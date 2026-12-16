"""Gráfico: CPI e PCE dos Estados Unidos, cheios e núcleos, em 12 meses, contra a meta de 2% do Fed.
Onde falta mês para o cálculo, a linha é interrompida. Usa eua_tools.py e o estilo da skill
graficos-conjuntura. Grava também a tabela dos últimos meses.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import eua_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x, _salvar,  # noqa: E402
                    fmt, periodo)

ESTILOS = {"cpi": (CIANO, "-", 1.8), "cpi_nucleo": (CIANO, "--", 1.6),
           "pce": (NAVY, "-", 2.2), "pce_nucleo": (NAVY, "--", 1.8)}
GAP_PX = 14


def per(m: str) -> str:
    return periodo({"mes": m})


def grafico(regs: list[dict], ult: list[dict], arquivo: Path) -> Path:
    meses = sorted({r["mes"] for r in regs if r["falta"] != "inicio"})
    pos = {m: i for i, m in enumerate(meses)}
    fig, (ax,) = _figura()
    ax.axhline(t.META, color=CINZA, linestyle=":", linewidth=1.6)
    ax.annotate("meta de 2%", (len(meses) - 1, t.META), xytext=(9, -3), va="top",
                textcoords="offset points", fontsize=8.5, color=CINZA)
    for k, (cor, est, larg) in ESTILOS.items():
        v = {r["mes"]: r["variacao_12m"] for r in regs if r["serie"] == k}
        ax.plot(range(len(meses)), [float("nan") if v.get(m) is None else v[m] for m in meses],
                color=cor, linestyle=est, linewidth=larg, label=t.SERIES[k][1])
    _rotulos_x(ax, [per(m) for m in meses])
    ax.set_xlim(-1, len(meses) + 17)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False, fontsize=9.5,
              labelcolor=CINZA, handlelength=2.4)
    d = [u["distancia_meta"] for u in ult]
    _moldura(fig, f"Inflação dos EUA está de {fmt(min(d))} a {fmt(max(d))} p.p. "
                  f"acima da meta de 2%" if min(d) > 0
             else "Inflação dos EUA contra a meta de 2% do Fed",
             f"Variação em 12 meses, {per(meses[0])} a {per(meses[-1])} · em % · CPI sem ajuste sazonal e "
             "PCE da tabela 2.8.4 · CPI sem out/2025 e out/2026 (falta out/2025)",
             "BLS (API v1); BEA, tabela 2.8.4, no DBnomics", legenda=True)
    fig.canvas.draw()
    tr, alvo = ax.transData, None
    for u in sorted(ult, key=lambda q: q["variacao_12m"]):
        x, y, cor = pos[u["ultimo_12m"]], u["variacao_12m"], ESTILOS[u["serie"]][0]
        py = tr.transform((0, y))[1]
        alvo = py if alvo is None else max(py, alvo + GAP_PX)
        ax.scatter([x], [y], color=AMBAR, s=28, zorder=6, edgecolor="none")
        ax.annotate(f"{u['nome']} {fmt(y, 2)} ({per(u['ultimo_12m'])})", (len(meses) - 1, y),
                    xytext=(9, (alvo - py) * 72 / fig.dpi), textcoords="offset points", va="center",
                    fontsize=8, fontweight="bold", color=cor)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs, ult = t.inflacao_eua(), t.ultimos_eua()
    faltas = t.meses_sem_calculo()
    assert {(r["serie"], r["mes"]) for r in faltas} == {(s, m) for s in ("cpi", "cpi_nucleo")
                                                        for m in ("202510", "202610")}, faltas
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    u = max(r["mes"] for r in regs)
    print(grafico(regs, ult, SAIDA / "graficos" / f"inflacao-eua-{u}.png"))
    out = ["| Série | Código | Último índice | Último mês em 12 meses | Variação (%) | "
           "Distância da meta (p.p.) |", "|---|---|---|---|---:|---:|"]
    out += [f"| {q['nome']} | {q['codigo']} | {per(q['ultimo_indice'])} | {per(q['ultimo_12m'])} | "
            f"{fmt(q['variacao_12m'], 2)} | {fmt(q['distancia_meta'], 2)} |" for q in ult]
    txt = {"indice": "o índice do mês não foi publicado", "base": "falta o índice de um ano antes"}
    out += ["", "| Série | Mês sem cálculo | Motivo |", "|---|---|---|"]
    out += [f"| {r['nome']} | {per(r['mes'])} | {txt[r['falta']]} |" for r in faltas]
    v = {(r["serie"], r["mes"]): r["variacao_12m"] for r in regs}
    out += ["", "| Série | set/2025 | set/2026 | Máximo desde 2019 |", "|---|---:|---:|---:|"]
    for k, (_, n, _) in t.SERIES.items():
        mx = max((r for r in regs if r["serie"] == k and r["variacao_12m"] is not None),
                 key=lambda r: r["variacao_12m"])
        out.append(f"| {n} | {fmt(v[k, '202509'], 2)} | {fmt(v[k, '202609'], 2)} | "
                   f"{fmt(mx['variacao_12m'], 2)} ({per(mx['mes'])}) |")
    (SAIDA / "tabelas" / f"inflacao-eua-{u}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
