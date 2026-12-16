"""Gráfico e tabela: os seis índices de preços em 12 meses desde 2010.

Usa indices_12m e ultimo_mes (inflacao_tools.py) e o estilo da skill graficos-conjuntura.
Linhas cheias para os índices ao consumidor do IBGE, tracejadas para os da FGV e da Fipe;
cada série termina com a bolinha e o último valor, rótulos afastados para não se sobreporem.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import inflacao_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)

SERIES = [("ipca", NAVY, "-", 2.4), ("inpc", CIANO, "-", 1.6), ("ipca15", CINZA, "-", 1.4),
          ("igpm", NAVY, "--", 1.6), ("igpdi", CIANO, "--", 1.6), ("ipcfipe", CINZA, ":", 1.8)]
GAP_PX = 13  # distância mínima entre rótulos da ponta, em pixels


def _espalhar(ax, ys):
    return comum.graficos.espalhar(ax, ys, GAP_PX)


def grafico(regs: list[dict], arquivo: Path) -> Path:
    rotulos = [periodo(r) for r in regs]
    fig, (ax,) = _figura()
    pontas = []
    for k, cor, estilo, larg in SERIES:
        pts = [(i, r[k]) for i, r in enumerate(regs) if r[k] is not None]
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=cor, linestyle=estilo, linewidth=larg, label=t.NOMES[k])
        pontas.append((xs[-1], ys[-1], cor, t.NOMES[k], regs[xs[-1]]["mes"]))
    ax.axhline(0, color=CINZA, linewidth=0.8)
    _rotulos_x(ax, rotulos)
    ax.set_xlim(-1, len(regs) + 22)
    fig.canvas.draw()
    desl = _espalhar(ax, [p[1] for p in pontas])
    ultimo = regs[-1]["mes"]
    for (x, y, cor, nome, mes), dy in zip(pontas, desl):
        ax.scatter([x], [y], color=AMBAR, s=26, zorder=6, edgecolor="none")
        nota = "" if mes == ultimo else f" ({periodo({'mes': mes})})"
        ax.annotate(f"{nome} {fmt(y)}{nota}", (len(regs) - 1, y), xytext=(10, dy),
                    textcoords="offset points", ha="left", va="center", fontsize=8.5,
                    fontweight="bold", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    # pico do IGP-M: o maior descolamento da série
    i_pico = max(range(len(regs)), key=lambda i: regs[i]["igpm"] if regs[i]["igpm"] is not None else float("-inf"))
    ax.scatter([i_pico], [regs[i_pico]["igpm"]], color=AMBAR, s=26, zorder=6, edgecolor="none")
    ax.annotate(f"IGP-M {fmt(regs[i_pico]['igpm'])} em {periodo(regs[i_pico])}",
                (i_pico, regs[i_pico]["igpm"]), xytext=(8, 0), textcoords="offset points",
                ha="left", va="center", fontsize=8.5, fontweight="bold", color=NAVY)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=6, frameon=False, fontsize=9.5,
              labelcolor=CINZA, handlelength=2.4)
    _moldura(fig, "IGPs se descolam dos índices ao consumidor",
             f"Variação acumulada em 12 meses, jan/2010 a {periodo(regs[-1])} · em % "
             "· IGP-M, IGP-DI e IPC-Fipe compostos por nós a partir das taxas mensais",
             "IBGE, SIDRA, tabelas 1737, 1736 e 3065; FGV e Fipe via Banco Central, SGS, "
             "séries 189, 190 e 193", legenda=True)
    return _salvar(fig, str(arquivo))


def tabela(linhas: list[dict]) -> str:
    """Tabela em markdown com o último mês de cada índice."""
    out = ["| Índice | Instituto | Último mês | Variação no mês (%) | Em 12 meses (%) | "
           "12 meses, um ano antes (%) | Fonte |", "|---|---|---|---:|---:|---:|---|"]
    for r in linhas:
        inst = "IBGE" if r["indice"] in t.SIDRA else t.SGS[r["indice"]][2]
        out.append(f"| {r['nome']} | {inst} | {periodo(r)} | {fmt(r['mensal'], 2)} | "
                   f"{fmt(r['doze_meses'], 2)} | {fmt(r['doze_meses_ano_anterior'], 2)} | "
                   f"{r['fonte']} |")
    return "\n".join(out)


if __name__ == "__main__":
    regs = t.indices_12m("201001")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(grafico(regs, pasta / f"indices-12m-{regs[-1]['mes']}.png"))
    tab = tabela(t.ultimo_mes())
    (pasta / f"tabela-ultimo-mes-{regs[-1]['mes']}.md").write_text(tab + "\n", encoding="utf-8")
    print(tab)
