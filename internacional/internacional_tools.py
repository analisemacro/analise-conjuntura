"""Tools de economia internacional: PIB trimestral do G20 (OCDE, API SDMX).

Dataflow e dimensões em anexos/anexo-fontes-internacional.md. Todas as funções devolvem listas de
dicionários com o campo "fonte"; trimestres no formato AAAATT (202603 = 3º trimestre de 2026).
"""

from __future__ import annotations

import csv
import io
import time
from functools import lru_cache

import requests

DATAFLOW = "OECD.SDD.NAD,DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_G20,1.1"
PAISES = {"USA": "Estados Unidos", "EA": "Área do euro", "CHN": "China", "JPN": "Japão",
          "IND": "Índia", "MEX": "México", "BRA": "Brasil", "G20": "G20"}
VARIACOES = {"GY": "interanual", "G1": "trimestral"}
TENTATIVAS = 5
FONTE = "OCDE, API SDMX, DF_QNA_EXPENDITURE_GROWTH_G20 (versão 1.1)"


def chave() -> str:
    """Chave da consulta, na ordem das 13 dimensões do dataflow (a 14ª é o tempo)."""
    return ".".join(["Q", "Y", "+".join(PAISES), "S1", "S1", "B1GQ", "_Z", "_Z", "_Z", "PC", "L",
                     "+".join(VARIACOES), "T0102"])


@lru_cache(maxsize=None)
def _csv(inicio: str) -> tuple:
    url = f"https://sdmx.oecd.org/public/rest/data/{DATAFLOW}/{chave()}"
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(url, params={"startPeriod": inicio,
                                          "dimensionAtObservation": "AllDimensions"}, timeout=120,
                             headers={"Accept": "application/vnd.sdmx.data+csv; version=1.0.0"})
            r.raise_for_status()
            return tuple(csv.DictReader(io.StringIO(r.text)))
        except requests.RequestException as e:
            erro = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"OCDE: falhou {TENTATIVAS} vezes ({erro})")


def coletar_pib(inicio: str = "2015-Q1") -> list[dict]:
    """Variação do PIB real por país e trimestre, com ajuste sazonal, em %.

    Devolve [{pais, nome, trimestre, interanual, trimestral, situacao (OBS_STATUS), fonte}]; para com
    erro se a API devolver mais de uma observação por país, trimestre e transformação.
    """
    v: dict = {}
    for x in _csv(inicio):
        k = (x["REF_AREA"], x["TIME_PERIOD"].replace("-Q", "0"))
        campo = VARIACOES[x["TRANSFORMATION"]]
        d = v.setdefault(k, {})
        if campo in d:
            raise RuntimeError(f"observação repetida: {k} {campo}")
        if x["OBS_VALUE"] not in ("", "NaN"):
            d[campo], d["situacao"] = float(x["OBS_VALUE"]), x["OBS_STATUS"]
    return [{"pais": p, "nome": PAISES[p], "trimestre": t, "interanual": d.get("interanual"),
             "trimestral": d.get("trimestral"), "situacao": d.get("situacao"), "fonte": FONTE}
            for (p, t), d in sorted(v.items())]


def ultimos_trimestres() -> list[dict]:
    """Último trimestre com dado de cada país, em cada variação.

    Devolve [{pais, nome, interanual_ate, trimestral_ate, fonte}] na ordem de PAISES.
    """
    regs = coletar_pib()
    ate = lambda p, c: max(r["trimestre"] for r in regs if r["pais"] == p and r[c] is not None)  # noqa: E731
    return [{"pais": p, "nome": n, "interanual_ate": ate(p, "interanual"),
             "trimestral_ate": ate(p, "trimestral"), "fonte": FONTE} for p, n in PAISES.items()]


def trimestre_equivalente() -> str:
    """O trimestre mais recente com as duas variações para todos os países."""
    return min(min(u["interanual_ate"], u["trimestral_ate"]) for u in ultimos_trimestres())


def comparar_paises(trimestre: str | None = None) -> list[dict]:
    """As duas variações de cada país no trimestre equivalente e a distância do Brasil, em p.p.

    Devolve [{pais, nome, trimestre, interanual, trimestral, dif_brasil (Brasil − país, interanual),
    dif_brasil_tri, fonte}], da maior para a menor variação interanual.
    """
    t = trimestre or trimestre_equivalente()
    r = {x["pais"]: x for x in coletar_pib() if x["trimestre"] == t}
    b = r["BRA"]
    return sorted(({"pais": p, "nome": n, "trimestre": t, "interanual": r[p]["interanual"],
                    "trimestral": r[p]["trimestral"], "dif_brasil": b["interanual"] - r[p]["interanual"],
                    "dif_brasil_tri": b["trimestral"] - r[p]["trimestral"], "fonte": FONTE}
                   for p, n in PAISES.items()), key=lambda x: -x["interanual"])
