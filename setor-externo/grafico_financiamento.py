"""Gráficos: quem financia o déficit em transações correntes (barras das entradas, das saídas e do
financiamento líquido em 12 meses) e a poupança e o investimento do país (% do PIB, 4 trimestres).
Usa externo_tools.py e o estilo da skill graficos-conjuntura. Grava também a tabela.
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

ENTRADAS = [("idp", "Investimento\ndireto no país"), ("carteira_pas", "Carteira\n(passivos)"),
            ("outros_pas", "Outros invest.\n(passivos)")]
SAIDAS = [("ide", "Investimento\ndireto no exterior"), ("carteira_ativos", "Carteira\n(ativos)"),
          ("outros_ativos", "Outros invest.\n(ativos)"), ("reservas", "Reservas"),
          ("derivativos", "Derivativos")]


def barras(u: dict, arquivo: Path) -> Path:
    itens = ([(n, u[k], CIANO) for k, n in ENTRADAS] + [(n, -u[k], CINZA) for k, n in SAIDAS]
             + [("Financiamento\nlíquido", u["financiamento"], NAVY)])
    fig, (ax,) = _figura()
    for i, (n, v, cor) in enumerate(itens):
        ax.bar(i, v, width=0.66, color=cor)
        ax.annotate(fmt(v), (i, v), xytext=(0, 3 if v >= 0 else -3), textcoords="offset points",
                    ha="center", va="bottom" if v >= 0 else "top", fontsize=10,
                    fontweight="bold", color=NAVY)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    ax.set_xticks(range(len(itens)))
    ax.set_xticklabels([n for n, _, _ in itens], fontsize=8)
    ys = [v for _, v, _ in itens]
    ax.set_ylim(min(ys) * 1.25, max(ys) * 1.15)
    ax.legend(handles=[Patch(color=CIANO, label="Entradas"), Patch(color=CINZA, label="Saídas"),
                       Patch(color=NAVY, label="Financiamento líquido (entradas − saídas)")],
              loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    _moldura(fig, f"IDP de US\\$ {fmt(u['idp'])} bi supera o déficit de US\\$ {fmt(-u['tc'])} bi "
                  "em transações correntes",
             f"Conta financeira em 12 meses até {periodo(u)} · em US\\$ bilhões · saídas com sinal "
             "negativo",
             "Banco Central, SGS, séries 22885, 22924, 22971, 22865, 22905, 22969, 23043 e 22966",
             legenda=True)
    return _salvar(fig, str(arquivo))


def linhas(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    pou, fbc = [r["poupanca"] for r in regs], [r["fbc"] for r in regs]
    ax.fill_between(xs, pou, fbc, color=GRADE, alpha=0.8, linewidth=0)
    for ys, cor, nome, dy in ((fbc, CIANO, "Formação bruta de capital", 0),
                              (pou, NAVY, "Poupança bruta", 0)):
        ax.plot(xs, ys, color=cor, linewidth=2.2, label=nome)
        ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=36, zorder=6, edgecolor="none")
        ax.annotate(fmt(ys[-1]), (xs[-1], ys[-1]), xytext=(7, dy), textcoords="offset points",
                    va="center", fontsize=10, fontweight="bold", color=cor)
    _rotulos_x(ax, [f"{r['trimestre'][:4]}T{int(r['trimestre'][4:])}" for r in regs])
    ax.set_xlim(-1, len(regs) + 5)
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    u = regs[-1]
    _moldura(fig, f"País investe {fmt(u['fbc'])}% do PIB e poupa {fmt(u['poupanca'])}%: faltam "
                  f"{fmt(-u['diferenca'])} pontos",
             f"Poupança bruta e formação bruta de capital, soma de quatro trimestres, "
             f"{regs[0]['trimestre'][:4]}T{int(regs[0]['trimestre'][4:])} a {u['trimestre'][:4]}T"
             f"{int(u['trimestre'][4:])} · em % do PIB", "IBGE, SIDRA, tabela 2072", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    f, p = x.financiamento_12m(), x.poupanca_investimento()
    u, a = f[-1], f[-13]
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    print(barras(u, SAIDA / "graficos" / f"financiamento-{u['mes']}.png"))
    print(linhas(p, SAIDA / "graficos" / f"poupanca-investimento-{p[-1]['trimestre']}.png"))
    nomes = ([("tc", "Transações correntes (TC)"), ("kc", "Conta capital (KC)"),
              ("eo", "Erros e omissões (EO)"), ("cf", "Conta financeira (CF)")]
             + [(k, "Entrada: " + n.replace("\n", " ")) for k, n in ENTRADAS]
             + [("entradas", "Total das entradas")]
             + [(k, "Saída: " + n.replace("\n", " ")) for k, n in SAIDAS]
             + [("saidas", "Total das saídas"), ("financiamento", "Financiamento líquido")])
    out = [f"| Conta (12 meses, US$ bilhões) | {periodo(a)} | {periodo(u)} |", "|---|---:|---:|"]
    out += [f"| {n} | {fmt(a[k])} | {fmt(u[k])} |" for k, n in nomes]
    (SAIDA / "tabelas" / f"financiamento-{u['mes']}.md").write_text("\n".join(out) + "\n",
                                                                  encoding="utf-8")
    print("\n".join(out))
