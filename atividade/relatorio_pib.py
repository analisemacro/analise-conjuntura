"""Relatório de conjuntura do PIB do último trimestre divulgado.

Usa as tools de pib_tools.py e a skill relatorio-conjuntura. Os números do texto saem
dos próprios registros, formatados com a mesma função dos gráficos e das tabelas.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "atividade"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import pib_tools as p  # noqa: E402
from montar import analise, gerar, periodo, tabela_grupo, tabela_serie  # noqa: E402
from estilo import fmt  # noqa: E402

PASTA = SAIDA / "relatorio" / "pib"  # um relatório por subpasta: o bloco tem mais de um


def ultimo(registros, grupo=None):
    """Registro do último período (de um setor/componente, se informado)."""
    if grupo:
        registros = [r for r in registros if grupo in (r.get("setor"), r.get("componente"))]
    return max(registros, key=lambda r: r["trimestre"])


def no(registros, trimestre, grupo=None):
    return next(r for r in registros if r["trimestre"] == trimestre
                and (grupo is None or grupo in (r.get("setor"), r.get("componente"))))


# ------------------------------------------------------------------ coleta
taxas = p.taxas_pib()
oferta = p.taxas_componentes("oferta")
contrib = p.contribuicoes_pib("demanda", "202301")
investimento = p.taxa_investimento("201001")

t = ultimo(taxas)
T = t["trimestre"]
ant = taxas[-2]
um_ano = no(taxas, f"{int(T[:4]) - 1}{T[4:]}")
rot, rot_ant, rot_ano = periodo(t), periodo(ant), periodo(um_ano)

# ------------------------------------------------------------------ seções
margens_ano = [r for r in taxas if r["trimestre"][:4] == str(int(T[:4]) - 1)]
mn = min(margens_ano, key=lambda r: r["margem"])
mx = max(margens_ano, key=lambda r: r["margem"])
sec_margem = analise(
    "Crescimento na margem", p.taxas_pib, taxas,
    f"Na série com ajuste sazonal, o PIB variou {fmt(t['margem'])}% em {rot} sobre o "
    f"trimestre anterior, depois de {fmt(ant['margem'])}% em {rot_ant}. Nos quatro trimestres "
    f"de {int(T[:4]) - 1}, a margem ficou entre {fmt(mn['margem'])}% ({periodo(mn)}) e "
    f"{fmt(mx['margem'])}% ({periodo(mx)}).",
    PASTA, tabela=tabela_serie(taxas, ["margem"], n=6, legenda="Variação na margem, em %"),
    indicador="PIB", campo="margem", inicio="202201",
    titulo_grafico=f"PIB {'cresce' if t['margem'] > 0 else 'recua'} {fmt(abs(t['margem']))}% na margem em {rot}",
)

sec_interanual = analise(
    "Crescimento interanual e acumulado", p.taxas_pib, taxas,
    f"Contra {rot_ano}, o PIB variou {fmt(t['interanual'])}%, ante {fmt(ant['interanual'])}% "
    f"na mesma comparação em {rot_ant}. A taxa acumulada em 4 trimestres passou de "
    f"{fmt(ant['acumulada_4t'])}% para {fmt(t['acumulada_4t'])}%, e a acumulada no ano está em "
    f"{fmt(t['acumulada_ano'])}%.",
    PASTA, tabela=tabela_serie(taxas, ["interanual", "acumulada_4t", "acumulada_ano"], n=4,
                               legenda="Taxas sem ajuste sazonal, em %"),
    indicador="PIB", campo=["interanual", "acumulada_4t"], inicio="201501",
    titulo_grafico="Acumulado em 4 trimestres desacelera desde o início de 2025",
)

o_ult = [r for r in oferta if r["trimestre"] == T and r["setor"] != "pib"]
lider = max(o_ult, key=lambda r: r["interanual"])
ag, ind, srv = (ultimo(oferta, s) for s in ("agropecuaria", "industria", "servicos"))
sec_oferta = analise(
    "Oferta: setores", p.taxas_componentes, oferta,
    f"Pela ótica da oferta, a maior variação interanual em {rot} foi a da "
    f"{lider['setor'].replace('agropecuaria', 'agropecuária')}, de {fmt(lider['interanual'])}%. "
    f"A indústria variou {fmt(ind['interanual'])}% e os serviços, {fmt(srv['interanual'])}%. "
    f"Na margem, a agropecuária variou {fmt(ag['margem'])}%, a indústria {fmt(ind['margem'])}% "
    f"e os serviços {fmt(srv['margem'])}%. Os impostos não têm série com ajuste sazonal e "
    f"ficam sem margem.",
    PASTA, tabela=tabela_grupo(oferta, ["margem", "interanual", "acumulada_4t"],
                               legenda=f"Taxas por setor em {rot}, em %"),
    indicador="PIB", campo="interanual", inicio="202201",
    titulo_grafico="Agropecuária tem a maior alta interanual da oferta",
)

c = {r["componente"]: r for r in contrib if r["trimestre"] == T}
sec_demanda = analise(
    "Demanda: contribuições para o crescimento", p.contribuicoes_pib, contrib,
    f"Dos {fmt(c['pib']['variacao'])}% de variação interanual do PIB em {rot}, a exportação "
    f"contribuiu com {fmt(c['exportacao']['contribuicao'])} p.p. e o consumo do governo com "
    f"{fmt(c['governo']['contribuicao'])} p.p. O consumo das famílias, com peso de "
    f"{fmt(c['familias']['peso'])}% do PIB, contribuiu com {fmt(c['familias']['contribuicao'])} p.p., "
    f"porque variou {fmt(c['familias']['variacao'])}%. A importação retirou "
    f"{fmt(abs(c['importacao']['contribuicao']))} p.p. O resíduo, de "
    f"{fmt(c['residuo']['contribuicao'])} p.p., reúne a variação de estoques, que não tem série "
    f"em volume, e a diferença criada pelo encadeamento dos índices.",
    PASTA, tabela=tabela_grupo(contrib, ["peso", "variacao", "contribuicao"],
                               legenda=f"Contribuições em {rot}",
                               rotulos={"peso": "Peso (%)", "variacao": "Variação (%)",
                                        "contribuicao": "Contribuição (p.p.)"}),
    indicador="PIB", inicio="202301",
    titulo_grafico="Exportação e governo sustentam o PIB pela demanda",
)

inv = ultimo(investimento)
inv_ano = no(investimento, um_ano["trimestre"])
sec_invest = analise(
    "Taxa de investimento", p.taxa_investimento, investimento,
    f"A FBCF somou {fmt(inv['taxa_investimento'])}% do PIB nos 4 trimestres encerrados em "
    f"{rot}, ante {fmt(inv_ano['taxa_investimento'])}% em {rot_ano}. As duas séries estão a "
    f"preços correntes, por isso a taxa reflete também a variação dos preços do investimento "
    f"em relação aos do PIB.",
    PASTA, tabela=tabela_serie(investimento, ["taxa_investimento"], n=5,
                               legenda="FBCF sobre o PIB, acumulados em 4 trimestres, em %"),
    indicador="PIB",
    titulo_grafico="Taxa de investimento recua em 2026",
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"O PIB variou {fmt(t['margem'])}% em {rot} sobre o trimestre anterior, na série com "
    f"ajuste sazonal, depois de {fmt(ant['margem'])}% em {rot_ant}.",
    f"Contra {rot_ano}, a variação foi de {fmt(t['interanual'])}%; em 4 trimestres, de "
    f"{fmt(t['acumulada_4t'])}%, e no ano, de {fmt(t['acumulada_ano'])}%.",
    f"Pela demanda, a exportação ({fmt(c['exportacao']['contribuicao'])} p.p.) e o governo "
    f"({fmt(c['governo']['contribuicao'])} p.p.) tiveram as maiores contribuições; pela oferta, "
    f"a agropecuária teve a maior variação, de {fmt(ag['interanual'])}%.",
]

if __name__ == "__main__":
    arquivos = gerar(
        PASTA, "PIB", taxas, resumo,
        [sec_margem, sec_interanual, sec_oferta, sec_demanda, sec_invest],
        autor="Análise Macro",
        tabela_resumo=tabela_serie(taxas, ["margem", "interanual", "acumulada_4t", "acumulada_ano"],
                                   n=4, legenda="Principais taxas do PIB, em %"),
    )
    for a in arquivos:
        print(a)
