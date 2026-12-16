"""Gráfico: despesa com pessoal do Executivo dos 27 entes contra os limites da LRF.

Usa pessoal_estados (fiscal_tools.py) e o estilo da skill graficos-conjuntura. Cada barra
tem a cor da faixa; os três limites de cada estado são traços sobre a barra, porque Bahia,
Goiás e Pará têm limites menores que os demais.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "fiscal"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import fiscal_tools as f  # noqa: E402
from estilo import CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _salvar, fmt  # noqa: E402

FAIXAS = {
    "abaixo_alerta": ("Abaixo do alerta", {"facecolor": GRADE, "edgecolor": CINZA, "linewidth": 0.6}),
    "alerta": ("Entre alerta e prudencial", {"facecolor": CIANO, "edgecolor": CIANO}),
    "prudencial": ("Entre prudencial e máximo", {"facecolor": NAVY, "edgecolor": NAVY}),
    "acima_maximo": ("Acima do máximo", {"facecolor": NAVY, "edgecolor": "white", "hatch": "xxxx",
                                         "linewidth": 0}),
}
LINHAS = {"maximo": ("Limite máximo", NAVY, "-"), "prudencial": ("Limite prudencial", CINZA, "--"),
          "alerta": ("Limite de alerta", CINZA, ":")}


def grafico(registros: list[dict], arquivo: Path) -> Path:
    regs = sorted(registros, key=lambda r: -r["publicado"])
    ano, q = regs[0]["ano"], regs[0]["quadrimestre"]
    fig, (ax,) = _figura()
    xs = range(len(regs))
    for x, r in zip(xs, regs):
        ax.bar(x, r["publicado"], width=0.72, **FAIXAS[r["faixa"]][1])
        for chave, (_, cor, estilo) in LINHAS.items():
            ax.hlines(r[chave], x - 0.45, x + 0.45, colors=cor, linestyles=estilo, linewidth=1.6, zorder=5)
        claro = r["faixa"] == "abaixo_alerta"
        ax.annotate(fmt(r["publicado"]), (x, r["publicado"]), xytext=(0, -4), textcoords="offset points",
                    ha="center", va="top", fontsize=7.5, fontweight="bold",
                    color=NAVY if claro else "white", zorder=6,
                    bbox=None if claro else {"boxstyle": "square,pad=0.15", "facecolor": NAVY,
                                             "edgecolor": "none"})
    ax.set_xticks(list(xs))
    ax.set_xticklabels([r["uf"] for r in regs], fontsize=8.5)
    ax.set_xlim(-0.6, len(regs) - 0.4)
    ax.set_ylim(0, max(r["publicado"] for r in regs) * 1.08)
    alcas = [Patch(label=nome, **estilo) for nome, estilo in FAIXAS.values()]
    alcas += [Line2D([], [], color=cor, linestyle=est, linewidth=1.6, label=nome)
              for nome, cor, est in LINHAS.values()]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=7, frameon=False,
              fontsize=8, labelcolor=CINZA, handlelength=1.6, columnspacing=1.0)
    acima = [r["uf"] for r in regs if r["faixa"] == "acima_maximo"]
    titulo = (f"{', '.join(acima[:-1])} e {acima[-1]} gastam com pessoal acima do limite da LRF"
              if len(acima) > 1 else f"{acima[0]} gasta com pessoal acima do limite da LRF"
              if acima else "Nenhum estado gasta com pessoal acima do limite da LRF")
    _moldura(fig, titulo,
             f"Despesa total com pessoal do Poder Executivo, {q}º quadrimestre de {ano} · "
             f"em % da receita corrente líquida ajustada",
             f"Tesouro Nacional, SICONFI, RGF Anexo 01", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    registros = f.pessoal_estados()
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    r0 = registros[0]
    print(grafico(registros, pasta / f"pessoal-estados-{r0['ano']}q{r0['quadrimestre']}.png"))
    for r in registros:
        print(f"{r['uf']}  publicado {r['publicado']:6.2f}  recalculado {r['recalculado']:6.2f}  "
              f"limites {r['alerta']}/{r['prudencial']}/{r['maximo']}  {r['faixa']}"
              + ("  (limites publicados como fração)" if r["limites_em_fracao"] else ""))
