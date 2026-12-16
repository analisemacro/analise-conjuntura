"""Câmbio: efetivo nominal do dólar e do real (BIS), DXY (Yahoo Finance, rota não oficial) e dólar em
reais (SGS 1).

Códigos e leitura do índice em anexos/anexo-fontes-internacional.md. Todas as funções devolvem listas de
dicionários com o campo "fonte"; meses no formato AAAAMM.
"""

from __future__ import annotations

import csv
import io
import sys
import time
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import sgs  # noqa: E402


def _sgs_diaria(codigo, inicio, fim):
    """Série diária do SGS ((AAAA-MM-DD, valor), ...): janelas de até dez anos, datas e tentativas."""
    return tuple(sorted(sgs.serie_diaria(codigo, inicio, fim).items()))

ROTA_BIS = "https://stats.bis.org/api/v1/data/WS_EER/M.N.B.US+BR"
ROTA_YAHOO = "https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB"
SGS_DOLAR = 1
SERIES = {"eer_dolar": "Câmbio efetivo do dólar", "eer_real": "Câmbio efetivo do real",
          "dxy": "DXY", "dolar": "Dólar em reais"}
TENTATIVAS = 5
FONTE = "BIS, WS_EER; Yahoo Finance, DX-Y.NYB; Banco Central, SGS, série 1"


def _get(url: str, params: dict) -> requests.Response:
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(url, params=params, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
            r.raise_for_status()
            return r
        except requests.RequestException as e:
            erro = e
            time.sleep(5 * (k + 1))
    raise RuntimeError(f"{url}: falhou {TENTATIVAS} vezes ({erro})")


@lru_cache(maxsize=None)
def _eer() -> dict:
    """{"US"|"BR": {AAAAMM: índice}} do BIS, 2020 = 100."""
    s: dict = {}
    r = _get(ROTA_BIS, {"startPeriod": "2015-01", "format": "csv"})
    for x in csv.DictReader(io.StringIO(r.content.decode("utf-8-sig"))):
        if x["OBS_VALUE"] not in ("", "NaN"):
            s.setdefault(x["REF_AREA"], {})[x["TIME_PERIOD"].replace("-", "")] = float(x["OBS_VALUE"])
    return s


@lru_cache(maxsize=None)
def _dxy_diario() -> tuple:
    """Fechamentos diários do DXY: ((AAAA-MM-DD, valor), ...); dias sem fechamento ficam de fora."""
    fim = int(datetime.now(timezone.utc).timestamp())
    j = _get(ROTA_YAHOO, {"period1": int(datetime(2015, 1, 1, tzinfo=timezone.utc).timestamp()),
                          "period2": fim, "interval": "1d"}).json()["chart"]["result"][0]
    g = j["meta"]["gmtoffset"]
    d: dict = {}
    for t, v in zip(j["timestamp"], j["indicators"]["quote"][0]["close"]):
        if v is not None:
            d[(datetime.fromtimestamp(t, timezone.utc) + timedelta(seconds=g)).strftime("%Y-%m-%d")] = v
    return tuple(sorted(d.items()))


def _medias(diario: tuple) -> dict:
    m: dict = {}
    for d, v in diario:
        m.setdefault(d[:4] + d[5:7], []).append(v)
    return {k: (sum(x) / len(x), len(x)) for k, x in m.items()}


def _dolar_diario() -> tuple:
    return _sgs_diaria(SGS_DOLAR, "2015-01-01", date.today().isoformat())


def estado_sgs() -> dict:
    """O mês mais recente da SGS 1 está completo? É incompleto se é o mês corrente.

    Devolve {mes, ultima_data, dias, incompleto, fonte}."""
    d = _dolar_diario()
    m = d[-1][0][:4] + d[-1][0][5:7]
    return {"mes": m, "ultima_data": d[-1][0], "dias": sum(x[0][:7] == d[-1][0][:7] for x in d),
            "incompleto": m >= date.today().strftime("%Y%m"), "fonte": "Banco Central, SGS, série 1"}


def cambio(inicio: str = "201501") -> list[dict]:
    """Câmbio efetivo do dólar e do real, DXY (média mensal, base 2020 = 100) e dólar (média mensal).

    Só meses completos (anteriores ao corrente); None onde a série não tem o mês. A base do DXY é a média
    das doze médias mensais de 2020.
    Devolve [{mes, eer_dolar, eer_real, dxy, dxy_original, dolar, dias_dxy, dias_dolar, fonte}].
    """
    e, x, r = _eer(), _medias(_dxy_diario()), _medias(_dolar_diario())
    b = sum(x[f"2020{m:02d}"][0] for m in range(1, 13)) / 12
    corrente = date.today().strftime("%Y%m")
    meses = sorted({*e["US"], *e["BR"], *x, *r})
    return [{"mes": m, "eer_dolar": e["US"].get(m), "eer_real": e["BR"].get(m),
             "dxy": x[m][0] / b * 100 if m in x else None, "dxy_original": x[m][0] if m in x else None,
             "dolar": r[m][0] if m in r else None, "dias_dxy": x.get(m, (0, 0))[1],
             "dias_dolar": r.get(m, (0, 0))[1], "fonte": FONTE}
            for m in meses if inicio <= m < corrente]


def variacao_12m(mes: str | None = None) -> list[dict]:
    """Variação em 12 meses de cada série no `mes` (padrão: o mais recente com as quatro séries).

    Devolve [{serie, nome, mes, atual, ano_antes, variacao (%), fonte}]; variacao None sem dado."""
    r = {x["mes"]: x for x in cambio()}
    if mes is None:
        mes = max(m for m, x in r.items() if all(x[k] is not None for k in SERIES))
    antes = f"{int(mes[:4]) - 1}{mes[4:]}"
    saida = []
    for k, n in SERIES.items():
        a, b = r[mes][k], r[antes][k]
        saida.append({"serie": k, "nome": n, "mes": mes, "atual": a, "ano_antes": b,
                      "variacao": None if a is None or b is None else (a / b - 1) * 100, "fonte": FONTE})
    return saida
