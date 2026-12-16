"""Gráfico: receita líquida e despesa total do Governo Central em 12 meses, em % do PIB.

Usa receita_despesa_pib (fiscal_tools.py) e a skill graficos-conjuntura (linha com a bolinha
e o último valor na ponta).
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "fiscal"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import fiscal_tools as f  # noqa: E402
from estilo import fmt, grafico, periodo  # noqa: E402

if __name__ == "__main__":
    regs = f.receita_despesa_pib()
    u = regs[-1]
    (SAIDA / "graficos").mkdir(exist_ok=True)
    arquivo = SAIDA / "graficos" / f"receita-despesa-pib-{u['mes']}.png"
    print(grafico(
        regs, "Governo Central", campo=["despesa_total", "receita_liquida"], tipo="linha",
        unidade="% do PIB", arquivo=str(arquivo),
        nomes={"despesa_total": "Despesa total", "receita_liquida": "Receita líquida"},
        descricao="Receita líquida e despesa total acumuladas em 12 meses",
        titulo=(f"Despesa em {fmt(u['despesa_total'])}% do PIB e receita em "
                f"{fmt(u['receita_liquida'])}% em 12 meses até {periodo(u)}"),
    ))
