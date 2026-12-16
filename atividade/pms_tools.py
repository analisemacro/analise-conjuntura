"""Tools para coletar e analisar a Pesquisa Mensal de Serviços (PMS, IBGE).

Os códigos de tabelas, variáveis, classificações e pesos seguem o Anexo A
(anexos/anexo-sidra-pms.md) e as fórmulas seguem o Anexo B (anexos/anexo-analises-pms.md). O desenho é o
mesmo da pmc_tools.py: frequência mensal (AAAAMM), registros em lista de dicionários, sem
DataFrame, e o campo "fonte" em cada registro. Todas as taxas, médias e contribuições saem
dos dois números-índice (7167 sem ajuste, 7168 com ajuste).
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
FIM_ABERTO = "209912"      # traz até o último mês divulgado
INICIO_SERIE = "201101"    # todas as séries da PMS começam em janeiro de 2011

TABELA_TOTAL = 5906        # total de serviços, índice-síntese
TABELA_ATIVIDADES = 8688   # atividades, total e subdivisões

VARIAVEIS = {
    "sem_ajuste": 7167,    # número-índice, sem ajuste sazonal (2022 = 100)
    "com_ajuste": 7168,    # número-índice com ajuste sazonal (2022 = 100)
}

# Classificação 11046: tipo de índice
TIPOS = {"volume": 56726, "receita": 56725}

# Classificação 12355: as cinco atividades, o total e as subdivisões (nome curto -> código)
ATIVIDADES = {
    "total": 107071, "familias": 106869, "informacao": 106874, "profissionais": 31399,
    "transportes": 106876, "outros": 31426,
}
SUBDIVISOES = {
    "alojamento_alimentacao": 106870, "alojamento": 56692, "alimentacao": 56693,
    "outros_familias": 31396, "tic": 31397, "telecomunicacoes": 39321,
    "tecnologia_informacao": 39322, "audiovisual": 31398, "tecnico_profissionais": 31400,
    "administrativos": 31421, "alugueis": 56694, "apoio_empresas": 56695,
    "transporte_terrestre": 31422, "rodoviario_cargas": 56696,
    "rodoviario_passageiros": 56697, "outros_terrestre": 56698, "aquaviario": 31423,
    "aereo": 31424, "armazenagem_correio": 31425, "residuos": 56699,
    "auxiliares_financeiros": 56700, "imobiliarias": 56701, "outros_nao_especificados": 56702,
}
CODIGOS = {**ATIVIDADES, **SUBDIVISOES}
NOMES = {str(c): n for n, c in CODIGOS.items()}

# Pesos de volume das cinco atividades na base 2022, em % (Anexo A)
PESOS = {
    "familias": 8.24, "informacao": 23.46, "profissionais": 21.67,
    "transportes": 36.40, "outros": 10.23,
}
CINCO = list(PESOS)


# ---------------------------------------------------------------- auxiliares

_deslocar = datas.deslocar_mes


def _series(registros: list[dict]) -> dict[str, dict[str, float]]:
    """Reorganiza os registros de coletar_pms em {atividade: {mes: valor}}."""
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


def _fonte(*tabelas: int) -> str:
    tabelas = sorted(set(tabelas))
    if len(tabelas) == 1:
        return f"IBGE, SIDRA, tabela {tabelas[0]}"
    return f"IBGE, SIDRA, tabelas {' e '.join(str(t) for t in tabelas)}"


def _validar_tipo(tipo: str) -> None:
    if tipo not in TIPOS:
        raise ValueError(f"tipo deve ser 'volume' ou 'receita', recebido: {tipo!r}")


# ---------------------------------------------------------------- tools

def coletar_pms(variavel: str = "sem_ajuste", tipo: str = "volume",
                atividades: list[str] | None = None, inicio: str = INICIO_SERIE) -> list[dict]:
    """Busca o número-índice da Pesquisa Mensal de Serviços na API do SIDRA.

    É a base das outras tools: todas coletam os dados por aqui. Sem atividades, usa a
    tabela do índice-síntese do total (5906); com atividades, a tabela por atividade (8688).

    Parâmetros:
        variavel: "sem_ajuste" (7167) ou "com_ajuste" (7168), índices com 2022 = 100.
        tipo: "volume" (56726, quantidade, padrão) ou "receita" (56725, receita nominal,
            inclui a inflação). Classificação 11046.
        atividades: nomes curtos da classificação 12355: as cinco atividades ("familias",
            "informacao", "profissionais", "transportes", "outros"), "total" ou as
            subdivisões do Anexo A; None para o total pela tabela 5906.
        inicio: primeiro mês no formato AAAAMM (padrão: 201101, início da série). A série
            vai até o último mês divulgado.

    Retorna:
        Lista de registros {"mes": "AAAAMM", "atividade": nome curto ou "total",
        "valor": float, "fonte": "IBGE, SIDRA, tabela N"}, ordenada por atividade e mês.
        Valores ausentes ("...", "-", "X") são descartados.
    """
    if variavel not in VARIAVEIS:
        raise ValueError(f"variavel deve ser uma de {list(VARIAVEIS)}")
    _validar_tipo(tipo)
    tabela = TABELA_ATIVIDADES if atividades is not None else TABELA_TOTAL
    url = URL_SIDRA.format(tabela=tabela, inicio=inicio, fim=FIM_ABERTO,
                           variavel=VARIAVEIS[variavel])
    url += f"&classificacao=11046[{TIPOS[tipo]}]"
    if atividades is not None:
        desconhecidas = [a for a in atividades if a not in CODIGOS]
        if desconhecidas:
            raise ValueError(f"atividades desconhecidas: {desconhecidas}")
        url += f"|12355[{','.join(str(CODIGOS[a]) for a in atividades)}]"

    with urllib.request.urlopen(url, timeout=120) as resposta:
        conteudo = resposta.read()
    if conteudo[:2] == b"\x1f\x8b":  # a API às vezes responde em gzip sem avisar
        conteudo = gzip.decompress(conteudo)
    dados = json.loads(conteudo)

    registros = []
    for resultado in dados[0]["resultados"]:
        atividade = "total"
        for classificacao in resultado["classificacoes"]:
            if classificacao["id"] == "12355":
                codigo = next(iter(classificacao["categoria"]))
                atividade = NOMES.get(codigo, codigo)
        for mes, valor in resultado["series"][0]["serie"].items():
            try:
                registros.append({"mes": mes, "atividade": atividade, "valor": float(valor),
                                  "fonte": _fonte(tabela)})
            except (TypeError, ValueError):
                continue  # "...", "-", "X"
    registros.sort(key=lambda r: (r["atividade"], r["mes"]))
    return registros


def taxas_pms(tipo: str = "volume") -> list[dict]:
    """Calcula as quatro taxas do total de serviços em cada mês.

    - margem: X[t] / X[t-1] − 1, no índice com ajuste sazonal (7168);
    - interanual: X[t] / X[t-12] − 1, no índice sem ajuste (7167);
    - acumulada_ano: soma do ano até t / mesmos meses do ano anterior − 1 (7167);
    - acumulada_12m: soma de t-11 a t / soma de t-23 a t-12 − 1 (7167).

    Parâmetros:
        tipo: "volume" (crescimento real, padrão) ou "receita" (receita nominal, inclui a
            inflação dos serviços).

    Retorna:
        Lista de registros {"mes", "tipo", "margem", "interanual", "acumulada_ano",
        "acumulada_12m", "fonte"}, em %, com None onde a taxa ainda não pode ser calculada.
    """
    _validar_tipo(tipo)
    sem = _series(coletar_pms("sem_ajuste", tipo))["total"]
    com = _series(coletar_pms("com_ajuste", tipo))["total"]
    return [
        {
            "mes": t, "tipo": tipo,
            "margem": _margem(com, t),
            "interanual": _interanual(sem, t),
            "acumulada_ano": _acumulada_ano(sem, t),
            "acumulada_12m": _acumulada_12m(sem, t),
            "fonte": _fonte(TABELA_TOTAL),
        }
        for t in sorted(sem)
    ]


def taxas_atividades() -> list[dict]:
    """Calcula margem, interanual e acumulada em 12 meses de cada uma das cinco atividades.

    A margem vem do índice com ajuste (7168) e as outras duas do índice sem ajuste (7167),
    no volume de serviços (tabela 8688). Ao lado, o peso da atividade na base 2022.

    Sem parâmetros: usa a série inteira, desde 2011, até o último mês divulgado.

    Retorna:
        Lista de registros {"mes", "atividade", "peso", "margem", "interanual",
        "acumulada_12m", "fonte"}, em %, ordenada por atividade e mês.
    """
    sem = _series(coletar_pms("sem_ajuste", atividades=CINCO))
    com = _series(coletar_pms("com_ajuste", atividades=CINCO))
    registros = []
    for a in CINCO:
        serie, ajustada = sem.get(a, {}), com.get(a, {})
        for t in sorted(serie):
            registros.append({
                "mes": t, "atividade": a, "peso": PESOS[a],
                "margem": _margem(ajustada, t),
                "interanual": _interanual(serie, t),
                "acumulada_12m": _acumulada_12m(serie, t),
                "fonte": _fonte(TABELA_ATIVIDADES),
            })
    return registros


def contribuicoes_pms(inicio: str = "202301") -> list[dict]:
    """Decompõe, mês a mês, a variação interanual do volume de serviços nas cinco atividades.

    - contribuição = peso da atividade (base 2022, Anexo A) × variação interanual da
      atividade, em p.p.;
    - resíduo = variação interanual do total − soma das contribuições. O IBGE encadeia os
      pesos mês a mês, por isso os pesos fixos aproximam o total e a diferença fica no
      resíduo.

    Parâmetros:
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "peso", "variacao", "contribuicao", "fonte"},
        com uma linha "residuo" e uma linha "total" (variação do total) por mês. Peso e
        variação em %, contribuição em p.p.
    """
    coleta = _deslocar(inicio, 12)
    atividades = _series(coletar_pms("sem_ajuste", atividades=CINCO, inicio=coleta))
    total = _series(coletar_pms("sem_ajuste", inicio=coleta))["total"]
    fonte = _fonte(TABELA_TOTAL, TABELA_ATIVIDADES)
    registros = []
    for t in sorted(total):
        if t < inicio:
            continue
        variacao_total = _interanual(total, t)
        if variacao_total is None:
            continue
        soma = 0.0
        for a in CINCO:
            variacao = _interanual(atividades.get(a, {}), t)
            if variacao is None:
                continue
            contribuicao = PESOS[a] / 100 * variacao
            soma += contribuicao
            registros.append({"mes": t, "atividade": a, "peso": PESOS[a], "variacao": variacao,
                              "contribuicao": round(contribuicao, 2), "fonte": fonte})
        registros.append({"mes": t, "atividade": "residuo", "peso": None, "variacao": None,
                          "contribuicao": round(variacao_total - soma, 2), "fonte": fonte})
        registros.append({"mes": t, "atividade": "total", "peso": 100.0,
                          "variacao": variacao_total, "contribuicao": variacao_total,
                          "fonte": fonte})
    return registros


def indice_pms(base: str = "201912", inicio: str = "201912") -> list[dict]:
    """Rebaseia o índice de volume com ajuste sazonal do total e de cada atividade.

    índice = X[t] / X[base] × 100, no volume com ajuste (7168): o total pela tabela 5906 e
    as cinco atividades pela 8688.

    Parâmetros:
        base: mês-base no formato AAAAMM (padrão: dezembro de 2019 = 100).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "indice", "fonte"}, com o total como
        atividade "total"; índice com o mês-base = 100.
    """
    primeiro = min(inicio, base)
    series = _series(coletar_pms("com_ajuste", atividades=CINCO, inicio=primeiro))
    series["total"] = _series(coletar_pms("com_ajuste", inicio=primeiro))["total"]
    fonte = _fonte(TABELA_TOTAL, TABELA_ATIVIDADES)
    registros = []
    for a in ["total"] + CINCO:
        serie = series.get(a, {})
        if not serie.get(base):
            raise ValueError(f"o mês-base {base} não está na série de {a}")
        for t in sorted(serie):
            if t >= inicio:
                registros.append({"mes": t, "atividade": a,
                                  "indice": round(serie[t] / serie[base] * 100, 2),
                                  "fonte": fonte})
    return registros


def acumulado_12m_atividades(inicio: str = "201901") -> list[dict]:
    """Calcula, mês a mês, a variação acumulada em 12 meses de cada atividade e do total.

    acumulada_12m = soma de t-11 a t / soma de t-23 a t-12 − 1, no volume sem ajuste
    (7167): o total pela tabela 5906 e as cinco atividades pela 8688.

    Parâmetros:
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "acumulada_12m", "fonte"}, em %, com o
        total como atividade "total".
    """
    coleta = _deslocar(inicio, 23)  # a primeira taxa precisa de 24 meses
    series = _series(coletar_pms("sem_ajuste", atividades=CINCO, inicio=coleta))
    series["total"] = _series(coletar_pms("sem_ajuste", inicio=coleta))["total"]
    fonte = _fonte(TABELA_TOTAL, TABELA_ATIVIDADES)
    registros = []
    for a in ["total"] + CINCO:
        serie = series.get(a, {})
        for t in sorted(serie):
            taxa = _acumulada_12m(serie, t)
            if t >= inicio and taxa is not None:
                registros.append({"mes": t, "atividade": a, "acumulada_12m": taxa,
                                  "fonte": fonte})
    return registros


def medias_moveis(atividade: str = "total", janelas: list[int] = [3, 6],
                  inicio: str = "201901") -> list[dict]:
    """Calcula médias móveis do número-índice de volume com ajuste sazonal (7168).

    mm_n[t] = média de X[t-n+1] a X[t], para cada janela n. A média móvel suaviza o ruído
    mês a mês do índice dessazonalizado.

    Parâmetros:
        atividade: "total" (tabela 5906, padrão) ou uma das cinco atividades ("familias",
            "informacao", "profissionais", "transportes", "outros"), pela tabela 8688.
        janelas: tamanhos das janelas, em meses (padrão: 3 e 6).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "atividade", "indice", "mm3", "mm6", ..., "fonte"}, com
        o índice e as médias na base 2022 = 100; None enquanto a janela não estiver completa.
    """
    if atividade != "total" and atividade not in PESOS:
        raise ValueError(f"atividade deve ser 'total' ou uma de {CINCO}")
    if not janelas or any(n < 2 for n in janelas):
        raise ValueError("janelas devem ser inteiros maiores ou iguais a 2")
    coleta = _deslocar(inicio, max(janelas) - 1)
    if atividade == "total":
        serie = _series(coletar_pms("com_ajuste", inicio=coleta))["total"]
        fonte = _fonte(TABELA_TOTAL)
    else:
        serie = _series(coletar_pms("com_ajuste", atividades=[atividade], inicio=coleta))[atividade]
        fonte = _fonte(TABELA_ATIVIDADES)
    registros = []
    for t in sorted(serie):
        if t < inicio:
            continue
        registro = {"mes": t, "atividade": atividade, "indice": serie[t]}
        for n in janelas:
            soma = _soma(serie, t, n)
            registro[f"mm{n}"] = round(soma / n, 2) if soma is not None else None
        registro["fonte"] = fonte
        registros.append(registro)
    return registros


# As 19 folhas da classificação 12355 (Anexo A): os segmentos sem subdivisão abaixo deles
SEGMENTOS = [
    "alojamento", "alimentacao", "outros_familias",
    "telecomunicacoes", "tecnologia_informacao", "audiovisual",
    "tecnico_profissionais", "alugueis", "apoio_empresas",
    "rodoviario_cargas", "rodoviario_passageiros", "outros_terrestre", "aquaviario", "aereo",
    "armazenagem_correio",
    "residuos", "auxiliares_financeiros", "imobiliarias", "outros_nao_especificados",
]


def difusao_pms(inicio: str = "202301") -> list[dict]:
    """Calcula a difusão do volume de serviços: a parcela dos 19 segmentos que cresceram.

    Em cada mês, difusao = segmentos com variação interanual positiva / 19 × 100, no índice
    de volume sem ajuste (7167) das 19 folhas da classificação 12355 (tabela 8688). A
    difusão é um nível, não uma taxa: 100% quer dizer que todos os segmentos cresceram sobre
    o mesmo mês do ano anterior.

    Nove segmentos só têm série a partir de janeiro de 2022 (base 2022); por isso a difusão
    com os 19 completos começa em janeiro de 2023, e meses com algum segmento sem taxa
    ficam de fora.

    Parâmetros:
        inicio: primeiro mês do resultado, no formato AAAAMM (padrão e mínimo útil: 202301).

    Retorna:
        Lista de registros {"mes", "difusao", "positivos", "segmentos", "fonte"}: difusão em
        %, número de segmentos com alta e número de segmentos com taxa no mês (19).
    """
    coleta = _deslocar(inicio, 12)
    series = _series(coletar_pms("sem_ajuste", atividades=SEGMENTOS, inicio=coleta))
    meses = sorted({m for serie in series.values() for m in serie})
    registros = []
    for t in meses:
        if t < inicio:
            continue
        pares = [(series.get(s, {}).get(t), series.get(s, {}).get(_deslocar(t, 12)))
                 for s in SEGMENTOS]
        if any(x is None or base is None for x, base in pares):
            continue  # algum segmento sem taxa: a difusão não seria sobre os 19
        positivos = sum(1 for x, base in pares if x > base)  # sem arredondar a taxa
        registros.append({"mes": t, "difusao": round(positivos / len(SEGMENTOS) * 100, 2),
                          "positivos": positivos, "segmentos": len(SEGMENTOS),
                          "fonte": _fonte(TABELA_ATIVIDADES)})
    return registros
