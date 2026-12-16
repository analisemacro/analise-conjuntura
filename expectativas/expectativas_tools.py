"""Tools de expectativas de mercado: estatísticas anuais do Focus no Olinda.

Recurso: https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais
Campos: Indicador, IndicadorDetalhe, Data (data de cálculo), DataReferencia (ano), Media, Mediana,
DesvioPadrao, Minimo, Maximo, numeroRespondentes, baseCalculo. O servidor não aceita o '$' dos
parâmetros codificado: a URL é montada à mão. Rota e baseCalculo em anexos/anexo-fontes-expectativas.md.

Todas as funções devolvem listas de dicionários com o campo "fonte"; datas AAAA-MM-DD.
"""

from __future__ import annotations

from datetime import date, timedelta
from urllib.parse import quote

import requests
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import rede  # noqa: E402

ROTA = "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais"
BASE_CALCULO = 0     # expectativas informadas desde o 30º dia anterior à data de cálculo
INDICADORES = {      # indicador no Olinda: unidade (a API não traz; convenção do Relatório Focus)
    "IPCA": "variação % no ano",
    "PIB Total": "variação % no ano",
    "Câmbio": "R$/US$, fim do ano",
    "Selic": "% a.a., fim do ano",
}
TENTATIVAS = 5


def _get(filtro, extra="", top=5000):
    url = f"{ROTA}?$format=json&$top={top}&$filter={quote(filtro, safe='')}{extra}"
    return rede.json_(url)["value"]


def ultima_data() -> str:
    """Última data de cálculo publicada com baseCalculo = 0."""
    v = _get(f"baseCalculo eq {BASE_CALCULO} and Indicador eq 'IPCA'",
             "&$orderby=Data%20desc", top=1)
    return v[0]["Data"]


def data_anterior(dia: str, semanas: int = 4) -> str:
    """Data de cálculo `semanas` semanas antes de `dia`; se não houver cálculo nesse dia, a última
    data de cálculo anterior a ele."""
    alvo = (date.fromisoformat(dia) - timedelta(weeks=semanas)).isoformat()
    v = _get(f"baseCalculo eq {BASE_CALCULO} and Indicador eq 'IPCA' and Data le '{alvo}'",
             "&$orderby=Data%20desc", top=1)
    return v[0]["Data"]


def expectativas(dia: str, anos: tuple[str, ...]) -> list[dict]:
    """Estatísticas dos quatro indicadores na data de cálculo `dia`, para os anos pedidos.

    Devolve [{indicador, unidade, ano, data, mediana, media, minimo, maximo, desvio,
    respondentes, fonte}].
    """
    filtro = (f"Data eq '{dia}' and baseCalculo eq {BASE_CALCULO} and ("
              + " or ".join(f"Indicador eq '{i}'" for i in INDICADORES) + ")")
    saida = []
    for x in _get(filtro):
        if x["DataReferencia"] in anos and not x.get("IndicadorDetalhe"):
            saida.append({"indicador": x["Indicador"], "unidade": INDICADORES[x["Indicador"]],
                          "ano": x["DataReferencia"], "data": x["Data"], "mediana": x["Mediana"],
                          "media": x["Media"], "minimo": x["Minimo"], "maximo": x["Maximo"],
                          "desvio": x["DesvioPadrao"], "respondentes": x["numeroRespondentes"],
                          "fonte": "Banco Central, Focus, API de Expectativas (Olinda), "
                                   "ExpectativasMercadoAnuais, baseCalculo 0"})
    return saida


def comparar_quatro_semanas(dia: str | None = None, semanas: int = 4) -> list[dict]:
    """Mediana de IPCA, PIB Total, Câmbio e Selic para o ano corrente e o seguinte na última data
    de cálculo e `semanas` semanas antes, com a diferença e o número de respondentes.

    O ano corrente é o da data de cálculo mais recente.

    Devolve [{indicador, unidade, ano, data_antes, data_agora, mediana_antes, mediana_agora,
    diferenca, respondentes_antes, respondentes_agora, fonte}], na ordem IPCA, PIB, Câmbio, Selic.
    """
    agora = dia or ultima_data()
    antes = data_anterior(agora, semanas)
    anos = (agora[:4], str(int(agora[:4]) + 1))
    a = {(x["indicador"], x["ano"]): x for x in expectativas(antes, anos)}
    n = {(x["indicador"], x["ano"]): x for x in expectativas(agora, anos)}
    saida = []
    for ind in INDICADORES:
        for ano in anos:
            xa, xn = a[(ind, ano)], n[(ind, ano)]
            saida.append({"indicador": ind, "unidade": INDICADORES[ind], "ano": ano,
                          "data_antes": antes, "data_agora": agora,
                          "mediana_antes": xa["mediana"], "mediana_agora": xn["mediana"],
                          "diferenca": xn["mediana"] - xa["mediana"],
                          "respondentes_antes": xa["respondentes"],
                          "respondentes_agora": xn["respondentes"], "fonte": xn["fonte"]})
    return saida


# ------------------------------------------------------------------ séries semanais

def serie_diaria(indicador: str, anos: tuple[str, ...], inicio: str = "2024-01-01") -> list[dict]:
    """Mediana diária (baseCalculo 0) de um indicador para os anos de referência pedidos, desde
    `inicio`. Devolve [{indicador, ano, data, mediana, respondentes, fonte}] ordenada por data."""
    filtro = (f"Indicador eq '{indicador}' and baseCalculo eq {BASE_CALCULO} and "
              f"Data ge '{inicio}' and (" + " or ".join(f"DataReferencia eq '{a}'" for a in anos) + ")")
    saida = [{"indicador": x["Indicador"], "ano": x["DataReferencia"], "data": x["Data"],
              "mediana": x["Mediana"], "respondentes": x["numeroRespondentes"],
              "fonte": "Banco Central, Focus, API de Expectativas (Olinda), "
                       "ExpectativasMercadoAnuais, baseCalculo 0"}
             for x in _get(filtro, top=20000) if not x.get("IndicadorDetalhe")]
    return sorted(saida, key=lambda x: (x["ano"], x["data"]))


def serie_semanal(indicador: str, anos: tuple[str, ...] | None = None,
                  inicio: str = "2024-01-01") -> list[dict]:
    """Mediana semanal: para cada semana (segunda a domingo) e ano de referência, a última data de
    cálculo disponível na semana (em geral a sexta-feira).

    Anos padrão: o anterior, o corrente e o seguinte ao da última data de cálculo.
    Devolve [{indicador, unidade, ano, semana (segunda-feira AAAA-MM-DD), data, mediana,
    respondentes, fonte}].
    """
    if anos is None:
        a = int(ultima_data()[:4])
        anos = (str(a - 1), str(a), str(a + 1))
    ult: dict = {}
    for x in serie_diaria(indicador, anos, inicio):
        d = date.fromisoformat(x["data"])
        semana = (d - timedelta(days=d.weekday())).isoformat()
        k = (x["ano"], semana)
        if k not in ult or x["data"] > ult[k]["data"]:
            ult[k] = {**x, "semana": semana, "unidade": INDICADORES[indicador]}
    return sorted(ult.values(), key=lambda x: (x["ano"], x["semana"]))


def sequencia_revisoes(serie: list[dict], ano: str) -> dict:
    """Quantas semanas seguidas, até a última, a mediana do `ano` subiu ou caiu.

    Uma semana sem mudança (diferença menor que 0,00005) interrompe a sequência.
    Devolve {ano, direcao ("subiu", "caiu" ou "estável"), semanas, desde (data de cálculo da
    semana anterior ao início da sequência), ate, valor_inicio, valor_fim}.
    """
    s = [x for x in serie if x["ano"] == ano]
    difs = [(s[i]["mediana"] - s[i - 1]["mediana"], i) for i in range(1, len(s))]
    sinal = lambda v: 0 if abs(v) < 0.00005 else (1 if v > 0 else -1)  # noqa: E731
    ultimo = sinal(difs[-1][0])
    n = 0
    for v, _ in reversed(difs):
        if sinal(v) != ultimo or ultimo == 0:
            break
        n += 1
    ini = s[len(s) - 1 - n] if n else s[-1]
    return {"ano": ano, "direcao": {1: "subiu", -1: "caiu", 0: "estável"}[ultimo], "semanas": n,
            "desde": ini["data"], "ate": s[-1]["data"], "valor_inicio": ini["mediana"],
            "valor_fim": s[-1]["mediana"]}


def sem_revisao_contraria(serie: list[dict], ano: str) -> dict:
    """Complemento de sequencia_revisoes: semanas seguidas, até a última, sem revisão no sentido
    contrário ao da última mudança (semanas sem mudança não interrompem).

    Devolve {ano, direcao ("alta" ou "queda"), semanas, altas, quedas, estaveis, desde, ate,
    valor_inicio, valor_fim}.
    """
    s = [x for x in serie if x["ano"] == ano]
    sinal = lambda v: 0 if abs(v) < 0.00005 else (1 if v > 0 else -1)  # noqa: E731
    difs = [sinal(s[i]["mediana"] - s[i - 1]["mediana"]) for i in range(1, len(s))]
    direcao = next(d for d in reversed(difs) if d)
    n = 0
    for d in reversed(difs):
        if d == -direcao:
            break
        n += 1
    janela = difs[len(difs) - n:]
    ini = s[len(s) - 1 - n]
    return {"ano": ano, "direcao": "alta" if direcao > 0 else "queda", "semanas": n,
            "altas": janela.count(1), "quedas": janela.count(-1), "estaveis": janela.count(0),
            "desde": ini["data"], "ate": s[-1]["data"], "valor_inicio": ini["mediana"],
            "valor_fim": s[-1]["mediana"]}


# ------------------------------------------------------------------ Selic por reunião

ROTA_SELIC = "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoSelic"


def _pm():
    """Tools de política monetária (calendário das reuniões e SGS), da pasta vizinha."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "politica-monetaria"))
    import pm_tools
    return pm_tools


def selic_por_reuniao(dia: str) -> list[dict]:
    """Mediana da Selic esperada para cada reunião ainda não realizada na data de cálculo `dia`.

    Reunião "Rn/AAAA" é futura se a n-ésima reunião do ano, nas atas do Copom, foi depois de
    `dia` ou ainda não tem ata. Ordena por ano e número. Inclui a Selic meta vigente em `dia`
    (SGS 432) e marca a primeira reunião com mediana abaixo dela.

    Devolve [{reuniao, ano, numero, data_calculo, mediana, respondentes, selic_vigente,
    primeira_abaixo, fonte}].
    """
    pm = _pm()
    datas = pm._datas_reunioes()
    url = (f"{ROTA_SELIC}?$format=json&$top=1000&$filter="
           + quote(f"Data eq '{dia}' and baseCalculo eq {BASE_CALCULO}", safe=""))
    v = requests.get(url, timeout=120).json()["value"]
    meta = dict(pm._sgs(432, dia, dia))[dia]
    regs = []
    for x in v:
        n, a = x["Reuniao"][1:].split("/")
        if datas.get((int(a), int(n)), "9999") > dia:
            regs.append({"reuniao": x["Reuniao"], "ano": int(a), "numero": int(n),
                         "data_calculo": dia, "mediana": x["Mediana"],
                         "respondentes": x["numeroRespondentes"], "selic_vigente": meta,
                         "fonte": "Banco Central, Focus, API de Expectativas (Olinda), "
                                  "ExpectativasMercadoSelic, baseCalculo 0; Banco Central, SGS, série 432"})
    regs.sort(key=lambda r: (r["ano"], r["numero"]))
    primeira = next((r["reuniao"] for r in regs if r["mediana"] < meta - 1e-9), None)
    for r in regs:
        r["primeira_abaixo"] = r["reuniao"] == primeira
    return regs


# ------------------------------------------------------------------ ancoragem de longo prazo

META_SGS = 13521
META_CONTINUA, INICIO_META_CONTINUA = 3.0, 2025
HORIZONTE = 3      # ano de referência = ano da data de cálculo + 3


def metas_por_ano() -> dict:
    """Meta de inflação de cada ano: SGS 13521 (um valor por ano, datado de janeiro) até onde a
    série vai; de 2025 em diante, meta contínua de 3%."""
    pm = _pm()
    metas = {int(d[:4]): v for d, v in pm._sgs(META_SGS, "2000-01-01", date.today().isoformat())}
    return metas


def meta_do_ano(ano: int, metas: dict) -> float:
    if ano in metas:
        return metas[ano]
    if ano >= INICIO_META_CONTINUA:
        return META_CONTINUA
    raise KeyError(f"sem meta para {ano}")


def ipca_longo_prazo(inicio: int = 2010, horizonte: int = HORIZONTE) -> list[dict]:
    """IPCA esperado (mediana do Focus, baseCalculo 0) para o ano da data de cálculo + `horizonte`,
    em cada data de cálculo desde `inicio`, com a meta desse ano e a distância até ela.

    Devolve [{data, ano_referencia, mediana, meta, distancia, fonte}].
    """
    metas = metas_por_ano()
    saida = []
    for a in range(inicio, date.today().year + 1):
        alvo = str(a + horizonte)
        filtro = (f"Indicador eq 'IPCA' and baseCalculo eq {BASE_CALCULO} and DataReferencia eq "
                  f"'{alvo}' and Data ge '{a}-01-01' and Data le '{a}-12-31'")
        for x in _get(filtro, top=1000):
            if x.get("IndicadorDetalhe"):
                continue
            m = meta_do_ano(int(alvo), metas)
            saida.append({"data": x["Data"], "ano_referencia": int(alvo), "mediana": x["Mediana"],
                          "meta": m, "distancia": x["Mediana"] - m,
                          "fonte": "Banco Central, Focus, API de Expectativas (Olinda), ExpectativasMercadoAnuais, "
                                   "baseCalculo 0; Banco Central, SGS, série 13521"})
    return sorted(saida, key=lambda x: x["data"])


def ipca_longo_prazo_mensal(inicio: int = 2010, horizonte: int = HORIZONTE) -> list[dict]:
    """Média mensal de ipca_longo_prazo: expectativa, meta e distância (média dos dias de cálculo
    do mês). Devolve [{mes (AAAAMM), ano_referencia, mediana, meta, distancia, dias, fonte}]."""
    por_mes: dict = {}
    for x in ipca_longo_prazo(inicio, horizonte):
        por_mes.setdefault(x["data"][:4] + x["data"][5:7], []).append(x)
    return [{"mes": m, "ano_referencia": xs[0]["ano_referencia"],
             "mediana": sum(x["mediana"] for x in xs) / len(xs),
             "meta": sum(x["meta"] for x in xs) / len(xs),
             "distancia": sum(x["distancia"] for x in xs) / len(xs), "dias": len(xs),
             "fonte": xs[0]["fonte"]} for m, xs in sorted(por_mes.items())]


# ------------------------------------------------------------------ dispersão

def dispersao_mensal(indicador: str = "IPCA", horizonte: int = 1, inicio: int = 2015) -> list[dict]:
    """Média mensal de mediana, desvio-padrão, mínimo, máximo e respondentes do Focus
    (baseCalculo 0) para o ano da data de cálculo + `horizonte`.

    Devolve [{mes (AAAAMM), ano_referencia, mediana, desvio, minimo, maximo, respondentes, dias,
    fonte}].
    """
    por_mes: dict = {}
    for a in range(inicio, date.today().year + 1):
        filtro = (f"Indicador eq '{indicador}' and baseCalculo eq {BASE_CALCULO} and "
                  f"DataReferencia eq '{a + horizonte}' and Data ge '{a}-01-01' and "
                  f"Data le '{a}-12-31'")
        for x in _get(filtro, top=1000):
            if not x.get("IndicadorDetalhe"):
                por_mes.setdefault(x["Data"][:4] + x["Data"][5:7], []).append(x)
    media = lambda xs, k: sum(x[k] for x in xs) / len(xs)  # noqa: E731
    return [{"mes": m, "ano_referencia": int(xs[0]["DataReferencia"]),
             "mediana": media(xs, "Mediana"), "desvio": media(xs, "DesvioPadrao"),
             "minimo": media(xs, "Minimo"), "maximo": media(xs, "Maximo"),
             "respondentes": media(xs, "numeroRespondentes"), "dias": len(xs),
             "ultima_data": max(x["Data"] for x in xs),
             "fonte": "Banco Central, Focus, API de Expectativas (Olinda), ExpectativasMercadoAnuais, baseCalculo 0"}
            for m, xs in sorted(por_mes.items())]


# ------------------------------------------------------------------ outros indicadores

OUTROS = {  # indicador no Olinda: unidade (a API não informa; convenção do Focus)
    "IPCA Livres": "variação % no ano",
    "IPCA Administrados": "variação % no ano",
    "IPCA Alimentação no domicílio": "variação % no ano",
    "IPCA Bens industrializados": "variação % no ano",
    "IPCA Serviços": "variação % no ano",
    "IGP-M": "variação % no ano",
    "Taxa de desocupação": "% (a API não define o conceito)",
}


def comparar_indicadores(indicadores: dict, dia: str | None = None, semanas: int = 4) -> list[dict]:
    """Como comparar_quatro_semanas, para qualquer dicionário {indicador: unidade} do recurso
    ExpectativasMercadoAnuais (sem IndicadorDetalhe): mediana do ano corrente e do seguinte na
    última data de cálculo e `semanas` semanas antes, diferença e respondentes.

    Devolve [{indicador, unidade, ano, data_antes, data_agora, mediana_antes, mediana_agora,
    diferenca, respondentes_antes, respondentes_agora, fonte}].
    """
    agora = dia or ultima_data()
    antes = data_anterior(agora, semanas)
    anos = (agora[:4], str(int(agora[:4]) + 1))

    def coleta(d):
        f = (f"Data eq '{d}' and baseCalculo eq {BASE_CALCULO} and ("
             + " or ".join(f"Indicador eq '{i}'" for i in indicadores) + ")")
        return {(x["Indicador"], x["DataReferencia"]): x for x in _get(f)
                if x["DataReferencia"] in anos and not x.get("IndicadorDetalhe")}

    a, n = coleta(antes), coleta(agora)
    saida = []
    for ind, un in indicadores.items():
        for ano in anos:
            xa, xn = a[(ind, ano)], n[(ind, ano)]
            saida.append({"indicador": ind, "unidade": un, "ano": ano, "data_antes": antes,
                          "data_agora": agora, "mediana_antes": xa["Mediana"],
                          "mediana_agora": xn["Mediana"],
                          "diferenca": xn["Mediana"] - xa["Mediana"],
                          "respondentes_antes": xa["numeroRespondentes"],
                          "respondentes_agora": xn["numeroRespondentes"],
                          "fonte": "Banco Central, Focus, API de Expectativas (Olinda), "
                                   "ExpectativasMercadoAnuais, baseCalculo 0"})
    return saida
