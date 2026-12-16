"""Gráfico: juro real ex-ante, ex-post e tendência pelo filtro HP (λ = 14.400), mensal desde 2006.

Usa juro_real (pm_tools.py) e o estilo da skill graficos-conjuntura. Bolinha e último valor na
ponta de cada linha; o título diz se a política está contracionista (ex-ante acima da tendência)
ou expansionista, e quanto.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import pm_tools as p  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)
from comum.graficos import espalhar as _espalhar  # noqa: E402

SERIES = [("exante", "Ex-ante (Focus)", NAVY, "-", 2.3),
          ("expost", "Ex-post", CIANO, "-", 1.6),
          ("hp", "Tendência HP, λ = 14.400", CINZA, "--", 1.6)]


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for campo, nome, cor, estilo, larg in SERIES:
        pts = [(x, r[campo]) for x, r in zip(xs, regs) if r[campo] is not None]
        ax.plot(*zip(*pts), color=cor, linestyle=estilo, linewidth=larg, label=nome)
        pontas.append((pts[-1][0], pts[-1][1], cor, nome.split(" (")[0].split(",")[0]))
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 22)
    fig.canvas.draw()
    for (x, y, cor, nome), dy in zip(pontas, _espalhar(ax, [q[1] for q in pontas], 13)):
        ax.scatter([x], [y], color=AMBAR, s=30, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y, 2)}", (len(regs) - 1, y), xytext=(8, dy),
                    textcoords="offset points", ha="left", va="center", fontsize=8.5,
                    fontweight="bold", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=CINZA, handlelength=2.4)
    u = regs[-1]
    _moldura(fig, f"Juro real ex-ante de {fmt(u['exante'], 2)}% em {periodo(u)}, "
                  f"{fmt(abs(u['hiato']), 2)} p.p. {'acima' if u['hiato'] > 0 else 'abaixo'} "
                  f"da tendência HP",
             f"Juro real em % ao ano, média mensal, {periodo(regs[0])} a {periodo(u)} · ex-ante: "
             "Selic esperada nas 8 próximas reuniões descontada do IPCA esperado em 12 meses",
             "Banco Central, Focus (Olinda); SGS, séries 4390 e 13522", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = p.juro_real("200601")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, pasta / f"juro-real-{regs[-1]['mes']}.png"))
