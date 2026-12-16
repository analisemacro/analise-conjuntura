"""Gráfico: IPCA esperado para o ano corrente + 3 (média mensal da mediana do Focus) contra a meta
desse ano, em degraus, com a área da distância e a bolinha no último valor. Usa
ipca_longo_prazo_mensal (expectativas_tools.py) e o estilo da skill graficos-conjuntura.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

import expectativas_tools as e  # noqa: E402
from estilo import (AMBAR, CIANO, CINZA, NAVY, _figura, _moldura, _rotulos_x, _salvar,  # noqa: E402
                    fmt, periodo)


def periodos_acima(regs: list[dict], limite: float = 1.0) -> list[tuple[str, str]]:
    """Períodos (mês inicial, mês final) com distância ≥ limite (tolerância de 1e-9)."""
    saida, ini, ant = [], None, None
    for r in regs:
        if r["distancia"] >= limite - 1e-9:
            ini = ini or r["mes"]
            ant = r["mes"]
        elif ini:
            saida.append((ini, ant))
            ini = None
    if ini:
        saida.append((ini, ant))
    return saida


def grafico(regs: list[dict], arquivo: Path) -> Path:
    xs = list(range(len(regs)))
    exp_, meta = [r["mediana"] for r in regs], [r["meta"] for r in regs]
    fig, (ax,) = _figura()
    ax.fill_between(xs, meta, exp_, where=[a >= b for a, b in zip(exp_, meta)], step="mid",
                    color=CIANO, alpha=0.25, linewidth=0, interpolate=True)
    ax.step(xs, meta, where="mid", color=CINZA, linestyle="--", linewidth=1.4)
    ax.plot(xs, exp_, color=NAVY, linewidth=2.2)
    for ini, fim in periodos_acima(regs):
        i0 = next(i for i, r in enumerate(regs) if r["mes"] == ini)
        i1 = next(i for i, r in enumerate(regs) if r["mes"] == fim)
        ax.axvspan(i0 - 0.5, i1 + 0.5, color=AMBAR, alpha=0.18, linewidth=0)
    u = regs[-1]
    ax.scatter([xs[-1]], [u["mediana"]], color=AMBAR, s=40, zorder=6, edgecolor="none")
    ax.annotate(f"{fmt(u['mediana'], 2)} ({u['ano_referencia']})", (xs[-1], u["mediana"]),
                xytext=(7, 4), textcoords="offset points", fontsize=9.5, fontweight="bold",
                color=NAVY)
    ax.annotate(f"meta {fmt(u['meta'], 1)}", (xs[-1], u["meta"]), xytext=(7, -2),
                textcoords="offset points", va="center", fontsize=9, color=CINZA)
    _rotulos_x(ax, [periodo(r) for r in regs])
    ax.set_xlim(-1, len(regs) + 16)
    alcas = [Line2D([], [], color=NAVY, linewidth=2.2, label="IPCA esperado, ano corrente + 3"),
             Line2D([], [], color=CINZA, linestyle="--", label="Meta do ano de referência"),
             Patch(color=CIANO, alpha=0.25, label="Distância até a meta"),
             Patch(color=AMBAR, alpha=0.3, label="Distância de 1 ponto")]
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=4, frameon=False,
              fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, f"IPCA esperado para {u['ano_referencia']} fica a quase 1 ponto da meta em "
                  f"{periodo(u)}, perto do máximo da série",
             f"Mediana do IPCA esperado para o ano da data de cálculo + 3, média mensal, "
             f"{periodo(regs[0])} a {periodo(u)} · em %",
             "Banco Central, Focus (Olinda), ExpectativasMercadoAnuais, baseCalculo 0; "
             "SGS, série 13521 (meta contínua de 3% desde 2025)", legenda=True)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    regs = e.ipca_longo_prazo_mensal(2010)
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(grafico(regs, SAIDA / "graficos" / f"ancoragem-ipca-t3-{regs[-1]['mes']}.png"))
    print(periodos_acima(regs))
