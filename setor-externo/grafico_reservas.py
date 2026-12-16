"""Gráficos: reservas internacionais, reservas em meses de importação e dólar médio mensal desde
2008. Usa reservas_cambio (externo_tools.py) e o estilo da skill graficos-conjuntura."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "setor-externo"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import externo_tools as x  # noqa: E402
from estilo import (AMBAR, NAVY, _figura, _moldura, _rotulos_x, _salvar, fmt, periodo)  # noqa: E402


def linha(regs, campo, casas, titulo, subtitulo, fonte, arquivo):
    pts = [r for r in regs if r[campo] is not None]
    xs, ys = list(range(len(pts))), [r[campo] for r in pts]
    fig, (ax,) = _figura()
    ax.plot(xs, ys, color=NAVY, linewidth=2.2)
    ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(fmt(ys[-1], casas), (xs[-1], ys[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", fontsize=10.5, fontweight="bold", color=NAVY)
    _rotulos_x(ax, [periodo(r) for r in pts])
    ax.set_xlim(-1, len(pts) + 10)
    _moldura(fig, titulo, subtitulo, fonte)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    r = x.reservas_cambio()
    u, a = r[-1], r[-13]
    m = [q for q in r if q["meses_importacao"] is not None]
    um, am = m[-1], m[-13]
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    per = f"jan/2008 a {periodo(u)}"
    verbo = "sobe" if u["dolar"] > a["dolar"] else "cai"
    print(linha(r, "reservas", 1, f"Reservas internacionais de US\\$ {fmt(u['reservas'])} bi em "
                f"{periodo(u)}", f"Conceito liquidez, último dia útil do mês, {per} · em US\\$ bilhões",
                "Banco Central, SGS, série 13982", SAIDA / "graficos" / f"reservas-{u['mes']}.png"))
    print(linha(r, "meses_importacao", 1, f"Reservas pagam {fmt(um['meses_importacao'])} meses de "
                f"importação de bens em {periodo(um)}",
                f"Reservas do último dia útil ÷ importação média mensal dos 12 meses, jan/2008 a "
                f"{periodo(um)} · em meses", "Banco Central, SGS, séries 13982 e 22709",
                SAIDA / "graficos" / f"reservas-meses-importacao-{um['mes']}.png"))
    print(linha(r, "dolar", 2, f"Dólar médio {verbo} de R\\$ {fmt(a['dolar'], 2)} para "
                f"R\\$ {fmt(u['dolar'], 2)} em um ano", f"Dólar americano, venda, média dos dias úteis "
                f"do mês, {per} · em R\\$", "Banco Central, SGS, série 1",
                SAIDA / "graficos" / f"dolar-{u['mes']}.png"))
    mx, mn = max(r, key=lambda q: q["reservas"]), min(r, key=lambda q: q["reservas"])
    xm, nm = max(m, key=lambda q: q["meses_importacao"]), min(m, key=lambda q: q["meses_importacao"])
    xd, nd = max(r, key=lambda q: q["dolar"]), min(r, key=lambda q: q["dolar"])
    e = lambda q, k, c: f"{fmt(q[k], c)} ({periodo(q)})"  # noqa: E731
    out = ["| Medida | Último mês | Um ano antes | Máximo desde 2008 | Mínimo desde 2008 |",
           "|---|---:|---:|---:|---:|",
           f"| Reservas (US$ bi) | {e(u, 'reservas', 1)} | {e(a, 'reservas', 1)} | "
           f"{e(mx, 'reservas', 1)} | {e(mn, 'reservas', 1)} |",
           f"| Importação média mensal (US$ bi) | {e(um, 'importacao_media', 1)} | "
           f"{e(am, 'importacao_media', 1)} | | |",
           f"| Reservas em meses de importação | {e(um, 'meses_importacao', 1)} | "
           f"{e(am, 'meses_importacao', 1)} | {e(xm, 'meses_importacao', 1)} | "
           f"{e(nm, 'meses_importacao', 1)} |",
           f"| Dólar médio (R$) | {e(u, 'dolar', 2)} | {e(a, 'dolar', 2)} | {e(xd, 'dolar', 2)} | "
           f"{e(nd, 'dolar', 2)} |"]
    (SAIDA / "tabelas" / f"reservas-{u['mes']}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    print(len(r), len(m), u["dia_reservas"], "dias/mês mín", min(q["dias_dolar"] for q in r))
    for q in r[-14:]:
        print(q["mes"], q["dia_reservas"], round(q["reservas"], 1), round(q["dolar"], 4), q["dias_dolar"])
