"""Coleta do SGS do Banco Central: a versão única de _sgs, _sgs_diaria e coletar_sgs dos blocos.

Regras de sempre: dataInicial e dataFinal em toda consulta, janelas de até dez anos, até cinco tentativas
e valores não numéricos descartados. As séries ficam guardadas na sessão (a mesma consulta não vai à API
duas vezes).
"""

from __future__ import annotations

import html
import re
from calendar import monthrange
from datetime import date
from functools import lru_cache

from comum import datas, rede

ROTA = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"
ROTA_METADADOS = "https://www3.bcb.gov.br/wssgs/services/FachadaWSSGS"
ANOS_JANELA = 10


def _janelas(inicio: str, fim: str):
    """Janelas [ini, fim] de até ANOS_JANELA anos entre datas AAAA-MM-DD."""
    a = int(inicio[:4])
    while a <= int(fim[:4]):
        b = min(a + ANOS_JANELA - 1, int(fim[:4]))
        yield (inicio if a == int(inicio[:4]) else f"{a}-01-01",
               fim if b == int(fim[:4]) else f"{b}-12-31")
        a = b + 1


@lru_cache(maxsize=None)
def _coletar(codigo: int, inicio: str, fim: str) -> tuple:
    saida = {}
    for ini, fi in _janelas(inicio, fim):
        try:
            dados = rede.json_(ROTA.format(codigo=codigo), {
                "formato": "json", "dataInicial": datas.ddmmaaaa(ini), "dataFinal": datas.ddmmaaaa(fi)})
        except rede.NaoEncontrado:  # o SGS responde 404 a uma janela sem nenhum dado
            continue
        for d in dados:
            try:
                saida[datas.iso(d["data"])] = float(d["valor"])
            except (TypeError, ValueError):
                continue
    if not saida:
        raise RuntimeError(f"SGS {codigo}: nenhum dado entre {inicio} e {fim}")
    return tuple(sorted(saida.items()))


def serie_diaria(codigo: int, inicio: str, fim: str | None = None) -> dict[str, float]:
    """Série do SGS por data: {AAAA-MM-DD: valor}, de `inicio` a `fim` (padrão: hoje)."""
    return dict(_coletar(codigo, inicio, fim or date.today().isoformat()))


def serie_mensal(codigo: int, inicio: str, fim: str | None = None) -> dict[str, float]:
    """Série mensal do SGS: {AAAAMM: valor}, de `inicio` a `fim` (meses AAAAMM; padrão: mês corrente).

    Para séries mensais, que o SGS data no dia 1. Em séries diárias, use serie_diaria e agregue.
    """
    fim = fim or datas.mes_corrente()
    ultimo = monthrange(int(fim[:4]), int(fim[4:]))[1]
    d = _coletar(codigo, f"{inicio[:4]}-{inicio[4:]}-01", f"{fim[:4]}-{fim[4:]}-{ultimo}")
    return {k[:4] + k[5:7]: v for k, v in d}


@lru_cache(maxsize=None)
def metadados(codigo: int) -> dict:
    """Nome, unidade, periodicidade e último valor da série, pelo webservice antigo do SGS (a API nova
    não tem rota de metadados). Devolve {codigo, nome, unidade, periodicidade, valor, data}."""
    t = html.unescape(html.unescape(rede.texto(ROTA_METADADOS, {
        "method": "getUltimoValorXML", "codigoSerie": codigo}, encoding="utf-8")))
    campo = lambda k: (m.group(1).strip() if (m := re.search(f"<{k}>(.*?)</{k}>", t, re.S)) else None)  # noqa: E731
    return {"codigo": codigo, "nome": campo("NOME"), "unidade": campo("UNIDADE"),
            "periodicidade": campo("PERIODICIDADE"), "valor": campo("VALOR"),
            "data": f"{campo('ANO')}-{int(campo('MES') or 0):02d}-{int(campo('DIA') or 0):02d}"}


def coletar_sgs(codigo: int, inicio: str):
    """Compatível com o coletar_sgs da aula (secao-1): tabela pandas com as colunas data e valor.

    Parâmetros: codigo da série (ex.: 433, IPCA mensal) e inicio no formato "dd/mm/aaaa".
    """
    import pandas as pd
    s = serie_diaria(codigo, datas.iso(inicio))
    return pd.DataFrame({"data": pd.to_datetime(list(s)), "valor": list(s.values())})
