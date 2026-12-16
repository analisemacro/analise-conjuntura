"""Tools do setor externo: transações correntes e componentes (balanço de pagamentos, BPM6).

SGS do Banco Central, mensal: 22701 (transações correntes), 22707 (balança comercial), 22719
(serviços), 22800 (renda primária) e 22838 (renda secundária), em US$ milhões; 23079 (transações
correntes em 12 meses, % do PIB). Códigos em anexos/anexo-fontes-externo.md.

Todas as funções devolvem listas de dicionários com o campo "fonte"; meses no formato AAAAMM.
"""

from __future__ import annotations

import time
from datetime import date
from functools import lru_cache

import requests
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, sgs  # noqa: E402

SALDO = 22701
COMPONENTES = {"balanca": (22707, "Balança comercial"), "servicos": (22719, "Serviços"),
               "renda_primaria": (22800, "Renda primária"),
               "renda_secundaria": (22838, "Renda secundária")}
SALDO_PIB = 23079
TENTATIVAS = 5


def _sgs(codigo, inicio, fim):
    return tuple(sorted(sgs.serie_mensal(codigo, inicio, fim).items()))


_mes_antes = datas.deslocar_mes


def coletar_bp(inicio: str = "199501") -> list[dict]:
    """Transações correntes e os quatro componentes, por mês, em US$ milhões.

    Devolve [{mes, saldo, balanca, servicos, renda_primaria, renda_secundaria, fonte}].
    """
    fim = date.today().strftime("%Y%m")
    s = {"saldo": dict(_sgs(SALDO, inicio, fim))}
    s |= {k: dict(_sgs(c, inicio, fim)) for k, (c, _) in COMPONENTES.items()}
    meses = sorted(set.intersection(*(set(x) for x in s.values())))
    return [{"mes": m, **{k: x[m] for k, x in s.items()},
             "fonte": "Banco Central, SGS, séries 22701, 22707, 22719, 22800 e 22838"}
            for m in meses]


def acumulado_12m(inicio: str = "199501") -> list[dict]:
    """Transações correntes e componentes acumulados em 12 meses, em US$ bilhões, com a soma dos
    componentes e a diferença para o saldo.

    Devolve [{mes, saldo, balanca, servicos, renda_primaria, renda_secundaria, soma, diferenca
    (US$ milhões), fonte}] a partir do 12º mês.
    """
    regs = coletar_bp(inicio)
    saida = []
    for i in range(11, len(regs)):
        jan = regs[i - 11:i + 1]
        if _mes_antes(jan[-1]["mes"], 11) != jan[0]["mes"]:
            continue
        ac = {k: sum(r[k] for r in jan) / 1000 for k in ("saldo", *COMPONENTES)}
        soma = sum(ac[k] for k in COMPONENTES)
        saida.append({"mes": jan[-1]["mes"], **ac, "soma": soma,
                      "diferenca": (soma - ac["saldo"]) * 1000, "fonte": regs[0]["fonte"]})
    return saida


def saldo_pib(inicio: str = "199501") -> list[dict]:
    """Saldo em transações correntes em 12 meses, % do PIB (23079): [{mes, saldo_pib, fonte}]."""
    return [{"mes": m, "saldo_pib": v, "fonte": "Banco Central, SGS, série 23079"}
            for m, v in _sgs(SALDO_PIB, inicio, date.today().strftime("%Y%m"))]


def comparar_ano(mes: str | None = None) -> list[dict]:
    """Saldo e componentes em 12 meses no último mês (ou `mes`) e no mesmo mês do ano anterior,
    em US$ bilhões, com a mudança de cada um e a sua parte na mudança do saldo.

    Devolve [{conta, nome, mes, mes_anterior, atual, ano_antes, mudanca, parte (%), fonte}], com o
    saldo primeiro e os componentes em ordem decrescente de |mudança|.
    """
    ac = {r["mes"]: r for r in acumulado_12m()}
    mes = mes or max(ac)
    antes = _mes_antes(mes, 12)
    total = ac[mes]["saldo"] - ac[antes]["saldo"]
    linhas = [{"conta": k, "nome": n, "mes": mes, "mes_anterior": antes, "atual": ac[mes][k],
               "ano_antes": ac[antes][k], "mudanca": ac[mes][k] - ac[antes][k],
               "parte": (ac[mes][k] - ac[antes][k]) / total * 100, "fonte": ac[mes]["fonte"]}
              for k, n in (("saldo", "Transações correntes"),
                           *((c, n) for c, (_, n) in COMPONENTES.items()))]
    return linhas[:1] + sorted(linhas[1:], key=lambda r: -abs(r["mudanca"]))


# ------------------------------------------------------------------ comércio por capítulo (UN Comtrade)

ROTA_COMTRADE = "https://comtradeapi.un.org/public/v1/preview/C/M/HS"
ROTA_HS = "https://comtradeapi.un.org/files/v1/app/reference/HS.json"
FLUXOS = {"X": "Exportações", "M": "Importações"}
FONTE_COMTRADE = "UN Comtrade, prévia pública, capítulos do Sistema Harmonizado (Brasil, mundo)"


@lru_cache(maxsize=None)
def _comtrade(periodo: str, fluxo: str, cmd: str) -> tuple:
    """Um mês (AAAAMM), um fluxo, na rota de prévia: ((cmdCode, primaryValue, cifvalue, fobvalue),
    ...). Exige linhas agregadas (um valor por código); até cinco tentativas."""
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(ROTA_COMTRADE, timeout=90, params={
                "reporterCode": 76, "partnerCode": 0, "flowCode": fluxo, "cmdCode": cmd,
                "period": periodo})
            r.raise_for_status()
            j = r.json()
            if j.get("error"):
                raise ValueError(j["error"])
            dados = j.get("data") or []
            time.sleep(1.2)                                   # a prévia limita a frequência
            if len({d["cmdCode"] for d in dados}) != len(dados):
                raise RuntimeError(f"{periodo} {fluxo}: mais de uma linha por código")
            return tuple((d["cmdCode"], d["primaryValue"], d.get("cifvalue"), d.get("fobvalue"))
                         for d in dados)
        except (requests.RequestException, ValueError) as e:
            erro = e
            time.sleep(4 * (k + 1))
    raise RuntimeError(f"Comtrade {periodo} {fluxo}: falhou {TENTATIVAS} vezes ({erro})")


def ultimo_mes_comtrade() -> str:
    """Mês mais recente com dado nos dois fluxos (AAAAMM), procurando a partir do mês corrente."""
    m = date.today().strftime("%Y%m")
    for _ in range(18):
        if all(_comtrade(m, f, "TOTAL") for f in FLUXOS):
            return m
        m = _mes_antes(m, 1)
    raise RuntimeError("nenhum mês com dado nos dois fluxos em 18 meses")


@lru_cache(maxsize=None)
def _nomes_hs() -> tuple:
    r = requests.get(ROTA_HS, timeout=120)
    r.raise_for_status()
    return tuple((x["id"], x["text"]) for x in r.json()["results"] if len(x["id"]) == 2)


def conferir_comtrade(fim: str | None = None, meses: int = 12) -> list[dict]:
    """Para cada mês e fluxo: número de capítulos, soma dos capítulos, TOTAL publicado e
    diferença (US$). Devolve [{mes, fluxo, capitulos, soma, total, diferenca, fonte}]."""
    fim = fim or ultimo_mes_comtrade()
    saida = []
    for k in range(meses - 1, -1, -1):
        m = _mes_antes(fim, k)
        for f in FLUXOS:
            cap, tot = _comtrade(m, f, "AG2"), _comtrade(m, f, "TOTAL")
            soma = sum(v for _, v, _, _ in cap)
            total = tot[0][1] if tot else None
            saida.append({"mes": m, "fluxo": f, "capitulos": len(cap), "soma": soma,
                          "total": total, "diferenca": None if total is None else soma - total,
                          "fonte": FONTE_COMTRADE})
    return saida


def comercio_capitulos(fluxo: str, fim: str | None = None, meses: int = 12) -> list[dict]:
    """Valor de cada capítulo do SH somado nos `meses` meses até `fim`, em US$, com a participação
    no total. fluxo: "X" (exportações) ou "M" (importações). Para com erro se faltar algum mês.

    Devolve [{fluxo, capitulo, descricao (inglês, lista do Comtrade), valor, participacao (%),
    inicio, fim, fonte}] em ordem decrescente de valor.
    """
    fim = fim or ultimo_mes_comtrade()
    lista = [_mes_antes(fim, k) for k in range(meses - 1, -1, -1)]
    soma: dict = {}
    for m in lista:
        linhas = _comtrade(m, fluxo, "AG2")
        if not linhas:
            raise RuntimeError(f"sem dado em {m}, fluxo {fluxo}")
        for c, v, _, _ in linhas:
            soma[c] = soma.get(c, 0.0) + v
    total, nomes = sum(soma.values()), dict(_nomes_hs())
    return [{"fluxo": fluxo, "capitulo": c, "descricao": nomes.get(c, c), "valor": v,
             "participacao": v / total * 100, "inicio": lista[0], "fim": fim,
             "fonte": FONTE_COMTRADE} for c, v in sorted(soma.items(), key=lambda q: -q[1])]


# ------------------------------------------------------------------ financiamento e poupança

BP = {"tc": 22701, "kc": 22851, "eo": 23060, "cf": 22863, "idp": 22885, "carteira_pas": 22924,
      "outros_pas": 22971, "ide": 22865, "reservas": 23043, "derivativos": 22966,
      "carteira_liq": 22905, "outros_liq": 22969}
ROTA_2072 = "https://apisidra.ibge.gov.br/values/t/2072/n1/all/v/all/p/all"
VAR_2072 = {"pib": "933", "poupanca": "940", "fbc": "941", "cessao": "6596",
            "transf_capital": "942", "capacidade": "943"}


def financiamento_12m(inicio: str = "199501") -> list[dict]:
    """Balanço de pagamentos em 12 meses, em US$ bilhões: déficit, entradas, saídas e financiamento.

    Os líquidos são ativos menos passivos; por isso ativos de carteira = 22905 + 22924 e ativos de
    outros investimentos = 22969 + 22971. Entradas = IDP + carteira + outros (passivos). Saídas =
    investimento direto no exterior + carteira + outros (ativos) + reservas + derivativos.
    Financiamento = entradas − saídas. Identidades: tc + kc − cf + eo = 0 e financiamento = −cf.

    Devolve [{mes, tc, kc, eo, cf, idp, carteira_pas, outros_pas, ide, carteira_ativos,
    outros_ativos, reservas, derivativos, entradas, saidas, financiamento, residuo_bp (US$ mi),
    residuo_financiamento (US$ mi), fonte}].
    """
    fim = date.today().strftime("%Y%m")
    s = {k: dict(_sgs(c, inicio, fim)) for k, c in BP.items()}
    meses = sorted(set.intersection(*(set(v) for v in s.values())))
    saida = []
    for i in range(11, len(meses)):
        jan = meses[i - 11:i + 1]
        if _mes_antes(jan[-1], 11) != jan[0]:
            continue
        a = {k: sum(v[m] for m in jan) / 1000 for k, v in s.items()}
        a["carteira_ativos"] = a["carteira_liq"] + a["carteira_pas"]
        a["outros_ativos"] = a["outros_liq"] + a["outros_pas"]
        a["entradas"] = a["idp"] + a["carteira_pas"] + a["outros_pas"]
        a["saidas"] = (a["ide"] + a["carteira_ativos"] + a["outros_ativos"] + a["reservas"]
                       + a["derivativos"])
        a["financiamento"] = a["entradas"] - a["saidas"]
        a["residuo_bp"] = (a["tc"] + a["kc"] - a["cf"] + a["eo"]) * 1000
        a["residuo_financiamento"] = (a["financiamento"] + a["cf"]) * 1000
        saida.append({"mes": jan[-1], **a, "fonte": "Banco Central, SGS, séries "
                      + ", ".join(str(c) for c in BP.values())})
    return saida


def poupanca_investimento() -> list[dict]:
    """Poupança bruta e formação bruta de capital, soma de quatro trimestres em % do PIB de quatro
    trimestres (IBGE, tabela 2072, valores correntes).

    Devolve [{trimestre (AAAATT), poupanca, fbc, capacidade, diferenca (poupança − fbc, p.p.),
    residuo (R$ milhões: poupança − fbc + cessão + transferências de capital − capacidade), fonte}].
    """
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(ROTA_2072, timeout=120)
            r.raise_for_status()
            j = r.json()[1:]
            break
        except (requests.RequestException, ValueError) as e:
            erro = e
            time.sleep(2 * (k + 1))
    else:
        raise RuntimeError(f"SIDRA 2072: falhou {TENTATIVAS} vezes ({erro})")
    v = {k: {x["D3C"]: float(x["V"]) for x in j if x["D2C"] == c and x["V"] not in ("...", "-", "..")}
         for k, c in VAR_2072.items()}
    tris = sorted(set.intersection(*(set(x) for x in v.values())))
    saida = []
    for i in range(3, len(tris)):
        s = {k: sum(x[t] for t in tris[i - 3:i + 1]) for k, x in v.items()}
        saida.append({"trimestre": tris[i],
                      **{k: s[k] / s["pib"] * 100 for k in ("poupanca", "fbc", "capacidade")},
                      "diferenca": (s["poupanca"] - s["fbc"]) / s["pib"] * 100,
                      "residuo": s["poupanca"] - s["fbc"] + s["cessao"] + s["transf_capital"]
                      - s["capacidade"], "fonte": "IBGE, SIDRA, tabela 2072"})
    return saida


# ------------------------------------------------------------------ investimento direto

IDP_PARTES = {"capital": (22891, "Participação no capital (exceto lucros reinvestidos)"),
              "lucros": (22892, "Lucros reinvestidos"),
              "intercompanhia": (22893, "Empréstimos intercompanhia")}
IDP, IDE, TC_12M = 22885, 22865, 24419
PIB_MIN = 0.5      # |23079| mínimo, em % do PIB, para usar o quociente 24419/23079


def pib_dolares(inicio: str = "199512") -> list[dict]:
    """PIB de 12 meses em US$ bilhões: 24419 ÷ 23079 (transações correntes em US$ e em % do PIB).

    A 23079 tem duas casas; com |23079| < PIB_MIN o erro do quociente passa de 1% e o mês é
    interpolado linearmente entre os vizinhos válidos (campo `interpolado`).
    Devolve [{mes, pib, interpolado, fonte}].
    """
    fim = date.today().strftime("%Y%m")
    us, pct = dict(_sgs(TC_12M, inicio, fim)), dict(_sgs(SALDO_PIB, inicio, fim))
    meses = sorted(set(us) & set(pct))
    v = [us[m] / pct[m] / 10 if abs(pct[m]) >= PIB_MIN else None for m in meses]
    ok = [i for i, q in enumerate(v) if q is not None]
    saida = []
    for i, m in enumerate(meses):
        q = v[i]
        if q is None:
            a = max((j for j in ok if j < i), default=None)
            b = min((j for j in ok if j > i), default=None)
            q = (v[b] if a is None else v[a] if b is None
                 else v[a] + (v[b] - v[a]) * (i - a) / (b - a))
        saida.append({"mes": m, "pib": q, "interpolado": v[i] is None,
                      "fonte": "Banco Central, SGS, séries 24419 e 23079"})
    return saida


def investimento_direto() -> list[dict]:
    """IDP, suas partes, IDP menos investimento direto no exterior e déficit, em 12 meses.

    Partes em US$ bilhões; a 22892 não é publicada de 1999 a 2009 e conta como zero (as outras duas
    partes somam o IDP nesses meses). Em % do PIB: idp_pib, liquido_pib (IDP − IDE) e deficit_pib
    (−23079, positivo é déficit). cobertura = IDP ÷ déficit, em % (None se não há déficit);
    cobertura_liquida usa IDP − IDE; novo = capital + intercompanhia.

    Devolve [{mes, idp, ide, capital, lucros, intercompanhia, novo, liquido, deficit, pib, idp_pib,
    liquido_pib, novo_pib, deficit_pib, cobertura, cobertura_liquida, cobertura_nova, residuo
    (US$ milhões), interpolado, fonte}].
    """
    fim = date.today().strftime("%Y%m")
    s = {"idp": dict(_sgs(IDP, "199501", fim)), "ide": dict(_sgs(IDE, "199501", fim))}
    s |= {k: dict(_sgs(c, "199501", fim)) for k, (c, _) in IDP_PARTES.items()}
    tc, pct = dict(_sgs(TC_12M, "199512", fim)), dict(_sgs(SALDO_PIB, "199512", fim))
    meses, saida = sorted(s["idp"]), []
    for p in pib_dolares():
        m = p["mes"]
        jan = [_mes_antes(m, k) for k in range(12)]
        if not all(q in s["idp"] for q in jan):
            continue
        a = {k: sum(v.get(q, 0.0) for q in jan) / 1000 for k, v in s.items()}
        a["novo"], a["liquido"] = a["capital"] + a["intercompanhia"], a["idp"] - a["ide"]
        a["deficit"] = -tc[m] / 1000
        pr = {f"{k}_pib": a[k] / p["pib"] * 100 for k in ("idp", "liquido", "novo")}
        cob = {n: (a[k] / a["deficit"] * 100 if a["deficit"] > 0 else None) for n, k in
               (("cobertura", "idp"), ("cobertura_liquida", "liquido"), ("cobertura_nova", "novo"))}
        saida.append({"mes": m, **a, **pr, "deficit_pib": -pct[m], "pib": p["pib"], **cob,
                      "residuo": (a["capital"] + a["lucros"] + a["intercompanhia"] - a["idp"]) * 1000,
                      "interpolado": p["interpolado"],
                      "fonte": "Banco Central, SGS, séries 22885, 22891, 22892, 22893, 22865, "
                               "24419 e 23079"})
    return saida


# ------------------------------------------------------------------ reservas e câmbio

RESERVAS, IMPORTACAO, DOLAR = 13982, 22709, 1


def _sgs_diaria(codigo, inicio, fim):
    return tuple(sorted(sgs.serie_diaria(codigo, inicio, fim).items()))


def reservas_cambio(inicio: str = "200801") -> list[dict]:
    """Reservas (último dia útil do mês), dólar (média dos dias úteis) e reservas em meses de
    importação, só com meses completos (anteriores ao mês corrente).

    Meses de importação = reservas ÷ média mensal da importação de bens dos 12 meses até o mês; None
    enquanto a importação do mês não saiu.
    Devolve [{mes, dia_reservas, reservas (US$ bi), dolar, dias_dolar, importacao_media (US$ bi),
    meses_importacao, fonte}].
    """
    hoje = date.today()
    corrente = hoje.strftime("%Y%m")
    ini = f"{inicio[:4]}-{inicio[4:]}-01"
    ult, dol = {}, {}
    for d, v in _sgs_diaria(RESERVAS, ini, hoje.isoformat()):
        ult[d[:4] + d[5:7]] = (d, v)                       # a última data do mês prevalece
    for d, v in _sgs_diaria(DOLAR, ini, hoje.isoformat()):
        dol.setdefault(d[:4] + d[5:7], []).append(v)
    imp = dict(_sgs(IMPORTACAO, _mes_antes(inicio, 12), corrente))
    saida = []
    for m in sorted(set(ult) & set(dol)):
        if m >= corrente:
            continue
        jan = [imp.get(_mes_antes(m, k)) for k in range(12)]
        media = None if None in jan else sum(jan) / 12
        saida.append({"mes": m, "dia_reservas": ult[m][0], "reservas": ult[m][1] / 1000,
                      "dolar": sum(dol[m]) / len(dol[m]), "dias_dolar": len(dol[m]),
                      "importacao_media": None if media is None else media / 1000,
                      "meses_importacao": None if media is None else ult[m][1] / media,
                      "fonte": "Banco Central, SGS, séries 13982, 22709 e 1"})
    return saida
