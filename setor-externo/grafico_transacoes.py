"""Gráficos: transações correntes em 12 meses.

1. componentes em barras empilhadas e o saldo em linha, em US$ bilhões;
2. saldo em % do PIB, com a bolinha no último valor.
Usa externo_tools.py e o estilo da skill graficos-conjuntura. Grava também a tabela da comparação.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "setor-externo"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import externo_tools as x  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)

CORES = {"balanca": CIANO, "servicos": CINZA, "renda_primaria": GRADE,
         "renda_secundaria": NAVY}


def componentes(regs: list[dict], comp: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    pos, neg = [0.0] * len(regs), [0.0] * len(regs)
    for k, (_, nome) in x.COMPONENTES.items():
        v = [r[k] for r in regs]
        base = [p if q >= 0 else n for q, p, n in zip(v, pos, neg)]
        ax.bar(xs, v, bottom=base, width=1.0, color=CORES[k], linewidth=0)
        pos = [p + max(q, 0) for p, q in zip(pos, v)]
        neg = [n + min(q, 0) for n, q in zip(neg, v)]
    ax.axhline(0, color=CINZA, linewidth=0.8)
    saldo = [r["saldo"] for r in regs]
    ax.plot(xs, saldo, color="white", linewidth=4.0, zorder=5)      # contorno
    ax.plot(xs, saldo, color=NAVY, linewidth=2.2, zorder=6)
    ax.scatter([xs[-1]], [saldo[-1]], color=AMBAR, s=40, zorder=7, edgecolor="none")
    ax.annotate(fmt(saldo[-1]), (xs[-1], saldo[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=10, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-2, len(regs) + 18)
    alcas = [Patch(color=CORES[k], label=n) for k, (_, n) in x.COMPONENTES.items()]
    alcas.append(Line2D([], [], color=NAVY, linewidth=2.2, label="Transações correntes"))
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=5, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    s, c1 = comp[0], comp[1]
    _moldura(fig, f"{c1['nome']} explica a mudança: déficit vai de US\\$ {fmt(-s['ano_antes'])} bi a "
                  f"US\\$ {fmt(-s['atual'])} bi",
             f"Saldo em transações correntes e componentes, acumulado em 12 meses, "
             f"{periodo(regs[0])} a {periodo(regs[-1])} · em US$ bilhões",
             "Banco Central, SGS, séries 22701, 22707, 22719, 22800 e 22838", legenda=True)
    return _salvar(fig, str(arquivo))


def pib(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    ys = [r["saldo_pib"] for r in regs]
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    ax.plot(xs, ys, color=NAVY, linewidth=2.2)
    ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(fmt(ys[-1], 2), (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-2, len(regs) + 14)
    _moldura(fig, f"Déficit em transações correntes é de {fmt(-ys[-1], 2)}% do PIB em "
                  f"{periodo(regs[-1])}, ante {fmt(-ys[-13], 2)}% um ano antes",
             f"Saldo em transações correntes acumulado em 12 meses, {periodo(regs[0])} a "
             f"{periodo(regs[-1])} · em % do PIB", "Banco Central, SGS, série 23079")
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    ac, comp, pp = x.acumulado_12m(), x.comparar_ano(), x.saldo_pib()
    u = ac[-1]["mes"]
    zeros = [r["mes"] for r in pp if r["saldo_pib"] == 0]
    print("meses com 0,0 na 23079:", zeros)
    pp = [r for r in pp if r["mes"] >= ac[0]["mes"]]       # primeiro mês com 12 meses de dados
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    print(componentes(ac, comp, pasta / f"transacoes-correntes-componentes-{u}.png"))
    print(pib(pp, pasta / f"transacoes-correntes-pib-{u}.png"))
    linhas = [f"| Conta | {periodo({'mes': comp[0]['mes_anterior']})} (US$ bi) | "
              f"{periodo({'mes': u})} (US$ bi) | Mudança (US$ bi) |", "|---|---:|---:|---:|"]
    linhas += [f"| {r['nome']} | {fmt(r['ano_antes'])} | {fmt(r['atual'])} | {fmt(r['mudanca'])} |"
               for r in comp]
    (SAIDA / "tabelas").mkdir(exist_ok=True)
    (SAIDA / "tabelas" / f"transacoes-correntes-{u}.md").write_text("\n".join(linhas) + "\n",
                                                                  encoding="utf-8")
    print("\n".join(linhas))
