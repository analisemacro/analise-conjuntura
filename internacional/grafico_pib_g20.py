"""Gráficos: variação interanual do PIB (linhas, desde 2015) e variações interanual e trimestral de
cada país no trimestre equivalente (barras). Usa internacional_tools.py e o estilo da skill
graficos-conjuntura. Grava também a tabela dos últimos trimestres e a da comparação.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.patches import Patch  # noqa: E402

import internacional_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt)

ESTILOS = {"BRA": (NAVY, "-", 2.8), "G20": (CIANO, "-", 2.2), "USA": (CIANO, "--", 1.4),
           "EA": (CINZA, "-", 1.4), "CHN": (NAVY, "--", 1.4), "JPN": (CINZA, "--", 1.4),
           "IND": (CINZA, ":", 1.8), "MEX": (CIANO, ":", 1.8)}
EIXO = (-12, 14)      # fora dele ficam só trimestres de 2020 a 2022
GAP_PX = 14


from comum.datas import trimestre_curto as tri  # noqa: E402


def linhas(regs: list[dict], arquivo: Path) -> Path:
    tris = sorted({r["trimestre"] for r in regs})
    pos = {q: i for i, q in enumerate(tris)}
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for p, (cor, est, larg) in ESTILOS.items():
        s = [r for r in regs if r["pais"] == p and r["interanual"] is not None]
        ax.plot([pos[r["trimestre"]] for r in s], [r["interanual"] for r in s], color=cor,
                linestyle=est, linewidth=larg, label=t.PAISES[p], zorder=5 if p == "BRA" else 3)
        u = s[-1]
        pontas.append((pos[u["trimestre"]], u["interanual"], cor, t.PAISES[p], u["trimestre"]))
    fora = sorted({r["trimestre"] for r in regs if r["interanual"] is not None
                   and not EIXO[0] <= r["interanual"] <= EIXO[1]})
    assert all(q[:4] in ("2020", "2021", "2022") for q in fora), fora
    ax.set_ylim(*EIXO)
    ax.set_xlim(-1, len(tris) + 8)
    _rotulos_x(ax, [tri(q) for q in tris])
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=8, frameon=False, fontsize=8.5,
              labelcolor=CINZA, handlelength=2.2, columnspacing=1.0)
    comp = t.comparar_paises()
    acima = [c["nome"] for c in comp if c["dif_brasil"] < 0]
    lista = " e ".join([", ".join(acima[:-1]), acima[-1]] if len(acima) > 1 else acima)
    _moldura(fig, (f"Brasil cresce menos que {lista}" if acima else "Brasil cresce mais que todos")
                  + f" em {tri(comp[0]['trimestre'])}",
             f"PIB real, variação sobre o mesmo trimestre do ano anterior, {tri(tris[0])} a "
             f"{tri(tris[-1])} · em % · eixo limitado a {fmt(EIXO[0], 0)} e {EIXO[1]} (alguns valores de 2020-2022 saem da escala)",
             "OCDE, DF_QNA_EXPENDITURE_GROWTH_G20", legenda=True)
    fig.canvas.draw()
    tr, alvo = ax.transData, None
    for x, y, cor, nome, q in sorted(pontas, key=lambda z: z[1]):
        py = tr.transform((0, y))[1]
        alvo = py if alvo is None else max(py, alvo + GAP_PX)
        ax.scatter([x], [y], color=AMBAR, s=22, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y)} ({tri(q)})", (len(tris) - 1, y),
                    xytext=(9, (alvo - py) * 72 / fig.dpi), textcoords="offset points", va="center",
                    fontsize=8, fontweight="bold", color=cor)
    return _salvar(fig, str(arquivo))


def barras(comp: list[dict], arquivo: Path) -> Path:
    regs = comp[::-1]
    fig, (ax,) = _figura()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    for i, r in enumerate(regs):
        br = r["pais"] == "BRA"
        for dy, k, cor in ((0.19, "interanual", NAVY if br else CINZA),
                           (-0.19, "trimestral", CIANO if br else GRADE)):
            ax.barh(i + dy, r[k], height=0.36, color=cor, zorder=3)
            ax.annotate(fmt(r[k]), (r[k], i + dy), xytext=(4, 0), textcoords="offset points",
                        va="center", fontsize=8.5, fontweight="bold" if br else "normal", color=NAVY)
    ax.axvline(0, color=CINZA, linewidth=0.8)
    ax.set_yticks(range(len(regs)))
    ax.set_yticklabels([f"{r['nome']} ({tri(r['trimestre'])})" for r in regs], fontsize=9.5)
    ax.set_xlim(min(0, min(r["trimestral"] for r in regs)), max(r["interanual"] for r in regs) * 1.1)
    ax.legend(handles=[Patch(color=CINZA, label="Interanual (Brasil em azul-escuro)"),
                       Patch(color=GRADE, label="Trimestral (Brasil em azul)")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    b = next(r for r in comp if r["pais"] == "BRA")
    g = next(r for r in comp if r["pais"] == "G20")
    _moldura(fig, f"Brasil cresce {fmt(b['interanual'])}% e G20, {fmt(g['interanual'])}% em "
                  f"{tri(b['trimestre'])}",
             "PIB real no trimestre equivalente (o mais recente com dado para todos), variação "
             "interanual e sobre o trimestre anterior · em %",
             "OCDE, DF_QNA_EXPENDITURE_GROWTH_G20", legenda=True)
    fig.subplots_adjust(left=0.17)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs, comp, ult = t.coletar_pib(), t.comparar_paises(), t.ultimos_trimestres()
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    q = comp[0]["trimestre"]
    print(linhas(regs, SAIDA / "graficos" / f"pib-g20-interanual-{q}.png"))
    print(barras(comp, SAIDA / "graficos" / f"pib-g20-equivalente-{q}.png"))
    out = ["| País | Último trimestre (interanual) | Último trimestre (trimestral) |", "|---|---|---|"]
    out += [f"| {u['nome']} | {tri(u['interanual_ate'])} | {tri(u['trimestral_ate'])} |" for u in ult]
    out += ["", f"| País ({tri(q)}) | Interanual (%) | Trimestral (%) | Brasil − país, interanual "
            "(p.p.) | Brasil − país, trimestral (p.p.) |", "|---|---:|---:|---:|---:|"]
    out += [f"| {c['nome']} | {fmt(c['interanual'], 2)} | {fmt(c['trimestral'], 2)} | "
            + ("— | — |" if c["pais"] == "BRA" else
               f"{fmt(c['dif_brasil'], 2)} | {fmt(c['dif_brasil_tri'], 2)} |") for c in comp]
    (SAIDA / "tabelas" / f"pib-g20-{q}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
