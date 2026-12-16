"""Relatório de política monetária: Selic meta e efetiva, juro real, comunicado do Copom, mudança
entre comunicados e tom das atas.

Usa as tools de pm_tools.py, minutes_tools.py e dicionario_tom.py, e as skills graficos-conjuntura
e relatorio-conjuntura. Os gráficos são desenhados pelos scripts grafico_*.py e entram como PNG
pronto; os números anotados neles entram na checagem do texto.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import comunicado_copom as cc  # noqa: E402
import dicionario_tom as dt  # noqa: E402
import grafico_juro_real as gj  # noqa: E402
import grafico_selic as gsel  # noqa: E402
import grafico_tom_atas as gta  # noqa: E402
import grafico_tom_dicionario as gtd  # noqa: E402
import pm_tools as p  # noqa: E402
from montar import MESES_EXTENSO, analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Política monetária"
GRAF = SAIDA / "graficos"
GRAF.mkdir(exist_ok=True)


def data_br(d: str) -> str:
    a, m, dia = d.split("-")
    return f"{int(dia)}/{int(m)}/{a}"


def ext(d: str) -> str:
    return f"{MESES_EXTENSO[int(d[5:7]) - 1]} de {d[:4]}"


# ------------------------------------------------------------------ 1. Selic meta e efetiva
sl = p.selic("2000-01-01")
reun = p.reunioes_copom("2000-01-01")
U = sl[-1]
d06 = [r for r in sl if r["data"] >= "2006-01-01"]
neg, pos = min(d06, key=lambda r: r["diferenca"]), max(d06, key=lambda r: r["diferenca"])
difs = sorted(r["diferenca"] for r in d06)
mediana = difs[len(difs) // 2]
fora14 = sum(abs(r["diferenca"] + 0.10) > 0.005 for r in sl if r["data"] >= "2014-01-01")
dif1178 = max(abs(r["dif_1178"]) for r in sl if r["dif_1178"] is not None)
linhas1 = [["Último dia útil", data_br(U["data"]), fmt(U["meta"], 2), fmt(U["efetiva"], 2),
            fmt(U["diferenca"], 2)],
           ["Maior diferença negativa desde 2006", data_br(neg["data"]), fmt(neg["meta"], 2),
            fmt(neg["efetiva"], 2), fmt(neg["diferenca"], 2)],
           ["Maior diferença positiva desde 2006", data_br(pos["data"]), fmt(pos["meta"], 2),
            fmt(pos["efetiva"], 2), fmt(pos["diferenca"], 2)],
           ["Mediana da diferença desde 2006", "", "", "", fmt(mediana, 2)],
           ["Maior distância entre a anualização e a série 1178", "", "", "", fmt(dif1178, 4)]]
tab1 = tabela_livre(["Medida", "Data", "Meta (% a.a.)", "Efetiva (% a.a.)", "Diferença (p.p.)"],
                    linhas1, f"{IND}: Selic meta (432) e efetiva (11, anualizada por 252 dias "
                    f"úteis)", U["fonte"], sinal=[False, False, False, False, True],
                    neutras=[0, 1, 2, 3, 4])
png1 = gsel.grafico(sl, reun, GRAF / f"selic-meta-efetiva-{U['data']}.png")
sec1 = analise(
    "Selic meta e Selic efetiva", p.selic, sl,
    f"A Selic efetiva acompanha a meta definida pelo Copom. Em {data_br(U['data'])}, a meta estava em "
    f"{fmt(U['meta'], 2)}% ao ano e a efetiva, anualizada por 252 dias úteis, em "
    f"{fmt(U['efetiva'], 2)}%: uma diferença de {fmt(U['diferenca'], 2)} p.p. Desde 2006, a maior "
    f"distância foi de {fmt(neg['diferenca'], 2)} p.p., em {data_br(neg['data'])}, e a efetiva só "
    f"ficou acima da meta por até {fmt(pos['diferenca'], 2)} p.p. Desde 2014, a diferença é de "
    f"{fmt(mediana, 2)} p.p. em quase todos os dias úteis ({fora14} exceções). A efetiva muda logo "
    f"depois de cada uma das {len(reun)} reuniões do Copom do período, marcadas no gráfico. Nossa "
    f"anualização da série diária reproduz a série 1178 do Banco Central, com distância máxima de "
    f"{fmt(dif1178, 4)} p.p.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png1, "registros": sl,
                       "numeros": [U["meta"], U["efetiva"], U["diferenca"]]}],
)

# ------------------------------------------------------------------ 2. juro real
jr = p.juro_real("200601")
J = jr[-1]
JA = next(r for r in jr if r["mes"] == "202506")
ex = sorted(r["exante"] for r in jr)
med_ex = ex[len(ex) // 2]
pct = sum(x < J["exante"] for x in ex) / len(ex) * 100
hp_medio = sum(r["hp"] for r in jr) / len(jr)
linhas2 = [["Selic esperada, 8 próximas reuniões (Focus)", fmt(J["selic_esperada"], 2)],
           ["IPCA esperado em 12 meses (Focus)", fmt(J["ipca_esperado"], 2)],
           ["Juro real ex-ante", fmt(J["exante"], 2)],
           ["Selic acumulada em 12 meses", fmt(J["selic_12m"], 2)],
           ["IPCA em 12 meses", fmt(J["ipca_12m"], 2)],
           ["Juro real ex-post", fmt(J["expost"], 2)],
           ["Tendência HP do ex-ante (λ = 14.400)", fmt(J["hp"], 2)],
           ["Ex-ante menos tendência HP (p.p.)", fmt(J["hiato"], 2)],
           [f"Juro real ex-ante em {periodo(JA)}", fmt(JA["exante"], 2)],
           ["Mediana do ex-ante desde jan/2006", fmt(med_ex, 2)],
           ["Média da tendência HP desde jan/2006", fmt(hp_medio, 2)],
           ["Ex-ante atual menos a média da tendência HP (p.p.)", fmt(J["exante"] - hp_medio, 2)],
           ["Meses desde 2006 com ex-ante menor que o atual (%)", fmt(pct, 1)]]
tab2 = tabela_livre(["Medida", f"{periodo(J)} (% a.a.)"], linhas2,
                    f"{IND}, {periodo(J)}: juro real ex-ante e ex-post", J["fonte"],
                    neutras=list(range(len(linhas2))))
png2 = gj.grafico(jr, GRAF / f"juro-real-{J['mes']}.png")
sec2 = analise(
    "Juro real: ex-ante, ex-post e tendência", p.juro_real, jr,
    f"Descontamos da Selic esperada pelo mercado nas oito próximas reuniões o IPCA esperado para 12 "
    f"meses, pela equação de Fisher, em cada dia de pesquisa do Focus. Em {periodo(J)}, o juro real "
    f"ex-ante foi de {fmt(J['exante'], 2)}% ao ano, e o ex-post, que usa a Selic e o IPCA dos últimos "
    f"12 meses, de {fmt(J['expost'], 2)}%. O filtro HP com λ = 14.400 põe a tendência em "
    f"{fmt(J['hp'], 2)}%, {fmt(abs(J['hiato']), 2)} p.p. acima do ex-ante, o que leria a política "
    f"como expansionista. Essa leitura é frágil: a tendência acompanha o próprio juro real, que ficou "
    f"alto por quase dois anos, e na ponta da série ela é revisada a cada mês novo. Comparado ao "
    f"histórico, o juro real é alto: o ex-ante atual supera {fmt(pct, 1)}% dos meses desde 2006, "
    f"contra uma mediana de {fmt(med_ex, 2)}%, e fica {fmt(J['exante'] - hp_medio, 2)} p.p. acima da "
    f"tendência média do período. A política segue contracionista, mas menos que em {periodo(JA)}, "
    f"quando o ex-ante estava em {fmt(JA['exante'], 2)}%, porque o mercado espera cortes.",
    PASTA, tabela=tab2, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png2, "registros": jr,
                       "numeros": [J["exante"], J["expost"], J["hp"]]}],
)

# ------------------------------------------------------------------ 3. comunicado
com = p.comunicado()[0]
res = p.conferir_citacoes(com["html"], cc.CITACOES)
if not all(r["existe"] for r in res):
    raise SystemExit("citação do comunicado não encontrada")
linhas3 = [[r["topico"], r["afirmacao"], f"“{r['trecho']}”"] for r in res]
tab3 = tabela_livre(["Tópico", "Afirmação", "Trecho do comunicado"], linhas3,
                    f"{IND}: o comunicado da {com['reuniao']}ª reunião do Copom, por tópico",
                    com["fonte"], neutras=list(range(len(linhas3))),
                    alinhar=["left", "left", "left"])
sec3 = analise(
    "O que o Copom decidiu e sinalizou", p.comunicado, [com],
    f"Na {com['reuniao']}ª reunião, encerrada em {data_br(com['data'])}, o Copom manteve a Selic. O "
    f"comunicado descreve um cenário externo mais adverso, a atividade doméstica moderando de forma "
    f"mais acentuada e a inflação cheia e a média dos núcleos acelerando acima do teto da meta. As "
    f"expectativas do Focus se afastaram mais da meta, e a projeção do Copom para o horizonte "
    f"relevante subiu. Os riscos seguem com assimetria para cima. Para as próximas reuniões, o texto "
    f"diz só que o Comitê seguirá acompanhando o cenário para manter a restrição adequada, e chama a "
    f"Selic de substancialmente contracionista; não indica direção nem ritmo. Cada afirmação da tabela "
    f"vem com o trecho literal que a sustenta, conferido por código no texto baixado da API do Banco "
    f"Central.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 4. mudança entre comunicados
cmp_ = p.comparar_comunicados()
ant_n, nov_n = cmp_[0]["reunioes"]
html_a, html_n = p.comunicado(ant_n)[0]["html"], p.comunicado(nov_n)[0]["html"]
import comparar_comunicados as cco  # noqa: E402
linhas4 = []
for r in cmp_:
    t = cco.tema(r["novo"] or r["anterior"])
    if r["tipo"] == "alterado":
        linhas4 += [[t, f"“{a}”", f"“{b}”"] for a, b in r["trechos"]]
    elif r["tipo"] == "saiu":
        linhas4.append([t + " (parágrafo saiu)", f"“{r['anterior']}”", "(saiu)"])
    elif r["tipo"] == "entrou":
        linhas4.append([t + " (parágrafo entrou)", "(não havia)", f"“{r['novo']}”"])
conf = (p.conferir_citacoes(html_a, [{"trecho": l[1].strip("“”")} for l in linhas4 if l[1][0] == "“"])
        + p.conferir_citacoes(html_n, [{"trecho": l[2].strip("“”")} for l in linhas4 if l[2][0] == "“"]))
if not all(c["existe"] for c in conf):
    raise SystemExit("trecho da comparação não encontrado")
saiu = next(r for r in cmp_ if r["tipo"] == "saiu")
tab4 = tabela_livre(["Tema", f"Redação anterior ({ant_n}ª)", f"Redação nova ({nov_n}ª)"], linhas4,
                    f"{IND}: trechos que mudaram entre os comunicados da {ant_n}ª e da {nov_n}ª "
                    f"reuniões", cmp_[0]["fonte"], neutras=list(range(len(linhas4))),
                    alinhar=["left", "left", "left"])
sec4 = analise(
    "O que mudou entre os dois últimos comunicados", p.comparar_comunicados, cmp_,
    f"Pareamos cada parágrafo do comunicado da {nov_n}ª reunião com o parágrafo mais parecido da "
    f"{ant_n}ª e listamos só as palavras que mudaram. A mudança de sinalização está num parágrafo que "
    f"saiu: o que dizia que “{saiu['anterior'][:-1]}”. Junto com ele, a decisão passou de reduzir a "
    f"Selic para mantê-la. O resto do texto mudou na mesma direção: o ambiente externo passou de "
    f"“permanece incerto” para “tornou-se mais adverso”, os núcleos passaram de “desaceleraram” para "
    f"“aceleraram”, as expectativas “distanciaram-se adicionalmente” da meta, e o parágrafo final "
    f"passou a falar em “taxa Selic substancialmente contracionista”. Nenhum parágrafo entrou; os "
    f"parágrafos sobre a política fiscal e a votação ficaram iguais.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 5. tom das atas
manual = json.loads((RAIZ / "tom_atas.json").read_text(encoding="utf-8"))
dic = json.loads((RAIZ / "tom_dicionario.json").read_text(encoding="utf-8"))
D = {a["reuniao"]: a for a in dic["atas"]}
cmpd = dic["comparacao_com_manual"]


def idx(a):
    return (a["preocupados"] - a["tranquilos"]) / max(1, a["preocupados"] + a["tranquilos"])


linhas5 = [[f"{a['reuniao']}ª", data_br(a["data"]), a["decisao"], fmt(a["selic_decidida"], 2),
            f"{a['saldo']:+d}".replace("-", "−"), fmt(idx(a), 2), fmt(D[a["reuniao"]]["indice"], 2),
            fmt(D[a["reuniao"]]["novo"]["indice"], 2)] for a in manual]
linhas5.append(["Concordância por parágrafo (%)", "", "", "", "", "", fmt(100 * cmpd["concordancia"], 0), ""])
linhas5.append(["Kappa de Cohen", "", "", "", "", "", fmt(cmpd["kappa"], 2), ""])
tab5 = tabela_livre(["Ata", "Data", "Decisão", "Selic (% a.a.)", "Saldo manual",
                     "Índice manual", "Dicionário, texto inteiro", "Dicionário, só texto novo"],
                    linhas5, f"{IND}: tom das atas do Copom, de −1 (tranquilo) a +1 (preocupado)",
                    "Banco Central, atas do Copom em português e em inglês; classificação manual "
                    "do agente e dicionário determinístico", sinal=[False] * 4 + [True] * 4,
                    neutras=[len(linhas5) - 2, len(linhas5) - 1])
png5a = gta.grafico(manual, GRAF / "tom-atas-275-282.png")
png5b = gtd.grafico(dic, manual, GRAF / "tom-dicionario-275-282.png")
M = {a["reuniao"]: a for a in manual}
sec5 = analise(
    "O tom das atas", dt.tom_ata, manual,
    f"Medimos o tom das oito últimas atas de duas formas. Na primeira, o agente (Claude) classificou "
    f"cada parágrafo como preocupado com a inflação, neutro ou tranquilo, com o trecho literal que "
    f"justifica o rótulo. Na segunda, um dicionário fixo de termos e modificadores, aplicado às atas "
    f"em inglês, dá sempre o mesmo resultado para o mesmo texto. Nas duas medidas, o tom não "
    f"endureceu antes do último corte da Selic: o índice manual foi de {fmt(idx(M[279]), 2)} na 279ª "
    f"para {fmt(idx(M[281]), 2)} na 281ª, e o dicionário só com o texto novo, de "
    f"{fmt(D[279]['novo']['indice'], 2)} para {fmt(D[281]['novo']['indice'], 2)}. O tom endureceu "
    f"depois, na 282ª, que interrompeu os cortes ({fmt(idx(M[282]), 2)} e "
    f"{fmt(D[282]['novo']['indice'], 2)}). As duas medidas concordam em {fmt(100 * cmpd['concordancia'], 0)}% "
    f"dos parágrafos (kappa de {fmt(cmpd['kappa'], 2)}). Elas divergem entre dezembro e março, quando "
    f"o dicionário conta como preocupação frases de nível, como inflação “acima da meta”, e a "
    f"classificação manual exigia direção. A classificação manual é do agente; outro leitor poderia "
    f"rotular de outra forma alguns parágrafos.",
    PASTA, tabela=tab5, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png5a, "registros": manual,
                       "numeros": [a["selic_decidida"] for a in manual]},
                      {"arquivo": png5b,
                       "registros": [{"fonte": "Banco Central, site, Copom minutes em inglês (PDF), "
                                               "reuniões 275 a 282"}],
                       "numeros": [D[n]["novo"]["indice"] for n in D]}],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Decisão: o Copom manteve a Selic em {fmt(U['meta'], 2)}% na {com['reuniao']}ª reunião e retirou "
    f"do comunicado o parágrafo sobre a magnitude do ciclo de calibração; a Selic efetiva segue "
    f"{fmt(abs(U['diferenca']), 2)} p.p. abaixo da meta.",
    f"Juro real: o ex-ante foi de {fmt(J['exante'], 2)}% em {periodo(J)}, acima de {fmt(pct, 1)}% dos "
    f"meses desde 2006; a política segue contracionista, embora menos que em {periodo(JA)}.",
    f"Tom: as atas ficaram mais tranquilas antes do último corte e endureceram na pausa: o índice do "
    f"dicionário só com texto novo foi de {fmt(D[281]['novo']['indice'], 2)} para "
    f"{fmt(D[282]['novo']['indice'], 2)}.",
]

if __name__ == "__main__":
    arquivos = gerar(PASTA, IND, [{"data": com["data"]}], resumo, [sec1, sec2, sec3, sec4, sec5],
                     titulo=f"Política monetária no Brasil, reunião de {ext(com['data'])}",
                     nome=f"relatorio-politica-monetaria-{com['reuniao']}")
    for a in arquivos:
        print(a)
