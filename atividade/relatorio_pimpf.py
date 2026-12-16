"""Relatório de conjuntura da PIM-PF do último mês divulgado.

Usa as tools de pimpf_tools.py (e, por elas, a coletar_pib da pib_tools.py) e as skills
graficos-conjuntura e relatorio-conjuntura. Os números do texto saem dos registros,
formatados pela mesma função dos gráficos e das tabelas. Todo número da PIM-PF é de produção
física; os do PIB dizem que são do volume do PIB.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "atividade"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import pimpf_tools as p  # noqa: E402
from montar import (_resumo_docstring, analise, gerar, periodo_extenso,  # noqa: E402
                    tabela_grupo, tabela_livre, tabela_serie, titulo_tabela)
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio" / "pimpf"  # um relatório por subpasta: o bloco tem mais de um
IND = "PIM-PF"
NOMES = {
    "geral": "Indústria geral", "extrativa": "Extrativa", "transformacao": "Transformação",
    "bens_capital": "Bens de capital", "bens_intermediarios": "Intermediários",
    "duraveis": "Duráveis", "semi_nao_duraveis": "Semi e não duráveis",
    "nao_especificados": "Não especificados", "residuo": "Resíduo",
    "indice": "Índice de produção física", "difusao": "Difusão",
}
TEXTO = {
    "bens_capital": "bens de capital", "bens_intermediarios": "bens intermediários",
    "duraveis": "bens de consumo duráveis", "semi_nao_duraveis": "bens semiduráveis e não duráveis",
}


def variou(v: float) -> str:
    """'cresceu 1,2%', 'caiu 0,8%' ou 'ficou estável', com o número de fmt."""
    if fmt(v) == fmt(0):
        return "ficou estável"
    return f"{'cresceu' if v > 0 else 'caiu'} {fmt(abs(v))}%"


def distancia(indice: float) -> str:
    """'12,1% acima', '0,8% abaixo' ou 'no mesmo nível', para um índice com base = 100."""
    if fmt(indice - 100) == fmt(0):
        return "no mesmo nível"
    return f"{fmt(abs(indice - 100))}% {'acima' if indice > 100 else 'abaixo'}"


def trimestre_extenso(t: str) -> str:
    return f"{int(t[4:])}º trimestre de {t[:4]}"


# ------------------------------------------------------------------ coleta
ger = p.taxas_pimpf("geral")
ext = p.taxas_pimpf("extrativa")
tra = p.taxas_pimpf("transformacao")
cat = p.taxas_categorias()
nivel = p.coletar_pimpf("com_ajuste", ["geral"], inicio="201901")
contrib = p.contribuicoes_pimpf("secoes", "202301")
indice = p.indice_pimpf(None, base="201912", inicio="201912")
acum = p.acumulado_12m(None, inicio="201901")
difusao = p.difusao_pimpf("201901")
bk = p.bk_e_fbcf("201201")
pp = p.pimpf_e_pib("201201")

T = ger[-1]["mes"]
rot = periodo({"mes": T})
rot_ant = periodo({"mes": p._deslocar(T, 1)})
rot_ano = periodo({"mes": p._deslocar(T, 12)})
G, E, X = ger[-1], ext[-1], tra[-1]
margens = {r["mes"]: r["margem"] for r in ger}

# ------------------------------------------------------------------ 1. trajetória
traj = [{"mes": r["mes"], "setor": "geral", "indice": r["valor"], "margem": margens.get(r["mes"]),
         "fonte": "IBGE, SIDRA, tabela 8888"} for r in nivel]
pico = max(traj, key=lambda r: r["indice"])
quedas = 0
for r in reversed(traj):
    if r["margem"] is None or not fmt(r["margem"]).startswith("−"):
        break  # conta só as quedas que a tabela mostra como queda (0,0 não conta)
    quedas += 1
anterior = traj[-2]
sec_traj = analise(
    "Trajetória da indústria geral", p.coletar_pimpf, traj,
    f"Com ajuste sazonal, o índice de produção física da indústria geral ficou em "
    f"{fmt(traj[-1]['indice'])} em {rot} (2022 = 100): a produção física {variou(G['margem'])} "
    f"sobre {rot_ant}; em {rot_ant}, a margem havia sido de {fmt(anterior['margem'])}%. "
    + (f"É o {quedas}º mês seguido de queda na margem. " if quedas >= 2 else "")
    + (f"O maior nível da produção física desde 2019 foi o de {periodo(pico)}."
       if pico["mes"] != T else "É o maior nível da produção física desde 2019."),
    PASTA,
    tabela=tabela_serie(traj, ["indice", "margem"], n=6, indicador=IND,
                        descricao="produção física da indústria geral com ajuste sazonal",
                        unidade="índice (2022 = 100) e %",
                        rotulos={"indice": "Índice (2022 = 100)", "margem": "Margem (%)"}),
    indicador=IND, campo="indice", unidade="índice, 2022 = 100",
    descricao="Produção física da indústria geral com ajuste sazonal",
    nomes=NOMES,
    titulo_grafico=(f"Produção física da indústria cai pelo {quedas}º mês seguido" if quedas >= 2
                    else f"Produção física da indústria {'recua' if G['margem'] < 0 else 'avança'} "
                         f"{fmt(abs(G['margem']))}% em {rot}"),
)

# ------------------------------------------------------------------ 2. as quatro taxas
ROT = {"margem": "Margem (com ajuste)", "interanual": "Interanual",
       "acumulada_ano": "Acumulada no ano", "acumulada_12m": "Acumulada em 12 meses"}
tab_taxas = tabela_livre(
    ["Taxa", "Indústria geral", "Extrativa", "Transformação"],
    [[ROT[k], fmt(G[k]), fmt(E[k]), fmt(X[k])] for k in ROT],
    titulo_tabela(IND, ger, "as quatro taxas da produção física por seção", "%"),
    "IBGE, SIDRA, tabela 8888", sinal=[False, True, True, True])
doze = [{"mes": a["mes"], "extrativa": b["acumulada_12m"], "transformacao": c["acumulada_12m"],
         "geral": a["acumulada_12m"], "fonte": a["fonte"]}
        for a, b, c in zip(ger, ext, tra) if a["mes"] >= "201901"]
sec_taxas = analise(
    "As quatro taxas: indústria geral, extrativa e transformação", p.taxas_pimpf, doze,
    f"Em {rot}, a produção física da indústria geral {variou(G['margem'])} sobre {rot_ant} "
    f"(com ajuste sazonal) e {variou(G['interanual'])} sobre {rot_ano}; no acumulado do ano, "
    f"a variação é de {fmt(G['acumulada_ano'])}% e, em 12 meses, de {fmt(G['acumulada_12m'])}%. "
    f"A produção física da extrativa {variou(E['interanual'])} sobre {rot_ano} e acumula "
    f"{fmt(E['acumulada_12m'])}% em 12 meses; a da transformação {variou(X['interanual'])} "
    f"e acumula {fmt(X['acumulada_12m'])}%. A transformação tem peso de "
    f"{fmt(p.PESOS['transformacao'])}% na indústria geral, por isso a taxa da indústria geral fica mais perto da dela.",
    PASTA, tabela=tab_taxas,
    indicador=IND, campo=["extrativa", "transformacao", "geral"], unidade="%", nomes=NOMES,
    descricao="Produção física, variação acumulada em 12 meses",
    titulo_grafico=(f"Extrativa acumula {fmt(E['acumulada_12m'])}% em 12 meses; "
                    f"transformação, {fmt(X['acumulada_12m'])}%"),
)
sec_taxas["tabela"]["linhas"].append(["Peso na indústria geral (%)"]
                                     + [fmt(p.PESOS[s]) for s in ("geral", "extrativa", "transformacao")])
sec_taxas["tabela"]["neutras"] = [4]
sec_taxas["tabela"]["totais"] = [4]

# ------------------------------------------------------------------ 3. taxas por categoria
geral_cat = [{"mes": r["mes"], "setor": "geral", "peso": 100.0, "margem": r["margem"],
              "interanual": r["interanual"], "acumulada_12m": r["acumulada_12m"],
              "fonte": "IBGE, SIDRA, tabela 8888"} for r in ger]
cat_geral = cat + geral_cat
u = {r["setor"]: r for r in cat if r["mes"] == T}
alta = max(p.QUATRO, key=lambda c: u[c]["interanual"])
baixa = min(p.QUATRO, key=lambda c: u[c]["interanual"])
positivas_cat = [c for c in p.QUATRO if u[c]["interanual"] > 0]
sec_cat = analise(
    "Taxas por grande categoria", p.taxas_categorias, cat_geral,
    f"Sobre {rot_ano}, a maior variação da produção física foi a de {TEXTO[alta]}, que "
    f"{variou(u[alta]['interanual'])} com peso de {fmt(u[alta]['peso'])}% na indústria geral"
    + (", a única das quatro categorias em alta" if positivas_cat == [alta] else "")
    + f"; a menor foi a de {TEXTO[baixa]}, que {variou(u[baixa]['interanual'])} "
    f"(peso de {fmt(u[baixa]['peso'])}%). Na margem, com ajuste sazonal, a produção física de "
    f"bens de capital {variou(u['bens_capital']['margem'])} e a de bens intermediários, a "
    f"categoria de maior peso ({fmt(u['bens_intermediarios']['peso'])}%), "
    f"{variou(u['bens_intermediarios']['margem'])}.",
    PASTA,
    tabela=tabela_grupo(cat_geral, ["margem", "interanual", "acumulada_12m"], indicador=IND,
                        descricao="taxas da produção física por grande categoria", unidade="%",
                        nomes=NOMES, cabecalho="Categoria"),
    indicador=IND, campo="interanual", inicio="202401", unidade="%", nomes=NOMES,
    descricao="Produção física, variação contra o mesmo mês do ano anterior",
    titulo_grafico=(f"{NOMES[alta]}: a única categoria com produção maior que em {rot_ano}"
                    if positivas_cat == [alta]
                    else f"{NOMES[alta]} lidera a produção; {NOMES[baixa].lower()} tem a maior queda"),
)

# ------------------------------------------------------------------ 4. extrativa e transformação
ix = {r["setor"]: r for r in indice if r["mes"] == T}
c = {r["setor"]: r for r in contrib if r["mes"] == T}
largo = {}
for r in indice:
    largo.setdefault(r["mes"], {"mes": r["mes"], "fonte": r["fonte"]})[r["setor"]] = r["indice"]
indice_largo = [largo[m] for m in sorted(largo)]
combinado = [{"mes": T, "setor": s, "peso": p.PESOS.get(s), "indice": ix.get(s, {}).get("indice"),
              "variacao": c[s]["variacao"], "contribuicao": c[s]["contribuicao"],
              "fonte": c[s]["fonte"]} for s in ["extrativa", "transformacao", "residuo", "geral"]]
sec_secoes = analise(
    "Extrativa e transformação", p.indice_pimpf, indice_largo,
    f"Com dezembro de 2019 = 100, o índice de produção física da extrativa está em "
    f"{fmt(ix['extrativa']['indice'])} em {rot} e o da transformação em "
    f"{fmt(ix['transformacao']['indice'])}, ante {fmt(ix['geral']['indice'])} da indústria geral "
    f"(com ajuste sazonal). Na variação interanual da produção física da indústria geral, de "
    f"{fmt(c['geral']['variacao'])}%, a extrativa contribuiu com "
    f"{fmt(c['extrativa']['contribuicao'])} p.p. e a transformação com "
    f"{fmt(c['transformacao']['contribuicao'])} p.p. Usamos os pesos fixos da PIA 2019; como o "
    f"IBGE encadeia os pesos, a diferença fica no resíduo, de {fmt(c['residuo']['contribuicao'])} p.p.",
    PASTA,
    tabela=tabela_grupo(combinado, ["indice", "variacao", "contribuicao"], indicador=IND,
                        descricao="produção física e contribuições por seção",
                        unidade="índice (dez/2019 = 100), % e p.p.", nomes=NOMES,
                        cabecalho="Seção",
                        rotulos={"indice": "Índice (dez/2019 = 100)",
                                 "variacao": "Interanual (%)"}),
    indicador=IND, campo=["extrativa", "transformacao", "geral"],
    unidade="índice, dez/2019 = 100", nomes=NOMES,
    descricao="Produção física com ajuste sazonal",
    titulo_grafico=(f"Extrativa produz {distancia(ix['extrativa']['indice'])} de dez/2019; "
                    f"transformação, {distancia(ix['transformacao']['indice'])}"),
    outros_graficos=[{
        "registros": contrib, "tool": p.contribuicoes_pimpf, "nomes": NOMES,
        "descricao": "Produção física, contribuição para a variação interanual da indústria geral",
        "titulo": (f"Transformação tira {fmt(abs(c['transformacao']['contribuicao']))} p.p. da "
                   f"indústria em {rot}" if c["transformacao"]["contribuicao"] < 0 else
                   f"Transformação soma {fmt(c['transformacao']['contribuicao'])} p.p. à "
                   f"indústria em {rot}"),
    }],
)

# ------------------------------------------------------------------ 5. difusão
d, d_ant = difusao[-1], difusao[-2]
sec_difusao = analise(
    "Difusão", p.difusao_pimpf, difusao,
    f"Em {rot}, {d['positivas']} das {d['atividades']} atividades da transformação tiveram "
    f"produção física maior que em {rot_ano}: a difusão ficou em {fmt(d['difusao'])}%, ante "
    f"{fmt(d_ant['difusao'])}% em {rot_ant}. No mesmo mês, a produção física da indústria geral "
    f"{variou(d['interanual'])} sobre {rot_ano}. A difusão conta quantas atividades cresceram, e "
    f"não quanto: ela não depende dos pesos.",
    PASTA,
    tabela=tabela_serie(difusao, ["difusao", "positivas", "interanual"], n=6, indicador=IND,
                        descricao="difusão da produção física entre as 24 atividades",
                        unidade="%",
                        rotulos={"difusao": "Difusão (%)", "positivas": "Atividades em alta (de 24)",
                                 "interanual": "Indústria geral, interanual (%)"},
                        inteiros=("positivas",)),
    indicador=IND, campo="difusao", unidade="% das 24 atividades",
    descricao="Produção física, parcela das atividades com variação interanual positiva",
    titulo_grafico=f"{d['positivas']} das {d['atividades']} atividades produzem mais que em {rot_ano}",
)

# ------------------------------------------------------------------ 6. duráveis contra as outras
a_t = {r["setor"]: r["acumulada_12m"] for r in acum if r["mes"] == T}
a_a = {r["setor"]: r["acumulada_12m"] for r in acum if r["mes"] == p._deslocar(T, 12)}
ordem6 = p.QUATRO + ["geral"]
tab_dur = tabela_livre(
    ["Categoria", "Peso (%)", f"12 meses até {rot_ano}", f"12 meses até {rot}"],
    [[NOMES[s], fmt(p.PESOS[s]), fmt(a_a[s]), fmt(a_t[s])] for s in ordem6],
    titulo_tabela(IND, acum, "produção física acumulada em 12 meses, por categoria", "%"),
    "IBGE, SIDRA, tabelas 8887 e 8888", sinal=[False, False, True, True], totais=[4])
acima = [s for s in p.QUATRO if s != "duraveis" and a_t[s] < a_t["duraveis"]]
sec_dur = analise(
    "Duráveis contra as outras categorias", p.acumulado_12m, acum,
    f"Em 12 meses até {rot}, a produção física de bens de consumo duráveis acumula "
    f"{fmt(a_t['duraveis'])}%, ante {fmt(a_a['duraveis'])}% em 12 meses até {rot_ano}. "
    f"Na mesma medida, a produção física de bens de capital acumula {fmt(a_t['bens_capital'])}%, "
    f"a de bens intermediários {fmt(a_t['bens_intermediarios'])}% e a de bens semiduráveis e não "
    f"duráveis {fmt(a_t['semi_nao_duraveis'])}%; a indústria geral, {fmt(a_t['geral'])}%. "
    + (f"Os duráveis têm o maior acumulado das quatro categorias. " if len(acima) == 3 else "")
    + f"A categoria acompanha o crédito e a renda das famílias e pesa "
    f"{fmt(p.PESOS['duraveis'])}% na indústria geral.",
    PASTA, tabela=tab_dur,
    indicador=IND, campo="acumulada_12m", unidade="%", nomes=NOMES,
    descricao="Produção física, variação acumulada em 12 meses, por categoria",
    titulo_grafico=(f"Duráveis acumulam {fmt(a_t['duraveis'])}% em 12 meses; "
                    f"bens de capital, {fmt(a_t['bens_capital'])}%"),
)


# ------------------------------------------------------------------ 7 e 8. comparações com o PIB
def secao_pib(titulo, tool, registros, campo_pim, campo_pib, setor_tri, nome_pim, nome_pib,
              texto_pim, texto_pib, titulo_grafico):
    """Seção trimestral: interanual da PIM-PF contra a do PIB, com a correlação."""
    ultimo = registros[-1]
    corr = ultimo["correlacao"]
    tri = p.pimpf_trimestral(setor_tri, registros[-4]["trimestre"])
    extra = [r for r in tri if r["trimestre"] > ultimo["trimestre"] and r["interanual"] is not None]
    linhas = [[periodo(r), fmt(r[campo_pim]), fmt(r[campo_pib])] for r in registros[-4:]]
    linhas += [[periodo(r), fmt(r["interanual"]), "–"] for r in extra]
    linhas.append([f"Correlação, {periodo(registros[0])} a {periodo(ultimo)}", fmt(corr, 2), ""])
    tab = tabela_livre(
        ["Trimestre", nome_pim, nome_pib], linhas,
        f"{IND} e PIB, {trimestre_extenso(ultimo['trimestre'])}: variação contra o mesmo "
        f"trimestre do ano anterior, em %",
        registros[-1]["fonte"], sinal=[False, True, True],
        totais=[len(linhas) - 1], neutras=[len(linhas) - 1])
    leitura = (
        f"No {trimestre_extenso(ultimo['trimestre'])}, a produção física {texto_pim} "
        f"{variou(ultimo[campo_pim])} sobre o mesmo trimestre de {int(ultimo['trimestre'][:4]) - 1}, "
        f"e o volume {texto_pib} no PIB {variou(ultimo[campo_pib])}. "
        + (f"Com o {trimestre_extenso(extra[-1]['trimestre'])} já fechado na PIM-PF, a produção "
           f"física {texto_pim} {variou(extra[-1]['interanual'])}; o PIB desse trimestre ainda não "
           f"foi divulgado. " if extra else "")
        + f"De {periodo(registros[0])} a {periodo(ultimo)}, a correlação entre as duas variações "
        f"interanuais é de {fmt(corr, 2)}. Comparamos médias trimestrais do índice sem ajuste, "
        f"nunca a margem.")
    secao = analise(titulo, tool, registros, leitura, PASTA, tabela=tab,
                    indicador=IND, campo=[campo_pim, campo_pib], unidade="%",
                    nomes={campo_pim: nome_pim, campo_pib: nome_pib},
                    descricao=("Média trimestral da produção física e volume do PIB, variação "
                               "contra o mesmo trimestre do ano anterior"),
                    titulo_grafico=titulo_grafico.format(
                        corr=fmt(corr, 2), tri=periodo(ultimo),
                        pim=variou(ultimo[campo_pim]).replace("cresceu", "cresce").replace("caiu", "cai"),
                        pib=variou(ultimo[campo_pib]).replace("cresceu", "cresce").replace("caiu", "cai")))
    secao["tools_extras"].append(("pimpf_trimestral", _resumo_docstring(p.pimpf_trimestral)))
    return secao


sec_bk = secao_pib(
    "Bens de capital contra o investimento", p.bk_e_fbcf, bk, "bens_capital", "fbcf",
    "bens_capital", "Bens de capital, produção física", "FBCF, volume do PIB",
    "de bens de capital", "da formação bruta de capital fixo (FBCF)",
    "Em {tri}, a produção de bens de capital {pim} e a FBCF {pib}")
sec_pib = secao_pib(
    "PIM-PF contra o PIB industrial", p.pimpf_e_pib, pp, "pimpf", "pib",
    "transformacao", "Transformação, produção física", "Transformação, volume do PIB",
    "da transformação", "da indústria de transformação",
    "Transformação: em {tri}, PIM-PF {pim} e PIB {pib}; correlação de {corr}")

# ------------------------------------------------------------------ resumo
b, q = u["bens_capital"], u["duraveis"]
ub = bk[-1]
resumo = [
    f"Investimento: a produção física de bens de capital {variou(b['interanual'])} sobre "
    f"{rot_ano} e acumula {fmt(b['acumulada_12m'])}% em 12 meses; no "
    f"{trimestre_extenso(ub['trimestre'])}, ela {variou(ub['bens_capital'])} sobre o mesmo "
    f"trimestre de {int(ub['trimestre'][:4]) - 1}, e o volume da FBCF no PIB {variou(ub['fbcf'])}.",
    f"Consumo de duráveis: a produção física de bens de consumo duráveis {variou(q['interanual'])} "
    f"sobre {rot_ano} e acumula {fmt(q['acumulada_12m'])}% em 12 meses"
    + (", a única das quatro categorias em alta sobre o ano anterior." if positivas_cat == ["duraveis"]
       else "."),
    f"Difusão: {d['positivas']} das {d['atividades']} atividades tiveram produção física maior "
    f"que em {rot_ano} ({fmt(d['difusao'])}%), e a da indústria geral {variou(G['interanual'])}.",
]
tabela_resumo = tabela_livre(
    ["Série", "Margem", "Interanual", "Acumulada no ano", "12 meses"],
    [[NOMES[s], fmt(x["margem"]), fmt(x["interanual"]),
      fmt(x["acumulada_ano"]) if x.get("acumulada_ano") is not None else "–",
      fmt(x["acumulada_12m"])]
     for s, x in (("bens_capital", b), ("duraveis", q), ("geral", G))],
    titulo_tabela(IND, ger, "principais taxas da produção física", "%"),
    "IBGE, SIDRA, tabelas 8887 e 8888", sinal=[False, True, True, True, True], totais=[2])

if __name__ == "__main__":
    print(f"Último mês: {periodo_extenso(ger)}")
    arquivos = gerar(PASTA, IND, ger, resumo,
                     [sec_traj, sec_taxas, sec_cat, sec_secoes, sec_difusao, sec_dur, sec_bk,
                      sec_pib],
                     tabela_resumo=tabela_resumo)
    for a in arquivos:
        print(a)
