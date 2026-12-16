"""Relatório de expectativas de mercado (Focus): o que mudou em quatro semanas, revisões semanais,
Selic por reunião, ancoragem de longo prazo, dispersão e outros indicadores (classificações do
IPCA, IGP-M e desocupação).

Usa as tools de expectativas_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os
gráficos vêm dos scripts grafico_*.py e entram como PNG pronto. Toda expectativa citada no texto
leva a data de cálculo e o ano de referência.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import expectativas_tools as e  # noqa: E402
import grafico_ancoragem as gan  # noqa: E402
import grafico_dispersao as gdi  # noqa: E402
import grafico_outros as gou  # noqa: E402
import grafico_revisoes as grv  # noqa: E402
import grafico_selic_reunioes as gsr  # noqa: E402
from montar import analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Expectativas"
GRAF = SAIDA / "graficos"
GRAF.mkdir(exist_ok=True)


from comum.datas import data_br as br  # noqa: E402


from comum.datas import data_extenso as ext  # noqa: E402


def mes(m: str) -> str:
    return periodo({"mes": m})


# ------------------------------------------------------------------ 1. o que mudou em 4 semanas
c4 = e.comparar_quatro_semanas()
AG, AN = c4[0]["data_agora"], c4[0]["data_antes"]
ANO, ANO1 = AG[:4], str(int(AG[:4]) + 1)
C = {(x["indicador"], x["ano"]): x for x in c4}
linhas1 = [[x["indicador"], x["unidade"], x["ano"], fmt(x["mediana_antes"], 2),
            fmt(x["mediana_agora"], 2), fmt(x["diferenca"], 2), str(x["respondentes_agora"])]
           for x in c4]
tab1 = tabela_livre(["Indicador", "Unidade", "Ano", f"Mediana {br(AN)}", f"Mediana {br(AG)}",
                     "Diferença", f"Respondentes {br(AG)}"], linhas1,
                    f"{IND}: mediana do Focus nas datas de cálculo de {br(AN)} e {br(AG)}",
                    c4[0]["fonte"], sinal=[False] * 5 + [True, False],
                    alinhar=["left", "left", "left", "right", "right", "right", "right"])
ip1, pib1, cb0, sl0, sl1 = (C[("IPCA", ANO1)], C[("PIB Total", ANO1)], C[("Câmbio", ANO)],
                            C[("Selic", ANO)], C[("Selic", ANO1)])
sec1 = analise(
    "O que o mercado espera e o que mudou em quatro semanas", e.comparar_quatro_semanas, c4,
    f"Comparamos a mediana do Focus calculada em {br(AN)} com a de {br(AG)}, a última disponível, "
    f"para o ano corrente e o seguinte. A expectativa de IPCA para {ANO1} subiu de "
    f"{fmt(ip1['mediana_antes'], 2)}% (cálculo de {br(AN)}) para {fmt(ip1['mediana_agora'], 2)}% "
    f"(cálculo de {br(AG)}). A de crescimento do PIB em {ANO1} caiu de "
    f"{fmt(pib1['mediana_antes'], 2)}% para {fmt(pib1['mediana_agora'], 2)}% nas mesmas datas. O "
    f"câmbio esperado para o fim de {ANO} passou de R${fmt(cb0['mediana_antes'], 2)} para "
    f"R${fmt(cb0['mediana_agora'], 2)} por dólar. A Selic esperada para o fim de {ANO} subiu de "
    f"{fmt(sl0['mediana_antes'], 2)}% para {fmt(sl0['mediana_agora'], 2)}%, e a do fim de {ANO1}, "
    f"de {fmt(sl1['mediana_antes'], 2)}% para {fmt(sl1['mediana_agora'], 2)}%. Em quatro semanas, "
    f"o mercado passou a esperar mais inflação, menos crescimento, câmbio mais depreciado e juros "
    f"mais altos por mais tempo.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 2. revisões semanais
anos3 = (str(int(ANO) - 1), ANO, ANO1)
series = {ind: e.serie_semanal(ind, anos3) for ind in e.INDICADORES}
png2 = grv.painel(series, anos3, GRAF / f"revisoes-semanais-{AG}.png")
seq = {ind: (e.sequencia_revisoes(s, ANO1), e.sem_revisao_contraria(s, ANO1))
       for ind, s in series.items()}
linhas2 = [[ind, str(q["semanas"]), q["direcao"], str(c["semanas"]), str(c["altas"]),
            str(c["quedas"]), br(c["desde"]), fmt(c["valor_inicio"], 2), fmt(c["valor_fim"], 2)]
           for ind, (q, c) in seq.items()]
tab2 = tabela_livre(["Indicador", "Semanas seguidas", "Direção", "Semanas sem revisão contrária",
                     "Altas", "Quedas", "Desde (cálculo)", "Valor inicial", f"Valor em {br(AG)}"],
                    linhas2, f"{IND}: revisões semanais da mediana para {ANO1}",
                    series["IPCA"][0]["fonte"], neutras=list(range(len(linhas2))))
qi, ci = seq["IPCA"]
qp, cp = seq["PIB Total"]
cc_, cs = seq["Câmbio"][1], seq["Selic"][1]
regs2 = [x for s in series.values() for x in s]
sec2 = analise(
    "As revisões vêm na mesma direção", e.serie_semanal, regs2,
    f"Montamos a mediana semanal desde janeiro de 2024, com a última data de cálculo de cada "
    f"semana, para {anos3[0]}, {ANO} e {ANO1}. A mudança não foi isolada. A expectativa de IPCA "
    f"para {ANO1} subiu em cada uma das {qi['semanas']} últimas semanas, de "
    f"{fmt(ci['valor_inicio'], 2)}% (cálculo de {br(ci['desde'])}) para {fmt(ci['valor_fim'], 2)}% "
    f"(cálculo de {br(AG)}). A de PIB para {ANO1} caiu nas {qp['semanas']} últimas semanas e não "
    f"tem revisão para cima há {cp['semanas']} semanas, de {fmt(cp['valor_inicio'], 2)}% "
    f"({br(cp['desde'])}) para {fmt(cp['valor_fim'], 2)}% ({br(AG)}). Câmbio e Selic para o fim "
    f"de {ANO1} ficaram estáveis na última semana, mas não caem há {cc_['semanas']} semanas: o "
    f"câmbio foi de R${fmt(cc_['valor_inicio'], 2)} ({br(cc_['desde'])}) para "
    f"R${fmt(cc_['valor_fim'], 2)} ({br(AG)}), e a Selic, de {fmt(cs['valor_inicio'], 2)}% para "
    f"{fmt(cs['valor_fim'], 2)}% nas mesmas datas. Pela contagem estrita, uma semana sem mudança "
    f"interrompe a sequência; por isso acrescentamos a contagem sem revisão contrária.",
    PASTA, tabela=tab2, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png2, "registros": regs2, "numeros": []}],
)

# ------------------------------------------------------------------ 3. Selic por reunião
s_an, s_ag = e.selic_por_reuniao(AN), e.selic_por_reuniao(AG)
png3 = gsr.grafico(s_an, s_ag, GRAF / f"selic-por-reuniao-{AG}.png")
A3 = {r["reuniao"]: r for r in s_an}
N3 = {r["reuniao"]: r for r in s_ag}
chaves = sorted(set(A3) | set(N3), key=lambda k: (int(k.split("/")[1]), int(k[1:].split("/")[0])))
linhas3 = []
for k in chaves:
    a, n = A3.get(k), N3.get(k)
    marca = " e ".join(br(d) for d, x in ((AN, a), (AG, n)) if x and x["primeira_abaixo"])
    linhas3.append([k, fmt(a["mediana"], 3) if a else "—",
                    fmt(n["mediana"], 3) if n else "realizada em 4/11/2026",
                    fmt(n["mediana"] - a["mediana"], 3) if a and n else "—", marca])
linhas3.append(["Selic meta vigente", fmt(s_an[0]["selic_vigente"], 2),
                fmt(s_ag[0]["selic_vigente"], 2), "", ""])
tab3 = tabela_livre(["Reunião", f"Mediana {br(AN)} (% a.a.)", f"Mediana {br(AG)} (% a.a.)",
                     "Diferença (p.p.)", "Primeira abaixo da Selic vigente no cálculo de"],
                    linhas3, f"{IND}: Selic esperada por reunião do Copom",
                    s_ag[0]["fonte"], sinal=[False, False, False, True, False],
                    neutras=[len(linhas3) - 1])
pa = next(r for r in s_an if r["primeira_abaixo"])
pn = next(r for r in s_ag if r["primeira_abaixo"])
r6 = N3["R6/2027"]
sec3 = analise(
    "Quando o mercado espera o próximo corte", e.selic_por_reuniao, s_ag,
    f"Na data de cálculo de {br(AN)}, a mediana do Focus já ficava abaixo da Selic de "
    f"{fmt(pa['selic_vigente'], 2)}% na reunião seguinte, a {pa['reuniao']}, com "
    f"{fmt(pa['mediana'], 3)}%: o mercado esperava um corte em 4/11/2026, que não aconteceu. Na de "
    f"{br(AG)}, a primeira reunião com mediana abaixo de {fmt(pn['selic_vigente'], 2)}% é a "
    f"{pn['reuniao']}, com {fmt(pn['mediana'], 3)}%. Esse valor é a média das duas respostas "
    f"centrais, uma em 13,50% e outra em {fmt(pn['selic_vigente'], 2)}%: o mercado está dividido "
    f"sobre essa reunião. A primeira mediana num nível que o Copom decide é a da R6/2027, com "
    f"{fmt(r6['mediana'], 3)}% (cálculo de {br(AG)}). O primeiro corte esperado foi adiado em seis "
    f"reuniões, e a trajetória inteira subiu.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png3, "registros": s_ag, "numeros": [13.5]}],
)

# ------------------------------------------------------------------ 4. ancoragem
an4 = e.ipca_longo_prazo_mensal(2010)
U4 = an4[-1]
png4 = gan.grafico(an4, GRAF / f"ancoragem-ipca-t3-{U4['mes']}.png")
per4 = gan.periodos_acima(an4)
diario = [x for x in e.ipca_longo_prazo(int(AG[:4])) if x["data"] >= f"{AG[:7]}-01"]
d4 = next(x for x in diario if abs(x["distancia"] - 1) < 1e-9)
linhas4 = [[f"{mes(i)} a {mes(f)}" if i != f else mes(i),
            str(next(r for r in an4 if r["mes"] == i)["ano_referencia"]),
            fmt(max(r["distancia"] for r in an4 if i <= r["mes"] <= f), 2)] for i, f in per4]
linhas4.append([f"{mes(U4['mes'])} (média do mês)", str(U4["ano_referencia"]),
                fmt(U4["distancia"], 4)])
linhas4.append([f"Desde o cálculo de {br(d4['data'])} (diário)", str(d4["ano_referencia"]),
                fmt(d4["distancia"], 2)])
linhas4.append([f"IPCA esperado em {br(AG)} (%)", str(d4["ano_referencia"]),
                fmt(diario[-1]["mediana"], 2)])
linhas4.append(["Meta contínua (%)", str(d4["ano_referencia"]), fmt(d4["meta"], 2)])
tab4 = tabela_livre(["Período", "Ano de referência", "Distância até a meta (p.p.)"], linhas4,
                    f"{IND}: distância do IPCA esperado para o ano + 3 até a meta (períodos de 1 ponto e último dado)",
                    U4["fonte"], neutras=list(range(len(linhas4))))
sec4 = analise(
    "Ancoragem das expectativas de longo prazo", e.ipca_longo_prazo_mensal, an4,
    f"Em cada data de cálculo desde 2010, tomamos o IPCA esperado para o ano corrente mais três e o "
    f"comparamos com a meta desse ano (SGS 13521; meta contínua de 3% para os anos que a série ainda "
    f"não traz). A distância chegou a 1 ponto em três períodos, sem nunca passar disso. Desde dez/2022 "
    f"a expectativa ficou acima da meta em todos os meses. Em {mes(U4['mes'])}, a média mensal do "
    f"IPCA esperado para {U4['ano_referencia']} ficou {fmt(U4['distancia'], 4)} ponto acima da meta; "
    f"na série diária, a mediana está em {fmt(diario[-1]['mediana'], 2)}% desde o cálculo de "
    f"{br(d4['data'])}, exatamente {fmt(d4['distancia'], 2)} ponto acima dos "
    f"{fmt(d4['meta'], 2)}%. As expectativas de longo prazo não estão ancoradas.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png4, "registros": an4, "numeros": [U4["mediana"]]}],
)

# ------------------------------------------------------------------ 5. dispersão
d5 = e.dispersao_mensal("IPCA", 1, 2015)
U5, P5 = d5[-1], d5[-2]
media5 = sum(r["desvio"] for r in d5) / len(d5)
mx5, mn5 = max(d5, key=lambda r: r["desvio"]), min(d5, key=lambda r: r["desvio"])
ant5 = [r for r in d5[:-1] if r["desvio"] >= U5["desvio"]][-1]
png5 = gdi.grafico(d5, GRAF / f"dispersao-ipca-t1-{U5['mes']}.png")
linhas5 = [[mes(U5["mes"]), str(U5["ano_referencia"]), fmt(U5["mediana"], 2), fmt(U5["desvio"], 2),
            fmt(U5["minimo"], 2), fmt(U5["maximo"], 2)],
           [mes(P5["mes"]), str(P5["ano_referencia"]), fmt(P5["mediana"], 2), fmt(P5["desvio"], 2),
            fmt(P5["minimo"], 2), fmt(P5["maximo"], 2)],
           [f"Maior dispersão: {mes(mx5['mes'])}", str(mx5["ano_referencia"]), fmt(mx5["mediana"], 2),
            fmt(mx5["desvio"], 2), fmt(mx5["minimo"], 2), fmt(mx5["maximo"], 2)],
           [f"Menor dispersão: {mes(mn5['mes'])}", str(mn5["ano_referencia"]), fmt(mn5["mediana"], 2),
            fmt(mn5["desvio"], 2), fmt(mn5["minimo"], 2), fmt(mn5["maximo"], 2)],
           [f"Último mês com desvio maior: {mes(ant5['mes'])}", str(ant5["ano_referencia"]),
            fmt(ant5["mediana"], 2), fmt(ant5["desvio"], 2), fmt(ant5["minimo"], 2),
            fmt(ant5["maximo"], 2)],
           [f"Média de {mes(d5[0]['mes'])} a {mes(U5['mes'])}", "", "", fmt(media5, 2), "", ""]]
tab5 = tabela_livre(["Mês", "Ano de referência", "Mediana (%)", "Desvio-padrão (p.p.)",
                     "Mínimo (%)", "Máximo (%)"], linhas5,
                    f"{IND}: dispersão das projeções de IPCA para o ano seguinte (médias mensais)",
                    U5["fonte"], neutras=list(range(len(linhas5))))
sec5 = analise(
    "Dispersão das projeções de inflação", e.dispersao_mensal, d5,
    f"Para o IPCA do ano seguinte ao da data de cálculo, tiramos a média mensal da mediana, do "
    f"desvio-padrão, do mínimo e do máximo das projeções desde 2015. Em {mes(U5['mes'])}, o "
    f"desvio-padrão das projeções para {U5['ano_referencia']} foi de {fmt(U5['desvio'], 2)} ponto, "
    f"ante {fmt(media5, 2)} na média do período e {fmt(P5['desvio'], 2)} em {mes(P5['mes'])}: o maior "
    f"desde {mes(ant5['mes'])}. Fica abaixo do recorde de {mes(mx5['mes'])} ({fmt(mx5['desvio'], 2)}) "
    f"e bem acima do mínimo de {mes(mn5['mes'])} ({fmt(mn5['desvio'], 2)}). A mediana do mês, "
    f"{fmt(U5['mediana'], 2)}%, conviveu com projeções de {fmt(U5['minimo'], 2)}% a "
    f"{fmt(U5['maximo'], 2)}%: o mercado subiu a inflação esperada e ficou menos de acordo sobre "
    f"ela. A série salta todo janeiro porque o ano de referência muda.",
    PASTA, tabela=tab5, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png5, "registros": d5,
                       "numeros": [U5["mediana"], U5["desvio"]]}],
)

# ------------------------------------------------------------------ 6. outros indicadores
c6 = e.comparar_indicadores(e.OUTROS)
O = {(x["indicador"], x["ano"]): x for x in c6}
png6 = gou.grafico(c6, GRAF / f"outros-indicadores-{AG}.png")
linhas6 = [[x["indicador"], x["unidade"], x["ano"], fmt(x["mediana_antes"], 2),
            fmt(x["mediana_agora"], 2), fmt(x["diferenca"], 2), str(x["respondentes_agora"])]
           for x in c6]
tab6 = tabela_livre(["Indicador", "Unidade", "Ano", f"Mediana {br(AN)}", f"Mediana {br(AG)}",
                     "Diferença", f"Respondentes {br(AG)}"], linhas6,
                    f"{IND}: classificações do IPCA, IGP-M e desocupação nas datas de cálculo de "
                    f"{br(AN)} e {br(AG)}", c6[0]["fonte"], sinal=[False] * 5 + [True, False],
                    alinhar=["left", "left", "left", "right", "right", "right", "right"])
al0, al1 = O[("IPCA Alimentação no domicílio", ANO)], O[("IPCA Alimentação no domicílio", ANO1)]
ad1, sv1 = O[("IPCA Administrados", ANO1)], O[("IPCA Serviços", ANO1)]
ig0 = O[("IGP-M", ANO)]
de1 = O[("Taxa de desocupação", ANO1)]
sec6 = analise(
    "Classificações do IPCA, IGP-M e desocupação", e.comparar_indicadores, c6,
    f"O Focus também coleta projeções para as classificações do IPCA, o IGP-M e a taxa de "
    f"desocupação, com menos respondentes que os indicadores principais. Entre os cálculos de "
    f"{br(AN)} e {br(AG)}, a mediana de todas as classificações do IPCA para {ANO1} subiu. A maior "
    f"alta foi em alimentação no domicílio, de {fmt(al1['mediana_antes'], 2)}% para "
    f"{fmt(al1['mediana_agora'], 2)}%, seguida dos administrados, de {fmt(ad1['mediana_antes'], 2)}% "
    f"para {fmt(ad1['mediana_agora'], 2)}%; serviços foram de {fmt(sv1['mediana_antes'], 2)}% para "
    f"{fmt(sv1['mediana_agora'], 2)}%. Para {ANO}, a alimentação no domicílio subiu de "
    f"{fmt(al0['mediana_antes'], 2)}% para {fmt(al0['mediana_agora'], 2)}%. O IGP-M esperado para "
    f"{ANO} passou de {fmt(ig0['mediana_antes'], 2)}% para {fmt(ig0['mediana_agora'], 2)}%. A taxa "
    f"de desocupação esperada para {ANO1} caiu de {fmt(de1['mediana_antes'], 2)}% para "
    f"{fmt(de1['mediana_agora'], 2)}%; a API não informa se é a média do ano ou o último trimestre.",
    PASTA, tabela=tab6, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png6, "registros": c6, "numeros": [x["diferenca"] for x in c6]}],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Inflação: a mediana do IPCA para {ANO1} subiu de {fmt(ip1['mediana_antes'], 2)}% (cálculo de "
    f"{br(AN)}) para {fmt(ip1['mediana_agora'], 2)}% (cálculo de {br(AG)}), com {qi['semanas']} "
    f"semanas seguidas de alta, e a de {U4['ano_referencia']} está {fmt(d4['distancia'], 2)} ponto "
    f"acima da meta desde {br(d4['data'])}.",
    f"Juros e atividade: a Selic esperada para o fim de {ANO1} subiu de "
    f"{fmt(sl1['mediana_antes'], 2)}% para {fmt(sl1['mediana_agora'], 2)}% e o primeiro corte foi "
    f"adiado da {pa['reuniao']} para a {pn['reuniao']}; o PIB esperado para {ANO1} caiu de "
    f"{fmt(pib1['mediana_antes'], 2)}% para {fmt(pib1['mediana_agora'], 2)}%.",
    f"Incerteza: o desvio-padrão das projeções de IPCA para {U5['ano_referencia']} foi de "
    f"{fmt(U5['desvio'], 2)} ponto em {mes(U5['mes'])}, ante {fmt(media5, 2)} na média desde 2015.",
]

if __name__ == "__main__":
    arquivos = gerar(PASTA, IND, [{"data": AG}], resumo, [sec1, sec2, sec3, sec4, sec5, sec6],
                     titulo=f"Expectativas de mercado, Focus de {ext(AG)}",
                     nome=f"relatorio-expectativas-{AG}")
    for a in arquivos:
        print(a)
