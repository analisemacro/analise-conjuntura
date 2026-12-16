"""Gráfico: diferença da mediana do Focus em quatro semanas para as classificações do IPCA, o
IGP-M e a taxa de desocupação, no ano corrente e no seguinte (barras horizontais agrupadas).
Usa comparar_indicadores (expectativas_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

import expectativas_tools as e  # noqa: E402
from estilo import CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _salvar, fmt  # noqa: E402

CURTO = {"IPCA Livres": "IPCA livres", "IPCA Administrados": "IPCA administrados",
         "IPCA Alimentação no domicílio": "IPCA alimentação no domicílio",
         "IPCA Bens industrializados": "IPCA bens industrializados",
         "IPCA Serviços": "IPCA serviços", "IGP-M": "IGP-M",
         "Taxa de desocupação": "Taxa de desocupação"}


from comum.datas import data_br as br  # noqa: E402


def grafico(regs: list[dict], arquivo: Path) -> Path:
    inds = list(dict.fromkeys(r["indicador"] for r in regs))[::-1]
    anos = sorted({r["ano"] for r in regs})
    v = {(r["indicador"], r["ano"]): r["diferenca"] for r in regs}
    fig, (ax,) = _figura()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    for k, (ano, cor) in enumerate(zip(anos, (CIANO, NAVY))):
        ys = [i + (k - 0.5) * 0.38 for i in range(len(inds))]
        vals = [v[(ind, ano)] for ind in inds]
        ax.barh(ys, vals, height=0.36, color=cor, zorder=3)
        for y, x in zip(ys, vals):
            ax.annotate(fmt(x, 2), (x, y), xytext=(4 if x >= 0 else -4, 0),
                        textcoords="offset points", ha="left" if x >= 0 else "right",
                        va="center", fontsize=8.5, fontweight="bold", color=cor)
    ax.axvline(0, color=CINZA, linewidth=0.8)
    ax.set_yticks(range(len(inds)))
    ax.set_yticklabels([CURTO[i] for i in inds], fontsize=9.5)
    ax.xaxis.set_major_locator(MultipleLocator(0.25))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: fmt(x, 2)))
    lo = min(v.values())
    hi = max(v.values())
    ax.set_xlim(lo - 0.25, hi + 0.3)
    ax.legend(handles=[Patch(color=c, label=f"Ano de referência {a}")
                       for a, c in zip(anos, (CIANO, NAVY))],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    _moldura(fig, "Mercado eleva todas as classificações do IPCA de 2027",
             f"Diferença da mediana do Focus entre os cálculos de {br(regs[0]['data_antes'])} e "
             f"{br(regs[0]['data_agora'])} · em p.p. · baseCalculo 0",
             "Banco Central, Focus, API de Expectativas (Olinda), ExpectativasMercadoAnuais",
             legenda=True)
    fig.subplots_adjust(left=0.22)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = e.comparar_indicadores(e.OUTROS)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(grafico(regs, SAIDA / "graficos" / f"outros-indicadores-{regs[0]['data_agora']}.png"))
