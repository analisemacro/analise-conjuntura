"""Coleta do IBGE: SIDRA pela API v3 (servicodados) e pela apisidra. Versão única de _sidra, das
coletas de cada tool do IBGE e do _baixar com gzip.

A API v3 devolve, para cada variável, os resultados por combinação de categorias; agregados() entrega
essa resposta crua, e serie() o caso simples de uma variável sem classificação. O tratamento das
classificações (setores, grupos, atividades) continua na tool de cada bloco.
"""

from __future__ import annotations

from functools import lru_cache

from comum import rede

V3 = "https://servicodados.ibge.gov.br/api/v3/agregados"
APISIDRA = "https://apisidra.ibge.gov.br/values"
SEM_VALOR = ("...", "-", "X", "", "..")


@lru_cache(maxsize=None)
def metadados(tabela: int) -> dict:
    """Metadados da tabela: nome, periodicidade, variáveis e classificações."""
    return rede.json_(f"{V3}/{tabela}/metadados")


@lru_cache(maxsize=None)
def _agregados(tabela: int, periodos: str, variaveis: str, localidades: str,
               classificacao: str | None) -> tuple:
    p = {"localidades": localidades}
    if classificacao:
        p["classificacao"] = classificacao
    return tuple(rede.json_(f"{V3}/{tabela}/periodos/{periodos}/variaveis/{variaveis}", p))


def agregados(tabela: int, periodos: str, variaveis: str | int, localidades: str = "N1[all]",
              classificacao: str | None = None) -> list:
    """Resposta crua da API v3 (lista de variáveis com resultados e séries).

    periodos: "202001-202610", "202609|202610" ou "all"; variaveis: "63" ou "63|66";
    classificacao: por exemplo "315[all]" ou "544[129314,56689]".
    """
    return list(_agregados(tabela, periodos, str(variaveis), localidades, classificacao))


def valor(v) -> float | None:
    """Valor do SIDRA como número; None para os marcadores de dado ausente."""
    return None if v in SEM_VALOR else float(v)


def serie(tabela: int, variavel: int, inicio: str, fim: str, localidades: str = "N1[all]") -> dict:
    """Série de uma variável sem classificação: {período: valor}, sem os períodos sem dado."""
    s = agregados(tabela, f"{inicio}-{fim}", variavel, localidades)[0]["resultados"][0]["series"][0]["serie"]
    return {p: valor(v) for p, v in sorted(s.items()) if valor(v) is not None}


@lru_cache(maxsize=None)
def _apisidra(caminho: str) -> tuple:
    return tuple(rede.json_(f"{APISIDRA}/{caminho.strip('/')}"))


def apisidra(caminho: str) -> list[dict]:
    """Consulta a apisidra (ex.: "t/2072/n1/all/v/all/p/all"). A primeira linha da resposta, com os
    nomes das colunas, fica de fora."""
    return list(_apisidra(caminho))[1:]
