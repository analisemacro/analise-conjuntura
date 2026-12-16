"""Tools para coletar e analisar a Pesquisa Mensal de Comércio (PMC, IBGE).

Os códigos de tabelas, variáveis, classificações e pesos seguem o Anexo A
(anexos/anexo-sidra-pmc.md) e as fórmulas seguem o Anexo B (anexos/anexo-analises-pmc.md). O desenho é o
mesmo da pib_tools.py, com frequência mensal (AAAAMM). Todas as funções devolvem lista de
registros (lista de dicionários), sem DataFrame.
"""

import gzip
import json
import urllib.request
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, taxas  # noqa: E402

URL_SIDRA = ("https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/"
             "{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]")
FIM_ABERTO = "209912"  # traz até o último mês divulgado

# Tabelas: (recorte, por atividade?) -> código
TABELAS = {
    ("restrito", False): 8880, ("ampliado", False): 8881,
    ("restrito", True): 8882, ("ampliado", True): 8883,
}
INICIO_SERIE = {"restrito": "200001", "ampliado": "200301"}

VARIAVEIS = {
    "sem_ajuste": 7169,         # número-índice, sem ajuste sazonal (2022 = 100)
    "com_ajuste": 7170,         # número-índice, com ajuste sazonal (2022 = 100)
    "margem_ibge": 11708,       # mês / mês anterior, com ajuste (publicada)
    "interanual_ibge": 11709,   # mês / mesmo mês do ano anterior (publicada)
    "acumulada_ano_ibge": 11710,
    "acumulada_12m_ibge": 11711,
}

# Classificação 11046: tipo de índice por recorte
TIPOS = {
    ("restrito", "volume"): 56734, ("restrito", "receita"): 56733,
    ("ampliado", "volume"): 56736, ("ampliado", "receita"): 56735,
}

# Classificação 85: nome curto -> código
ATIVIDADES = {
    "combustiveis": 90671, "hiper_alimentos": 90672, "tecidos_vestuario": 90673,
    "moveis_eletro": 2759, "farmacia_perfumaria": 103155, "livros_papelaria": 103156,
    "informatica_escritorio": 103157, "outros_pessoal_domestico": 103158,
    "veiculos_pecas": 103159, "material_construcao": 2762, "atacado_alimentos": 56741,
}
NOMES = {str(c): n for n, c in ATIVIDADES.items()}

# Pesos de volume na base 2022, em % (Anexo A)
PESOS = {
    "restrito": {
        "combustiveis": 12.06, "hiper_alimentos": 54.00, "tecidos_vestuario": 6.25,
        "moveis_eletro": 6.93, "farmacia_perfumaria": 9.33, "livros_papelaria": 0.33,
        "informatica_escritorio": 1.43, "outros_pessoal_domestico": 9.68,
    },
    "ampliado": {
        "combustiveis": 7.19, "hiper_alimentos": 32.18, "tecidos_vestuario": 3.72,
        "moveis_eletro": 4.13, "farmacia_perfumaria": 5.56, "livros_papelaria": 0.20,
        "informatica_escritorio": 0.85, "outros_pessoal_domestico": 5.77,
        "veiculos_pecas": 16.82, "material_construcao": 7.67, "atacado_alimentos": 15.91,
    },
}
SEM_AJUSTE_SAZONAL = {"atacado_alimentos"}  # sem série 7170


# ---------------------------------------------------------------- auxiliares

def _validar_recorte(recorte: str) -> None:
    if recorte not in INICIO_SERIE:
        raise ValueError(f"recorte deve ser 'restrito' ou 'ampliado', recebido: {recorte!r}")


_deslocar = datas.deslocar_mes


def _series(registros: list[dict]) -> dict[str, dict[str, float]]:
    """Reorganiza os registros de coletar_pmc em {atividade: {mes: valor}}."""
    saida: dict[str, dict[str, float]] = {}
    for r in registros:
        saida.setdefault(r["atividade"], {})[r["mes"]] = r["valor"]
    return saida


_taxa = taxas.taxa


_soma = taxas.soma


_margem = taxas.margem


_interanual = taxas.interanual


_acumulada_ano = taxas.acumulada_ano


_acumulada_12m = taxas.acumulada_12m


def _fonte(recorte: str, por_atividade: bool) -> str:
    return f"IBGE, SIDRA, tabela {TABELAS[(recorte, por_atividade)]}"


# ---------------------------------------------------------------- tools

def coletar_pmc(recorte: str, variavel: str = "sem_ajuste", tipo: str = "volume",
                atividades: list[str] | None = None, inicio: str | None = None) -> list[dict]:
    """Busca uma série da Pesquisa Mensal de Comércio na API do SIDRA.

    É a base das outras tools: todas coletam os dados por aqui. Sem atividades, usa a
    tabela do índice-síntese (8880 restrito, 8881 ampliado); com atividades, a tabela por
    atividade (8882 restrito, 8883 ampliado).

    Parâmetros:
        recorte: "restrito" (varejo) ou "ampliado" (varejo + veículos, material de
            construção e atacado alimentar).
        variavel: "sem_ajuste" (7169), "com_ajuste" (7170) ou uma taxa publicada pelo
            IBGE: "margem_ibge" (11708), "interanual_ibge" (11709), "acumulada_ano_ibge"
            (11710), "acumulada_12m_ibge" (11711).
        tipo: "volume" (quantidade, padrão) ou "receita" (receita nominal, inclui a
            inflação). Classificação 11046.
        atividades: nomes curtos da classificação 85 (ex.: ["combustiveis"]), ["all"] para
            todas, ou None para o total do recorte.
        inicio: primeiro mês no formato AAAAMM; None usa o início da série do recorte.
            A série vai até o último mês divulgado.

    Retorna:
        Lista de registros {"mes": "AAAAMM", "atividade": nome curto ou "total",
        "valor": float, "fonte": "IBGE, SIDRA, tabela N"}, ordenada por atividade e mês.
        Valores ausentes ("...", "-", "X") são descartados.
    """
    _validar_recorte(recorte)
    if variavel not in VARIAVEIS:
        raise ValueError(f"variavel deve ser uma de {list(VARIAVEIS)}")
    if (recorte, tipo) not in TIPOS:
        raise ValueError("tipo deve ser 'volume' ou 'receita'")
    por_atividade = atividades is not None
    tabela = TABELAS[(recorte, por_atividade)]
    url = URL_SIDRA.format(tabela=tabela, inicio=inicio or INICIO_SERIE[recorte],
                           fim=FIM_ABERTO, variavel=VARIAVEIS[variavel])
    url += f"&classificacao=11046[{TIPOS[(recorte, tipo)]}]"
    if por_atividade:
        if atividades == ["all"]:
            codigos = "all"
        else:
            desconhecidas = [a for a in atividades if a not in ATIVIDADES]
            if desconhecidas:
                raise ValueError(f"atividades desconhecidas: {desconhecidas}")
            codigos = ",".join(str(ATIVIDADES[a]) for a in atividades)
        url += f"|85[{codigos}]"

    with urllib.request.urlopen(url, timeout=120) as resposta:
        conteudo = resposta.read()
    if conteudo[:2] == b"\x1f\x8b":  # a API às vezes responde em gzip sem avisar
        conteudo = gzip.decompress(conteudo)
    dados = json.loads(conteudo)

    registros = []
    for resultado in dados[0]["resultados"]:
        atividade = "total"
        for classificacao in resultado["classificacoes"]:
            if classificacao["id"] == "85":
                codigo = next(iter(classificacao["categoria"]))
                atividade = NOMES.get(codigo, codigo)  # subdivisões ficam com o código
        for mes, valor in resultado["series"][0]["serie"].items():
            try:
                registros.append({"mes": mes, "atividade": atividade, "valor": float(valor),
                                  "fonte": f"IBGE, SIDRA, tabela {tabela}"})
            except (TypeError, ValueError):
                continue  # "...", "-", "X"
    registros.sort(key=lambda r: (r["atividade"], r["mes"]))
    return registros


def taxas_pmc(recorte: str) -> list[dict]:
    """Calcula as quatro taxas do volume de vendas do recorte e as põe ao lado das publicadas.

    - margem: X[t] / X[t-1] − 1, no índice com ajuste sazonal (7170);
    - interanual: X[t] / X[t-12] − 1, no índice sem ajuste (7169);
    - acumulada_ano: soma do ano até t / mesmos meses do ano anterior − 1 (7169);
    - acumulada_12m: soma de t-11 a t / soma de t-23 a t-12 − 1 (7169).
    Ao lado de cada uma, a taxa publicada pelo IBGE (variáveis 11708 a 11711), só para
    verificação.

    Parâmetros:
        recorte: "restrito" ou "ampliado".

    Retorna:
        Lista de registros {"mes", "recorte", "margem", "margem_ibge", "interanual",
        "interanual_ibge", "acumulada_ano", "acumulada_ano_ibge", "acumulada_12m",
        "acumulada_12m_ibge", "fonte"}, em %, com None onde a taxa não existe.
    """
    _validar_recorte(recorte)
    sem = _series(coletar_pmc(recorte, "sem_ajuste"))["total"]
    com = _series(coletar_pmc(recorte, "com_ajuste"))["total"]
    publicadas = {v: _series(coletar_pmc(recorte, v)).get("total", {})
                  for v in ("margem_ibge", "interanual_ibge", "acumulada_ano_ibge",
                            "acumulada_12m_ibge")}
    return [
        {
            "mes": t, "recorte": recorte,
            "margem": _margem(com, t), "margem_ibge": publicadas["margem_ibge"].get(t),
            "interanual": _interanual(sem, t),
            "interanual_ibge": publicadas["interanual_ibge"].get(t),
            "acumulada_ano": _acumulada_ano(sem, t),
            "acumulada_ano_ibge": publicadas["acumulada_ano_ibge"].get(t),
            "acumulada_12m": _acumulada_12m(sem, t),
            "acumulada_12m_ibge": publicadas["acumulada_12m_ibge"].get(t),
            "fonte": _fonte(recorte, False),
        }
        for t in sorted(sem)
    ]


def taxas_atividades(recorte: str) -> list[dict]:
    """Calcula margem, interanual e acumulada em 12 meses de cada atividade do recorte.

    A margem vem do índice com ajuste (7170) e as outras duas do índice sem ajuste (7169),
    no volume de vendas. Ao lado, o peso da atividade na base 2022. O atacado alimentar não
    tem série com ajuste sazonal e fica sem margem.

    Parâmetros:
        recorte: "restrito" (8 atividades, tabela 8882) ou "ampliado" (11, tabela 8883).

    Retorna:
        Lista de registros {"mes", "atividade", "peso", "margem", "interanual",
        "acumulada_12m", "fonte"}, em %, ordenada por atividade e mês.
    """
    _validar_recorte(recorte)
    nomes = list(PESOS[recorte])
    sem = _series(coletar_pmc(recorte, "sem_ajuste", atividades=nomes))
    com = _series(coletar_pmc(recorte, "com_ajuste",
                              atividades=[a for a in nomes if a not in SEM_AJUSTE_SAZONAL]))
    registros = []
    for a in nomes:
        serie, ajustada = sem.get(a, {}), com.get(a, {})
        for t in sorted(serie):
            registros.append({
                "mes": t, "atividade": a, "peso": PESOS[recorte][a],
                "margem": _margem(ajustada, t) if ajustada else None,
                "interanual": _interanual(serie, t),
                "acumulada_12m": _acumulada_12m(serie, t),
                "fonte": _fonte(recorte, True),
            })
    return registros


def contribuicoes_pmc(recorte: str, inicio: str = "202301") -> list[dict]:
    """Decompõe a variação interanual do volume de vendas nas contribuições das atividades.

    - contribuição = peso da atividade (base 2022, Anexo A) × variação interanual da
      atividade, em p.p.;
    - resíduo = variação interanual do total − soma das contribuições. O IBGE encadeia os
      pesos mês a mês, por isso os pesos fixos aproximam a composição publicada e a
      diferença fica no resíduo.

    Parâmetros:
        recorte: "restrito" ou "ampliado".
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "peso", "variacao", "contribuicao", "fonte"},
        com uma linha "residuo" e uma linha "total" (variação do recorte) por mês. Peso e
        variação em %, contribuição em p.p.
    """
    _validar_recorte(recorte)
    coleta = _deslocar(inicio, 12)
    pesos = PESOS[recorte]
    atividades = _series(coletar_pmc(recorte, "sem_ajuste", atividades=list(pesos), inicio=coleta))
    total = _series(coletar_pmc(recorte, "sem_ajuste", inicio=coleta))["total"]
    fonte = f"IBGE, SIDRA, tabelas {TABELAS[(recorte, False)]} e {TABELAS[(recorte, True)]}"
    registros = []
    for t in sorted(total):
        if t < inicio:
            continue
        variacao_total = _interanual(total, t)
        if variacao_total is None:
            continue
        soma = 0.0
        for a, peso in pesos.items():
            variacao = _interanual(atividades.get(a, {}), t)
            if variacao is None:
                continue
            contribuicao = peso / 100 * variacao
            soma += contribuicao
            registros.append({"mes": t, "atividade": a, "peso": peso, "variacao": variacao,
                              "contribuicao": round(contribuicao, 2), "fonte": fonte})
        registros.append({"mes": t, "atividade": "residuo", "peso": None, "variacao": None,
                          "contribuicao": round(variacao_total - soma, 2), "fonte": fonte})
        registros.append({"mes": t, "atividade": "total", "peso": 100.0,
                          "variacao": variacao_total, "contribuicao": variacao_total,
                          "fonte": fonte})
    return registros


def indice_pmc(recorte: str, base: str = "201912", inicio: str = "201901") -> list[dict]:
    """Rebaseia o índice com ajuste sazonal do total e de cada atividade num mês-base.

    índice = X[t] / X[base] × 100, no volume com ajuste (7170). O atacado alimentar fica
    de fora: não tem série com ajuste e começa em 2022.

    Parâmetros:
        recorte: "restrito" ou "ampliado".
        base: mês-base no formato AAAAMM (padrão: dezembro de 2019 = 100).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "indice", "fonte"}, com o total do recorte
        como atividade "total"; índice com base no mês escolhido = 100.
    """
    _validar_recorte(recorte)
    primeiro = min(inicio, base)
    nomes = [a for a in PESOS[recorte] if a not in SEM_AJUSTE_SAZONAL]
    series = _series(coletar_pmc(recorte, "com_ajuste", atividades=nomes, inicio=primeiro))
    series["total"] = _series(coletar_pmc(recorte, "com_ajuste", inicio=primeiro))["total"]
    fonte = f"IBGE, SIDRA, tabelas {TABELAS[(recorte, False)]} e {TABELAS[(recorte, True)]}"
    registros = []
    for a in ["total"] + nomes:
        serie = series.get(a, {})
        if not serie.get(base):
            continue
        for t in sorted(serie):
            if t >= inicio:
                registros.append({"mes": t, "atividade": a,
                                  "indice": round(serie[t] / serie[base] * 100, 2),
                                  "fonte": fonte})
    return registros


def margem_bruta_e_ajustada(recorte: str, mes: str | None = None) -> list[dict]:
    """Compara a margem calculada no índice sem ajuste e no índice com ajuste sazonal.

    - margem_bruta: X[t] / X[t-1] − 1 no índice sem ajuste (7169);
    - margem_ajustada: a mesma conta no índice com ajuste (7170);
    - diferenca: bruta − ajustada, o efeito sazonal do mês (em dezembro, o Natal).

    Parâmetros:
        recorte: "restrito" ou "ampliado".
        mes: mês no formato AAAAMM; None usa o último dezembro divulgado.

    Retorna:
        Lista com um registro {"mes", "recorte", "margem_bruta", "margem_ajustada",
        "diferenca", "fonte"}, em % (diferença em p.p.).
    """
    _validar_recorte(recorte)
    sem = _series(coletar_pmc(recorte, "sem_ajuste"))["total"]
    com = _series(coletar_pmc(recorte, "com_ajuste"))["total"]
    if mes is None:
        mes = max(t for t in sem if t.endswith("12"))
    if mes not in sem:
        raise ValueError(f"o mês {mes} não está na série")
    bruta, ajustada = _margem(sem, mes), _margem(com, mes)
    diferenca = round(bruta - ajustada, 2) if None not in (bruta, ajustada) else None
    return [{"mes": mes, "recorte": recorte, "margem_bruta": bruta,
             "margem_ajustada": ajustada, "diferenca": diferenca,
             "fonte": _fonte(recorte, False)}]


def medias_moveis(recorte: str, janelas: list[int] = [3, 6], inicio: str = "201901") -> list[dict]:
    """Calcula médias móveis do número-índice de volume com ajuste sazonal (7170).

    mm_n[t] = média de X[t-n+1] a X[t], para cada janela n. A média móvel suaviza o ruído
    mês a mês do índice dessazonalizado.

    Parâmetros:
        recorte: "restrito" ou "ampliado".
        janelas: tamanhos das janelas, em meses (padrão: 3 e 6).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "recorte", "indice", "mm3", "mm6", ..., "fonte"}, com o
        índice e as médias na base 2022 = 100; None enquanto a janela não estiver completa.
    """
    _validar_recorte(recorte)
    if not janelas or any(n < 2 for n in janelas):
        raise ValueError("janelas devem ser inteiros maiores ou iguais a 2")
    coleta = _deslocar(inicio, max(janelas) - 1)
    serie = _series(coletar_pmc(recorte, "com_ajuste", inicio=coleta))["total"]
    registros = []
    for t in sorted(serie):
        if t < inicio:
            continue
        registro = {"mes": t, "recorte": recorte, "indice": serie[t]}
        for n in janelas:
            soma = _soma(serie, t, n)
            registro[f"mm{n}"] = round(soma / n, 2) if soma is not None else None
        registro["fonte"] = _fonte(recorte, False)
        registros.append(registro)
    return registros
