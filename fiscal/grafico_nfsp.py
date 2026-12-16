"""Gráfico: primário e nominal do setor público consolidado, com os juros como a área entre eles.

Usa nfsp_pib (fiscal_tools.py) e o estilo da skill graficos-conjuntura. Superávit positivo:
o nominal é o primário menos os juros, e a área entre as duas linhas é a conta de juros.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "fiscal"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.patches import Patch  # noqa: E402

import fiscal_tools as f  # noqa: E402
from estilo import (CIANO, CINZA, GRADE, NAVY, _anotar_ultimo, _figura, _moldura,  # noqa: E402
                    _rotulos_x, _salvar, fmt, periodo)

if __name__ == "__main__":
    regs = f.nfsp_pib("200201")
    u = regs[-1]
    xs = list(range(len(regs)))
    prim = [r["primario"] for r in regs]
    nom = [r["nominal"] for r in regs]
    fig, (ax,) = _figura()
    ax.fill_between(xs, nom, prim, color=GRADE, alpha=0.9, linewidth=0, label="Juros nominais (a área)")
    ax.plot(xs, prim, color=CIANO, linewidth=2.0, label="Resultado primário")
    ax.plot(xs, nom, color=NAVY, linewidth=2.2, label="Resultado nominal")
    ax.axhline(0, color=CINZA, linewidth=0.8)
    _anotar_ultimo(ax, xs[-1], prim[-1], deslocamento=(6, 6)); ax.texts[-1].set_color(CIANO)
    _anotar_ultimo(ax, xs[-1], nom[-1], deslocamento=(6, -4))
    meio = (prim[-1] + nom[-1]) / 2
    ax.annotate(f"juros\n{fmt(u['juros'])}", (xs[-1], meio), xytext=(8, 0), textcoords="offset points",
                ha="left", va="center", fontsize=9, color=CINZA)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-0.5, len(xs) + 9)
    alcas = [ax.lines[0], ax.lines[1], Patch(facecolor=GRADE, label="Juros nominais (a área entre as linhas)")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    parte = round(u["juros"] / -u["nominal"] * 100)
    _moldura(fig, f"Juros respondem por {parte}% do déficit nominal de {fmt(-u['nominal'])}% do PIB",
             "Setor público consolidado, acumulado em 12 meses, superávit positivo · em % do PIB",
             "Banco Central, SGS, séries 5727, 5760 e 5793 (sinal invertido)", legenda=True)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(_salvar(fig, str(SAIDA / "graficos" / f"nfsp-{u['mes']}.png")))
