"""Gráfico: IPCA em 12 meses contra a meta de inflação e o intervalo de tolerância, desde 2006.

Usa ipca_meta (inflacao_tools.py) e o estilo da skill graficos-conjuntura. Meta tracejada,
intervalo sombreado em degraus (muda a cada ano), meses fora do intervalo em vermelho, bolinha e
último valor na ponta.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import inflacao_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)

VERMELHO = "#c0392b"  # só para os meses fora do intervalo, a pedido


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    # degraus: cada mês ocupa [x-0,5, x+0,5]
    bordas = [x + d for x in xs for d in (-0.5, 0.5)]
    dup = lambda campo: [r[campo] for r in regs for _ in (0, 1)]  # noqa: E731
    ax.fill_between(bordas, dup("piso"), dup("teto"), color=GRADE, alpha=0.8, linewidth=0)
    ax.plot(bordas, dup("meta"), color=CINZA, linestyle="--", linewidth=1.3)
    ax.plot(xs, [r["ipca_12m"] for r in regs], color=NAVY, linewidth=2.0)
    fora = [(x, r["ipca_12m"]) for x, r in zip(xs, regs) if r["fora"]]
    ax.scatter(*zip(*fora), color=VERMELHO, s=14, zorder=5, edgecolor="none")
    u = regs[-1]
    ax.scatter([xs[-1]], [u["ipca_12m"]], color=AMBAR, s=46, zorder=6, edgecolor=NAVY,
               linewidth=0.8)
    ax.annotate(fmt(u["ipca_12m"], 2), (xs[-1], u["ipca_12m"]), xytext=(7, 11),
                textcoords="offset points", ha="left", va="center", fontsize=10.5,
                fontweight="bold", color=NAVY)
    ax.annotate(f"teto {fmt(u['teto'])}", (xs[-1] + 0.5, u["teto"]), xytext=(7, -5),
                textcoords="offset points", ha="left", va="center", fontsize=8.5, color=CINZA)
    ax.annotate(f"meta {fmt(u['meta'])}", (xs[-1] + 0.5, u["meta"]), xytext=(7, 0),
                textcoords="offset points", ha="left", va="center", fontsize=8.5, color=CINZA)
    ax.annotate(f"piso {fmt(u['piso'])}", (xs[-1] + 0.5, u["piso"]), xytext=(7, 0),
                textcoords="offset points", ha="left", va="center", fontsize=8.5, color=CINZA)
    # início da meta contínua
    i25 = next(i for i, r in enumerate(regs) if r["mes"] == "202501")
    ax.axvline(i25 - 0.5, color=CINZA, linewidth=0.8, linestyle=":")
    ax.annotate("meta contínua", (i25 - 0.5, ax.get_ylim()[1]), xytext=(-4, -4),
                textcoords="offset points", ha="right", va="top", fontsize=8.5, color=CINZA)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 14)
    alcas = [Line2D([], [], color=NAVY, linewidth=2, label="IPCA em 12 meses"),
             Line2D([], [], color=CINZA, linestyle="--", label="Meta"),
             Patch(facecolor=GRADE, label="Intervalo de tolerância"),
             Line2D([], [], marker="o", linestyle="none", color=VERMELHO, markersize=5,
                    label="Mês fora do intervalo")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    seg = u["seguidos_fora"]
    titulo = (f"IPCA acima do teto da meta há {seg} meses seguidos" if u["fora"] == "acima" and seg > 1
              else "IPCA acima do teto da meta" if u["fora"] == "acima"
              else "IPCA abaixo do piso da meta" if u["fora"] else "IPCA dentro do intervalo da meta")
    _moldura(fig, titulo,
             f"Variação acumulada em 12 meses e meta do ano, jan/2006 a {periodo(u)} · em % "
             "· tolerância de 2 p.p. até 2016 e de 1,5 p.p. desde 2017",
             "Banco Central, SGS, séries 13522 e 13521", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = t.ipca_meta("200601")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, pasta / f"ipca-meta-{regs[-1]['mes']}.png"))
