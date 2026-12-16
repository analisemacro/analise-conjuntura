"""Gráfico: resultado primário de cada grupo do setor público e o consolidado (tracejado).

Usa primario_grupos (fiscal_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "fiscal"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import fiscal_tools as f  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)

SERIES = [("governo_central", "Governo Central", NAVY, "-", 2.2),
          ("regionais", "Estados e municípios", CIANO, "-", 1.9),
          ("estatais", "Empresas estatais", CINZA, "-", 1.6),
          ("consolidado", "Setor público consolidado", CINZA, "--", 1.6)]

if __name__ == "__main__":
    regs = f.primario_grupos("200201")
    u = regs[-1]
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for campo, nome, cor, estilo, larg in SERIES:
        ys = [r[campo] for r in regs]
        ax.plot(xs, ys, color=cor, linestyle=estilo, linewidth=larg, label=nome)
        pontas.append((ys[-1], cor))
    # bolinha e último valor na ponta, rótulos espalhados na vertical
    for k, (y, cor) in enumerate(sorted(pontas, key=lambda p: p[0])):
        ax.scatter([xs[-1]], [y], color=AMBAR, s=30, zorder=6, edgecolor="none")
        ax.annotate(fmt(y), (xs[-1], y), xytext=(6, (k - 1.5) * 9), textcoords="offset points",
                    ha="left", va="center", fontsize=9.5, fontweight="bold", color=cor)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-0.5, len(xs) + 8)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    _moldura(fig, "O primário do setor público segue o do Governo Central",
             "Resultado primário acumulado em 12 meses, superávit positivo · em % do PIB",
             "Banco Central, SGS, séries 5783, 5786, 5789 e 5793 (sinal invertido)", legenda=True)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(_salvar(fig, str(SAIDA / "graficos" / f"primario-grupos-{u['mes']}.png")))
