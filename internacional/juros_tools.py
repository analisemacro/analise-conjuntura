"""Taxas básicas dos bancos centrais (BIS, WS_CBPOL) e diferencial da Selic sobre a taxa do Fed.

Dataflow e regra do último dia em anexos/anexo-fontes-internacional.md. Todas as funções devolvem listas de
dicionários com o campo "fonte"; meses no formato AAAAMM.
"""

from __future__ import annotations

import csv
import io
import time
from calendar import monthrange
from functools import lru_cache

import requests

ROTA = "https://stats.bis.org/api/v1/data/WS_CBPOL"
BANCOS = {"US": "Estados Unidos (Fed)", "XM": "Área do euro", "JP": "Japão", "GB": "Reino Unido",
          "CN": "China", "MX": "México", "BR": "Brasil (Selic)"}
CHAVE = "D." + "+".join(BANCOS)
FONTE = "BIS, WS_CBPOL"
TENTATIVAS = 5


@lru_cache(maxsize=None)
def _diarias(inicio: str) -> dict:
    """{país: {AAAA-MM-DD: taxa}} do BIS; observações sem valor (vazio ou NaN) ficam de fora."""
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(f"{ROTA}/{CHAVE}", params={"startPeriod": inicio, "format": "csv"},
                             timeout=180)
            r.raise_for_status()
            break
        except requests.RequestException as e:
            erro = e
            time.sleep(5 * (k + 1))
    else:
        raise RuntimeError(f"BIS: falhou {TENTATIVAS} vezes ({erro})")
    saida: dict = {p: {} for p in BANCOS}
    for x in csv.DictReader(io.StringIO(r.content.decode("utf-8-sig"))):
        if x["OBS_VALUE"] not in ("", "NaN"):
            if x["TIME_PERIOD"] in saida[x["REF_AREA"]]:
                raise RuntimeError(f"observação repetida: {x['REF_AREA']} {x['TIME_PERIOD']}")
            saida[x["REF_AREA"]][x["TIME_PERIOD"]] = float(x["OBS_VALUE"])
    return saida


def cobertura(inicio: str = "2015-01-01") -> list[dict]:
    """Primeira e última data com taxa de cada banco central: [{pais, nome, de, ate, dias, fonte}]."""
    return [{"pais": p, "nome": n, "de": min(_diarias(inicio)[p], default=None),
             "ate": max(_diarias(inicio)[p], default=None), "dias": len(_diarias(inicio)[p]),
             "fonte": FONTE} for p, n in BANCOS.items()]


def taxas_mensais(inicio: str = "2015-01-01") -> list[dict]:
    """Taxa de cada banco central no último dia de cada mês com dado.

    Só meses completos: o mês entra para um país se a série dele tem dado em mês posterior ou se o último
    dia com dado é um dos três últimos dias do calendário do mês.
    Devolve [{mes, pais, nome, dia, taxa, fonte}].
    """
    saida = []
    for p, s in _diarias(inicio).items():
        ult: dict = {}
        for d in sorted(s):
            ult[d[:7]] = d
        fim = max(ult, default="")
        for ym, d in ult.items():
            a, m = int(ym[:4]), int(ym[5:])
            if ym < fim or int(d[8:]) >= monthrange(a, m)[1] - 2:
                saida.append({"mes": ym.replace("-", ""), "pais": p, "nome": BANCOS[p], "dia": d,
                              "taxa": s[d], "fonte": FONTE})
    return sorted(saida, key=lambda r: (r["mes"], r["pais"]))


def diferencial(inicio: str = "2015-01-01") -> list[dict]:
    """Selic menos a taxa do Fed no último dia do mês, em p.p.: [{mes, selic, fed, diferencial, fonte}]."""
    t = {(r["mes"], r["pais"]): r["taxa"] for r in taxas_mensais(inicio)}
    return [{"mes": m, "selic": t[m, "BR"], "fed": t[m, "US"],
             "diferencial": t[m, "BR"] - t[m, "US"], "fonte": FONTE}
            for m in sorted({m for m, _ in t}) if (m, "BR") in t and (m, "US") in t]
