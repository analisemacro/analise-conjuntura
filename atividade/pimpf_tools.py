"""Tools para coletar e analisar a Pesquisa Industrial Mensal - Produção Física (PIM-PF, IBGE).

Os códigos de tabelas, variáveis, classificações e pesos seguem o Anexo A
(anexos/anexo-sidra-pimpf.md) e as fórmulas seguem o Anexo B (anexos/anexo-analises-pimpf.md). O desenho é
o mesmo da pmc_tools.py e da pms_tools.py: frequência mensal (AAAAMM), registros em lista de
dicionários, sem DataFrame, e o campo "fonte" em cada registro. A PIM-PF não tem tipo de
índice: ela mede só a produção física (quantidade). Todas as taxas, contribuições, difusões e
médias trimestrais saem dos dois números-índice (12606 sem ajuste, 12607 com ajuste).
"""

import math
import sys
from pathlib import Path

# coletar_pib, para as comparações com o PIB trimestral (aula 06)
from pib_tools import coletar_pib  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, rede, taxas  # noqa: E402

URL_SIDRA = ("https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/"
             "{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]")
FIM_ABERTO = "209912"      # traz até o último mês divulgado
INICIO_SERIE = "200201"    # todas as séries da PIM-PF começam em janeiro de 2002

TABELA_SECOES = 8888       # indústria geral, seções e 24 atividades (classificação 544)
TABELA_CATEGORIAS = 8887   # grandes categorias econômicas (classificação 543)
CLASSIFICACAO = {TABELA_SECOES: 544, TABELA_CATEGORIAS: 543}

VARIAVEIS = {
    "sem_ajuste": 12606,   # número-índice, sem ajuste sazonal (2022 = 100)
    "com_ajuste": 12607,   # número-índice com ajuste sazonal (2022 = 100)
}

# Classificação 544: indústria geral e seções (nome curto -> código)
SECOES = {"geral": 129314, "extrativa": 129315, "transformacao": 129316}

# Classificação 544: as 24 atividades da transformação
ATIVIDADES = {
    "alimentos": 129317, "bebidas": 129318, "fumo": 129319, "texteis": 129320,
    "vestuario": 129321, "couro_calcados": 129322, "madeira": 129323,
    "celulose_papel": 129324, "impressao": 129325, "petroleo_biocombustiveis": 129326,
    "quimicos": 56689, "farmaceuticos": 129330, "borracha_plastico": 129331,
    "minerais_nao_metalicos": 129332, "metalurgia": 129333, "produtos_de_metal": 129334,
    "informatica_eletronicos": 129335, "maquinas_eletricas": 129336,
    "maquinas_equipamentos": 129337, "veiculos": 129338, "outros_transporte": 129339,
    "moveis": 129340, "produtos_diversos": 129341, "manutencao": 129342,
}

# Classificação 543: grandes categorias econômicas
CATEGORIAS = {
    "bens_capital": 129278, "bens_intermediarios": 129283, "bens_consumo": 129300,
    "duraveis": 129301, "semi_nao_duraveis": 129305, "nao_especificados": 129311,
}

CODIGOS = {**SECOES, **ATIVIDADES, **CATEGORIAS}
NOMES = {str(c): n for n, c in CODIGOS.items()}
TABELA = {**{s: TABELA_SECOES for s in {**SECOES, **ATIVIDADES}},
          **{c: TABELA_CATEGORIAS for c in CATEGORIAS}}

# Pesos na indústria geral, em %, base PIA 2019 (Anexo A)
PESOS = {
    "geral": 100.00, "extrativa": 14.56, "transformacao": 85.44,
    "alimentos": 15.09, "bebidas": 2.99, "fumo": 0.42, "texteis": 1.27, "vestuario": 2.02,
    "couro_calcados": 1.44, "madeira": 1.05, "celulose_papel": 3.70, "impressao": 0.60,
    "petroleo_biocombustiveis": 13.52, "quimicos": 7.44, "farmaceuticos": 2.42,
    "borracha_plastico": 3.44, "minerais_nao_metalicos": 2.67, "metalurgia": 4.94,
    "produtos_de_metal": 3.01, "informatica_eletronicos": 2.02, "maquinas_eletricas": 2.27,
    "maquinas_equipamentos": 3.84, "veiculos": 6.19, "outros_transporte": 1.14,
    "moveis": 1.15, "produtos_diversos": 1.22, "manutencao": 1.59,
    "bens_capital": 6.01, "bens_intermediarios": 60.55, "bens_consumo": 31.84,
    "duraveis": 4.36, "semi_nao_duraveis": 27.48, "nao_especificados": 1.60,
}

# As quatro categorias da leitura (capital, intermediários, duráveis, semi e não duráveis)
QUATRO = ["bens_capital", "bens_intermediarios", "duraveis", "semi_nao_duraveis"]
VINTE_E_QUATRO = list(ATIVIDADES)

# Itens de cada nível de contribuição; a soma dos pesos de cada nível dá 100
NIVEIS = {
    "secoes": ["extrativa", "transformacao"],
    "categorias": QUATRO + ["nao_especificados"],
    "atividades": ["extrativa"] + VINTE_E_QUATRO,
}


# ---------------------------------------------------------------- auxiliares

_deslocar = datas.deslocar_mes


def _deslocar_trimestre(trimestre: str, k: int) -> str:
    """Devolve o trimestre AAAATT deslocado k trimestres para trás."""
    indice = int(trimestre[:4]) * 4 + int(trimestre[4:]) - 1 - k
    return f"{indice // 4}{indice % 4 + 1:02d}"


def _series(registros: list[dict], chave: str = "mes") -> dict[str, dict[str, float]]:
    """Reorganiza registros em {setor: {período: valor}}."""
    saida: dict[str, dict[str, float]] = {}
    for r in registros:
        saida.setdefault(r["setor"], {})[r[chave]] = r["valor"]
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


def _validar_setores(setores: list[str]) -> None:
    desconhecidos = [s for s in setores if s not in CODIGOS]
    if desconhecidos:
        raise ValueError(f"setores desconhecidos: {desconhecidos}; use os nomes curtos do Anexo A")


def _baixar(url, tentativas=5):
    return rede.json_(url, tentativas=tentativas)


def _correlacao(x: list[float], y: list[float]) -> float | None:
    """Correlação de Pearson entre duas listas de mesmo tamanho (None com menos de 3 pares)."""
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    return round(sxy / math.sqrt(sxx * syy), 2)


# ---------------------------------------------------------------- tools

def coletar_pimpf(variavel: str = "sem_ajuste", setores: list[str] | None = None,
                  inicio: str = INICIO_SERIE) -> list[dict]:
    """Busca o número-índice de produção física da PIM-PF na API do SIDRA.

    É a base das outras tools: todas coletam os dados por aqui. A indústria geral, as seções
    e as 24 atividades vêm da tabela 8888 (classificação 544); as grandes categorias, da
    tabela 8887 (classificação 543). Uma lista com setores das duas tabelas faz duas
    consultas.

    Parâmetros:
        variavel: "sem_ajuste" (12606) ou "com_ajuste" (12607), índices com 2022 = 100.
        setores: nomes curtos do Anexo A: "geral", "extrativa", "transformacao", as 24
            atividades (ex.: "veiculos") ou as categorias ("bens_capital",
            "bens_intermediarios", "bens_consumo", "duraveis", "semi_nao_duraveis",
            "nao_especificados"); None para a indústria geral.
        inicio: primeiro mês no formato AAAAMM (padrão: 200201, início da série). A série
            vai até o último mês divulgado.

    Retorna:
        Lista de registros {"mes": "AAAAMM", "setor": nome curto, "valor": float,
        "fonte": "IBGE, SIDRA, tabela N"}, ordenada por setor e mês. Valores ausentes
        ("...", "-", "X") são descartados.
    """
    if variavel not in VARIAVEIS:
        raise ValueError(f"variavel deve ser uma de {list(VARIAVEIS)}")
    setores = ["geral"] if setores is None else setores
    _validar_setores(setores)

    registros = []
    for tabela in (TABELA_SECOES, TABELA_CATEGORIAS):
        da_tabela = [s for s in setores if TABELA[s] == tabela]
        if not da_tabela:
            continue
        url = URL_SIDRA.format(tabela=tabela, inicio=inicio, fim=FIM_ABERTO,
                               variavel=VARIAVEIS[variavel])
        url += f"&classificacao={CLASSIFICACAO[tabela]}[{','.join(str(CODIGOS[s]) for s in da_tabela)}]"
        for resultado in _baixar(url)[0]["resultados"]:
            codigo = next(iter(resultado["classificacoes"][0]["categoria"]))
            setor = NOMES.get(codigo, codigo)
            for mes, valor in resultado["series"][0]["serie"].items():
                try:
                    registros.append({"mes": mes, "setor": setor, "valor": float(valor),
                                      "fonte": _fonte(tabela)})
                except (TypeError, ValueError):
                    continue  # "...", "-", "X"
    registros.sort(key=lambda r: (r["setor"], r["mes"]))
    return registros


def taxas_pimpf(setor: str = "geral") -> list[dict]:
    """Calcula as quatro taxas da produção física de um setor em cada mês.

    - margem: X[t] / X[t-1] − 1, no índice com ajuste sazonal (12607);
    - interanual: X[t] / X[t-12] − 1, no índice sem ajuste (12606);
    - acumulada_ano: soma do ano até t / mesmos meses do ano anterior − 1 (12606);
    - acumulada_12m: soma de t-11 a t / soma de t-23 a t-12 − 1 (12606).

    Parâmetros:
        setor: "geral" (indústria geral, padrão), "extrativa", "transformacao", uma das 24
            atividades ou uma das grandes categorias (nomes curtos do Anexo A).

    Retorna:
        Lista de registros {"mes", "setor", "margem", "interanual", "acumulada_ano",
        "acumulada_12m", "fonte"}, em %, com None onde a taxa ainda não pode ser calculada.
    """
    _validar_setores([setor])
    sem = _series(coletar_pimpf("sem_ajuste", [setor])).get(setor, {})
    com = _series(coletar_pimpf("com_ajuste", [setor])).get(setor, {})
    return [
        {
            "mes": t, "setor": setor,
            "margem": _margem(com, t),
            "interanual": _interanual(sem, t),
            "acumulada_ano": _acumulada_ano(sem, t),
            "acumulada_12m": _acumulada_12m(sem, t),
            "fonte": _fonte(TABELA[setor]),
        }
        for t in sorted(sem)
    ]


def taxas_categorias() -> list[dict]:
    """Calcula margem, interanual e acumulada em 12 meses das quatro grandes categorias.

    As categorias são bens de capital, bens intermediários, bens de consumo duráveis e bens
    de consumo semiduráveis e não duráveis (tabela 8887). A margem vem do índice com ajuste
    (12607) e as outras duas do índice sem ajuste (12606). Ao lado, o peso da categoria na
    indústria geral (PIA 2019).

    Sem parâmetros: usa a série inteira, desde 2002, até o último mês divulgado.

    Retorna:
        Lista de registros {"mes", "setor", "peso", "margem", "interanual",
        "acumulada_12m", "fonte"}, em %, ordenada por categoria e mês.
    """
    sem = _series(coletar_pimpf("sem_ajuste", QUATRO))
    com = _series(coletar_pimpf("com_ajuste", QUATRO))
    registros = []
    for c in QUATRO:
        serie, ajustada = sem.get(c, {}), com.get(c, {})
        for t in sorted(serie):
            registros.append({
                "mes": t, "setor": c, "peso": PESOS[c],
                "margem": _margem(ajustada, t),
                "interanual": _interanual(serie, t),
                "acumulada_12m": _acumulada_12m(serie, t),
                "fonte": _fonte(TABELA_CATEGORIAS),
            })
    return registros


def taxas_atividades() -> list[dict]:
    """Calcula a variação interanual e a acumulada em 12 meses das 24 atividades.

    As duas taxas vêm do índice sem ajuste (12606) da tabela 8888. Ao lado, o peso da
    atividade na indústria geral (PIA 2019); os 24 pesos somam 85,44, o peso da
    transformação.

    Sem parâmetros: usa a série inteira, desde 2002, até o último mês divulgado.

    Retorna:
        Lista de registros {"mes", "setor", "peso", "interanual", "acumulada_12m",
        "fonte"}, em %, ordenada por atividade e mês.
    """
    sem = _series(coletar_pimpf("sem_ajuste", VINTE_E_QUATRO))
    registros = []
    for a in VINTE_E_QUATRO:
        serie = sem.get(a, {})
        for t in sorted(serie):
            registros.append({
                "mes": t, "setor": a, "peso": PESOS[a],
                "interanual": _interanual(serie, t),
                "acumulada_12m": _acumulada_12m(serie, t),
                "fonte": _fonte(TABELA_SECOES),
            })
    return registros


def contribuicoes_pimpf(nivel: str = "secoes", inicio: str = "202301") -> list[dict]:
    """Decompõe, mês a mês, a variação interanual da indústria geral num nível de abertura.

    - contribuição = peso / 100 × variação interanual do item, em p.p. (pesos da PIA 2019,
      Anexo A);
    - resíduo = variação interanual da indústria geral − soma das contribuições. O IBGE
      encadeia os pesos, por isso os pesos fixos aproximam a indústria geral e a diferença
      fica no resíduo.

    Os itens de cada nível somam 100 de peso:
        "secoes": extrativa e transformação;
        "categorias": as quatro categorias e os bens não especificados;
        "atividades": as 24 atividades da transformação e a extrativa, que entra para que
            a soma feche na indústria geral.

    Parâmetros:
        nivel: "secoes" (padrão), "categorias" ou "atividades".
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "setor", "peso", "variacao", "contribuicao", "fonte"},
        com uma linha "residuo" e uma linha "geral" (variação da indústria geral) por mês.
        Peso e variação em %, contribuição em p.p.
    """
    if nivel not in NIVEIS:
        raise ValueError(f"nivel deve ser um de {list(NIVEIS)}, recebido: {nivel!r}")
    itens = NIVEIS[nivel]
    coleta = _deslocar(inicio, 12)
    series = _series(coletar_pimpf("sem_ajuste", ["geral"] + itens, inicio=coleta))
    geral = series["geral"]
    fonte = _fonte(*(TABELA[s] for s in ["geral"] + itens))
    registros = []
    for t in sorted(geral):
        if t < inicio:
            continue
        variacao_geral = _interanual(geral, t)
        if variacao_geral is None:
            continue
        soma = 0.0
        for s in itens:
            variacao = _interanual(series.get(s, {}), t)
            if variacao is None:
                continue
            contribuicao = PESOS[s] / 100 * variacao
            soma += contribuicao
            registros.append({"mes": t, "setor": s, "peso": PESOS[s], "variacao": variacao,
                              "contribuicao": round(contribuicao, 2), "fonte": fonte})
        registros.append({"mes": t, "setor": "residuo", "peso": None, "variacao": None,
                          "contribuicao": round(variacao_geral - soma, 2), "fonte": fonte})
        registros.append({"mes": t, "setor": "geral", "peso": 100.0,
                          "variacao": variacao_geral, "contribuicao": variacao_geral,
                          "fonte": fonte})
    return registros


def indice_pimpf(setores: list[str] | None = None, base: str = "201912",
                 inicio: str = "201912") -> list[dict]:
    """Rebaseia o índice de produção física com ajuste sazonal (12607) dos setores.

    índice = X[t] / X[base] × 100. A indústria geral sempre entra, ao lado dos setores
    pedidos, para servir de referência.

    Parâmetros:
        setores: nomes curtos do Anexo A (seções, atividades ou categorias); None para a
            extrativa e a transformação.
        base: mês-base no formato AAAAMM (padrão: dezembro de 2019 = 100).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "setor", "indice", "fonte"}, com o mês-base = 100,
        a indústria geral primeiro.
    """
    setores = ["extrativa", "transformacao"] if setores is None else setores
    todos = ["geral"] + [s for s in setores if s != "geral"]
    _validar_setores(todos)
    series = _series(coletar_pimpf("com_ajuste", todos, inicio=min(inicio, base)))
    fonte = _fonte(*(TABELA[s] for s in todos))
    registros = []
    for s in todos:
        serie = series.get(s, {})
        if not serie.get(base):
            raise ValueError(f"o mês-base {base} não está na série de {s}")
        for t in sorted(serie):
            if t >= inicio:
                registros.append({"mes": t, "setor": s,
                                  "indice": round(serie[t] / serie[base] * 100, 2),
                                  "fonte": fonte})
    return registros


def acumulado_12m(setores: list[str] | None = None, inicio: str = "201901") -> list[dict]:
    """Calcula, mês a mês, a variação acumulada em 12 meses dos setores e da indústria geral.

    acumulada_12m = soma de t-11 a t / soma de t-23 a t-12 − 1, no índice sem ajuste
    (12606).

    Parâmetros:
        setores: nomes curtos do Anexo A; None para as quatro grandes categorias (bens de
            capital, intermediários, duráveis, semi e não duráveis).
        inicio: primeiro mês do resultado, no formato AAAAMM.

    Retorna:
        Lista de registros {"mes", "setor", "acumulada_12m", "fonte"}, em %, a indústria
        geral primeiro.
    """
    setores = QUATRO if setores is None else setores
    todos = ["geral"] + [s for s in setores if s != "geral"]
    _validar_setores(todos)
    coleta = _deslocar(inicio, 23)  # a primeira taxa precisa de 24 meses
    series = _series(coletar_pimpf("sem_ajuste", todos, inicio=coleta))
    fonte = _fonte(*(TABELA[s] for s in todos))
    registros = []
    for s in todos:
        serie = series.get(s, {})
        for t in sorted(serie):
            taxa = _acumulada_12m(serie, t)
            if t >= inicio and taxa is not None:
                registros.append({"mes": t, "setor": s, "acumulada_12m": taxa,
                                  "fonte": fonte})
    return registros


def difusao_pimpf(inicio: str = "201901") -> list[dict]:
    """Calcula a difusão da produção física: a parcela das 24 atividades que cresceram.

    Em cada mês, difusao = atividades com variação interanual positiva / atividades com dado
    no mês × 100, no índice sem ajuste (12606) das 24 atividades da transformação (tabela
    8888). A comparação usa os índices sem arredondar a taxa. A difusão é um nível, não uma
    taxa: 100% quer dizer que todas as atividades produziram mais que no mesmo mês do ano
    anterior. Ao lado, a variação interanual da indústria geral.

    Parâmetros:
        inicio: primeiro mês do resultado, no formato AAAAMM (o mínimo útil é 200301).

    Retorna:
        Lista de registros {"mes", "difusao", "positivas", "atividades", "interanual",
        "fonte"}: difusão em %, número de atividades em alta, número de atividades com dado
        no mês e interanual da indústria geral, em %.
    """
    coleta = _deslocar(inicio, 12)
    series = _series(coletar_pimpf("sem_ajuste", ["geral"] + VINTE_E_QUATRO, inicio=coleta))
    geral = series["geral"]
    registros = []
    for t in sorted(geral):
        if t < inicio:
            continue
        pares = [(series.get(a, {}).get(t), series.get(a, {}).get(_deslocar(t, 12)))
                 for a in VINTE_E_QUATRO]
        pares = [(x, b) for x, b in pares if x is not None and b]
        if not pares:
            continue
        positivas = sum(1 for x, b in pares if x > b)
        registros.append({"mes": t, "difusao": round(positivas / len(pares) * 100, 2),
                          "positivas": positivas, "atividades": len(pares),
                          "interanual": _interanual(geral, t),
                          "fonte": _fonte(TABELA_SECOES)})
    return registros


def pimpf_trimestral(setor: str = "geral", inicio: str = "200201") -> list[dict]:
    """Converte o índice mensal sem ajuste (12606) de um setor em médias trimestrais.

    - media: média do índice nos três meses de cada trimestre completo (trimestres com
      algum mês faltando ficam de fora);
    - interanual: media[T] / media[T-4] − 1, a variação contra o mesmo trimestre do ano
      anterior, que é a comparação usada com o PIB.

    Parâmetros:
        setor: "geral" (padrão), uma seção, uma atividade ou uma categoria (Anexo A).
        inicio: primeiro trimestre do resultado, no formato AAAATT do PIB (ex.: "201201").

    Retorna:
        Lista de registros {"trimestre": "AAAATT", "setor", "media", "interanual",
        "fonte"}: média na base 2022 = 100 e interanual em % (None no primeiro ano).
    """
    _validar_setores([setor])
    coleta_t = _deslocar_trimestre(inicio, 4)
    coleta = f"{coleta_t[:4]}{(int(coleta_t[4:]) - 1) * 3 + 1:02d}"
    serie = _series(coletar_pimpf("sem_ajuste", [setor], inicio=max(coleta, INICIO_SERIE))).get(setor, {})
    medias: dict[str, float] = {}
    for ano in sorted({m[:4] for m in serie}):
        for q in range(1, 5):
            valores = [serie.get(f"{ano}{(q - 1) * 3 + k:02d}") for k in (1, 2, 3)]
            if None not in valores:
                medias[f"{ano}{q:02d}"] = sum(valores) / 3
    registros = []
    for trimestre in sorted(medias):
        if trimestre < inicio:
            continue
        registros.append({
            "trimestre": trimestre, "setor": setor,
            "media": round(medias[trimestre], 2),
            "interanual": _taxa(medias[trimestre],
                                medias.get(_deslocar_trimestre(trimestre, 4))),
            "fonte": _fonte(TABELA[setor]),
        })
    return registros


def _contra_pib(setor_pimpf: str, setor_pib: str, campo_pimpf: str, campo_pib: str,
                inicio: str) -> list[dict]:
    """Junta a interanual trimestral da PIM-PF com a de um setor do PIB (tabela 1620)."""
    pim = {r["trimestre"]: r["interanual"] for r in pimpf_trimestral(setor_pimpf, inicio)
           if r["interanual"] is not None}
    pib = {r["trimestre"]: r["valor"]
           for r in coletar_pib(1620, [setor_pib], _deslocar_trimestre(inicio, 4))}
    pares = []
    for t in sorted(pim):
        variacao_pib = _taxa(pib.get(t), pib.get(_deslocar_trimestre(t, 4)))
        if t >= inicio and variacao_pib is not None:
            pares.append((t, pim[t], variacao_pib))
    correlacao = _correlacao([p[1] for p in pares], [p[2] for p in pares])
    fonte = f"IBGE, SIDRA, tabelas {TABELA[setor_pimpf]} e 1620"
    return [{"trimestre": t, campo_pimpf: a, campo_pib: b, "correlacao": correlacao,
             "fonte": fonte} for t, a, b in pares]


def bk_e_fbcf(inicio: str = "201201") -> list[dict]:
    """Compara a produção física de bens de capital com o investimento (FBCF) do PIB.

    Por trimestre: a variação interanual da média trimestral de bens de capital na PIM-PF
    (pimpf_trimestral, tabela 8887) e a variação interanual da formação bruta de capital
    fixo no índice de volume do PIB sem ajuste (coletar_pib, tabela 1620, código 93406).
    A correlação de Pearson entre as duas é calculada sobre todos os trimestres do
    resultado e repetida em cada registro.

    Parâmetros:
        inicio: primeiro trimestre do resultado, no formato AAAATT (padrão: 201201).

    Retorna:
        Lista de registros {"trimestre", "bens_capital", "fbcf", "correlacao", "fonte"}:
        as duas interanuais em % e a correlação entre −1 e 1, só nos trimestres com as duas
        séries.
    """
    return _contra_pib("bens_capital", "fbcf", "bens_capital", "fbcf", inicio)


def pimpf_e_pib(inicio: str = "201201") -> list[dict]:
    """Compara a transformação na PIM-PF com a indústria de transformação no PIB.

    Por trimestre: a variação interanual da média trimestral da transformação na PIM-PF
    (pimpf_trimestral, tabela 8888) e a variação interanual da indústria de transformação no
    índice de volume do PIB sem ajuste (coletar_pib, tabela 1620, código 90693). A
    correlação de Pearson entre as duas é calculada sobre todos os trimestres do resultado e
    repetida em cada registro.

    Parâmetros:
        inicio: primeiro trimestre do resultado, no formato AAAATT (padrão: 201201).

    Retorna:
        Lista de registros {"trimestre", "pimpf", "pib", "correlacao", "fonte"}: as duas
        interanuais em % e a correlação entre −1 e 1, só nos trimestres com as duas séries.
    """
    return _contra_pib("transformacao", "transformacao", "pimpf", "pib", inicio)
