"""Painel: mediana semanal do Focus desde jan/2024 para IPCA, PIB, câmbio e Selic, uma linha por
ano de referência (anterior, corrente e seguinte), bolinha no último valor.

Usa serie_semanal, sequencia_revisoes e sem_revisao_contraria (expectativas_tools.py) e as cores
da skill graficos-conjuntura. Grava também tabelas/revisoes-<data>.md com as sequências.
"""

import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

import expectativas_tools as e  # noqa: E402
from estilo import (ALTURA_PX, AMBAR, CIANO, CINZA, DPI, FUNDO, GRADE, LARGURA_PX, NAVY,  # noqa: E402
                    _salvar, fmt)

TITULOS = {"IPCA": "IPCA (% no ano)", "PIB Total": "PIB (% no ano)",
           "Câmbio": r"Câmbio (R\$/US\$, fim do ano)", "Selic": "Selic (% a.a., fim do ano)"}


from comum.datas import data_br as br  # noqa: E402


def painel(series: dict, anos: tuple[str, str, str], arquivo: Path) -> Path:
    plt.rcParams.update({"font.family": "sans-serif",
                         "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"]})
    fig, eixos = plt.subplots(2, 2, figsize=(LARGURA_PX / DPI, ALTURA_PX * 1.45 / DPI), dpi=DPI)
    fig.patch.set_facecolor(FUNDO)
    estilos = {anos[0]: (CINZA, "--", 1.4), anos[1]: (CIANO, "-", 1.8), anos[2]: (NAVY, "-", 2.3)}
    for ax, (ind, serie) in zip(eixos.flat, series.items()):
        ax.set_facecolor(FUNDO)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_color(CINZA)
        ax.tick_params(colors=CINZA, labelsize=8.5)
        ax.grid(axis="y", color=GRADE, linewidth=0.8)
        ax.set_axisbelow(True)
        casas = 2
        pontas = []
        for ano in anos:
            s = [x for x in serie if x["ano"] == ano]
            xs = [date.fromisoformat(x["data"]) for x in s]
            ys = [x["mediana"] for x in s]
            cor, est, larg = estilos[ano]
            ax.plot(xs, ys, color=cor, linestyle=est, linewidth=larg, label=ano)
            ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=24, zorder=6, edgecolor="none")
            pontas.append((xs[-1], ys[-1], cor))
        # rótulos da ponta: afasta na vertical os que ficam a menos de 9 pontos um do outro
        fig.canvas.draw()
        tr = ax.transData
        ordem = sorted(pontas, key=lambda q: tr.transform((mdates.date2num(q[0]), q[1]))[1])
        alvo_ant = None
        for x, y, cor in ordem:
            py = tr.transform((mdates.date2num(x), y))[1]
            alvo = py if alvo_ant is None else max(py, alvo_ant + 12)
            dy = (alvo - py) * 72 / fig.dpi
            ax.annotate(fmt(y, casas), (x, y), xytext=(5, dy), textcoords="offset points",
                        va="center", fontsize=8, fontweight="bold", color=cor)
            alvo_ant = alvo
        ax.set_title(TITULOS[ind], loc="left", fontsize=10.5, fontweight="bold", color=NAVY)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v, 2 if ind == "Câmbio" else 1)))
        ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=(1, 7)))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
        ax.set_xlim(date(2024, 1, 1), date(2027, 3, 15))
    alcas = [plt.Line2D([], [], color=estilos[a][0], linestyle=estilos[a][1],
                        linewidth=estilos[a][2], label=f"Ano de referência {a}") for a in anos]
    fig.legend(handles=alcas, loc="upper left", bbox_to_anchor=(0.012, 0.865), ncol=3,
               frameon=False, fontsize=9.5, labelcolor=CINZA)
    ult = series["IPCA"][-1]["data"]
    fig.text(0.012, 0.965, f"Mercado revisa {anos[2]} para mais inflação, menos crescimento e "
             "juros mais altos", ha="left", va="top", fontsize=16, fontweight="bold", color=NAVY)
    fig.text(0.012, 0.915, f"Mediana do Focus na última data de cálculo de cada semana, "
             f"jan/2024 a {br(ult)} · baseCalculo 0", ha="left", va="top", fontsize=10.5,
             color=CINZA)
    fig.text(0.012, 0.02, "Elaboração: Análise Macro · dados: Banco Central, Focus, API de "
             "Expectativas (Olinda), ExpectativasMercadoAnuais", ha="left", va="bottom",
             fontsize=8.5, color=CINZA)
    fig.subplots_adjust(left=0.05, right=0.95, top=0.79, bottom=0.08, hspace=0.38, wspace=0.14)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    a = int(e.ultima_data()[:4])
    anos = (str(a - 1), str(a), str(a + 1))
    series = {ind: e.serie_semanal(ind, anos) for ind in e.INDICADORES}
    ult = series["IPCA"][-1]["data"]
    (SAIDA / "graficos").mkdir(exist_ok=True)
    print(painel(series, anos, SAIDA / "graficos" / f"revisoes-semanais-{ult}.png"))
    linhas = ["| Indicador | Ano | Semanas seguidas na mesma direção (estrito) | Direção | "
              "Semanas sem revisão contrária | Altas | Quedas | Sem mudança | De (data de cálculo) | "
              "Valor | Até (data de cálculo) | Valor |", "|---|---|---:|---|---:|---:|---:|---:|---|---:|---|---:|"]
    for ind, s in series.items():
        q, c = e.sequencia_revisoes(s, anos[2]), e.sem_revisao_contraria(s, anos[2])
        linhas.append(f"| {ind} | {anos[2]} | {q['semanas']} | {q['direcao']} | {c['semanas']} | "
                      f"{c['altas']} | {c['quedas']} | {c['estaveis']} | {br(c['desde'])} | "
                      f"{fmt(c['valor_inicio'], 2)} | {br(c['ate'])} | {fmt(c['valor_fim'], 2)} |")
    (SAIDA / "tabelas").mkdir(exist_ok=True)
    (SAIDA / "tabelas" / f"revisoes-{ult}.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
