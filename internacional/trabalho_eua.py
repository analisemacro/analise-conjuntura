"""Mercado de trabalho dos Estados Unidos: emprego não agrícola (payroll) e taxa de desemprego (BLS).

Códigos em anexos/anexo-fontes-internacional.md. Todas as funções devolvem listas de dicionários com o campo
"fonte"; meses no formato AAAAMM. As duas séries têm ajuste sazonal (informação do pedido).
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache

from eua_tools import ROTA_BLS, _pedir

EMPREGO, DESEMPREGO = "CES0000000001", "LNS14000000"
FONTE = "BLS, API v1, CES0000000001 e LNS14000000"


@lru_cache(maxsize=None)
def _coletar(inicio: int) -> dict:
    """{código: {AAAAMM: (valor ou None, notas)}} do BLS, de `inicio` ao ano corrente."""
    fim, saida = date.today().year, {}
    for a in range(inicio, fim + 1, 10):
        j = _pedir("POST", ROTA_BLS, json={"seriesid": [EMPREGO, DESEMPREGO], "startyear": str(a),
                                           "endyear": str(min(a + 9, fim))})
        if j["status"] != "REQUEST_SUCCEEDED":
            raise RuntimeError(f"BLS: {j['status']} {j.get('message')}")
        for s in j["Results"]["series"]:
            for x in s["data"]:
                if "M01" <= x["period"] <= "M12":
                    nota = "; ".join(n["text"] for n in x["footnotes"] if n.get("text"))
                    saida.setdefault(s["seriesID"], {})[x["year"] + x["period"][1:]] = (
                        None if x["value"] == "-" else float(x["value"]), nota)
    return saida


def _antes(m: str, n: int) -> str:
    t = int(m[:4]) * 12 + int(m[4:]) - 1 - n
    return f"{t // 12}{t % 12 + 1:02d}"


def mercado_trabalho(inicio: int = 2022) -> list[dict]:
    """Emprego, variação mensal, média de 3 meses e taxa de desemprego, desde janeiro de `inicio`.

    variacao = emprego − emprego do mês anterior, em milhares (None sem um dos dois); media_3m = média
    das três variações até o mês (None se faltar alguma). Todos os meses do intervalo aparecem, mesmo
    sem dado, até o último mês com alguma das séries.
    Devolve [{mes, emprego, variacao, media_3m, desemprego, nota_emprego, nota_desemprego, fonte}].
    """
    d = _coletar(inicio)
    e, u = d[EMPREGO], d[DESEMPREGO]
    fim = max([*e, *u])
    meses = [f"{inicio}01"]
    while meses[-1] < fim:
        meses.append(_antes(meses[-1], -1))
    val = lambda s, m: s.get(m, (None, ""))[0]  # noqa: E731
    var = {m: (val(e, m) - val(e, _antes(m, 1))
               if val(e, m) is not None and val(e, _antes(m, 1)) is not None else None) for m in meses}
    saida = []
    for m in meses:
        j = [var.get(_antes(m, k)) for k in range(3)]
        saida.append({"mes": m, "emprego": val(e, m), "variacao": var[m],
                      "media_3m": None if None in j else sum(j) / 3, "desemprego": val(u, m),
                      "nota_emprego": e.get(m, (None, ""))[1],
                      "nota_desemprego": u.get(m, (None, ""))[1], "fonte": FONTE})
    return saida


def meses_sem_dado() -> list[dict]:
    """Meses sem valor publicado no intervalo, por série: [{serie, codigo, mes, nota, fonte}]."""
    return [{"serie": n, "codigo": c, "mes": r["mes"], "nota": r[f"nota_{k}"] or "sem nota do BLS",
             "fonte": FONTE}
            for r in mercado_trabalho()
            for n, c, k in (("Emprego não agrícola", EMPREGO, "emprego"),
                            ("Taxa de desemprego", DESEMPREGO, "desemprego")) if r[k] is None]
