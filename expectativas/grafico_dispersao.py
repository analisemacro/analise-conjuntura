"""Gráfico: IPCA esperado para o ano seguinte (média mensal da mediana do Focus) com a faixa de
um desvio-padrão e a faixa do mínimo ao máximo, desde 2015, e a bolinha no último valor.
Usa dispersao_mensal (expectativas_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import expectativas_tools as e  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    med = [r["mediana"] for r in regs]
    fig, (ax,) = _figura()
    ax.fill_between(xs, [r["minimo"] for r in regs], [r["maximo"] for r in regs], color=GRADE,
                    alpha=0.9, linewidth=0)
    ax.fill_between(xs, [m - r["desvio"] for m, r in zip(med, regs)],
                    [m + r["desvio"] for m, r in zip(med, regs)], color=CIANO, alpha=0.35,
                    linewidth=0)
    ax.plot(xs, med, color=NAVY, linewidth=2.2)
    u = regs[-1]
    ax.scatter([xs[-1]], [u["mediana"]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(f"{fmt(u['mediana'], 2)} ± {fmt(u['desvio'], 2)}", (xs[-1], u["mediana"]),
                xytext=(7, 0), textcoords="offset points", va="center", fontsize=9.5,
                fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 14)
    media_dp = sum(r["desvio"] for r in regs) / len(regs)
    alcas = [Line2D([], [], color=NAVY, linewidth=2.2, label="Mediana"),
             Patch(color=CIANO, alpha=0.35, label="Mediana ± 1 desvio-padrão"),
             Patch(color=GRADE, label="Do mínimo ao máximo")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, f"Desvio-padrão das projeções para {u['ano_referencia']} sobe a "
                  f"{fmt(u['desvio'], 2)} ponto, acima da média de {fmt(media_dp, 2)}",
             f"IPCA esperado para o ano seguinte ao da data de cálculo, média mensal, "
             f"{periodo(regs[0])} a {periodo(u)} · em %",
             "Banco Central, Focus (Olinda), ExpectativasMercadoAnuais, baseCalculo 0",
             legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = e.dispersao_mensal("IPCA", 1, 2015)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(grafico(regs, SAIDA / "graficos" / f"dispersao-ipca-t1-{regs[-1]['mes']}.png"))
