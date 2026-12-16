"""Tools para coletar e analisar o mercado de crédito do Brasil (SGS do Banco Central).

Os códigos seguem o Anexo A (anexos/anexo-fontes-credito.md) e as fórmulas o Anexo B
(anexos/anexo-analises-credito.md). O desenho é o das aulas anteriores: registros em lista de
dicionários, sem DataFrame, e o campo "fonte" em cada registro. As séries de crédito vêm do
SGS; o IPCA, para deflacionar as concessões, vem do SIDRA (tabela 1737).

Cada análise termina no último mês comum às suas séries (o mês de referência), nunca numa
data fixa. O saldo é estoque e nunca se soma no tempo; as concessões são fluxo e se somam em
12 meses. O ajuste sazonal das concessões é cálculo nosso pelo X-13.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, rede, sgs, taxas  # noqa: E402
from comum import x13 as comum_x13  # noqa: E402

# X-13 da aula 10 (pnad_tools): acha o executável e lê a tabela s11

URL_IPCA = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all"

# Nome -> (código SGS, unidade), Anexo A
SERIES = {
    "concessoes_total": (20631, "R$ milhões"),
    "concessoes_pj": (20632, "R$ milhões"),
    "concessoes_pf": (20633, "R$ milhões"),
    "concessoes_livres": (20634, "R$ milhões"),
    "concessoes_direcionadas": (20685, "R$ milhões"),
    "saldo_total": (20539, "R$ milhões"),
    "saldo_pj": (20540, "R$ milhões"),
    "saldo_pf": (20541, "R$ milhões"),
    "saldo_pib": (20622, "% do PIB"),
    "saldo_bancos_publicos": (2007, "R$ milhões"),
    "saldo_bancos_privados": (2043, "R$ milhões"),
    "juros_total": (20714, "% ao ano"),
    "juros_pj": (20715, "% ao ano"),
    "juros_pf": (20716, "% ao ano"),
    "spread_total": (20783, "p.p."),
    "selic": (4189, "% ao ano"),
    "inadimplencia_total": (21082, "% do saldo"),
    "inadimplencia_pj": (21083, "% do saldo"),
    "inadimplencia_pf": (21084, "% do saldo"),
    "juros_rotativo": (22022, "% ao ano"),
    "juros_consignado": (20747, "% ao ano"),
    "juros_veiculos": (20749, "% ao ano"),
    "inadimplencia_rotativo": (21127, "% do saldo"),
    "inadimplencia_consignado": (21119, "% do saldo"),
    "inadimplencia_veiculos": (21121, "% do saldo"),
    "endividamento": (29037, "% da renda em 12 meses"),
    "endividamento_sem_habitacional": (29038, "% da renda em 12 meses"),
    "comprometimento_renda": (29034, "% da renda, com ajuste sazonal"),
}
CONCESSOES = ["concessoes_pf", "concessoes_pj", "concessoes_livres", "concessoes_direcionadas"]
MODALIDADES = ["rotativo", "consignado", "veiculos"]
FAMILIAS = ["endividamento", "endividamento_sem_habitacional", "comprometimento_renda"]
INICIO_CONCESSOES = "201103"
INICIO_SALDO = "200801"
INICIO_FAMILIAS = "200501"

_CACHE: dict[str, dict[str, float]] = {}   # série baixada, uma vez por sessão


# ---------------------------------------------------------------- auxiliares

_deslocar = datas.deslocar_mes


_taxa = taxas.taxa


def _baixar(url, tentativas=5):
    return rede.json_(url, tentativas=tentativas)


def _fonte(*nomes: str) -> str:
    codigos = sorted({SERIES[n][0] for n in nomes})
    if len(codigos) == 1:
        return f"Banco Central, SGS, série {codigos[0]}"
    lista = ", ".join(str(c) for c in codigos[:-1]) + f" e {codigos[-1]}"
    return f"Banco Central, SGS, séries {lista}"


def _serie(nome: str) -> dict[str, float]:
    """A série inteira {mes: valor}, guardada na sessão. A Selic perde o mês corrente."""
    if nome not in SERIES:
        raise ValueError(f"série desconhecida: {nome}; use os nomes do Anexo A")
    if nome not in _CACHE:
        dados = sgs.serie_mensal(SERIES[nome][0], "198001")  # a série inteira
        if nome == "selic":  # o SGS traz o mês corrente, ainda incompleto
            dados.pop(time.strftime("%Y%m"), None)
        _CACHE[nome] = dados
    return _CACHE[nome]


def _ipca() -> dict[str, float]:
    if "ipca" not in _CACHE:
        linhas = _baixar(URL_IPCA)[1:]  # a primeira linha é o cabeçalho
        dados = {}
        for r in linhas:
            try:
                dados[r["D3C"]] = float(r["V"])
            except (TypeError, ValueError):
                continue
        _CACHE["ipca"] = dados
    return _CACHE["ipca"]


def mes_referencia(series: list[str], ipca: bool = False) -> str:
    """Último mês com dado em todas as séries pedidas (e no IPCA, se ipca=True)."""
    ultimos = [max(_serie(s)) for s in series]
    if ipca:
        ultimos.append(max(_ipca()))
    return min(ultimos)


def _painel(series: list[str], inicio: str) -> list[dict]:
    """Um registro por mês, de inicio ao último mês comum, com um campo por série."""
    t = mes_referencia(series)
    dados = {s: _serie(s) for s in series}
    meses = sorted({m for d in dados.values() for m in d if inicio <= m <= t})
    return [{"mes": m, **{s: dados[s].get(m) for s in series}, "fonte": _fonte(*series)}
            for m in meses]


def _x13(meses, valores, titulo, executavel):
    return comum_x13.ajustar(meses, valores, f"Credito {titulo}", executavel, "{:.2f}")


# ---------------------------------------------------------------- tools

def coletar_sgs(series: list[str], inicio: str = "200001") -> list[dict]:
    """Busca no SGS do Banco Central as séries de crédito do Anexo A, pelo nome.

    É a base das outras tools. Cada série vem inteira numa chamada e fica guardada na
    sessão; a coleta tenta de novo até cinco vezes. A Selic (4189) perde o mês corrente,
    que o SGS traz incompleto.

    Parâmetros:
        series: nomes do Anexo A (ex.: ["saldo_total", "juros_pf"]).
        inicio: primeiro mês, AAAAMM.

    Retorna:
        Lista de registros {"mes": "AAAAMM", "serie", "valor", "unidade", "fonte"},
        ordenada por série e mês, até o último mês de cada série.
    """
    registros = []
    for s in series:
        for m, v in sorted(_serie(s).items()):
            if m >= inicio:
                registros.append({"mes": m, "serie": s, "valor": v, "unidade": SERIES[s][1],
                                  "fonte": _fonte(s)})
    return registros


def coletar_ipca(inicio: str = "200001") -> list[dict]:
    """Busca o número-índice do IPCA no SIDRA (tabela 1737, variável 2266, dez/1993 = 100).

    Serve para deflacionar as concessões: real[m] = nominal[m] × IPCA[t] / IPCA[m].

    Parâmetros:
        inicio: primeiro mês, AAAAMM.

    Retorna:
        Lista de registros {"mes", "ipca", "fonte"}.
    """
    return [{"mes": m, "ipca": v, "fonte": "IBGE, SIDRA, tabela 1737"}
            for m, v in sorted(_ipca().items()) if m >= inicio]


def estoque_e_fluxo(mes: str | None = None) -> list[dict]:
    """Saldo (estoque) e concessões (fluxo) do mês de referência.

    - saldo de t e de t-12, a diferença em R$ milhões e a variação em %;
    - concessões de t e a soma das concessões de t-11 a t.
    O saldo nunca se soma no tempo: somar 12 saldos conta o mesmo empréstimo 12 vezes.

    Parâmetros:
        mes: mês de referência, AAAAMM; None para o último comum ao saldo e às concessões.

    Retorna:
        Lista com um registro {"mes", "saldo", "saldo_12m_antes", "diferenca_saldo",
        "variacao_saldo_12m", "concessoes", "concessoes_12m", "fonte"}, em R$ milhões e %.
    """
    t = mes or mes_referencia(["saldo_total", "concessoes_total"])
    saldo, conc = _serie("saldo_total"), _serie("concessoes_total")
    meses12 = [_deslocar(t, k) for k in range(12)]
    return [{
        "mes": t, "saldo": saldo[t], "saldo_12m_antes": saldo.get(_deslocar(t, 12)),
        "diferenca_saldo": saldo[t] - saldo[_deslocar(t, 12)],
        "variacao_saldo_12m": _taxa(saldo[t], saldo.get(_deslocar(t, 12))),
        "concessoes": conc[t],
        "concessoes_12m": sum(conc[m] for m in meses12) if all(m in conc for m in meses12) else None,
        "fonte": _fonte("saldo_total", "concessoes_total"),
    }]


def concessoes_credito(serie: str = "concessoes_total", inicio: str = INICIO_CONCESSOES,
                       x13: str | None = None) -> list[dict]:
    """Concessões nominais, reais e reais com ajuste sazonal, e a soma real de 12 meses.

    - real[m] = nominal[m] × IPCA[t] / IPCA[m], a preços do mês de referência t;
    - real_sa: a série real ajustada pelo X-13ARIMA-SEATS (US Census Bureau), chamado direto
      do Python com as opções da aula 10. O Banco Central não publica as concessões
      dessazonalizadas: o ajuste é cálculo nosso;
    - real_12m: soma das concessões reais de t-11 a t; variacao_12m: essa soma contra a dos
      12 meses anteriores, em %. Nunca compare um mês com o anterior sem ajuste sazonal.

    Parâmetros:
        serie: "concessoes_total" (padrão), "concessoes_pf", "concessoes_pj",
            "concessoes_livres" ou "concessoes_direcionadas".
        inicio: primeiro mês, AAAAMM (padrão: 201103, início das séries).
        x13: caminho do executável x13as (ou da pasta); None para usar X13PATH.

    Retorna:
        Lista de registros {"mes", "serie", "nominal", "real", "real_sa", "real_12m",
        "variacao_12m", "preco_de", "fonte"}, em R$ milhões; preco_de é o mês t dos preços.
    """
    if not serie.startswith("concessoes_"):
        raise ValueError("serie deve ser uma das concessões do Anexo A")
    t = mes_referencia([serie], ipca=True)
    nominal, ipca = _serie(serie), _ipca()
    meses = sorted(m for m in nominal if inicio <= m <= t and m in ipca)
    real = {m: nominal[m] * ipca[t] / ipca[m] for m in meses}
    ajustada = _x13(meses, [real[m] for m in meses], serie, x13)

    def soma12(m):
        janela = [_deslocar(m, k) for k in range(12)]
        return sum(real[x] for x in janela) if all(x in real for x in janela) else None

    fonte = f"{_fonte(serie)}; IBGE, SIDRA, tabela 1737; ajuste sazonal X-13ARIMA-SEATS: Análise Macro"
    registros = []
    for m in meses:
        s12 = soma12(m)
        registros.append({
            "mes": m, "serie": serie, "nominal": nominal[m], "real": round(real[m], 1),
            "real_sa": round(ajustada[m], 1) if m in ajustada else None,
            "real_12m": None if s12 is None else round(s12, 1),
            "variacao_12m": _taxa(s12, soma12(_deslocar(m, 12))),
            "preco_de": t, "fonte": fonte,
        })
    return registros


def concessoes_segmentos(inicio: str = INICIO_CONCESSOES, x13: str | None = None) -> list[dict]:
    """Concessões reais com ajuste sazonal de PF, PJ, recursos livres e direcionados.

    Para cada segmento, roda concessoes_credito: deflaciona pelo IPCA a preços do mês de
    referência e ajusta pelo X-13 (ajuste nosso). Os quatro segmentos usam o mesmo mês de
    referência.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 201103).
        x13: caminho do executável x13as; None para usar X13PATH.

    Retorna:
        Lista de registros {"mes", "recorte" ("pf", "pj", "livres", "direcionadas"),
        "real", "real_sa", "variacao_12m", "preco_de", "fonte"}, em R$ milhões e %.
    """
    t = mes_referencia(CONCESSOES, ipca=True)
    registros = []
    for s in CONCESSOES:
        for r in concessoes_credito(s, inicio, x13):
            if r["mes"] <= t:
                registros.append({"mes": r["mes"], "recorte": s.replace("concessoes_", ""),
                                  "real": r["real"], "real_sa": r["real_sa"],
                                  "variacao_12m": r["variacao_12m"], "preco_de": r["preco_de"],
                                  "fonte": r["fonte"]})
    return registros


def saldo_credito(inicio: str = INICIO_SALDO) -> list[dict]:
    """O saldo em % do PIB e a variação nominal do saldo em 12 meses, total, PF e PJ.

    variacao_12m = saldo[t] / saldo[t-12] − 1, em %. O saldo é estoque: compara duas datas,
    nunca se soma no tempo.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 200801).

    Retorna:
        Lista de registros {"mes", "saldo_pib", "saldo_total", "variacao_total",
        "variacao_pf", "variacao_pj", "fonte"}: saldo em R$ milhões, o resto em %.
    """
    series = ["saldo_pib", "saldo_total", "saldo_pf", "saldo_pj"]
    t = mes_referencia(series)
    dados = {s: _serie(s) for s in series}
    registros = []
    for m in sorted(dados["saldo_total"]):
        if not inicio <= m <= t:
            continue
        ano = _deslocar(m, 12)
        registros.append({
            "mes": m, "saldo_pib": dados["saldo_pib"].get(m), "saldo_total": dados["saldo_total"][m],
            **{f"variacao_{s}": _taxa(dados[f"saldo_{s}"].get(m), dados[f"saldo_{s}"].get(ano))
               for s in ("total", "pf", "pj")},
            "fonte": _fonte(*series),
        })
    return registros


def bancos_publicos_privados(inicio: str = INICIO_SALDO) -> list[dict]:
    """A participação dos bancos públicos e privados na soma dos dois saldos, em %.

    publicos = saldo_bancos_publicos / (publicos + privados) × 100; privados = 100 − publicos.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 200801).

    Retorna:
        Lista de registros {"mes", "publicos", "privados", "saldo_publicos",
        "saldo_privados", "fonte"}: participações em %, saldos em R$ milhões.
    """
    registros = []
    for r in _painel(["saldo_bancos_publicos", "saldo_bancos_privados"], inicio):
        pub, pri = r["saldo_bancos_publicos"], r["saldo_bancos_privados"]
        if pub is None or pri is None:
            continue
        registros.append({"mes": r["mes"], "publicos": round(pub / (pub + pri) * 100, 2),
                          "privados": round(pri / (pub + pri) * 100, 2),
                          "saldo_publicos": pub, "saldo_privados": pri, "fonte": r["fonte"]})
    return registros


def juros_spread_selic(inicio: str = INICIO_CONCESSOES) -> list[dict]:
    """A taxa média de juros total, o spread e a Selic, até o último mês comum às três.

    Juros e Selic em % ao ano; spread em pontos percentuais. A Selic do SGS (4189) é a
    acumulada no mês, anualizada, e o mês corrente, incompleto, fica de fora.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 201103).

    Retorna:
        Lista de registros {"mes", "juros_total", "spread_total", "selic", "fonte"}.
    """
    return _painel(["juros_total", "spread_total", "selic"], inicio)


def juros_pf_pj(inicio: str = INICIO_CONCESSOES) -> list[dict]:
    """A taxa média de juros das operações com pessoas físicas e jurídicas, em % ao ano.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 201103).

    Retorna:
        Lista de registros {"mes", "juros_pf", "juros_pj", "fonte"}.
    """
    return _painel(["juros_pf", "juros_pj"], inicio)


def inadimplencia_credito(inicio: str = INICIO_CONCESSOES) -> list[dict]:
    """A inadimplência total, de PF e de PJ: parcela do saldo com atraso acima de 90 dias.

    É um indicador atrasado: sobe meses depois de o crédito ficar mais caro e a renda
    apertar.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 201103).

    Retorna:
        Lista de registros {"mes", "inadimplencia_total", "inadimplencia_pf",
        "inadimplencia_pj", "fonte"}, em % do saldo.
    """
    return _painel(["inadimplencia_total", "inadimplencia_pf", "inadimplencia_pj"], inicio)


def modalidades_pf(inicio: str = INICIO_CONCESSOES) -> list[dict]:
    """Juros e inadimplência do rotativo do cartão, do consignado e de veículos (PF, livres).

    Os juros em % ao ano e a inadimplência em % do saldo. O rotativo passa de 400% ao ano:
    os gráficos usam escala logarítmica.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 201103).

    Retorna:
        Lista de registros {"mes", "recorte" ("rotativo", "consignado", "veiculos"),
        "juros", "inadimplencia", "fonte"}, até o último mês comum às seis séries.
    """
    nomes = [f"{p}_{m}" for m in MODALIDADES for p in ("juros", "inadimplencia")]
    t = mes_referencia(nomes)
    registros = []
    for m in MODALIDADES:
        juros, inad = _serie(f"juros_{m}"), _serie(f"inadimplencia_{m}")
        for mes in sorted(juros):
            if inicio <= mes <= t:
                registros.append({"mes": mes, "recorte": m, "juros": juros[mes],
                                  "inadimplencia": inad.get(mes),
                                  "fonte": _fonte(f"juros_{m}", f"inadimplencia_{m}")})
    return registros


def familias_credito(inicio: str = INICIO_FAMILIAS) -> list[dict]:
    """O endividamento e o comprometimento da renda das famílias com o sistema financeiro.

    - endividamento: dívida em % da renda acumulada em 12 meses (29037);
    - endividamento_sem_habitacional: o mesmo sem o crédito habitacional (29038);
    - comprometimento_renda: juros e amortizações em % da renda, com ajuste sazonal do Banco
      Central (29034).
    As séries de famílias terminam um mês antes das demais: o resultado vai até o último
    mês delas.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 200501).

    Retorna:
        Lista de registros {"mes", "endividamento", "endividamento_sem_habitacional",
        "comprometimento_renda", "fonte"}, em %.
    """
    return _painel(FAMILIAS, inicio)
