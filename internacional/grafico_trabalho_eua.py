"""Gráficos do mercado de trabalho dos EUA: payroll (barras) com a média de 3 meses e taxa de
desemprego (linha, interrompida no mês sem dado). Usa trabalho_eua.py e o estilo da skill
graficos-conjuntura. Grava também a tabela dos últimos 13 meses e dos meses sem dado.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import trabalho_eua as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x, _salvar,  # noqa: E402
                    fmt, periodo)


def payroll(regs: list[dict], arquivo: Path) -> Path:
    s = [r for r in regs if r["variacao"] is not None]
    xs = list(range(len(s)))
    fig, (ax,) = _figura()
    ax.bar(xs, [r["variacao"] for r in s], width=0.75, color=CIANO)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    m3 = [(x, r["media_3m"]) for x, r in zip(xs, s) if r["media_3m"] is not None]
    ax.plot(*zip(*m3), color=NAVY, linewidth=2.2)
    ax.scatter([m3[-1][0]], [m3[-1][1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    u = s[-1]
    ax.annotate(f"média {fmt(u['media_3m'], 0)}\nno mês {fmt(u['variacao'], 0)}", m3[-1],
                xytext=(9, 0), textcoords="offset points", va="center", fontsize=9.5,
                fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in s])
    ax.set_xlim(-1, len(s) + 5)
    ax.yaxis.set_major_formatter(lambda v, _: fmt(v, 0))
    ax.legend(handles=[Patch(color=CIANO, label="Variação no mês"),
                       Line2D([], [], color=NAVY, linewidth=2.2, label="Média de 3 meses")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    a = next(r for r in s if r["mes"] == f"{int(u['mes'][:4]) - 1}{u['mes'][4:]}")
    _moldura(fig, f"Média de 3 meses do payroll vai de {fmt(a['media_3m'], 0)} mil para "
                  f"{fmt(u['media_3m'], 0)} mil vagas em um ano",
             f"Emprego não agrícola, variação mensal e média de 3 meses, {periodo(s[0])} a {periodo(u)} "
             "· em milhares · com ajuste sazonal · dois últimos meses preliminares",
             f"BLS, API v1, {t.EMPREGO}", legenda=True)
    return _salvar(fig, str(arquivo))


def desemprego(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    ys = [float("nan") if r["desemprego"] is None else r["desemprego"] for r in regs]
    fig, (ax,) = _figura()
    ax.plot(xs, ys, color=NAVY, linewidth=2.2)
    ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(fmt(ys[-1]), (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 4)
    mx = max((r for r in regs if r["desemprego"] is not None), key=lambda r: r["desemprego"])
    falta = ", ".join(periodo(r) for r in regs if r["desemprego"] is None)
    u = regs[-1]
    _moldura(fig, f"Desemprego nos EUA está em {fmt(u['desemprego'])}% em {periodo(u)}; o máximo "
                  f"desde {regs[0]['mes'][:4]} é {fmt(mx['desemprego'])}% ({periodo(mx)})",
             f"Taxa de desemprego, {periodo(regs[0])} a {periodo(u)} · em % · com ajuste sazonal · sem "
             f"dado: {falta}", f"BLS, API v1, {t.DESEMPREGO}")
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = t.mercado_trabalho()
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    u = regs[-1]["mes"]
    print(payroll(regs, SAIDA / "graficos" / f"payroll-eua-{u}.png"))
    print(desemprego(regs, SAIDA / "graficos" / f"desemprego-eua-{u}.png"))
    f = lambda v, c: "sem dado" if v is None else fmt(v, c)  # noqa: E731
    out = ["| Mês | Emprego (mil) | Variação (mil) | Média de 3 meses (mil) | Desemprego (%) |",
           "|---|---:|---:|---:|---:|"]
    out += [f"| {periodo(r)}{' (preliminar)' if r['nota_emprego'] == 'preliminary' else ''} | "
            f"{f(r['emprego'], 0)} | {f(r['variacao'], 0)} | {f(r['media_3m'], 1)} | "
            f"{f(r['desemprego'], 1)} |" for r in regs[-13:]]
    out += ["", "| Série | Código | Mês sem dado | Nota do BLS |", "|---|---|---|---|"]
    out += [f"| {r['serie']} | {r['codigo']} | {periodo(r)} | {r['nota']} |" for r in t.meses_sem_dado()]
    (SAIDA / "tabelas" / f"trabalho-eua-{u}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
