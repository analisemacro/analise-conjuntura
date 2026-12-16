"""Tools da inflação dos Estados Unidos: CPI (BLS) e PCE (BEA, no DBnomics), cheios e núcleos.

Códigos e fórmula em anexos/anexo-fontes-internacional.md. Todas as funções devolvem listas de dicionários
com o campo "fonte"; meses no formato AAAAMM.
"""

from __future__ import annotations

import time
from datetime import date
from functools import lru_cache

import requests

META = 2.0
TENTATIVAS = 5
ROTA_BLS = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
ROTA_DBNOMICS = "https://api.db.nomics.world/v22/series/BEA/NIPA-T20804"
SERIES = {  # chave: (código, nome, origem)
    "cpi": ("CUUR0000SA0", "CPI", "BLS"), "cpi_nucleo": ("CUUR0000SA0L1E", "Núcleo do CPI", "BLS"),
    "pce": ("DPCERG-M", "PCE", "BEA"), "pce_nucleo": ("DPCCRG-M", "Núcleo do PCE", "BEA")}


def _pedir(metodo: str, url: str, **k) -> dict:
    erro = None
    for n in range(TENTATIVAS):
        try:
            r = requests.request(metodo, url, timeout=90, **k)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            erro = e
            time.sleep(4 * (n + 1))
    raise RuntimeError(f"{url}: falhou {TENTATIVAS} vezes ({erro})")


@lru_cache(maxsize=None)
def _bls(inicio: int) -> dict:
    """Índices do BLS: {código: {AAAAMM: valor ou None}}; None é mês publicado sem valor."""
    fim, saida = date.today().year, {}
    cods = [c for c, _, o in SERIES.values() if o == "BLS"]
    for a in range(inicio, fim + 1, 10):                        # até dez anos por consulta
        j = _pedir("POST", ROTA_BLS, json={"seriesid": cods, "startyear": str(a),
                                           "endyear": str(min(a + 9, fim))})
        if j["status"] != "REQUEST_SUCCEEDED":
            raise RuntimeError(f"BLS: {j['status']} {j.get('message')}")
        for s in j["Results"]["series"]:
            for x in s["data"]:
                if "M01" <= x["period"] <= "M12":
                    v = None if x["value"] == "-" else float(x["value"])
                    saida.setdefault(s["seriesID"], {})[x["year"] + x["period"][1:]] = v
    return saida


@lru_cache(maxsize=None)
def _bea(codigo: str) -> dict:
    s = _pedir("GET", f"{ROTA_DBNOMICS}/{codigo}", params={"observations": 1})["series"]["docs"][0]
    return {p.replace("-", ""): (None if v in ("NA", None) else float(v))
            for p, v in zip(s["period"], s["value"])}


def _ano_antes(m: str) -> str:
    return f"{int(m[:4]) - 1}{m[4:]}"


def inflacao_eua(inicio: int = 2018) -> list[dict]:
    """Índice e variação em 12 meses das quatro séries, desde janeiro de `inicio`.

    Variação = (índice do mês ÷ índice do mesmo mês do ano anterior − 1) × 100, sem interpolar. O
    campo `falta` diz o que impede o cálculo: "indice" (o mês não foi publicado), "base" (falta o
    mesmo mês do ano anterior) ou None; nos 12 primeiros meses, "inicio" (base antes da coleta).
    Devolve [{serie, nome, codigo, mes, indice, variacao_12m, falta, fonte}].
    """
    saida = []
    for k, (cod, nome, origem) in SERIES.items():
        ind = _bls(inicio)[cod] if origem == "BLS" else _bea(cod)
        fonte = (f"BLS, API v1, {cod}" if origem == "BLS"
                 else f"BEA, tabela 2.8.4, no DBnomics (BEA/NIPA-T20804/{cod})")
        ind = {m: v for m, v in ind.items() if m >= f"{inicio}01"}
        for m in sorted(ind):
            v, b = ind[m], ind.get(_ano_antes(m))
            falta = ("inicio" if int(m[:4]) == inicio else "indice" if v is None
                     else "base" if b is None else None)
            saida.append({"serie": k, "nome": nome, "codigo": cod, "mes": m, "indice": v,
                          "variacao_12m": (v / b - 1) * 100 if falta is None else None,
                          "falta": falta, "fonte": fonte})
    return saida


def meses_sem_calculo() -> list[dict]:
    """Meses em que falta dado para a variação em 12 meses, fora o primeiro ano."""
    return [r for r in inflacao_eua() if r["falta"] in ("indice", "base")]


def ultimos_eua() -> list[dict]:
    """Por série: último mês do índice, último mês com variação em 12 meses, valor e distância da meta.

    Devolve [{serie, nome, codigo, ultimo_indice, ultimo_12m, variacao_12m, distancia_meta, fonte}].
    """
    r, saida = inflacao_eua(), []
    for k, (cod, nome, _) in SERIES.items():
        s = [x for x in r if x["serie"] == k]
        u = [x for x in s if x["variacao_12m"] is not None][-1]
        saida.append({"serie": k, "nome": nome, "codigo": cod,
                      "ultimo_indice": [x["mes"] for x in s if x["indice"] is not None][-1],
                      "ultimo_12m": u["mes"], "variacao_12m": u["variacao_12m"],
                      "distancia_meta": u["variacao_12m"] - META, "fonte": u["fonte"]})
    return saida
