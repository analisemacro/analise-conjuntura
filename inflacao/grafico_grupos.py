"""Gráficos e tabela dos grupos do IPCA (tabela 7060 do SIDRA, pesos da POF 2017-2018).

1. pesos dos 9 grupos no último mês (barras horizontais);
2. os 10 subitens de maior peso (tabela em markdown);
3. contribuição de cada grupo para o IPCA do último mês (barras horizontais, p.p.);
4. contribuições dos 12 últimos meses (barras empilhadas, losango = índice geral).
A contribuição usa o peso do mês anterior: peso(t-1) × variação(t) / 100.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import inflacao_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, ESTILOS_BARRA, GRADE, NAVY, _figura,  # noqa: E402
                    _moldura, _salvar, fmt, periodo)

FONTE = "IBGE, SIDRA, tabela 7060 (variáveis 63 e 66)"


def _barras_h(ax, nomes, valores, casas, cores):
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, casas)))
    ys = list(range(len(nomes)))
    ax.barh(ys, valores, color=cores, height=0.68)
    ax.axvline(0, color=CINZA, linewidth=0.8)
    ax.set_yticks(ys)
    ax.set_yticklabels(nomes, fontsize=9.5)
    alcance = max(valores) - min(min(valores), 0)
    for y, v in zip(ys, valores):
        ax.annotate(fmt(v, casas), (v, y), xytext=(4 if v >= 0 else -4, 0),
                    textcoords="offset points", ha="left" if v >= 0 else "right", va="center",
                    fontsize=9, fontweight="bold", color=NAVY)
    ax.set_xlim(min(min(valores), 0) - 0.12 * alcance, max(valores) + 0.1 * alcance)


def grafico_pesos(pesos: list[dict], arquivo: Path) -> Path:
    grupos = sorted([p for p in pesos if p["grupo"] != "soma"], key=lambda p: p["peso"])
    soma = next(p["peso"] for p in pesos if p["grupo"] == "soma")
    fig, (ax,) = _figura()
    _barras_h(ax, [p["grupo"] for p in grupos], [p["peso"] for p in grupos], 1, NAVY)
    m = periodo(pesos[0])
    _moldura(fig, f"Alimentação e Transportes somam {fmt(grupos[-1]['peso'] + grupos[-2]['peso'])}% "
                  "do IPCA",
             f"Peso de cada grupo no IPCA, pesos de {m} (POF 2017-2018) · em % "
             f"· soma dos 9 grupos: {fmt(soma, 2)}", FONTE)
    fig.subplots_adjust(left=0.2)
    return _salvar(fig, str(arquivo))


def grafico_contribuicao(contrib: list[dict], arquivo: Path) -> Path:
    mes = max(c["mes"] for c in contrib)
    linhas = sorted([c for c in contrib if c["mes"] == mes and c["grupo"] != "soma"],
                    key=lambda c: c["contribuicao"])
    fecho = next(c for c in contrib if c["mes"] == mes and c["grupo"] == "soma")
    vals = [c["contribuicao"] for c in linhas]
    fig, (ax,) = _figura()
    _barras_h(ax, [c["grupo"] for c in linhas], vals, 2,
              [NAVY if v >= 0 else CIANO for v in vals])
    alta = linhas[-1]["grupo"]
    baixa = [c["grupo"] for c in linhas if c["contribuicao"] < 0]
    titulo = (f"{alta} puxa o IPCA de {periodo({'mes': mes})}; {' e '.join(baixa[:2])} seguram"
              if len(baixa) >= 2 else f"{alta} puxa o IPCA de {periodo({'mes': mes})}")
    _moldura(fig, titulo,
             f"Contribuição para a variação do mês = peso do mês anterior × variação ÷ 100 · em p.p. "
             f"· soma {fmt(fecho['contribuicao'], 4)}, índice geral "
             f"{fmt(fecho['indice_geral'], 2)}, diferença {fmt(fecho['diferenca'], 4)}",
             FONTE + "; contribuição: cálculo nosso")
    fig.subplots_adjust(left=0.2)
    return _salvar(fig, str(arquivo))


def grafico_empilhado(contrib: list[dict], arquivo: Path) -> Path:
    meses = sorted({c["mes"] for c in contrib})
    ultimo = [c for c in contrib if c["mes"] == meses[-1] and c["grupo"] != "soma"]
    grupos = [c["grupo"] for c in sorted(ultimo, key=lambda c: -c["peso_anterior"])]
    valor = {(c["mes"], c["grupo"]): c["contribuicao"] for c in contrib}
    geral = {c["mes"]: c["indice_geral"] for c in contrib if c["grupo"] == "soma"}
    fig, (ax,) = _figura()
    xs = list(range(len(meses)))
    pos, neg = [0.0] * len(meses), [0.0] * len(meses)
    alcas = []
    for g, estilo in zip(grupos, ESTILOS_BARRA):
        vals = [valor[(m, g)] for m in meses]
        bases = [p if v >= 0 else n for v, p, n in zip(vals, pos, neg)]
        ax.bar(xs, vals, bottom=bases, width=0.72, **estilo)
        for i, v in enumerate(vals):
            if v >= 0:
                pos[i] += v
            else:
                neg[i] += v
        alcas.append(Patch(label=g, **estilo))
    ax.axhline(0, color=CINZA, linewidth=0.8)
    ys = [geral[m] for m in meses]
    ax.scatter(xs[:-1], ys[:-1], marker="D", s=46, color=NAVY, edgecolor=GRADE, linewidth=1.2,
               zorder=5)
    ax.scatter(xs[-1:], ys[-1:], marker="D", s=70, color=AMBAR, edgecolor=NAVY, zorder=6)
    for x, y in zip(xs, ys):
        ax.annotate(fmt(y, 2), (x, max(pos[x], y)), xytext=(0, 6), textcoords="offset points",
                    ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=NAVY)
    alcas.append(Line2D([], [], marker="D", linestyle="none", color=NAVY, markeredgecolor=GRADE,
                        markersize=7, label="Índice geral"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, 2)))
    ax.set_xticks(xs)
    ax.set_xticklabels([periodo({"mes": m}) for m in meses], fontsize=8.5)
    ax.set_ylim(min(neg) * 1.25, max(max(pos), max(ys)) * 1.18)
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=5, frameon=False,
              fontsize=8.5, labelcolor=CINZA, handlelength=1.2, columnspacing=1.0)
    dif = max(abs(c["diferenca"]) for c in contrib if c["grupo"] == "soma")
    somas = {g: sum(valor[(m, g)] for m in meses) for g in grupos}
    maior = max(somas, key=somas.get)
    _moldura(fig, f"{maior} tem a maior contribuição somada nos 12 meses",
             f"Contribuição de cada grupo para o IPCA do mês, {periodo({'mes': meses[0]})} a "
             f"{periodo({'mes': meses[-1]})} · em p.p. · maior diferença entre a soma e o índice "
             f"geral: {fmt(dif, 4)}", FONTE + "; contribuição: cálculo nosso", legenda=True)
    fig.subplots_adjust(top=0.68)
    return _salvar(fig, str(arquivo))


def tabela_subitens(subs: list[dict]) -> str:
    out = [f"Pesos de {periodo(subs[0])}.", "",
           "| # | Subitem | Código | Grupo | Peso (%) | Variação no mês (%) |",
           "|---:|---|---|---|---:|---:|"]
    for i, s in enumerate(subs, 1):
        out.append(f"| {i} | {s['subitem']} | {s['codigo']} | {s['grupo']} | {fmt(s['peso'], 2)} | "
                   f"{fmt(s['variacao'], 2)} |")
    out.append(f"| | Soma dos 10 | | | {fmt(sum(s['peso'] for s in subs), 2)} | |")
    return "\n".join(out)


def tabela_contribuicoes(contrib: list[dict]) -> str:
    out = ["| Mês | Soma dos grupos (p.p.) | Índice geral (%) | Diferença (p.p.) |",
           "|---|---:|---:|---:|"]
    for c in (c for c in contrib if c["grupo"] == "soma"):
        out.append(f"| {periodo(c)} | {fmt(c['contribuicao'], 4)} | {fmt(c['indice_geral'], 2)} | "
                   f"{fmt(c['diferenca'], 4)} |")
    return "\n".join(out)


def tabela_soma_12m(contrib: list[dict]) -> str:
    """Soma das contribuições mensais de cada grupo nos 12 meses (não é a variação composta)."""
    somas: dict = {}
    for c in contrib:
        if c["grupo"] != "soma":
            somas[c["grupo"]] = somas.get(c["grupo"], 0.0) + c["contribuicao"]
    out = ["| Grupo | Soma das contribuições em 12 meses (p.p.) |", "|---|---:|"]
    out += [f"| {g} | {fmt(v, 2)} |" for g, v in sorted(somas.items(), key=lambda x: -x[1])]
    out.append(f"| Soma dos grupos | {fmt(sum(somas.values()), 2)} |")
    return "\n".join(out)


if __name__ == "__main__":
    mes = t.ultimo_mes_7060()
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    pesos = t.pesos_grupos(mes)
    contrib = t.contribuicoes_grupos(mes, 12)
    print(grafico_pesos(pesos, pasta / f"ipca-pesos-grupos-{mes}.png"))
    print(grafico_contribuicao(contrib, pasta / f"ipca-contribuicao-grupos-{mes}.png"))
    print(grafico_empilhado(contrib, pasta / f"ipca-contribuicao-12m-{mes}.png"))
    texto = (tabela_subitens(t.maiores_subitens(10, mes)) + "\n\n" + tabela_contribuicoes(contrib)
             + "\n\n" + tabela_soma_12m(contrib))
    (pasta / f"tabelas-grupos-{mes}.md").write_text(texto + "\n", encoding="utf-8")
    print(texto)
