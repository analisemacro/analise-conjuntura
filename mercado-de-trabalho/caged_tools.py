"""Tools para coletar e analisar o Novo CAGED (dados agregados).

Os códigos seguem o Anexo A (anexos/anexo-fontes-caged.md) e as fórmulas o Anexo B
(anexos/anexo-analises-caged.md). O desenho é o das aulas anteriores: registros em lista de
dicionários, sem DataFrame, e o campo "fonte" em cada registro. Os microdados ficam fora.

Duas fontes: o Ipeadata (admissões, desligamentos e saldo) e o SGS do Banco Central
(estoque). Cada medida vem de uma fonte só. O mês de referência é o último presente nas
duas, e toda análise termina nele.
"""

import sys
import time
from pathlib import Path

# pnad_tools (aula 10): X-13 e empregados com carteira da PNAD Contínua
import pnad_tools  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, rede, sgs, taxas  # noqa: E402
from comum import x13 as comum_x13  # noqa: E402

URL_IPEA = "http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{codigo}')"
INICIO_SERIE = "202001"   # o Novo CAGED começa em janeiro de 2020

# Ipeadata: nome -> código (Anexo A)
SERIES_IPEA = {
    "admissoes": "ADMISNC",
    "desligamentos": "DESLIGNC",
    "saldo_sem_ajuste": "CAGED12_SALDON12",
    "saldo_com_ajuste": "CAGED12_SALDONAJU12",
}
# SGS: nome -> código (Anexo A)
SERIES_SGS = {
    "total": 28763, "total_sa": 28784, "agropecuaria": 28764, "extrativa": 28765,
    "transformacao": 28766, "eletricidade_agua": 28767, "construcao": 28770,
    "comercio": 28771, "servicos": 28772,
}
# Os cinco grandes grupamentos (Anexo A)
GRUPAMENTOS = {
    "agropecuaria": ["agropecuaria"],
    "industria": ["extrativa", "transformacao", "eletricidade_agua"],
    "construcao": ["construcao"],
    "comercio": ["comercio"],
    "servicos": ["servicos"],
}
# Primeiro dígito do código IBGE do estado -> região (Anexo A)
REGIOES = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
# Código IBGE -> sigla da UF (tabela de códigos de UF do IBGE)
UFS = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
    "28": "SE", "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP", "41": "PR",
    "42": "SC", "43": "RS", "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}

_CACHE_IPEA: dict[str, list[dict]] = {}   # série baixada do Ipeadata, uma vez por sessão


# ---------------------------------------------------------------- auxiliares

_deslocar = datas.deslocar_mes


_taxa = taxas.taxa


def _baixar(url, timeout=300, tentativas=5):
    return rede.json_(url, timeout=timeout, tentativas=tentativas)


def _soma12(serie: dict[str, float], t: str) -> float | None:
    valores = [serie.get(_deslocar(t, k)) for k in range(12)]
    return None if None in valores else sum(valores)


def _serie(registros: list[dict], chave: str = "valor") -> dict[str, float]:
    return {r["mes"]: r[chave] for r in registros}


def mes_referencia() -> str:
    """Último mês presente nas duas fontes: o saldo do Ipeadata e o estoque total do SGS."""
    ipea = max(r["mes"] for r in coletar_ipea("saldo_sem_ajuste"))
    sgs = max(r["mes"] for r in coletar_sgs(["total"], inicio=_deslocar(time.strftime("%Y%m"), 6)))
    return min(ipea, sgs)


FONTE_IPEA = "Ipeadata, Novo CAGED (MTE), série {codigo}"
FONTE_SGS = "Banco Central, SGS, série {codigo}"


# ---------------------------------------------------------------- tools

def coletar_ipea(serie: str, nivel: str = "Brasil", inicio: str = INICIO_SERIE) -> list[dict]:
    """Baixa do Ipeadata uma série do Novo CAGED e filtra o nível territorial e o período.

    A API não aplica filtros: a série inteira vem de uma vez, com todos os níveis juntos
    (cerca de 450 mil registros nas admissões e nos desligamentos). Por isso a série baixada
    fica guardada na sessão, e o filtro é feito depois. Nas séries de saldo, o nível vem
    vazio e é tratado como "Brasil".

    Parâmetros:
        serie: nome do Anexo A: "admissoes", "desligamentos", "saldo_sem_ajuste" ou
            "saldo_com_ajuste".
        nivel: nível territorial (NIVNOME): "Brasil" (padrão), "Regiões", "Estados",
            "Área metropolitana" ou "Municípios". As séries de saldo só têm "Brasil".
        inicio: primeiro mês, AAAAMM (padrão: 202001, início do Novo CAGED).

    Retorna:
        Lista de registros {"mes": "AAAAMM", "territorio": código TERCODIGO ("0" ou "" no
        Brasil), "valor": float, "fonte"}, ordenada por território e mês.
    """
    if serie not in SERIES_IPEA:
        raise ValueError(f"serie deve ser uma de {list(SERIES_IPEA)}")
    codigo = SERIES_IPEA[serie]
    if codigo not in _CACHE_IPEA:
        _CACHE_IPEA[codigo] = _baixar(URL_IPEA.format(codigo=codigo))["value"]
    fonte = FONTE_IPEA.format(codigo=codigo)
    registros = []
    for r in _CACHE_IPEA[codigo]:
        if (r.get("NIVNOME") or "Brasil") != nivel or r.get("VALVALOR") is None:
            continue
        mes = r["VALDATA"][:4] + r["VALDATA"][5:7]
        if mes >= inicio:
            registros.append({"mes": mes, "territorio": r.get("TERCODIGO") or "0",
                              "valor": float(r["VALVALOR"]), "fonte": fonte})
    registros.sort(key=lambda r: (r["territorio"], r["mes"]))
    return registros


def coletar_sgs(series: list[str], ajuste_sazonal: bool = False,
                inicio: str = INICIO_SERIE) -> list[dict]:
    """Busca no SGS do Banco Central o estoque de empregos formais do Novo CAGED.

    O estoque é o número de vínculos com carteira ativos no fim do mês.

    Parâmetros:
        series: nomes do Anexo A: "total", "agropecuaria", "extrativa", "transformacao",
            "eletricidade_agua", "construcao", "comercio", "servicos" (ou "total_sa").
        ajuste_sazonal: True troca "total" por "total_sa" (28784), o estoque total com
            ajuste sazonal; os setores só existem sem ajuste.
        inicio: primeiro mês, AAAAMM (padrão: 202001).

    Retorna:
        Lista de registros {"mes", "serie", "estoque", "fonte"}, ordenada por série e mês.
    """
    nomes = ["total_sa" if (ajuste_sazonal and s == "total") else s for s in series]
    desconhecidas = [s for s in nomes if s not in SERIES_SGS]
    if desconhecidas:
        raise ValueError(f"séries desconhecidas: {desconhecidas}; use as do Anexo A")
    registros = []
    for nome in nomes:
        codigo = SERIES_SGS[nome]
        for mes, valor in sorted(sgs.serie_mensal(codigo, inicio).items()):
            registros.append({"mes": mes, "serie": nome,
                              "estoque": valor, "fonte": FONTE_SGS.format(codigo=codigo)})
    registros.sort(key=lambda r: (r["serie"], r["mes"]))
    return registros


def fluxos_caged(inicio: str = INICIO_SERIE) -> list[dict]:
    """Admissões, desligamentos, saldo e saldo em 12 meses do Brasil, por mês (Ipeadata).

    - saldo[t] = admissões[t] − desligamentos[t];
    - saldo_12m[t] = soma de saldo[t-11] a saldo[t].
    O saldo tem sazonalidade forte (todo dezembro é negativo): compare meses pelo saldo em
    12 meses ou com ajuste sazonal, nunca um mês contra o anterior. Vai até o mês de
    referência, o último presente no Ipeadata e no SGS.

    Parâmetros:
        inicio: primeiro mês do resultado, AAAAMM (padrão: 202001).

    Retorna:
        Lista de registros {"mes", "admissoes", "desligamentos", "saldo", "saldo_12m",
        "fonte"}, em vínculos; saldo_12m é None nos 11 primeiros meses da série.
    """
    t_ref = mes_referencia()
    adm = _serie(coletar_ipea("admissoes"))
    des = _serie(coletar_ipea("desligamentos"))
    saldo = {m: adm[m] - des[m] for m in adm if m in des}
    fonte = "Ipeadata, Novo CAGED (MTE), séries ADMISNC e DESLIGNC"
    return [{"mes": m, "admissoes": adm[m], "desligamentos": des[m], "saldo": saldo[m],
             "saldo_12m": _soma12(saldo, m), "fonte": fonte}
            for m in sorted(saldo) if inicio <= m <= t_ref]


def revisoes_caged(inicio: str = INICIO_SERIE) -> list[dict]:
    """O saldo declarado no prazo, o saldo com as declarações fora do prazo e a revisão.

    - saldo_sem_ajuste (CAGED12_SALDON12): o saldo como foi declarado no prazo;
    - saldo_com_ajuste (CAGED12_SALDONAJU12): incorpora as declarações entregues depois e
      as exclusões, atribuídas ao mês a que se referem;
    - revisao = saldo_com_ajuste − saldo_sem_ajuste. O último mês ainda não tem declarações
      fora do prazo, e as duas séries são iguais.
    "Ajuste" aqui é o das declarações fora do prazo, não o ajuste sazonal.

    Parâmetros:
        inicio: primeiro mês do resultado, AAAAMM (padrão: 202001).

    Retorna:
        Lista de registros {"mes", "saldo_sem_ajuste", "saldo_com_ajuste", "revisao",
        "fonte"}, em vínculos, até o mês de referência.
    """
    t_ref = mes_referencia()
    sem = _serie(coletar_ipea("saldo_sem_ajuste"))
    com = _serie(coletar_ipea("saldo_com_ajuste"))
    fonte = "Ipeadata, Novo CAGED (MTE), séries CAGED12_SALDON12 e CAGED12_SALDONAJU12"
    return [{"mes": m, "saldo_sem_ajuste": sem[m], "saldo_com_ajuste": com[m],
             "revisao": com[m] - sem[m], "fonte": fonte}
            for m in sorted(sem) if m in com and inicio <= m <= t_ref]


def estoque_caged(inicio: str = INICIO_SERIE) -> list[dict]:
    """O estoque de empregos formais sem e com ajuste sazonal e a variação em 12 meses (SGS).

    variacao_12m = estoque[t] / estoque[t-12] − 1, em %, no estoque sem ajuste (28763). O
    estoque com ajuste sazonal (28784) é o publicado pelo Banco Central.

    Parâmetros:
        inicio: primeiro mês do resultado, AAAAMM (padrão: 202001).

    Retorna:
        Lista de registros {"mes", "estoque", "estoque_sa", "variacao_12m", "fonte"}, em
        vínculos e %, até o mês de referência.
    """
    t_ref = mes_referencia()
    coleta = max(_deslocar(inicio, 12), INICIO_SERIE)
    sem = _serie(coletar_sgs(["total"], inicio=coleta), "estoque")
    com = _serie(coletar_sgs(["total"], ajuste_sazonal=True, inicio=coleta), "estoque")
    fonte = "Banco Central, SGS, séries 28763 e 28784"
    return [{"mes": m, "estoque": sem[m], "estoque_sa": com.get(m),
             "variacao_12m": _taxa(sem[m], sem.get(_deslocar(m, 12))), "fonte": fonte}
            for m in sorted(sem) if inicio <= m <= t_ref]


def setores_caged(inicio: str = "202012") -> list[dict]:
    """Estoque e saldo dos cinco grandes grupamentos, por mês (SGS).

    O grupamento soma as séries do Anexo A (indústria = extrativa + transformação +
    eletricidade e água). Para cada um:
    - saldo = estoque[t] − estoque[t-1];
    - saldo_12m = estoque[t] − estoque[t-12];
    - variacao_12m = estoque[t] / estoque[t-12] − 1, em %.
    O saldo pelo estoque fica perto do saldo do Ipeadata, mas não é igual: o estoque já
    incorpora declarações posteriores.

    Parâmetros:
        inicio: primeiro mês do resultado, AAAAMM (padrão: 202012, o primeiro com saldo em
            12 meses).

    Retorna:
        Lista de registros {"mes", "setor", "estoque", "saldo", "saldo_12m", "variacao_12m",
        "fonte"}, até o mês de referência, ordenada por setor e mês.
    """
    t_ref = mes_referencia()
    coleta = max(_deslocar(inicio, 12), INICIO_SERIE)
    nomes = [s for partes in GRUPAMENTOS.values() for s in partes]
    brutos = coletar_sgs(nomes, inicio=coleta)
    por_serie: dict[str, dict[str, float]] = {}
    for r in brutos:
        por_serie.setdefault(r["serie"], {})[r["mes"]] = r["estoque"]
    registros = []
    for setor, partes in GRUPAMENTOS.items():
        meses = set.intersection(*(set(por_serie[p]) for p in partes))
        estoque = {m: sum(por_serie[p][m] for p in partes) for m in meses}
        fonte = "Banco Central, SGS, " + (
            f"série {SERIES_SGS[partes[0]]}" if len(partes) == 1 else
            "séries " + ", ".join(str(SERIES_SGS[p]) for p in partes[:-1])
            + f" e {SERIES_SGS[partes[-1]]}")
        for m in sorted(estoque):
            if not inicio <= m <= t_ref:
                continue
            ant, ano = estoque.get(_deslocar(m, 1)), estoque.get(_deslocar(m, 12))
            registros.append({
                "mes": m, "setor": setor, "estoque": estoque[m],
                "saldo": None if ant is None else estoque[m] - ant,
                "saldo_12m": None if ano is None else estoque[m] - ano,
                "variacao_12m": _taxa(estoque[m], ano), "fonte": fonte,
            })
    return registros


def estados_caged(mes: str | None = None, meses: int = 12) -> list[dict]:
    """O saldo de cada estado somado nos últimos meses, com a região (Ipeadata).

    saldo = soma de (admissões − desligamentos) dos últimos `meses` meses até `mes`, com
    NIVNOME = "Estados". O primeiro dígito do código do estado é a região.

    Parâmetros:
        mes: último mês da soma, AAAAMM; None para o mês de referência.
        meses: número de meses somados (padrão: 12).

    Retorna:
        Lista de registros {"mes", "estado" (sigla), "codigo", "regiao", "saldo",
        "admissoes", "desligamentos", "meses", "fonte"}, em vínculos, do maior saldo para o
        menor.
    """
    t = mes or mes_referencia()
    janela = {_deslocar(t, k) for k in range(meses)}
    adm, des = {}, {}
    for destino, nome in ((adm, "admissoes"), (des, "desligamentos")):
        for r in coletar_ipea(nome, "Estados", inicio=_deslocar(t, meses - 1)):
            if r["mes"] in janela:
                destino.setdefault(r["territorio"], []).append(r["valor"])
    registros = []
    for codigo in sorted(adm):
        if len(adm[codigo]) != meses or len(des.get(codigo, [])) != meses:
            continue  # estado sem todos os meses da janela
        a, d = sum(adm[codigo]), sum(des[codigo])
        registros.append({"mes": t, "estado": UFS.get(codigo, codigo), "codigo": codigo,
                          "regiao": REGIOES.get(codigo[0], ""), "saldo": a - d,
                          "admissoes": a, "desligamentos": d, "meses": meses,
                          "fonte": "Ipeadata, Novo CAGED (MTE), séries ADMISNC e DESLIGNC"})
    registros.sort(key=lambda r: -r["saldo"])
    return registros


def dessazonalizar(serie: str = "saldo", inicio: str = INICIO_SERIE,
                   x13: str | None = None) -> list[dict]:
    """Ajusta o saldo, as admissões ou os desligamentos pelo X-13ARIMA-SEATS (US Census Bureau).

    Chamado direto do Python, com as mesmas opções da aula 10: escreve a especificação
    (transform auto, regression com aictest de dias úteis e Páscoa, outlier, automdl e
    seats, dados em linhas de até dez valores), roda o executável e lê a tabela s11. Como o
    saldo tem valores negativos, transform auto roda sem logaritmo. O Ministério do Trabalho
    não publica o saldo dessazonalizado: o ajuste é cálculo nosso.

    Parâmetros:
        serie: "saldo" (admissões − desligamentos, padrão), "admissoes" ou "desligamentos",
            do Brasil, pelo Ipeadata.
        inicio: primeiro mês da série, AAAAMM (padrão: 202001).
        x13: caminho do executável x13as (ou da pasta dele); None para usar X13PATH.

    Retorna:
        Lista de registros {"mes", "serie", "original", "ajustada", "sazonalidade", "fonte"},
        em vínculos, até o mês de referência. sazonalidade é False se a ajustada sai igual à
        original.
    """
    if serie not in ("saldo", "admissoes", "desligamentos"):
        raise ValueError("serie deve ser 'saldo', 'admissoes' ou 'desligamentos'")
    fluxos = fluxos_caged(inicio)
    valores = {r["mes"]: r[serie] for r in fluxos}
    meses = sorted(valores)
    ajustada = _x13(meses, [valores[m] for m in meses], serie, x13)
    sazonal = any(abs(ajustada[m] - valores[m]) > 1e-6 * max(1.0, abs(valores[m]))
                  for m in meses if m in ajustada)
    fonte = (f"{fluxos[0]['fonte']}; ajuste sazonal X-13ARIMA-SEATS: Análise Macro")
    return [{"mes": m, "serie": serie, "original": valores[m],
             "ajustada": round(ajustada[m], 1) if m in ajustada else None,
             "sazonalidade": sazonal, "fonte": fonte} for m in meses]


def _x13(meses, valores, titulo, executavel):
    return comum_x13.ajustar(meses, valores, f"Novo CAGED {titulo}", executavel)


def caged_e_pnad(inicio: str = "202103") -> list[dict]:
    """Compara o estoque do CAGED com os empregados com carteira da PNAD Contínua.

    Para cada trimestre móvel (pelo último mês t), na mesma medida e na mesma janela:
    - caged: média do estoque total (SGS 28763) de t-2 a t, contra a mesma média 12 meses
      antes, menos 1, em %;
    - pnad: variação em 12 meses dos empregados do setor privado com carteira da PNAD
      Contínua (indicador com_carteira, emprego_por_posicao da aula 10), em %.
    O CAGED conta vínculos declarados pelos empregadores; a PNAD conta pessoas, pela
    entrevista. O saldo do CAGED nunca se compara com a ocupação total da PNAD.

    Parâmetros:
        inicio: primeiro trimestre móvel, AAAAMM (padrão: 202103, o primeiro com 12 meses
            de média do CAGED).

    Retorna:
        Lista de registros {"mes", "caged", "pnad", "fonte"}, em %, só nos meses com as
        duas variações, até o mês de referência.
    """
    t_ref = mes_referencia()
    estoque = _serie(coletar_sgs(["total"]), "estoque")

    def media3(m):
        valores = [estoque.get(_deslocar(m, k)) for k in range(3)]
        return None if None in valores else sum(valores) / 3

    pnad = {r["mes"]: r["com_carteira_interanual"]
            for r in pnad_tools.emprego_por_posicao(inicio)}
    registros = []
    for m in sorted(pnad):
        caged = _taxa(media3(m), media3(_deslocar(m, 12)))
        if m >= inicio and m <= t_ref and caged is not None and pnad[m] is not None:
            registros.append({"mes": m, "caged": caged, "pnad": pnad[m],
                              "fonte": "Banco Central, SGS, série 28763; IBGE, SIDRA, tabela 6320"})
    return registros
