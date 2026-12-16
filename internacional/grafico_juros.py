"""Gráficos: taxa básica de cada banco central (BIS) e diferencial da Selic sobre a taxa do Fed, no
último dia do mês, desde 2015. Usa juros_tools.py e o estilo da skill graficos-conjuntura. Grava
também a tabela do último mês.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import juros_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x, _salvar,  # noqa: E402
                    fmt, periodo)

ESTILOS = {"BR": (NAVY, "-", 2.8), "US": (CIANO, "-", 2.2), "MX": (CIANO, "--", 1.6),
           "GB": (CINZA, "-", 1.5), "CN": (NAVY, "--", 1.5), "XM": (CINZA, "--", 1.5),
           "JP": (CINZA, ":", 1.8)}
GAP_PX = 14


def taxas(regs: list[dict], arquivo: Path) -> Path:
    meses = sorted({r["mes"] for r in regs})
    v = {(r["mes"], r["pais"]): r["taxa"] for r in regs}
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for p, (cor, est, larg) in ESTILOS.items():
        pts = [(i, v[m, p]) for i, m in enumerate(meses) if (m, p) in v]
        ax.plot(*zip(*pts), color=cor, linestyle=est, linewidth=larg, label=t.BANCOS[p])
        pontas.append((*pts[-1], cor, t.BANCOS[p]))
    _rotulos_x(ax, [periodo({"mes": m}) for m in meses])
    ax.set_xlim(-1, len(meses) + 24)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=7, frameon=False, fontsize=8.5,
              labelcolor=CINZA, columnspacing=1.0)
    u = meses[-1]
    acima = [p for p in t.BANCOS if p != "BR" and v[u, p] >= v[u, "BR"]]
    _moldura(fig, (f"Selic de {fmt(v[u, 'BR'], 2)}% é a mais alta das sete taxas em "
                   f"{periodo({'mes': u})}" if not acima else "Taxas básicas dos bancos centrais"),
             f"Taxa básica no último dia do mês, {periodo({'mes': meses[0]})} a {periodo({'mes': u})} · "
             "em % ao ano · Fed: ponto médio do intervalo · Japão desde set/2016",
             t.FONTE, legenda=True)
    fig.canvas.draw()
    tr, alvo = ax.transData, None
    for x, y, cor, nome in sorted(pontas, key=lambda q: q[1]):
        py = tr.transform((0, y))[1]
        alvo = py if alvo is None else max(py, alvo + GAP_PX)
        ax.scatter([x], [y], color=AMBAR, s=26, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y, 2)}", (x, y), xytext=(9, (alvo - py) * 72 / fig.dpi),
                    textcoords="offset points", va="center", fontsize=8.5, fontweight="bold", color=cor)
    return _salvar(fig, str(arquivo))


def dif(regs: list[dict], arquivo: Path) -> Path:
    xs, ys = list(range(len(regs))), [r["diferencial"] for r in regs]
    media = sum(ys) / len(ys)
    fig, (ax,) = _figura()
    ax.plot(xs, ys, color=NAVY, linewidth=2.2)
    ax.axhline(media, color=CINZA, linestyle="--", linewidth=1.2)
    ax.annotate(f"média {fmt(media, 2)}", (xs[-1], media), xytext=(9, 8), va="center",
                textcoords="offset points", fontsize=9, color=CINZA)
    ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(fmt(ys[-1], 3), (xs[-1], ys[-1]), xytext=(9, 0), textcoords="offset points",
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 12)
    _moldura(fig, f"Selic está {fmt(ys[-1], 3)} p.p. acima da taxa do Fed em {periodo(regs[-1])}",
             f"Selic menos taxa do Fed (ponto médio), último dia do mês, {periodo(regs[0])} a "
             f"{periodo(regs[-1])} · em p.p.", t.FONTE)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    r, d, c = t.taxas_mensais(), t.diferencial(), t.cobertura()
    u = d[-1]["mes"]
    a = f"{int(u[:4]) - 1}{u[4:]}"
    for k in ("graficos", "tabelas"):
        (SAIDA / k).mkdir(exist_ok=True)
    r = [x for x in r if x["mes"] <= u]
    print(taxas(r, SAIDA / "graficos" / f"taxas-basicas-{u}.png"))
    print(dif(d, SAIDA / "graficos" / f"diferencial-selic-fed-{u}.png"))
    v = {(x["mes"], x["pais"]): x for x in r}
    br = lambda s: "/".join(s.split("-")[::-1])  # noqa: E731
    out = [f"| Banco central | {periodo({'mes': a})} (%) | {periodo({'mes': u})} (%) | Dia usado | "
           "Selic − taxa (p.p.) | Último dia no BIS |", "|---|---:|---:|---|---:|---|"]
    ate = {x["pais"]: x["ate"] for x in c}
    for p in sorted(t.BANCOS, key=lambda q: -v[u, q]["taxa"]):
        out.append(f"| {t.BANCOS[p]} | {fmt(v[a, p]['taxa'], 3)} | {fmt(v[u, p]['taxa'], 3)} | "
                   f"{br(v[u, p]['dia'])} | {fmt(v[u, 'BR']['taxa'] - v[u, p]['taxa'], 3)} | {br(ate[p])} |")
    ys = [x["diferencial"] for x in d]
    mx, mn = max(d, key=lambda x: x["diferencial"]), min(d, key=lambda x: x["diferencial"])
    out += ["", "| Diferencial Selic − Fed | p.p. |", "|---|---:|",
            f"| {periodo(d[-1])} | {fmt(ys[-1], 3)} |", f"| {periodo(d[-13])} | {fmt(ys[-13], 3)} |",
            f"| Média de {periodo(d[0])} a {periodo(d[-1])} | {fmt(sum(ys) / len(ys), 2)} |",
            f"| Máximo ({periodo(mx)}) | {fmt(mx['diferencial'], 3)} |",
            f"| Mínimo ({periodo(mn)}) | {fmt(mn['diferencial'], 3)} |"]
    (SAIDA / "tabelas" / f"juros-{u}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
