"""Gráfico: Selic meta e Selic efetiva (anualizada por 252 dias úteis) desde 2000, com um traço
em cada reunião do Copom e a bolinha com o último valor; painel de baixo com a diferença
efetiva − meta, que na escala de cima não se vê.

Usa selic e reunioes_copom (pm_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import pm_tools as p  # noqa: E402
from estilo import (ALTURA_PX, AMBAR, CIANO, CINZA, DPI, FUNDO, GRADE, LARGURA_PX,  # noqa: E402
                    MESES, NAVY, _moldura, _salvar, fmt)


def _d(s: str) -> date:
    return date.fromisoformat(s)


def _data_br(s: str) -> str:
    a, m, d = s.split("-")
    return f"{int(d)}/{MESES[int(m) - 1]}/{a}"


def grafico(regs: list[dict], reunioes: list[dict], arquivo: Path) -> Path:
    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"]})
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(LARGURA_PX / DPI, ALTURA_PX * 1.25 / DPI), dpi=DPI,
                                 sharex=True, gridspec_kw={"height_ratios": [3, 1.1], "hspace": 0.12})
    fig.patch.set_facecolor(FUNDO)
    xs = [_d(r["data"]) for r in regs]
    for a in (ax, bx):
        a.set_facecolor(FUNDO)
        for lado in ("top", "right"):
            a.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            a.spines[lado].set_color(CINZA)
        a.tick_params(colors=CINZA, labelsize=9)
        a.grid(axis="y", color=GRADE, linewidth=0.8)
        a.set_axisbelow(True)
    # reuniões do Copom: traço curto na base do painel de cima
    for r in reunioes:
        ax.axvline(_d(r["data"]), ymin=0, ymax=0.035, color=CINZA, linewidth=0.7)
    ax.step(xs, [r["meta"] for r in regs], where="post", color=CINZA, linestyle="--",
            linewidth=1.4, label="Selic meta (432)")
    ax.plot(xs, [r["efetiva"] for r in regs], color=NAVY, linewidth=1.8,
            label="Selic efetiva, anualizada por 252 dias úteis (11)")
    ax.plot([], [], color=CINZA, marker="|", linestyle="none", markersize=8,
            label=f"Reunião do Copom ({len(reunioes)})")
    u = regs[-1]
    ax.scatter([xs[-1]], [u["efetiva"]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(f"efetiva {fmt(u['efetiva'], 2)}", (xs[-1], u["efetiva"]), xytext=(8, -8),
                textcoords="offset points", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.annotate(f"meta {fmt(u['meta'], 2)}", (xs[-1], u["meta"]), xytext=(8, 8),
                textcoords="offset points", fontsize=9.5, color=CINZA)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    ax.set_ylim(0, None)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    # diferença
    bx.axhline(0, color=CINZA, linewidth=0.8)
    bx.plot(xs, [r["diferenca"] for r in regs], color=CIANO, linewidth=1.0)
    bx.scatter([xs[-1]], [u["diferenca"]], color=AMBAR, s=30, zorder=6, edgecolor="none")
    bx.annotate(fmt(u["diferenca"], 2), (xs[-1], u["diferenca"]), xytext=(8, 0),
                textcoords="offset points", va="center", fontsize=9.5, fontweight="bold",
                color=CIANO)
    bx.set_ylim(-0.4, 0.2)
    bx.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, 2)))
    bx.set_ylabel("efetiva − meta (p.p.)", color=CINZA, fontsize=8.5)
    baixo = [r for r in regs if r["diferenca"] < -0.4]
    if baixo:
        pior = min(baixo, key=lambda r: r["diferenca"])
        bx.annotate(f"até {fmt(pior['diferenca'], 2)} em {_data_br(pior['data'])} (fora da escala)",
                    (_d(pior["data"]), -0.4), xytext=(6, 6), textcoords="offset points",
                    fontsize=8, color=CINZA)
    bx.xaxis.set_major_locator(mdates.YearLocator(2))
    bx.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    bx.set_xlim(xs[0], date(xs[-1].year + 2, 3, 31))
    _moldura(fig, f"Selic efetiva fica {fmt(abs(u['diferenca']), 2)} p.p. abaixo da meta",
             f"Taxa Selic, % ao ano, dias úteis de {_data_br(regs[0]['data'])} a "
             f"{_data_br(u['data'])} · no painel de baixo, a diferença em p.p.",
             "Banco Central, SGS, séries 432, 11 e 1178; site do BCB, atas do Copom",
             legenda=True)
    fig.subplots_adjust(top=0.78, bottom=0.1)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = p.selic("2000-01-01")
    reunioes = p.reunioes_copom("2000-01-01")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, reunioes, pasta / f"selic-meta-efetiva-{regs[-1]['data']}.png"))
