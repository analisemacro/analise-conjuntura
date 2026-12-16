"""Relatório de conjuntura da PMC do último mês divulgado.

Usa as tools de pmc_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os
números do texto saem dos próprios registros, formatados com a mesma função dos gráficos
e das tabelas. Toda taxa diz de qual recorte veio (restrito ou ampliado).
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "atividade"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import pmc_tools as p  # noqa: E402
from montar import analise, gerar, tabela_grupo, tabela_serie  # noqa: E402
from estilo import _nome, fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio" / "pmc"  # um relatório por subpasta: o bloco tem mais de um
FONTE_DOIS = "IBGE, SIDRA, tabelas 8880 e 8881"


def no_mes(registros, mes, **filtro):
    return next(r for r in registros if r["mes"] == mes
                and all(r.get(k) == v for k, v in filtro.items()))


def juntar(series: dict[str, list[dict]], campo: str) -> list[dict]:
    """Junta o mesmo campo de dois recortes num registro por mês: {"mes", "restrito", "ampliado"}."""
    por_mes: dict[str, dict] = {}
    for recorte, registros in series.items():
        for r in registros:
            if r.get(campo) is not None:
                por_mes.setdefault(r["mes"], {"mes": r["mes"], "fonte": FONTE_DOIS})[recorte] = r[campo]
    return [por_mes[m] for m in sorted(por_mes) if len(por_mes[m]) == 2 + len(series)]


# ------------------------------------------------------------------ coleta
taxas = {rec: p.taxas_pmc(rec) for rec in ("restrito", "ampliado")}
ativ = p.taxas_atividades("ampliado")            # as 11 atividades; as taxas não mudam de recorte
contrib = p.contribuicoes_pmc("restrito", "202401")
indice = p.indice_pmc("ampliado", base="201912", inicio="201912")
for r in indice:                                 # o total aqui é o do ampliado: dizemos qual
    if r["atividade"] == "total":
        r["atividade"] = "ampliado"
medias = p.medias_moveis("restrito") + p.medias_moveis("ampliado")
nivel = {rec: [{"mes": r["mes"], "indice": r["valor"]}
               for r in p.coletar_pmc(rec, "com_ajuste", inicio="201901")]
         for rec in ("restrito", "ampliado")}

T = taxas["restrito"][-1]["mes"]
ant = p._deslocar(T, 1)
um_ano = p._deslocar(T, 12)
rot, rot_ant, rot_ano = (periodo({"mes": m}) for m in (T, ant, um_ano))
R = {rec: taxas[rec][-1] for rec in taxas}

# ------------------------------------------------------------------ 1. trajetória
traj = juntar(nivel, "indice")
tr = {r["mes"]: r for r in traj}
sec_traj = analise(
    "Trajetória do varejo restrito e do ampliado", p.coletar_pmc, traj,
    f"No índice de volume com ajuste sazonal (2022 = 100), o varejo restrito ficou em "
    f"{fmt(tr[T]['restrito'])} em {rot}, ante {fmt(tr[um_ano]['restrito'])} em {rot_ano}. "
    f"O varejo ampliado ficou em {fmt(tr[T]['ampliado'])}, ante {fmt(tr[um_ano]['ampliado'])} "
    f"no mesmo mês de {um_ano[:4]}. Os dois índices são calculados sobre conjuntos de atividades "
    f"diferentes; por isso comparamos a trajetória de cada um, e não o nível de um contra o outro.",
    PASTA,
    tabela={"colunas": ["Mês", "Varejo restrito", "Varejo ampliado"],
            "linhas": [[periodo(tr[m]), fmt(tr[m]["restrito"]), fmt(tr[m]["ampliado"])]
                       for m in (um_ano, p._deslocar(T, 2), ant, T)],
            "legenda": "Índice de volume com ajuste sazonal, 2022 = 100"},
    indicador="PMC", campo=["restrito", "ampliado"],
    unidade="índice, 2022 = 100", descricao="Volume de vendas com ajuste sazonal",
    titulo_grafico=f"Restrito e ampliado recuam ante o pico de {um_ano[:4]}"
    if tr[T]["restrito"] < tr[um_ano]["restrito"] else "Restrito e ampliado ficam acima do nível de um ano antes",
)

# ------------------------------------------------------------------ 2. as quatro taxas
ROTULOS = {"margem": "Margem (com ajuste)", "interanual": "Interanual",
           "acumulada_ano": "Acumulada no ano", "acumulada_12m": "Acumulada em 12 meses"}
tabela_taxas = {
    "colunas": ["Taxa", "Restrito", "Restrito (IBGE)", "Ampliado", "Ampliado (IBGE)"],
    "linhas": [[ROTULOS[k], fmt(R["restrito"][k]), fmt(R["restrito"][k + "_ibge"]),
                fmt(R["ampliado"][k]), fmt(R["ampliado"][k + "_ibge"])] for k in ROTULOS],
    "legenda": f"Taxas do volume de vendas em {rot}, em %: calculadas e publicadas pelo IBGE",
}
doze = juntar(taxas, "acumulada_12m")
sec_taxas = analise(
    "As quatro taxas do restrito e do ampliado", p.taxas_pmc, doze,
    f"Em {rot}, o varejo restrito variou {fmt(R['restrito']['margem'])}% sobre {rot_ant} "
    f"(com ajuste sazonal), {fmt(R['restrito']['interanual'])}% sobre {rot_ano}, "
    f"{fmt(R['restrito']['acumulada_ano'])}% no acumulado do ano e "
    f"{fmt(R['restrito']['acumulada_12m'])}% em 12 meses. No varejo ampliado, as mesmas taxas "
    f"foram {fmt(R['ampliado']['margem'])}%, {fmt(R['ampliado']['interanual'])}%, "
    f"{fmt(R['ampliado']['acumulada_ano'])}% e {fmt(R['ampliado']['acumulada_12m'])}%. "
    f"Calculamos as quatro taxas a partir dos índices e as conferimos com as publicadas pelo "
    f"IBGE, lado a lado na tabela: as diferenças ficam no arredondamento.",
    PASTA, tabela=tabela_taxas,
    indicador="PMC", campo=["restrito", "ampliado"], inicio="201901", unidade="%",
    descricao="Volume de vendas, variação acumulada em 12 meses",
    titulo_grafico="Acumulado em 12 meses do restrito e do ampliado desde 2019",
)

# ------------------------------------------------------------------ 3. taxas por atividade
ult = {r["atividade"]: r for r in ativ if r["mes"] == T}
ordem = list(p.PESOS["ampliado"])
tabela_ativ = {
    "colunas": ["Atividade", "Peso restrito", "Peso ampliado", "Margem", "Interanual",
                "12 meses"],
    "linhas": [[_nome(a),
                fmt(p.PESOS["restrito"][a], 2) if a in p.PESOS["restrito"] else "–",
                fmt(p.PESOS["ampliado"][a], 2),
                fmt(ult[a]["margem"]) if ult[a]["margem"] is not None else "–",
                fmt(ult[a]["interanual"]), fmt(ult[a]["acumulada_12m"])] for a in ordem],
    "legenda": f"Taxas por atividade em {rot} e pesos de volume na base 2022, em %",
}
alta = max(ordem, key=lambda a: ult[a]["interanual"])
baixa = min(ordem, key=lambda a: ult[a]["interanual"])
hiper = ult["hiper_alimentos"]
sec_ativ = analise(
    "Taxas por atividade", p.taxas_atividades, ativ,
    f"Na comparação com {rot_ano}, a maior variação foi a de {_nome(alta).lower()}, "
    f"{fmt(ult[alta]['interanual'])}%, com peso de {fmt(p.PESOS['restrito'].get(alta, p.PESOS['ampliado'][alta]), 2)}% "
    f"no {'restrito' if alta in p.PESOS['restrito'] else 'ampliado'}; a menor foi a de "
    f"{_nome(baixa).lower()}, {fmt(ult[baixa]['interanual'])}%. Hiper e supermercados, a "
    f"atividade de maior peso no restrito ({fmt(p.PESOS['restrito']['hiper_alimentos'], 2)}%) e no "
    f"ampliado ({fmt(p.PESOS['ampliado']['hiper_alimentos'], 2)}%), variaram "
    f"{fmt(hiper['interanual'])}% no interanual e {fmt(hiper['margem'])}% na margem. As taxas de "
    f"cada atividade são as mesmas nos dois recortes; muda o peso. O atacado alimentar não tem "
    f"série com ajuste sazonal e fica sem margem.",
    PASTA, tabela=tabela_ativ,
    indicador="PMC", campo="interanual", inicio="202301", unidade="%",
    descricao="Volume de vendas por atividade, variação contra o mesmo mês do ano anterior",
    titulo_grafico=f"{_nome(alta)} tem a maior alta interanual em {rot}",
)

# ------------------------------------------------------------------ 4. contribuições do restrito
c = {r["atividade"]: r for r in contrib if r["mes"] == T}
comps = [a for a in p.PESOS["restrito"]]
maior = max(comps, key=lambda a: c[a]["contribuicao"])
menor = min(comps, key=lambda a: c[a]["contribuicao"])
sec_contrib = analise(
    "Contribuições para o varejo restrito", p.contribuicoes_pmc, contrib,
    f"Dos {fmt(c['total']['variacao'])}% de variação interanual do varejo restrito em {rot}, "
    f"{_nome(maior).lower()} contribuiu com {fmt(c[maior]['contribuicao'])} p.p. e "
    f"{_nome(menor).lower()} com {fmt(c[menor]['contribuicao'])} p.p. Hiper e supermercados "
    f"contribuíram com {fmt(c['hiper_alimentos']['contribuicao'])} p.p. Usamos os pesos fixos da "
    f"base 2022; o IBGE encadeia os pesos mês a mês, e a diferença fica no resíduo, de "
    f"{fmt(c['residuo']['contribuicao'])} p.p.",
    PASTA, tabela=tabela_grupo(contrib, ["peso", "variacao", "contribuicao"],
                               legenda=f"Contribuições para o varejo restrito em {rot}",
                               rotulos={"peso": "Peso (%)", "variacao": "Variação (%)",
                                        "contribuicao": "Contribuição (p.p.)"}),
    indicador="PMC", descricao="Varejo restrito, contribuição para a variação interanual",
    titulo_grafico=f"{_nome(maior)} dá a maior contribuição ao restrito em {rot}",
)

# ------------------------------------------------------------------ 5. número-índice
ix = {r["atividade"]: r for r in indice if r["mes"] == T}
acima = sorted(a for a in ix if a != "ampliado" and ix[a]["indice"] >= 100)
topo = max((a for a in ix if a != "ampliado"), key=lambda a: ix[a]["indice"])
fundo = min((a for a in ix if a != "ampliado"), key=lambda a: ix[a]["indice"])
sec_indice = analise(
    "Número-índice das atividades, dezembro de 2019 = 100", p.indice_pmc, indice,
    f"Com dezembro de 2019 = 100, o varejo ampliado está em {fmt(ix['ampliado']['indice'])} em "
    f"{rot}. Das {len(ix) - 1} atividades com ajuste sazonal, {len(acima)} estão acima do nível "
    f"de dezembro de 2019. A de maior índice é {_nome(topo).lower()}, em "
    f"{fmt(ix[topo]['indice'])}, e a de menor é {_nome(fundo).lower()}, em "
    f"{fmt(ix[fundo]['indice'])}. O atacado alimentar fica de fora, porque começa em 2022 e não "
    f"tem série com ajuste.",
    PASTA, tabela=tabela_grupo(indice, ["indice"],
                               legenda=f"Índice com ajuste sazonal em {rot}, dezembro de 2019 = 100",
                               rotulos={"indice": "Índice"}),
    indicador="PMC", campo="indice", unidade="índice, dez/2019 = 100",
    descricao="Volume de vendas com ajuste sazonal, por atividade e total do ampliado",
    titulo_grafico=f"{_nome(topo)} lidera; {_nome(fundo).lower()} fica abaixo de 2019",
)

# ------------------------------------------------------------------ 6. médias móveis
m = {rec: no_mes(medias, T, recorte=rec) for rec in ("restrito", "ampliado")}
m_ant3 = {rec: no_mes(medias, p._deslocar(T, 3), recorte=rec) for rec in m}
sec_medias = analise(
    "Médias móveis de 3 e de 6 meses", p.medias_moveis, medias,
    f"No varejo restrito, a média móvel de 3 meses do índice com ajuste ficou em "
    f"{fmt(m['restrito']['mm3'])} em {rot} e a de 6 meses em {fmt(m['restrito']['mm6'])}. No "
    f"varejo ampliado, as duas ficaram em {fmt(m['ampliado']['mm3'])} e "
    f"{fmt(m['ampliado']['mm6'])}. Nos dois recortes, a média de 3 meses está "
    f"{'abaixo' if all(m[r]['mm3'] < m[r]['mm6'] for r in m) else 'acima' if all(m[r]['mm3'] > m[r]['mm6'] for r in m) else 'em posições diferentes'} "
    f"da de 6 meses: os meses mais recentes têm nível "
    f"{'menor' if all(m[r]['mm3'] < m[r]['mm6'] for r in m) else 'maior'} que os anteriores.",
    PASTA,
    tabela={"colunas": ["Recorte", "Mês", "Índice", "Média de 3 meses", "Média de 6 meses"],
            "linhas": [[_nome(rec), periodo(r), fmt(r["indice"]), fmt(r["mm3"]), fmt(r["mm6"])]
                       for rec in ("restrito", "ampliado") for r in (m_ant3[rec], m[rec])],
            "legenda": "Índice de volume com ajuste sazonal e médias móveis, 2022 = 100"},
    indicador="PMC", campo=["mm3", "mm6"], inicio="202401", unidade="índice, 2022 = 100",
    titulo_grafico="Médias móveis do restrito e do ampliado desde 2024",
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Varejo restrito: {fmt(R['restrito']['margem'])}% na margem, "
    f"{fmt(R['restrito']['interanual'])}% sobre {rot_ano} e {fmt(R['restrito']['acumulada_12m'])}% "
    f"em 12 meses.",
    f"Varejo ampliado: {fmt(R['ampliado']['margem'])}% na margem, "
    f"{fmt(R['ampliado']['interanual'])}% sobre {rot_ano} e {fmt(R['ampliado']['acumulada_12m'])}% "
    f"em 12 meses.",
    f"No varejo restrito, {_nome(maior).lower()} deu a maior contribuição "
    f"({fmt(c[maior]['contribuicao'])} p.p.) e {_nome(menor).lower()} a menor "
    f"({fmt(c[menor]['contribuicao'])} p.p.).",
]
tabela_resumo = {
    "colunas": ["Recorte", "Margem", "Interanual", "Acumulada no ano", "12 meses"],
    "linhas": [[_nome(rec), fmt(R[rec]["margem"]), fmt(R[rec]["interanual"]),
                fmt(R[rec]["acumulada_ano"]), fmt(R[rec]["acumulada_12m"])]
               for rec in ("restrito", "ampliado")],
    "legenda": f"Principais taxas do volume de vendas em {rot}, em %",
}

if __name__ == "__main__":
    arquivos = gerar(PASTA, "PMC", taxas["restrito"], resumo,
                     [sec_traj, sec_taxas, sec_ativ, sec_contrib, sec_indice, sec_medias],
                     tabela_resumo=tabela_resumo)
    for a in arquivos:
        print(a)
