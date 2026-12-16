"""Gráficos: câmbio efetivo do dólar e do real com o DXY (base 2020 = 100) e dólar em reais, médias
mensais desde 2015. Usa cambio_tools.py e o estilo da skill graficos-conjuntura. Grava também a tabela
da variação em 12 meses.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import cambio_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x, _salvar,  # noqa: E402
                    fmt, periodo)

GAP_PX = 14


def per(m: str) -> str:
    return periodo({"mes": m})


def desenhar(regs, series, titulo, subtitulo, fonte, arquivo, casas, folga):
    fig, (ax,) = _figura()
    pontas = []
    for k, nome, cor, est, larg in series:
        pts = [(i, r[k]) for i, r in enumerate(regs) if r[k] is not None]
        ax.plot(*zip(*pts), color=cor, linestyle=est, linewidth=larg, label=nome)
        pontas.append((*pts[-1], cor, nome))
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + folga)
    if len(series) > 1:
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False, fontsize=9.5,
                  labelcolor=CINZA)
    _moldura(fig, titulo, subtitulo, fonte, legenda=len(series) > 1)
    fig.canvas.draw()
    tr, alvo = ax.transData, None
    for x, y, cor, nome in sorted(pontas, key=lambda q: q[1]):
        py = tr.transform((0, y))[1]
        alvo = py if alvo is None else max(py, alvo + GAP_PX)
        ax.scatter([x], [y], color=AMBAR, s=36, zorder=6, edgecolor="none")
        texto = f"{nome} {fmt(y, casas)} ({per(regs[x]['mes'])})" if len(series) > 1 else fmt(y, casas)
        ax.annotate(texto, (len(regs) - 1, y), xytext=(9, (alvo - py) * 72 / fig.dpi),
                    textcoords="offset points", va="center", fontsize=8.5, fontweight="bold", color=cor)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    r, v, s = t.cambio(), t.variacao_12m(), t.estado_sgs()
    u = r[-1]["mes"]
    w = t.variacao_12m(u)
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    V = {x["serie"]: x for x in v}
    m = v[0]["mes"]
    verbo = "valoriza" if V["eer_real"]["variacao"] > 0 else "desvaloriza"
    print(desenhar(
        r, [("eer_dolar", "Efetivo do dólar", CIANO, "-", 2.0), ("eer_real", "Efetivo do real", NAVY, "-", 2.4),
            ("dxy", "DXY", CINZA, "--", 1.6)],
        f"Em 12 meses até {per(m)}, o real se {verbo} {fmt(abs(V['eer_real']['variacao']))}% e o dólar "
        f"efetivo varia {fmt(V['eer_dolar']['variacao'])}%",
        f"Câmbio efetivo nominal amplo e DXY (média mensal), {per(r[0]['mes'])} a {per(u)} · índice, "
        "2020 = 100 · alta é valorização da moeda", "BIS, WS_EER; Yahoo Finance, DX-Y.NYB (não oficial)",
        SAIDA / "graficos" / f"cambio-efetivo-{u}.png", 2, 34))
    a, b = r[-2]["dolar"], r[-1]["dolar"]
    print(desenhar(
        r, [("dolar", "Dólar", NAVY, "-", 2.2)],
        f"Dólar médio vai de R\\$ {fmt(a, 2)} em {per(r[-2]['mes'])} para R\\$ {fmt(b, 2)} em {per(u)}",
        f"Dólar comercial, venda, média dos dias úteis do mês, {per(r[0]['mes'])} a {per(u)} · em R\\$ · "
        "mês corrente fora, por estar incompleto", "Banco Central, SGS, série 1",
        SAIDA / "graficos" / f"dolar-reais-{u}.png", 2, 10))
    f = lambda x, c: "sem dado" if x is None else fmt(x, c)  # noqa: E731
    out = []
    for tab in (v, w):
        mm = tab[0]["mes"]
        out += [f"| Série | {per(str(int(mm) - 100))} | {per(mm)} | Variação em 12 meses (%) |",
                "|---|---:|---:|---:|"]
        for x in tab:
            c = 2 if x["serie"] != "dolar" else 4
            out.append(f"| {x['nome']} | {f(x['ano_antes'], c)} | {f(x['atual'], c)} | "
                       f"{f(x['variacao'], 2)} |")
        out.append("")
    R = {x["mes"]: x for x in r}
    out += [f"| De {per(m)} a {per(u)} | Variação (%) |", "|---|---:|",
            f"| DXY | {fmt((R[u]['dxy'] / R[m]['dxy'] - 1) * 100, 2)} |",
            f"| Dólar em reais | {fmt((R[u]['dolar'] / R[m]['dolar'] - 1) * 100, 2)} |", "",
            f"SGS 1: último mês {per(s['mes'])}, {'incompleto' if s['incompleto'] else 'completo'} "
            f"({s['dias']} dias, até {'/'.join(s['ultima_data'].split('-')[::-1])})."]
    (SAIDA / "tabelas" / f"cambio-{u}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
