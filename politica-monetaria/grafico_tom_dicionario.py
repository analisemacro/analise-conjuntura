"""Gráfico: índice de tom por dicionário (texto inteiro e só texto novo) nas atas em inglês,
comparado com a classificação manual, todos em (H − D)/(H + D), de −1 a +1.
Lê tom_dicionario.json e tom_atas.json.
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

from estilo import (AMBAR, CIANO, CINZA, GRADE, MESES, NAVY, _figura, _moldura, _salvar,  # noqa: E402
                    fmt)


def grafico(dic: dict, manual: list[dict], arquivo: Path) -> Path:
    atas = dic["atas"]
    man = {x["reuniao"]: x for x in manual}
    fig, (ax,) = _figura()
    xs = list(range(len(atas)))
    inteiro = [a["indice"] for a in atas]
    novo = [a["novo"]["indice"] for a in atas]
    mi = [(man[a["reuniao"]]["preocupados"] - man[a["reuniao"]]["tranquilos"])
          / max(1, man[a["reuniao"]]["preocupados"] + man[a["reuniao"]]["tranquilos"]) for a in atas]
    ax.bar([x - 0.19 for x in xs], inteiro, width=0.36, color=GRADE, edgecolor=NAVY,
           linewidth=0.8, zorder=3)
    ax.bar([x + 0.19 for x in xs], novo, width=0.36, color=NAVY, zorder=3)
    for x, v in zip(xs, novo):
        ax.annotate(fmt(v, 2), (x + 0.19, v), xytext=(0, 3 if v >= 0 else -3),
                    textcoords="offset points", ha="center", va="bottom" if v >= 0 else "top",
                    fontsize=8.5, fontweight="bold", color=NAVY)
    ax.plot(xs, mi, color=AMBAR, marker="D", markersize=6, linewidth=1.6, zorder=5)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{a['reuniao']}ª\n{MESES[int(man[a['reuniao']]['data'][5:7]) - 1]}/"
                        f"{man[a['reuniao']]['data'][2:4]}" for a in atas], fontsize=8.5)
    ax.set_ylim(-1, 1)
    ax.yaxis.set_major_locator(MultipleLocator(0.2))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, 1)))
    c = dic["comparacao_com_manual"]
    alcas = [Patch(facecolor=GRADE, edgecolor=NAVY, label="Dicionário, texto inteiro"),
             Patch(color=NAVY, label="Dicionário, só texto novo"),
             Line2D([], [], color=AMBAR, marker="D", label="Classificação manual do agente")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, "Dicionário e leitura manual marcam o mesmo pico em junho e a volta em novembro",
             "Tom das atas do Copom em inglês, (hawkish − dovish)/(hawkish + dovish) · "
             f"concordância por parágrafo com a leitura manual: {fmt(100 * c['concordancia'], 0)}%, "
             f"kappa {fmt(c['kappa'], 2)}",
             f"Banco Central, Copom minutes (PDF); {atas[0]['versao'].split(' ')[0]}, "
             "determinístico; leitura manual do agente (Claude)", legenda=True)
    fig.subplots_adjust(bottom=0.17)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    dic = json.loads((RAIZ / "tom_dicionario.json").read_text(encoding="utf-8"))
    manual = json.loads((RAIZ / "tom_atas.json").read_text(encoding="utf-8"))
    pasta = SAIDA / "graficos"
    print(grafico(dic, manual, pasta / "tom-dicionario-275-282.png"))
