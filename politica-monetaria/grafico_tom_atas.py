"""Gráfico: saldo de tom de cada ata do Copom (barras) e a Selic decidida em cada reunião (linha,
eixo da direita). Lê tom_atas.json; avisa no gráfico que a classificação é do agente.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter, MultipleLocator  # noqa: E402

from estilo import (AMBAR, CIANO, CINZA, MESES, NAVY, _figura, _moldura, _salvar, fmt)  # noqa: E402


def _rotulo(a: dict) -> str:
    _, m, _ = a["data"].split("-")
    return f"{a['reuniao']}ª\n{MESES[int(m) - 1]}/{a['data'][2:4]}"


def grafico(atas: list[dict], arquivo: Path) -> Path:
    fig, (ax,) = _figura()
    xs = list(range(len(atas)))
    saldos = [a["saldo"] for a in atas]
    ax.bar(xs, saldos, width=0.6, color=[NAVY if s > 0 else CIANO for s in saldos], zorder=3)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    for x, s in zip(xs, saldos):
        ax.annotate(f"{s:+d}".replace("-", "−"), (x, s), xytext=(0, 4 if s >= 0 else -4),
                    textcoords="offset points", ha="center", va="bottom" if s >= 0 else "top",
                    fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xticks(xs)
    ax.set_xticklabels([_rotulo(a) for a in atas], fontsize=8.5)
    ax.set_ylabel("saldo de tom (parágrafos)", color=CINZA, fontsize=9)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:+.0f}".replace("-", "−")))
    ax.yaxis.set_major_locator(MultipleLocator(2))
    lim = max(abs(s) for s in saldos) + 2
    ax.set_ylim(-lim, lim)
    bx = ax.twinx()
    ys = [a["selic_decidida"] for a in atas]
    bx.step(xs, ys, where="mid", color=AMBAR, linewidth=2.2, zorder=4)
    bx.scatter(xs, ys, color=AMBAR, s=22, zorder=5)
    for x, y, a in zip(xs, ys, atas):
        acima = a["saldo"] <= 0                      # barra positiva: rótulo vai para baixo
        bx.annotate(fmt(y, 2), (x, y), xytext=(0, 7 if acima else -9), textcoords="offset points",
                    ha="center", va="bottom" if acima else "top",
                    fontsize=8.5, color=CINZA, zorder=6,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    bx.set_ylim(min(ys) - 1.5, max(ys) + 0.6)
    bx.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, 2)))
    bx.tick_params(colors=CINZA, labelsize=9)
    for lado in ("top",):
        bx.spines[lado].set_visible(False)
    bx.spines["right"].set_color(CINZA)
    bx.set_ylabel("Selic decidida (% a.a.)", color=CINZA, fontsize=9)
    alcas = [Patch(color=NAVY, label="Saldo preocupado com a inflação"),
             Patch(color=CIANO, label="Saldo tranquilo"),
             Line2D([], [], color=AMBAR, linewidth=2.2, marker="o", markersize=4,
                    label="Selic decidida (eixo da direita)")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, "Atas tranquilas antes dos cortes, preocupadas em junho e na pausa de novembro",
             "Saldo de tom por ata: parágrafos preocupados (+1) menos tranquilos (−1), sem a "
             "votação · classificação feita pelo agente (Claude), critério no anexo",
             "Banco Central, site, atas do Copom (atas_detalhes); classificação do agente",
             legenda=True)
    fig.subplots_adjust(right=0.92, bottom=0.17)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    atas = json.loads((RAIZ / "tom_atas.json").read_text(encoding="utf-8"))
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(atas, pasta / f"tom-atas-{atas[0]['reuniao']}-{atas[-1]['reuniao']}.png"))
