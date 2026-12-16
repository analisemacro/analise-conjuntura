"""Gráficos: IDP, IDP menos investimento direto no exterior e déficit em transações correntes (% do
PIB, 12 meses) e as três partes do IDP (barras empilhadas, US$ bilhões, 12 meses).
Usa investimento_direto (externo_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "setor-externo"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.patches import Patch  # noqa: E402

import externo_tools as x  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, GRADE, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)
from matplotlib.lines import Line2D  # noqa: E402

CORES = {"capital": NAVY, "lucros": CIANO, "intercompanhia": CINZA}
CURTO = {"capital": "Participação no capital", "lucros": "Lucros reinvestidos",
         "intercompanhia": "Empréstimos intercompanhia"}
SEM_LUCROS = ("199901", "201011")      # janelas de 12 meses com algum mês sem a série 22892


def linhas(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for k, nome, cor, estilo in (("idp_pib", "IDP", NAVY, "-"),
                                 ("liquido_pib", "IDP − investimento direto no exterior", CIANO, "-"),
                                 ("deficit_pib", "Déficit em transações correntes", CINZA, "--")):
        ys = [r[k] for r in regs]
        ax.plot(xs, ys, color=cor, linestyle=estilo, linewidth=2.0, label=nome)
        pontas.append((ys[-1], cor))
    for k, (y, cor) in enumerate(sorted(pontas)):
        ax.scatter([xs[-1]], [y], color=AMBAR, s=32, zorder=6, edgecolor="none")
        ax.annotate(fmt(y, 2), (xs[-1], y), xytext=(7, (k - 1) * 4), textcoords="offset points",
                    va="center", fontsize=9.5, fontweight="bold", color=cor)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-2, len(regs) + 16)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    u = regs[-1]
    _moldura(fig, f"IDP cobre {fmt(u['cobertura'], 0)}% do déficit; descontado o investimento no "
                  f"exterior, {fmt(u['cobertura_liquida'], 0)}%",
             f"Acumulado em 12 meses, {periodo(regs[0])} a {periodo(u)} · em % do PIB em dólares · "
             "déficit com sinal positivo",
             "Banco Central, SGS, séries 22885, 22865, 24419 e 23079", legenda=True)
    return _salvar(fig, str(arquivo))


def partes(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    pos, neg = [0.0] * len(regs), [0.0] * len(regs)
    for k in CORES:
        v = [r[k] for r in regs]
        ax.bar(xs, v, bottom=[p if q >= 0 else n for q, p, n in zip(v, pos, neg)], width=1.0,
               color=CORES[k], linewidth=0)
        pos = [p + max(q, 0) for p, q in zip(pos, v)]
        neg = [n + min(q, 0) for n, q in zip(neg, v)]
    i0 = next(i for i, r in enumerate(regs) if r["mes"] == SEM_LUCROS[0])
    i1 = next(i for i, r in enumerate(regs) if r["mes"] == SEM_LUCROS[1])
    ax.axvspan(i0 - 0.5, i1 + 0.5, color=GRADE, alpha=0.7, linewidth=0, zorder=0)
    ax.annotate("lucros reinvestidos não publicados\nou janela incompleta", ((i0 + i1) / 2, 1),
                xycoords=("data", "axes fraction"), xytext=(0, -6), textcoords="offset points",
                ha="center", va="top", fontsize=8.5, color=CINZA)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    idp = [r["idp"] for r in regs]
    ax.scatter([xs[-1]], [idp[-1]], color=AMBAR, s=32, zorder=6, edgecolor="none")
    ax.annotate(f"IDP {fmt(idp[-1])}", (xs[-1], idp[-1]), xytext=(7, 0),
                textcoords="offset points", va="center", fontsize=10, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-2, len(regs) + 26)
    ax.set_ylim(min(neg) * 1.2 if min(neg) < 0 else 0, max(pos) * 1.15)
    alcas = [Patch(color=CORES[k], label=CURTO[k]) for k in CORES]
    alcas.append(Line2D([], [], marker="o", linestyle="none", color=AMBAR, label="IDP total"))
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    u = regs[-1]
    _moldura(fig, f"Lucros reinvestidos são {fmt(u['lucros'] / u['idp'] * 100, 0)}% do IDP; "
                  f"o dinheiro novo soma US\\$ {fmt(u['novo'])} bi",
             f"Partes do IDP acumuladas em 12 meses, {periodo(regs[0])} a {periodo(u)} · em "
             "US\\$ bilhões", "Banco Central, SGS, séries 22885, 22891, 22892 e 22893", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    r = x.investimento_direto()
    u, a = r[-1], r[-13]
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    print(linhas(r, SAIDA / "graficos" / f"idp-cobertura-{u['mes']}.png"))
    print(partes(r, SAIDA / "graficos" / f"idp-partes-{u['mes']}.png"))
    it = [("idp", "IDP (US$ bi)", 1), ("capital", "Participação no capital (US$ bi)", 1),
          ("lucros", "Lucros reinvestidos (US$ bi)", 1),
          ("intercompanhia", "Empréstimos intercompanhia (US$ bi)", 1),
          ("novo", "Capital + intercompanhia (US$ bi)", 1),
          ("ide", "Investimento direto no exterior (US$ bi)", 1),
          ("liquido", "IDP − investimento no exterior (US$ bi)", 1),
          ("deficit", "Déficit em transações correntes (US$ bi)", 1),
          ("pib", "PIB (US$ bi)", 0), ("idp_pib", "IDP (% do PIB)", 2),
          ("liquido_pib", "IDP − investimento no exterior (% do PIB)", 2),
          ("deficit_pib", "Déficit (% do PIB)", 2), ("cobertura", "Cobertura: IDP ÷ déficit (%)", 1),
          ("cobertura_liquida", "Cobertura líquida do investimento no exterior (%)", 1),
          ("cobertura_nova", "Cobertura por capital + intercompanhia (%)", 1)]
    out = [f"| Medida (12 meses) | {periodo(a)} | {periodo(u)} |", "|---|---:|---:|"]
    out += [f"| {n} | {fmt(a[k], c)} | {fmt(u[k], c)} |" for k, n, c in it]
    (SAIDA / "tabelas" / f"idp-{u['mes']}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
