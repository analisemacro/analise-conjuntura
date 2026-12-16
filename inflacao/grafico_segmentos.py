"""Gráficos: segmentos do IPCA em 12 meses desde 2010, um por classificação da NT 57 do BCB.

1. livres e monitorados (IPCA cheio tracejado como referência);
2. os três segmentos dos livres: alimentação no domicílio, serviços e bens industriais, com
   serviços subjacentes (EX3 Serviços) tracejado;
3. comercializáveis e não comercializáveis (divisão dos livres).
Usa segmentos_12m (inflacao_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import inflacao_tools as t  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x,  # noqa: E402
                    _salvar, fmt, periodo)
from grafico_indices import _espalhar  # noqa: E402

NOME = {k: n for k, (_, n) in t.SEGMENTOS.items()} | {"ipca": "IPCA"}
FONTE = "Banco Central, SGS, séries {} (12 meses: composição nossa)"


def linhas(regs, series, titulo, subtitulo, codigos, arquivo, casas=1):
    """series: [(campo, cor, estilo, largura)]."""
    xs = list(range(len(regs)))
    fig, (ax,) = _figura()
    ax.axhline(0, color=CINZA, linewidth=0.8)
    pontas = []
    for campo, cor, estilo, larg in series:
        ys = [r[campo] for r in regs]
        ax.plot(xs, ys, color=cor, linestyle=estilo, linewidth=larg, label=NOME[campo])
        pontas.append((ys[-1], cor, NOME[campo]))
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 36)
    fig.canvas.draw()
    for (y, cor, nome), dy in zip(pontas, _espalhar(ax, [p[0] for p in pontas])):
        ax.scatter([xs[-1]], [y], color=AMBAR, s=28, zorder=6, edgecolor="none")
        ax.annotate(f"{nome} {fmt(y, casas)}", (xs[-1], y), xytext=(8, dy), textcoords="offset points",
                    ha="left", va="center", fontsize=8.5, fontweight="bold", color=cor, zorder=7,
                    bbox={"boxstyle": "square,pad=0.1", "facecolor": "white", "edgecolor": "none"})
    ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=len(series), frameon=False,
              fontsize=9.5, labelcolor=CINZA, handlelength=2.4)
    _moldura(fig, titulo, subtitulo, FONTE.format(codigos), legenda=True)
    return _salvar(fig, str(arquivo))


def _maior(u, campos):
    return max(campos, key=lambda c: u[c])


def graficos(regs, pasta) -> list:
    """Os três gráficos (livres x monitorados, segmentos dos livres, comercializáveis)."""
    u = regs[-1]
    saida = []
    per = f"jan/2010 a {periodo(u)}"
    m = u["mes"]

    a = _maior(u, ["livres", "monitorados"])
    saida.append(linhas(regs, [("livres", NAVY, "-", 2.2), ("monitorados", CIANO, "-", 1.9),
                        ("ipca", CINZA, "--", 1.4)],
                 f"{NOME[a]} sobem mais que {NOME[({'livres', 'monitorados'} - {a}).pop()].lower()} "
                 f"em 12 meses",
                 f"IPCA por tipo de preço, variação acumulada em 12 meses, {per} · em %",
                 "11428, 4449 e 13522", pasta / f"segmentos-livres-monitorados-{m}.png"))

    tres = ["alimentacao_domicilio", "servicos", "industriais"]
    b = _maior(u, tres)
    saida.append(linhas(regs, [("alimentacao_domicilio", NAVY, "-", 2.0), ("servicos", CIANO, "-", 2.0),
                        ("industriais", CINZA, "-", 1.7), ("servicos_subjacentes", CIANO, ":", 1.8)],
                 "Alimentação no domicílio e serviços sobem mais que os bens industriais",
                 f"Segmentos dos preços livres, variação acumulada em 12 meses, {per} · em % "
                 "· serviços subjacentes = EX3 Serviços",
                 "27864, 10844, 27863 e 29683", pasta / f"segmentos-livres-{m}.png", casas=2))

    c = _maior(u, ["comercializaveis", "nao_comercializaveis"])
    saida.append(linhas(regs, [("comercializaveis", NAVY, "-", 2.0),
                        ("nao_comercializaveis", CIANO, "-", 2.0)],
                 f"{NOME[c]} sobem mais em 12 meses",
                 f"Preços livres por exposição ao comércio externo, variação acumulada em 12 meses, "
                 f"{per} · em %", "4447 e 4448", pasta / f"segmentos-comercializaveis-{m}.png"))
    return saida


if __name__ == "__main__":
    regs = t.segmentos_12m("201001")
    pasta = SAIDA / "graficos"
    pasta.mkdir(exist_ok=True)
    for p in graficos(regs, pasta):
        print(p)
    u, m = regs[-1], regs[-1]["mes"]
    for k in list(t.SEGMENTOS) + ["ipca"]:
        print(f"{NOME[k]:<26} {u[k]:6.2f}  um ano antes "
              f"{next(r[k] for r in regs if r['mes'] == t._mes_antes(m, 12)):6.2f}")
