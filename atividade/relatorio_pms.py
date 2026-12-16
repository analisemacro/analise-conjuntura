"""Relatório de conjuntura da PMS do último mês divulgado.

Usa as tools de pms_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os
números do texto saem dos registros, formatados pela mesma função dos gráficos e das
tabelas, e todo número diz se é de volume ou de receita nominal.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "atividade"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import pms_tools as p  # noqa: E402
from montar import (analise, gerar, periodo_extenso, tabela_grupo, tabela_livre,  # noqa: E402
                    tabela_serie, titulo_tabela)
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio" / "pms"  # um relatório por subpasta: o bloco tem mais de um
IND = "PMS"
# Os nomes curtos "familias" e "informacao" também existem no PIB: aqui, os da PMS
NOMES = {
    "familias": "Prestados às famílias", "informacao": "Informação e comunicação",
    "profissionais": "Profissionais e administrativos", "transportes": "Transportes e correio",
    "outros": "Outros serviços", "total": "Total",
}


def nome(a: str) -> str:
    return NOMES[a].lower() if a != "total" else "o total"


# ------------------------------------------------------------------ coleta
vol = p.taxas_pms("volume")
rec = p.taxas_pms("receita")
ativ = p.taxas_atividades()
contrib = p.contribuicoes_pms("202201")
indice = p.indice_pms(base="201912", inicio="201912")
acum = p.acumulado_12m_atividades("202201")
medias = p.medias_moveis("total", [3, 6], inicio="202201")
difusao = p.difusao_pms("202301")

T = vol[-1]["mes"]
rot = periodo({"mes": T})
rot_ant = periodo({"mes": p._deslocar(T, 1)})
rot_ano = periodo({"mes": p._deslocar(T, 12)})
V, R = vol[-1], rec[-1]

# ------------------------------------------------------------------ 1. trajetória e médias
m = medias[-1]
m3 = next(r for r in medias if r["mes"] == p._deslocar(T, 3))
abaixo = m["mm3"] < m["mm6"]
sec_traj = analise(
    "Trajetória do volume e médias móveis", p.medias_moveis, medias,
    f"O índice de volume de serviços com ajuste sazonal ficou em {fmt(m['indice'])} em {rot} "
    f"(2022 = 100). A média móvel de 3 meses do volume ficou em {fmt(m['mm3'])} e a de 6 meses "
    f"em {fmt(m['mm6'])}; em {periodo(m3)}, as duas estavam em {fmt(m3['mm3'])} e "
    f"{fmt(m3['mm6'])}. Com a média de 3 meses {'abaixo' if abaixo else 'acima'} da de 6 meses, "
    f"os meses mais recentes têm volume {'menor' if abaixo else 'maior'} que o dos anteriores.",
    PASTA,
    tabela=tabela_serie(medias, ["indice", "mm3", "mm6"], n=4, indicador=IND,
                        descricao="índice de volume com ajuste sazonal e médias móveis",
                        unidade="índice, 2022 = 100",
                        rotulos={"indice": "Índice de volume", "mm3": "Média de 3 meses",
                                 "mm6": "Média de 6 meses"}),
    indicador=IND, campo=["indice", "mm3", "mm6"], unidade="índice, 2022 = 100",
    descricao="Volume de serviços com ajuste sazonal e médias móveis",
    nomes={"indice": "Índice de volume"},
    titulo_grafico=(f"Volume de serviços fica a menos de 1% do maior nível desde {medias[0]['mes'][:4]}"
                    if m["indice"] >= 0.99 * max(r["indice"] for r in medias)
                    else f"Volume de serviços abaixo do pico de {periodo(max(medias, key=lambda r: r['indice']))}"),
)

# ------------------------------------------------------------------ 2. as quatro taxas
ROT = {"margem": "Margem (com ajuste)", "interanual": "Interanual",
       "acumulada_ano": "Acumulada no ano", "acumulada_12m": "Acumulada em 12 meses"}
tab_taxas = tabela_livre(
    ["Taxa", "Volume", "Receita nominal"],
    [[ROT[k], fmt(V[k]), fmt(R[k])] for k in ROT],
    titulo_tabela(IND, vol, "as quatro taxas do volume e da receita nominal", "%"),
    "IBGE, SIDRA, tabela 5906", sinal=[False, True, True])
doze = [{"mes": a["mes"], "volume": a["acumulada_12m"], "receita": b["acumulada_12m"],
         "fonte": a["fonte"]}
        for a, b in zip(vol, rec) if a["acumulada_12m"] is not None and b["acumulada_12m"] is not None]
sec_taxas = analise(
    "As quatro taxas do volume e da receita nominal", p.taxas_pms, doze,
    f"Em {rot}, o volume de serviços variou {fmt(V['margem'])}% sobre {rot_ant} (com ajuste "
    f"sazonal), {fmt(V['interanual'])}% sobre {rot_ano}, {fmt(V['acumulada_ano'])}% no acumulado "
    f"do ano e {fmt(V['acumulada_12m'])}% em 12 meses. Na receita nominal, que inclui a variação "
    f"dos preços dos serviços, as mesmas taxas foram {fmt(R['margem'])}%, "
    f"{fmt(R['interanual'])}%, {fmt(R['acumulada_ano'])}% e {fmt(R['acumulada_12m'])}%. "
    f"Comparamos as duas séries da mesma tabela e do mesmo mês: a distância entre elas vem dos "
    f"preços, e não da quantidade de serviços prestados.",
    PASTA, tabela=tab_taxas,
    indicador=IND, campo=["volume", "receita"], inicio="201901", unidade="%",
    descricao="Variação acumulada em 12 meses do volume e da receita nominal",
    titulo_grafico="Receita nominal cresce acima do volume de serviços",
)

# ------------------------------------------------------------------ 3. taxas por atividade
total_ativ = [{"mes": r["mes"], "atividade": "total", "peso": 100.0, "margem": r["margem"],
               "interanual": r["interanual"], "acumulada_12m": r["acumulada_12m"],
               "fonte": r["fonte"]} for r in vol]
ativ_total = ativ + total_ativ
u = {r["atividade"]: r for r in ativ if r["mes"] == T}
alta = max(p.CINCO, key=lambda a: u[a]["interanual"])
baixa = min(p.CINCO, key=lambda a: u[a]["interanual"])
sec_ativ = analise(
    "Taxas por atividade", p.taxas_atividades, ativ_total,
    f"No volume, a maior variação sobre {rot_ano} foi a dos serviços de {nome(alta)}, "
    f"{fmt(u[alta]['interanual'])}%, com peso de {fmt(u[alta]['peso'])}% na base 2022; a menor "
    f"foi a de {nome(baixa)}, {fmt(u[baixa]['interanual'])}%, a atividade de maior peso "
    f"({fmt(u['transportes']['peso'])}%)." if baixa == "transportes" else
    f"No volume, a maior variação sobre {rot_ano} foi a dos serviços de {nome(alta)}, "
    f"{fmt(u[alta]['interanual'])}%, e a menor a de {nome(baixa)}, {fmt(u[baixa]['interanual'])}%.",
    PASTA,
    tabela=tabela_grupo(ativ_total, ["margem", "interanual", "acumulada_12m"], indicador=IND,
                        descricao="taxas do volume por atividade", unidade="%", nomes=NOMES),
    indicador=IND, campo="interanual", inicio="202301", unidade="%", nomes=NOMES,
    descricao="Volume de serviços, variação contra o mesmo mês do ano anterior",
    titulo_grafico=f"{NOMES[alta]} lidera a alta do volume; {NOMES[baixa].lower()} recua",
)
sec_ativ["leitura"] += (
    f" Na margem, com ajuste sazonal, o volume dos serviços prestados às famílias variou "
    f"{fmt(u['familias']['margem'])}% e o de transportes {fmt(u['transportes']['margem'])}%. "
    f"Em 12 meses, a maior variação do volume é a de {nome(max(p.CINCO, key=lambda a: u[a]['acumulada_12m']))}, "
    f"{fmt(max(u[a]['acumulada_12m'] for a in p.CINCO))}%.")

# ------------------------------------------------------------------ 4. contribuições
c = {r["atividade"]: r for r in contrib if r["mes"] == T}
maior = max(p.CINCO, key=lambda a: c[a]["contribuicao"])
menor = min(p.CINCO, key=lambda a: c[a]["contribuicao"])
sec_contrib = analise(
    "Contribuições para o volume desde 2022", p.contribuicoes_pms, contrib,
    f"Dos {fmt(c['total']['variacao'])}% de variação interanual do volume de serviços em {rot}, "
    f"os serviços de {nome(maior)} contribuíram com {fmt(c[maior]['contribuicao'])} p.p. e os de "
    f"{nome(menor)} com {fmt(c[menor]['contribuicao'])} p.p. Usamos os pesos de volume fixos da "
    f"base 2022; como o IBGE encadeia os pesos mês a mês, a diferença fica no resíduo, de "
    f"{fmt(c['residuo']['contribuicao'])} p.p.",
    PASTA,
    tabela=tabela_grupo(contrib, ["variacao", "contribuicao"], indicador=IND,
                        descricao="contribuições para a variação interanual do volume",
                        unidade="p.p. (peso e variação em %)", nomes=NOMES),
    indicador=IND, nomes=NOMES,
    descricao="Volume de serviços, contribuição para a variação interanual",
    titulo_grafico=f"{NOMES[maior]} sustenta o volume; {NOMES[menor].lower()} tira",
)

# ------------------------------------------------------------------ 5. índice e acumulado em 12 meses
ix = {r["atividade"]: r for r in indice if r["mes"] == T}
ac = {r["atividade"]: r for r in acum if r["mes"] == T}
combinado = [{"mes": T, "atividade": a, "peso": p.PESOS.get(a, 100.0),
              "indice": ix[a]["indice"], "acumulada_12m": ac[a]["acumulada_12m"],
              "fonte": ix[a]["fonte"]} for a in p.CINCO + ["total"]]
topo = max(p.CINCO, key=lambda a: ix[a]["indice"])
fundo = min(p.CINCO, key=lambda a: ix[a]["indice"])
sec_indice = analise(
    "Número-índice e acumulado em 12 meses das atividades", p.indice_pms, indice,
    f"Com dezembro de 2019 = 100, o índice de volume do total de serviços está em "
    f"{fmt(ix['total']['indice'])} em {rot}. O dos serviços de {nome(topo)} está em "
    f"{fmt(ix[topo]['indice'])}, o maior das cinco atividades, e o de {nome(fundo)} em "
    f"{fmt(ix[fundo]['indice'])}, o menor. No acumulado em 12 meses do volume, o total varia "
    f"{fmt(ac['total']['acumulada_12m'])}%; os serviços de {nome(topo)} variam "
    f"{fmt(ac[topo]['acumulada_12m'])}% e os de transportes {fmt(ac['transportes']['acumulada_12m'])}%.",
    PASTA,
    tabela=tabela_grupo(combinado, ["indice", "acumulada_12m"], indicador=IND,
                        descricao="índice de volume (dez/2019 = 100) e acumulado em 12 meses do volume",
                        unidade="índice e %", nomes=NOMES,
                        rotulos={"indice": "Índice (dez/2019 = 100)",
                                 "acumulada_12m": "Acumulada em 12 meses (%)"}),
    indicador=IND, campo="indice", unidade="índice, dez/2019 = 100", nomes=NOMES,
    descricao="Volume de serviços com ajuste sazonal, por atividade",
    titulo_grafico=f"{NOMES[topo]} lidera o volume desde 2019",
    outros_graficos=[{
        "registros": acum, "tool": p.acumulado_12m_atividades, "campo": "acumulada_12m",
        "unidade": "%", "nomes": NOMES,
        "descricao": "Volume de serviços, variação acumulada em 12 meses, por atividade",
        "titulo": f"Acumulado em 12 meses do volume: total em {fmt(ac['total']['acumulada_12m'])}%",
    }],
)

# ------------------------------------------------------------------ 6. difusão
d = difusao[-1]
d_ant = difusao[-2]
media_dif = sum(r["difusao"] for r in difusao) / len(difusao)
sec_difusao = analise(
    "Difusão dos serviços", p.difusao_pms, difusao,
    f"Em {rot}, {d['positivos']} dos {d['segmentos']} segmentos tiveram volume maior que em "
    f"{rot_ano}: a difusão do volume ficou em {fmt(d['difusao'])}%, ante {fmt(d_ant['difusao'])}% "
    f"em {rot_ant}. A difusão mede quantos segmentos cresceram, e não quanto: ela pode subir "
    f"num mês em que a variação do total cai.",
    PASTA,
    tabela=tabela_serie(difusao, ["difusao", "positivos"], n=6, indicador=IND,
                        descricao="difusão do volume entre os 19 segmentos", unidade="%",
                        rotulos={"difusao": "Difusão (%)", "positivos": "Segmentos em alta (de 19)"},
                        inteiros=("positivos",)),
    indicador=IND, campo="difusao", unidade="% dos 19 segmentos",
    descricao="Volume de serviços, parcela dos segmentos com variação interanual positiva",
    titulo_grafico=f"{d['positivos']} dos {d['segmentos']} segmentos crescem em {rot}",
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Volume de serviços: {fmt(V['margem'])}% na margem, {fmt(V['interanual'])}% sobre {rot_ano} "
    f"e {fmt(V['acumulada_12m'])}% em 12 meses.",
    f"Receita nominal de serviços: {fmt(R['interanual'])}% sobre {rot_ano} e "
    f"{fmt(R['acumulada_12m'])}% em 12 meses.",
    f"No volume, os serviços de {nome(maior)} deram a maior contribuição "
    f"({fmt(c[maior]['contribuicao'])} p.p.) e os de {nome(menor)} a menor "
    f"({fmt(c[menor]['contribuicao'])} p.p.); {d['positivos']} dos {d['segmentos']} segmentos "
    f"cresceram.",
]
tabela_resumo = tabela_livre(
    ["Série", "Margem", "Interanual", "Acumulada no ano", "12 meses"],
    [[rotulo, fmt(x["margem"]), fmt(x["interanual"]), fmt(x["acumulada_ano"]),
      fmt(x["acumulada_12m"])] for rotulo, x in (("Volume", V), ("Receita nominal", R))],
    titulo_tabela(IND, vol, "principais taxas do volume e da receita nominal", "%"),
    "IBGE, SIDRA, tabela 5906", sinal=[False, True, True, True, True])

if __name__ == "__main__":
    print(f"Último mês: {periodo_extenso(vol)}")
    arquivos = gerar(PASTA, IND, vol, resumo,
                     [sec_traj, sec_taxas, sec_ativ, sec_contrib, sec_indice, sec_difusao],
                     tabela_resumo=tabela_resumo)
    for a in arquivos:
        print(a)
