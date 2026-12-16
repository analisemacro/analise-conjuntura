"""Gráfico e tabela: mediana da Selic esperada por reunião do Copom na última data de cálculo e
quatro semanas antes, contra a Selic meta vigente. Usa selic_por_reuniao (expectativas_tools.py)
e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import expectativas_tools as e  # noqa: E402
from estilo import AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _salvar, fmt  # noqa: E402


from comum.datas import data_br as br  # noqa: E402


def grafico(antes: list[dict], agora: list[dict], arquivo: Path) -> Path:
    chaves = sorted({(r["ano"], r["numero"]) for r in antes + agora})
    rot = [f"R{n}/{str(a)[2:]}" for a, n in chaves]
    pos = {k: i for i, k in enumerate(chaves)}
    fig, (ax,) = _figura()
    meta = agora[0]["selic_vigente"]
    ax.axhline(meta, color=CINZA, linestyle="--", linewidth=1.2)
    ax.annotate(f"Selic atual {fmt(meta, 2)}", (0, meta), xytext=(0, 5), textcoords="offset points",
                fontsize=8.5, color=CINZA)
    for regs, cor, larg, nome in ((antes, CIANO, 1.8, br(antes[0]["data_calculo"])),
                                  (agora, NAVY, 2.4, br(agora[0]["data_calculo"]))):
        xs = [pos[(r["ano"], r["numero"])] for r in regs]
        ys = [r["mediana"] for r in regs]
        ax.step(xs, ys, where="mid", color=cor, linewidth=larg, label=f"Cálculo de {nome}")
        ax.scatter(xs, ys, color=cor, s=14, zorder=5)
        ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=40, zorder=6, edgecolor="none")
        ax.annotate(fmt(ys[-1], 2), (xs[-1], ys[-1]), xytext=(7, 0), textcoords="offset points",
                    va="center", fontsize=9.5, fontweight="bold", color=cor)
        p = next(r for r in regs if r["primeira_abaixo"])
        quebrada = abs(p["mediana"] * 4 - round(p["mediana"] * 4)) > 1e-9   # não é múltiplo de 0,25
        texto = (f"1ª mediana abaixo: {p['reuniao']} ({fmt(p['mediana'], 3)}, mercado dividido)"
                 if quebrada else f"1ª mediana abaixo: {p['reuniao']} ({fmt(p['mediana'], 2)})")
        ax.annotate(texto, (pos[(p["ano"], p["numero"])], p["mediana"]),
                    xytext=(10, 14) if cor == NAVY else (4, -26), textcoords="offset points",
                    fontsize=8.5, fontweight="bold", color=cor,
                    bbox={"boxstyle": "square,pad=0.15", "facecolor": "white", "edgecolor": "none"})
    ax.set_xticks(range(len(chaves)))
    ax.set_xticklabels(rot, fontsize=8.5)
    ax.set_xlim(-0.5, len(chaves) + 0.8)
    ax.yaxis.set_major_formatter(lambda v, _: fmt(v, 2))
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, frameon=False, fontsize=9.5,
              labelcolor=CINZA)
    pa, pn = (next(r for r in x if r["primeira_abaixo"]) for x in (antes, agora))
    _moldura(fig, f"Mercado adia o primeiro corte da Selic de {pa['reuniao']} para {pn['reuniao']}",
             "Mediana da Selic esperada por reunião do Copom, % a.a. · reuniões ainda não "
             "realizadas em cada data de cálculo · Focus, baseCalculo 0",
             "Banco Central, Focus, API de Expectativas (Olinda), ExpectativasMercadoSelic; "
             "SGS, série 432", legenda=True)
    return _salvar(fig, str(arquivo))


def tabela(antes: list[dict], agora: list[dict]) -> str:
    a = {r["reuniao"]: r for r in antes}
    n = {r["reuniao"]: r for r in agora}
    chaves = sorted(set(a) | set(n), key=lambda k: (int(k.split("/")[1]), int(k[1:].split("/")[0])))
    da, dn = br(antes[0]["data_calculo"]), br(agora[0]["data_calculo"])
    out = [f"Selic meta vigente: {fmt(antes[0]['selic_vigente'], 2)}% em {da} e "
           f"{fmt(agora[0]['selic_vigente'], 2)}% em {dn}. * = primeira mediana abaixo da Selic "
           "vigente.", "",
           f"| Reunião | Mediana em {da} (% a.a.) | Mediana em {dn} (% a.a.) | Diferença (p.p.) | "
           f"Respondentes em {dn} |", "|---|---:|---:|---:|---:|"]
    for k in chaves:
        va = a.get(k)
        vn = n.get(k)
        ta = "realizada (4/11/2026)" if va and not vn else (f"{fmt(va['mediana'], 3)}" if va else "—")
        if va and va["primeira_abaixo"]:
            ta += " *"
        tn = f"{fmt(vn['mediana'], 3)}" + (" *" if vn["primeira_abaixo"] else "") if vn else "—"
        dif = fmt(vn["mediana"] - va["mediana"], 3) if va and vn else "—"
        if va and not vn:
            ta, tn = f"{fmt(va['mediana'], 3)} *" if va["primeira_abaixo"] else fmt(va["mediana"], 3), \
                "realizada em 4/11/2026: 13,750 (manutenção)"
        out.append(f"| {k} | {ta} | {tn} | {dif} | {vn['respondentes'] if vn else '—'} |")
    return "\n".join(out)


if __name__ == "__main__":
    ag = e.ultima_data()
    an = e.data_anterior(ag)
    antes, agora = e.selic_por_reuniao(an), e.selic_por_reuniao(ag)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(grafico(antes, agora, SAIDA / "graficos" / f"selic-por-reuniao-{ag}.png"))
    t = tabela(antes, agora)
    (SAIDA / "tabelas" / f"selic-por-reuniao-{ag}.md").write_text(t + "\n", encoding="utf-8")
    print(t)
