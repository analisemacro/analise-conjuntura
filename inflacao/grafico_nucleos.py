"""Gráfico: IPCA, média dos cinco núcleos do RPM e faixa do menor ao maior, contra a meta.

Usa nucleos_12m (inflacao_tools.py) e o estilo da skill graficos-conjuntura. Meta em degraus
(tracejada) com o intervalo de tolerância sombreado; faixa dos núcleos em ciano claro.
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
from grafico_indices import _espalhar  # noqa: E402


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    bordas = [x + d for x in xs for d in (-0.5, 0.5)]
    dup = lambda c: [r[c] for r in regs for _ in (0, 1)]  # noqa: E731
    ax.fill_between(bordas, dup("piso"), dup("teto"), color=GRADE, alpha=0.6, linewidth=0)
    ax.plot(bordas, dup("meta"), color=CINZA, linestyle="--", linewidth=1.3)
    ax.fill_between(xs, [r["min5"] for r in regs], [r["max5"] for r in regs], color=CIANO,
                    alpha=0.25, linewidth=0)
    ax.plot(xs, [r["media5"] for r in regs], color=CIANO, linewidth=2.2)
    ax.plot(xs, [r["ipca"] for r in regs], color=NAVY, linewidth=2.2)
    u = regs[-1]
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 24)
    fig.canvas.draw()
    pontas = [(u["ipca"], NAVY, "IPCA", True), (u["media5"], CIANO, "Média dos núcleos", True),
              (u["max5"], CIANO, "maior", False), (u["min5"], CIANO, "menor", False),
              (u["meta"], CINZA, "meta", False)]
    for (y, cor, nome, ponto), dy in zip(pontas, _espalhar(ax, [p[0] for p in pontas])):
        if ponto:
            ax.scatter([xs[-1]], [y], color=AMBAR, s=30, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y, 2)}", (xs[-1] + 0.5, y), xytext=(8, dy),
                    textcoords="offset points", ha="left", va="center", fontsize=8.5,
                    fontweight="bold" if ponto else "normal", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    alcas = [Line2D([], [], color=NAVY, linewidth=2.2, label="IPCA"),
             Line2D([], [], color=CIANO, linewidth=2.2, label="Média dos 5 núcleos"),
             Patch(facecolor=CIANO, alpha=0.25, label="Do menor ao maior núcleo"),
             Line2D([], [], color=CINZA, linestyle="--", label="Meta"),
             Patch(facecolor=GRADE, label="Intervalo de tolerância")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=5, frameon=False,
              fontsize=9, labelcolor=CINZA)
    dentro = u["piso"] <= u["media5"] <= u["teto"]
    titulo = (f"Média dos núcleos em {fmt(u['media5'], 2)}%, "
              f"{'no teto do intervalo' if abs(u['media5'] - u['teto']) < 0.05 else 'dentro do intervalo' if dentro else 'acima do teto'}, "
              f"{fmt(u['media5'] - u['meta'], 2)} p.p. acima da meta" if u["media5"] > u["meta"]
              else f"Média dos núcleos em {fmt(u['media5'], 2)}%, abaixo da meta")
    _moldura(fig, titulo,
             f"Variação acumulada em 12 meses, {periodo(regs[0])} a {periodo(u)} · em % · "
             "núcleos do RPM: EX0, EX3, MS, DP e P55, compostos por nós",
             "Banco Central, SGS, séries 11427, 27839, 4466, 16122, 28750, 13522 e 13521",
             legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = t.nucleos_12m("201501")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, pasta / f"nucleos-{regs[-1]['mes']}.png"))
    for r in regs[-13::6] + regs[-1:]:
        print(r["mes"], {k: round(v, 2) for k, v in r.items() if isinstance(v, float)})
