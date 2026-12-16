"""Montagem de relatórios: dá acesso à skill relatorio-conjuntura e reúne os auxiliares repetidos nos
relatorio_*.py (rodar um script de gráfico e incluir um PNG pronto).

    from comum.relatorio import montar, rodar, pronto
    montar.analise(...); montar.gerar(...)
"""

from __future__ import annotations

import importlib
import runpy
import sys
from pathlib import Path

from comum import graficos  # noqa: F401  (o montar importa o estilo: o caminho da skill já fica pronto)
from comum.caminhos import SKILLS

if str(SKILLS / "relatorio-conjuntura") not in sys.path:
    sys.path.insert(0, str(SKILLS / "relatorio-conjuntura"))
montar = importlib.import_module("montar")


def rodar(script: str | Path) -> None:
    """Roda um script de gráfico como se fosse chamado pela linha de comando."""
    runpy.run_path(str(script), run_name="__main__")


def pronto(arquivo: str | Path, fonte: str, numeros=()) -> dict:
    """Item de graficos_prontos para montar.analise: PNG já desenhado, fonte e números anotados."""
    return {"arquivo": str(arquivo), "registros": [{"fonte": fonte}], "numeros": list(numeros)}
