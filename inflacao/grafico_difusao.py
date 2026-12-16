"""Gráfico: difusão do IPCA no mês e média de 12 meses desde 2010, com a média do período.

Usa difusao (inflacao_tools.py) e o estilo da skill graficos-conjuntura. A difusão é um nível
(% dos subitens com alta no mês): não se acumula e não se compara em nível com os núcleos.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import inflacao_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)
from grafico_indices import _espalhar  # noqa: E402


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    media = sum(r["difusao"] for r in regs) / len(regs)
    fig, (ax,) = _figura()
    ax.plot(xs, [r["difusao"] for r in regs], color=CIANO, linewidth=1.2, label="Difusão no mês")
    ax.plot(xs, [r["media_12m"] for r in regs], color=NAVY, linewidth=2.4,
            label="Média de 12 meses")
    ax.axhline(media, color=CINZA, linestyle="--", linewidth=1.3,
               label=f"Média de {periodo(regs[0])} a {periodo(regs[-1])}")
    u = regs[-1]
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 40)
    fig.canvas.draw()
    pontas = [(u["difusao"], CIANO, "No mês"), (u["media_12m"], NAVY, "Média 12m"),
              (media, CINZA, "Média do período")]
    for (y, cor, nome), dy in zip(pontas, _espalhar(ax, [p[0] for p in pontas])):
        if nome != "Média do período":
            ax.scatter([xs[-1]], [y], color=AMBAR, s=30, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y)}", (xs[-1], y), xytext=(8, dy), textcoords="offset points",
                    ha="left", va="center", fontsize=8.5, fontweight="bold", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=CINZA, handlelength=2.4)
    acima = u["media_12m"] > media
    _moldura(fig, f"Difusão de {periodo(u)} em {fmt(u['difusao'])}%; média de 12 meses "
                  f"{'acima' if acima else 'abaixo'} da média desde 2010",
             f"Difusão do IPCA: % dos subitens com alta no mês, sem pesos, {periodo(regs[0])} a "
             f"{periodo(u)} · nível, não se acumula",
             "Banco Central, SGS, série 21379", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = [r for r in t.difusao("200901") if r["mes"] >= "201001"]
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, pasta / f"difusao-{regs[-1]['mes']}.png"))
