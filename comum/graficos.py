"""Padrão dos gráficos: dá acesso ao estilo da skill graficos-conjuntura e reúne os complementos que
estavam copiados entre os grafico_*.py (rótulos na ponta sem sobreposição e cifrão escapado).

O padrão visual continua num lugar só, a skill (.claude/skills/graficos-conjuntura/estilo.py):

    from comum.graficos import estilo, espalhar, rotular_pontas
    estilo.grafico(...); estilo.NAVY; estilo.fmt(...)
"""

from __future__ import annotations

import importlib
import sys

from comum.caminhos import SKILLS

if str(SKILLS / "graficos-conjuntura") not in sys.path:
    sys.path.insert(0, str(SKILLS / "graficos-conjuntura"))
estilo = importlib.import_module("estilo")

GAP_PX = 14


def cifrao(texto: str) -> str:
    """Escapa o "$" para o matplotlib não ler como fórmula ("R$" → "R\\$")."""
    return texto.replace("$", r"\$")


def espalhar(ax, ys: list[float], gap_px: float = GAP_PX) -> list[float]:
    """Deslocamentos verticais (em pontos) para os rótulos dos valores ys ficarem a pelo menos gap_px
    um do outro, recentrados em torno dos valores reais. Chamar depois de fig.canvas.draw()."""
    tr = ax.transData
    px = [tr.transform((0, y))[1] for y in ys]
    ordem = sorted(range(len(ys)), key=lambda i: px[i])
    alvo = px[:]
    for a, b in zip(ordem, ordem[1:]):
        alvo[b] = max(alvo[b], alvo[a] + gap_px)
    excesso = (sum(alvo) - sum(px)) / len(px)
    escala = 72 / ax.figure.dpi
    return [(alvo[i] - excesso - px[i]) * escala for i in range(len(ys))]


def rotular_pontas(ax, pontas: list[tuple], x_rotulo: float | None = None, casas: int = 1,
                   gap_px: float = GAP_PX, tamanho: float = 8.5) -> None:
    """Bolinha âmbar e rótulo na ponta de cada série, sem sobreposição.

    pontas: [(x, y, cor, texto)]; texto None usa só o valor formatado. x_rotulo: x comum dos rótulos
    (padrão: o x de cada ponta).
    """
    ax.figure.canvas.draw()
    for (x, y, cor, txt), dy in zip(pontas, espalhar(ax, [p[1] for p in pontas], gap_px)):
        ax.scatter([x], [y], color=estilo.AMBAR, s=30, zorder=6, edgecolor="none")
        ax.annotate(txt or estilo.fmt(y, casas), (x if x_rotulo is None else x_rotulo, y),
                    xytext=(8, dy), textcoords="offset points", va="center", fontsize=tamanho,
                    fontweight="bold", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
