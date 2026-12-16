"""Tools da API SDMX da OCDE: busca de dataflows, dimensões, coleta genérica e índices de preços ao
consumidor dos países da análise internacional. Guia de uso em anexos/anexo-fontes-internacional.md.

Todas as funções devolvem listas de dicionários com o campo "fonte" (coletar_ocde devolve as linhas do
CSV da API); meses no formato AAAAMM.
"""

from __future__ import annotations

import csv
import html
import io
import re
import time
from functools import lru_cache

import requests

from internacional_tools import PAISES, TENTATIVAS

BASE = "https://sdmx.oecd.org/public/rest"
CPI_G20 = "OECD.SDD.TPS,DSD_G20_PRICES@DF_G20_PRICES,1.0"
CPI_1999 = "OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0"
CPI_2018 = "OECD.SDD.TPS,DSD_PRICES_COICOP2018@DF_PRICES_C2018_ALL,1.0"
INDICES = {"_T": "Índice cheio", "_TXCP01_NRG": "Sem alimentos e energia",
           "CP01": "Alimentos e bebidas não alcoólicas", "CP045_0722": "Energia"}
NUCLEO_HICP = "_TXNRG_01_02"   # área do euro: entra como _TXCP01_NRG (ver precos)
MESES_PARADA = 6               # atraso sobre o índice cheio a partir do qual a série é "parada"
TRANSF = {"GY": "interanual", "G1": "mensal", "_Z": "indice"}
XML = "application/vnd.sdmx.structure+xml; version=2.1"
CSV = "application/vnd.sdmx.data+csv; version=1.0.0"


@lru_cache(maxsize=None)
def _get(caminho: str, accept: str, params: tuple = ()) -> str:
    """GET na API, com até cinco tentativas e pausa entre consultas."""
    erro = None
    for k in range(TENTATIVAS):
        try:
            r = requests.get(f"{BASE}/{caminho}", params=dict(params), timeout=240,
                             headers={"Accept": accept})
            r.raise_for_status()
            time.sleep(1.5)
            return r.content.decode("utf-8-sig")
        except requests.RequestException as e:
            erro = e
            time.sleep(8 * (k + 1))
    raise RuntimeError(f"OCDE {caminho}: falhou {TENTATIVAS} vezes ({erro})")


@lru_cache(maxsize=None)
def _catalogo() -> tuple:
    t = _get("dataflow/all/all/latest?detail=full", XML)
    saida = []
    for m in re.finditer(r"<structure:Dataflow ([^>]*)>(.*?)</structure:Dataflow>", t, re.S):
        a = dict(re.findall(r'(\w+)="([^"]*)"', m[1]))
        n = re.search(r'<common:Name xml:lang="en">(.*?)</common:Name>', m[2])
        saida.append((a["agencyID"], a["id"], a["version"], html.unescape(n[1]) if n else ""))
    return tuple(saida)


def buscar_dataflows(termo: str) -> list[dict]:
    """Dataflows cujo nome em inglês ou código contém `termo`.

    Devolve [{agencia, dataflow, versao, nome, referencia ("agência,dataflow,versão"), fonte}].
    """
    return [{"agencia": a, "dataflow": d, "versao": v, "nome": n, "referencia": f"{a},{d},{v}",
             "fonte": "OCDE, API SDMX, catálogo de dataflows"}
            for a, d, v, n in _catalogo() if termo.lower() in f"{n} {d}".lower()]


def dimensoes(referencia: str) -> list[dict]:
    """Dimensões de um dataflow, na ordem da chave: [{posicao, dimensao, fonte}]."""
    a, d, v = referencia.split(",")
    t = _get(f"dataflow/{a}/{d}/{v}?references=datastructure&detail=full", XML)
    return [{"posicao": int(p), "dimensao": n, "fonte": f"OCDE, API SDMX, {referencia}"}
            for n, p in re.findall(r'<structure:(?:Dimension|TimeDimension) [^>]*id="([A-Z_0-9]+)"'
                                   r'[^>]*position="(\d+)"', t)]


def coletar_ocde(referencia: str, chave: str = "all", inicio: str | None = None,
                 ultimas: int | None = None) -> list[dict]:
    """Consulta qualquer dataflow. chave: dimensões separadas por ".", códigos por "+", vazio = todos,
    sem o tempo. inicio: startPeriod ("2015-01", "2015-Q1"); ultimas: lastNObservations.

    Devolve as linhas do CSV, um dicionário por observação (dimensões, OBS_VALUE e atributos).
    """
    p = [("dimensionAtObservation", "AllDimensions")]
    p += [("startPeriod", inicio)] if inicio else []
    p += [("lastNObservations", ultimas)] if ultimas else []
    return list(csv.DictReader(io.StringIO(_get(f"data/{referencia}/{chave}", CSV, tuple(p)))))


def precos(inicio: str = "2015-01") -> list[dict]:
    """Índices de preços ao consumidor mensais, sem ajuste sazonal, dos países de PAISES.

    Índice cheio: DF_G20_PRICES. Sem alimentos e energia, alimentos e energia: DF_PRICES_ALL (COICOP
    1999) e DF_PRICES_C2018_ALL (COICOP 2018); no mesmo mês, prevalece a COICOP 2018. Área do euro: só
    HICP; demais: CPI nacional. O núcleo da área do euro é o código _TXNRG_01_02 (pelo código, sem
    energia e sem as divisões 01 e 02), gravado como _TXCP01_NRG: não é idêntico ao dos outros.

    Devolve [{pais, nome, indicador, descricao, mes, interanual, mensal, indice, coicop, metodologia,
    situacao, fonte}].
    """
    grupos = "+".join([*list(INDICES)[1:], NUCLEO_HICP])
    v: dict = {}
    for ref, cod, coicop in ((CPI_G20, "_T", ""), (CPI_1999, grupos, "1999"),
                             (CPI_2018, grupos, "2018")):
        # REF_AREA.FREQ.METHODOLOGY.MEASURE.UNIT_MEASURE.EXPENDITURE.ADJUSTMENT.TRANSFORMATION
        for x in coletar_ocde(ref, f"{'+'.join(PAISES)}.M..CPI..{cod}.N.", inicio):
            metodo = "HICP" if x["REF_AREA"] == "EA" else "N"
            if x["TRANSFORMATION"] not in TRANSF or x["METHODOLOGY"] != metodo or not x["OBS_VALUE"]:
                continue
            e = x["EXPENDITURE"]
            if x["REF_AREA"] == "EA" and e in (NUCLEO_HICP, "_TXCP01_NRG"):
                if e != NUCLEO_HICP:
                    continue
                e = "_TXCP01_NRG"
            elif e == NUCLEO_HICP:
                continue
            k = (x["REF_AREA"], e, x["TIME_PERIOD"].replace("-", ""), coicop)
            d = v.setdefault(k, {"metodologia": metodo, "ref": ref})
            campo = TRANSF[x["TRANSFORMATION"]]
            if campo in d:
                raise RuntimeError(f"observação repetida: {k} {campo}")
            d[campo], d["situacao"] = float(x["OBS_VALUE"]), x["OBS_STATUS"]
    return [{"pais": p, "nome": PAISES[p], "indicador": e, "descricao": INDICES[e], "mes": m,
             "interanual": d.get("interanual"), "mensal": d.get("mensal"), "indice": d.get("indice"),
             "coicop": c, "metodologia": d["metodologia"], "situacao": d["situacao"],
             "fonte": f"OCDE, API SDMX, {d['ref'].split('@')[1].split(',')[0]}"}
            for (p, e, m, c), d in sorted(v.items())
            if not (c == "1999" and (p, e, m, "2018") in v)]


def precos_ultimo() -> list[dict]:
    """Último mês de cada país e índice, todas as combinações (mes None onde a OCDE não publica).

    parada = True quando o último mês fica mais de MESES_PARADA meses atrás do índice cheio do país.
    Devolve [{pais, nome, indicador, descricao, mes, interanual, mensal, desde, parada, coicop, fonte}].
    """
    r, saida = precos(), []
    n_mes = lambda m: int(m[:4]) * 12 + int(m[4:])  # noqa: E731
    for p, n in PAISES.items():
        for e, d in INDICES.items():
            s = [x for x in r if x["pais"] == p and x["indicador"] == e
                 and x["interanual"] is not None]
            u = max(s, key=lambda x: x["mes"]) if s else {}
            saida.append({"pais": p, "nome": n, "indicador": e, "descricao": d,
                          "desde": min((x["mes"] for x in s), default=None),
                          "parada": bool(u) and n_mes(max(
                              x["mes"] for x in r if x["pais"] == p and x["indicador"] == "_T"
                              and x["interanual"] is not None)) - n_mes(u["mes"]) > MESES_PARADA,
                          **{k: u.get(k) for k in ("mes", "interanual", "mensal", "coicop", "fonte")}})
    return saida


if __name__ == "__main__":
    from pathlib import Path

    f = lambda v: "—" if v is None else f"{v:.2f}".replace(".", ",").replace("-", "−")  # noqa: E731
    mm = lambda m: f"{m[4:]}/{m[:4]}"  # noqa: E731
    out = ["| País | Índice | Último mês | Interanual (%) | No mês (%) | COICOP |",
           "|---|---|---|---:|---:|---|"]
    for u in precos_ultimo():
        if u["mes"] is None:
            out.append(f"| {u['nome']} | {u['descricao']} | não publicado | — | — | — |")
        else:
            out.append(f"| {u['nome']} | {u['descricao']} | {mm(u['mes'])}"
                       + (" (série parada)" if u["parada"] else "")
                       + f" | {f(u['interanual'])} | {f(u['mensal'])} | {u['coicop'] or '—'} |")
    pasta = Path(__file__).resolve().parent / "tabelas"
    pasta.mkdir(exist_ok=True)
    (pasta / "precos-ocde.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
