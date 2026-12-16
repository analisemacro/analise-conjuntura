"""Gráficos: as duas dívidas em % do PIB e o primário efetivo contra o que estabiliza a dívida.

Usa divida_pib e primario_estabilizador (fiscal_tools.py) e a skill graficos-conjuntura
(linha com a bolinha e o último valor na ponta).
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
    (SAIDA / "graficos").mkdir(exist_ok=True)
    dv = f.divida_pib()
    u = dv[-1]
    a = next(x for x in dv if x["mes"] == f._mes_antes(u["mes"], 12))
    print(grafico(
        dv, "Dívida pública", campo=["dbgg", "dlsp"], tipo="linha", unidade="% do PIB",
        arquivo=str(SAIDA / "graficos" / f"divida-pib-{u['mes']}.png"),
        nomes={"dbgg": "Dívida bruta do governo geral", "dlsp": "Dívida líquida do setor público"},
        descricao="Dívida bruta do governo geral e dívida líquida do setor público consolidado",
        titulo=(f"Dívida bruta sobe {fmt(u['dbgg'] - a['dbgg'])} p.p. e líquida "
                f"{fmt(u['dlsp'] - a['dlsp'])} p.p. do PIB em 12 meses até {periodo(u)}"),
    ))
    ps = f.primario_estabilizador()
    v = ps[-1]
    print(grafico(
        ps, "Setor público consolidado", campo=["estabilizador", "efetivo"], tipo="linha",
        unidade="% do PIB", arquivo=str(SAIDA / "graficos" / f"primario-estabilizador-{v['mes']}.png"),
        nomes={"estabilizador": "Primário que estabiliza a dívida líquida",
               "efetivo": "Primário efetivo em 12 meses"},
        descricao="Primário que estabiliza a dívida líquida, s* = (r − g)/(1 + g) × d, e primário efetivo",
        titulo=(f"Para a dívida líquida parar de subir, o primário teria de ser de "
                f"{fmt(v['estabilizador'])}% do PIB; foi de {fmt(v['efetivo'])}%"),
    ))
