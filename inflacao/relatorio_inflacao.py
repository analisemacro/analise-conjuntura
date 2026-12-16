"""Relatório de inflação: leitura conjunta, meta, núcleos, segmentos, difusão, contribuições dos
grupos, pesos do IPCA e os seis índices.

Usa as tools de inflacao_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os
gráficos (seis linhas, faixa da meta, barras de pesos e contribuições, empilhadas com 9 grupos)
são desenhados por grafico_indices.py, grafico_meta.py e grafico_grupos.py e entram como PNG
pronto; os números anotados neles entram na checagem do texto.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "inflacao"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import grafico_grupos as gg  # noqa: E402
import grafico_indices as gi  # noqa: E402
import grafico_difusao as gd  # noqa: E402
import grafico_meta as gm  # noqa: E402
import grafico_nucleos as gn  # noqa: E402
import grafico_segmentos as gs  # noqa: E402
import inflacao_tools as t  # noqa: E402
from montar import analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Inflação"
GRAF = SAIDA / "graficos"
GRAF.mkdir(exist_ok=True)


from comum.datas import mes_extenso as ext  # noqa: E402


def per(mes: str) -> str:
    return periodo({"mes": mes})


def nomes_com(valor: float, chaves) -> str:
    """Nomes dos núcleos cujo valor, a duas casas como na tabela, é igual a valor."""
    achados = [t.NUCLEOS[k][1] for k in chaves if round(N[k], 2) == round(valor, 2)]
    return achados[0] if len(achados) == 1 else ", ".join(achados[:-1]) + " e " + achados[-1]


def posicao_teto(v: float, teto: float) -> str:
    if round(v, 4) == round(teto, 4):
        return "no teto do intervalo"
    return "abaixo do teto do intervalo" if v < teto else "acima do teto do intervalo"


def lado(v: float, ref: float) -> str:
    """'acima da', 'abaixo da' ou 'igual à', para comparar com um substantivo feminino."""
    return "acima da" if v > ref else "abaixo da" if v < ref else "igual à"


def mudou(antes: float, depois: float) -> str:
    return "caiu" if depois < antes else "subiu" if depois > antes else "ficou estável"


# ------------------------------------------------------------------ 1. meta
mt = t.ipca_meta("200601")
U1 = mt[-1]
desde25 = [r for r in mt if r["mes"] >= "202501"]
acima25 = sum(r["fora"] == "acima" for r in desde25)
abaixo25 = sum(r["fora"] == "abaixo" for r in desde25)
n_acima = sum(r["fora"] == "acima" for r in mt)
n_abaixo = sum(r["fora"] == "abaixo" for r in mt)
maior_seq = max(r["seguidos_fora"] for r in desde25)
fim_maior = next(r for r in desde25 if r["seguidos_fora"] == maior_seq)
SITUACAO = {"acima": "acima do teto", "abaixo": "abaixo do piso", None: "dentro"}
linhas1 = [[per(r["mes"]), fmt(r["ipca_12m"], 2), fmt(r["meta"], 2), fmt(r["piso"], 2),
            fmt(r["teto"], 2), SITUACAO[r["fora"]], str(r["seguidos_fora"])]
           for r in mt[-12:]]
tab1 = tabela_livre(["Mês", "IPCA em 12 meses (%)", "Meta (%)", "Piso (%)", "Teto (%)", "Situação",
                     "Meses seguidos fora"], linhas1,
                    f"{IND}: IPCA em 12 meses contra a meta contínua, últimos 12 meses",
                    U1["fonte"], neutras=list(range(12)))
png1 = gm.grafico(mt, GRAF / f"ipca-meta-{U1['mes']}.png")
sec1 = analise(
    "A inflação e a meta", t.ipca_meta, mt,
    f"Em {ext(U1['mes'])}, o IPCA acumulado em 12 meses foi de {fmt(U1['ipca_12m'], 2)}%, acima do "
    f"teto de {fmt(U1['teto'], 2)}% do intervalo da meta de {fmt(U1['meta'], 2)}%. É o "
    f"{U1['seguidos_fora']}º mês seguido fora do intervalo. Desde janeiro de 2025, quando a meta "
    f"passou a ser contínua e o IPCA em 12 meses é comparado com ela todo mês, o índice ficou "
    f"{acima25} dos {len(desde25)} meses acima do teto e {abaixo25} abaixo do piso. A sequência mais "
    f"longa foi de {maior_seq} meses, até {per(fim_maior['mes'])}; ela tinha começado antes, em outubro "
    f"de 2024, mas a contagem da meta contínua parte de janeiro de 2025. Desde 2006, foram "
    f"{n_acima} meses acima do teto e {n_abaixo} abaixo do piso; os meses abaixo concentram-se entre "
    f"2017 e 2020.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png1, "registros": mt,
                       "numeros": [U1["ipca_12m"], U1["teto"], U1["meta"], U1["piso"]]}],
)

# ------------------------------------------------------------------ 2. contribuições
M = t.ultimo_mes_7060()
ct = t.contribuicoes_grupos(M, 12)
fecho = next(c for c in ct if c["mes"] == M and c["grupo"] == "soma")
dif_max = max(abs(c["diferenca"]) for c in ct if c["grupo"] == "soma")
do_mes = sorted([c for c in ct if c["mes"] == M and c["grupo"] != "soma"],
                key=lambda c: -c["contribuicao"])
somas = {}
for c in ct:
    if c["grupo"] != "soma":
        somas[c["grupo"]] = somas.get(c["grupo"], 0.0) + c["contribuicao"]
linhas2 = [[c["grupo"], fmt(c["peso_anterior"], 2), fmt(c["variacao"], 2),
            fmt(c["contribuicao"], 2), fmt(somas[c["grupo"]], 2)] for c in do_mes]
linhas2.append(["Soma dos grupos", "", "", fmt(fecho["contribuicao"], 4),
                fmt(sum(somas.values()), 2)])
linhas2.append(["Índice geral", "", fmt(fecho["indice_geral"], 2), "", ""])
linhas2.append(["Diferença (soma − índice)", "", "", fmt(fecho["diferenca"], 4), ""])
linhas2.append(["Maior diferença em 12 meses, em módulo", "", "", fmt(dif_max, 4), ""])
tab2 = tabela_livre(["Grupo", f"Peso {per(t._mes_antes(M, 1))}", f"Variação {per(M)}",
                     f"Contribuição {per(M)}", "Soma em 12 meses"], linhas2,
                    f"{IND}, {ext(M)}: contribuição de cada grupo para o IPCA do mês (peso e "
                    f"variação em %, contribuições em p.p.)",
                    ct[0]["fonte"], sinal=[False, False, True, True, True],
                    totais=[len(linhas2) - 4, len(linhas2) - 3])
png2a = gg.grafico_contribuicao(ct, GRAF / f"ipca-contribuicao-grupos-{M}.png")
png2b = gg.grafico_empilhado(ct, GRAF / f"ipca-contribuicao-12m-{M}.png")
sobe, cai = do_mes[0], [c for c in do_mes if c["contribuicao"] < 0]
subs = t.maiores_subitens(10, M)
S = {s["subitem"]: s for s in subs}
maior12 = max(somas, key=somas.get)
seg12 = sorted(somas, key=somas.get)[-2]
sec2 = analise(
    "Quem puxou o IPCA do mês", t.contribuicoes_grupos, ct,
    f"O IPCA subiu {fmt(fecho['indice_geral'], 2)}% em {ext(M)}. A contribuição de cada grupo é o seu "
    f"peso no mês anterior vezes a variação do mês, dividido por 100. {sobe['grupo']} foi o grupo que "
    f"mais puxou para cima: alta de {fmt(sobe['variacao'], 2)}% e contribuição de "
    f"{fmt(sobe['contribuicao'], 2)} p.p. Puxaram para baixo "
    + " e ".join(f"{c['grupo']} ({fmt(c['contribuicao'], 2)} p.p., variação de {fmt(c['variacao'], 2)}%)"
                 for c in cai[::-1])
    + ". Entre os subitens de maior peso, "
    + " e ".join(f"{rotulo} {mudou(0, S[nome]['variacao'])}"
                 + ("" if S[nome]["variacao"] == 0 else f" {fmt(abs(S[nome]['variacao']), 2)}%")
                 for nome, rotulo in (("Gasolina", "a gasolina"),
                                      ("Energia elétrica residencial", "a energia elétrica residencial")))
    + f". A soma das "
    f"contribuições dá {fmt(fecho['contribuicao'], 4)}, e a diferença para o índice geral, "
    f"{fmt(fecho['diferenca'], 4)} p.p., vem do arredondamento das variações a duas casas; nos 12 meses, "
    f"a maior diferença foi de {fmt(dif_max, 4)} p.p. Somando as contribuições mensais de "
    f"{per(ct[0]['mes'])} a {per(M)}, {maior12} lidera com {fmt(somas[maior12], 2)} p.p., à frente de "
    f"{seg12} ({fmt(somas[seg12], 2)} p.p.). Essa soma ({fmt(sum(somas.values()), 2)}) não é o IPCA em 12 "
    f"meses, que compõe as taxas mensais.",
    PASTA, tabela=tab2, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png2a, "registros": ct,
         "numeros": [c["contribuicao"] for c in do_mes]},
        {"arquivo": png2b, "registros": ct, "numeros": []},
    ],
)

# ------------------------------------------------------------------ 3. pesos
pg = t.pesos_grupos(M)
G = {p["grupo"]: p for p in pg}
cp = t.conferir_pesos(M)
dif_itens = max(abs(r["diferenca"]) for r in cp[1:])
linhas3 = [[s["subitem"], s["grupo"], fmt(s["peso"], 2), fmt(s["variacao"], 2)] for s in subs]
soma10 = sum(s["peso"] for s in subs)
linhas3.append(["Soma dos 10", "", fmt(soma10, 2), ""])
linhas3.append(["Soma dos 9 grupos", "", fmt(G["soma"]["peso"], 4), ""])
linhas3.append(["Maior diferença entre item e soma dos subitens", "", fmt(dif_itens, 4), ""])
tab3 = tabela_livre(["Subitem", "Grupo", "Peso (%)", f"Variação {per(M)} (%)"], linhas3,
                    f"{IND}, pesos de {ext(M)}: os 10 subitens de maior peso no IPCA",
                    subs[0]["fonte"], sinal=[False, False, False, True],
                    totais=[10, 11, 12], neutras=[12])
png3 = gg.grafico_pesos(pg, GRAF / f"ipca-pesos-grupos-{M}.png")
gr = [p for p in pg if p["grupo"] != "soma"]
sec3 = analise(
    "Quanto cada grupo pesa", t.pesos_grupos, pg,
    f"Os pesos de {ext(M)} vêm da tabela 7060 do SIDRA, com a estrutura da POF 2017-2018, e são "
    f"atualizados todo mês pela variação relativa dos preços; são eles que ponderam a variação de "
    f"{ext(t._mes_antes(M, -1))}. {gr[0]['grupo']} ({fmt(gr[0]['peso'])}%) e {gr[1]['grupo']} "
    f"({fmt(gr[1]['peso'])}%) são os maiores grupos, e com {gr[2]['grupo']} ({fmt(gr[2]['peso'])}%) "
    f"passam da metade do índice. Os 10 subitens de maior peso somam {fmt(soma10, 2)}%; a gasolina "
    f"sozinha pesa {fmt(S['Gasolina']['peso'], 2)}%. Conferimos a estrutura: os 9 grupos somam "
    f"{fmt(G['soma']['peso'], 4)} e, nos 51 itens, a soma dos subitens difere do peso do item em no "
    f"máximo {fmt(dif_itens, 4)}, arredondamento dos pesos a quatro casas.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png3, "registros": pg, "numeros": [p["peso"] for p in gr]}],
)

# ------------------------------------------------------------------ 4. os seis índices
ix = t.indices_12m("201001")
um = t.ultimo_mes()
extremos = {}
for k in t.ORDEM:
    s = [r for r in ix if r[k] is not None]
    extremos[k] = (max(s, key=lambda r: r[k]), min(s, key=lambda r: r[k]))
linhas4 = [[r["nome"], "IBGE" if r["indice"] in t.SIDRA else t.SGS[r["indice"]][2], per(r["mes"]),
            fmt(r["mensal"], 2), fmt(r["doze_meses"], 2), fmt(r["doze_meses_ano_anterior"], 2),
            fmt(extremos[r["indice"]][0][r["indice"]], 2), per(extremos[r["indice"]][0]["mes"]),
            fmt(extremos[r["indice"]][1][r["indice"]], 2), per(extremos[r["indice"]][1]["mes"])]
           for r in um]
tab4 = tabela_livre(["Índice", "Fonte", "Mês", "No mês", "12 meses", "Ano antes",
                     "Máximo", "em", "Mínimo", "em"], linhas4,
                    f"{IND}: último mês de cada índice, variação em 12 meses um ano antes, e máximo e "
                    f"mínimo em 12 meses desde janeiro de 2010 (em %)",
                    "IBGE, SIDRA, tabelas 1737, 1736 e 3065; FGV e Fipe via Banco Central, SGS, séries "
                    "189, 190 e 193 (12 meses: composição nossa)",
                    sinal=[False, False, False, True, True, True, True, False, True, False])
png4 = gi.grafico(ix, GRAF / f"indices-12m-{ix[-1]['mes']}.png")
I = {r["indice"]: r for r in um}
ipca_pico = next(r for r in ix if r["mes"] == extremos["igpm"][0]["mes"])["ipca"]
ipca_vale = next(r for r in ix if r["mes"] == extremos["igpm"][1]["mes"])["ipca"]
consumo = [I[k]["doze_meses"] for k in ("ipca", "inpc", "ipca15")]
sec4 = analise(
    "Os seis índices de preços", t.indices_12m, ix,
    f"Os índices ao consumidor contam a mesma história: em 12 meses até {ext(I['ipca']['mes'])}, o "
    f"IPCA acumulava {fmt(I['ipca']['doze_meses'], 2)}% e o INPC {fmt(I['inpc']['doze_meses'], 2)}%; "
    f"o IPCA-15 de {ext(I['ipca15']['mes'])}, {fmt(I['ipca15']['doze_meses'], 2)}%; e o "
    f"IPC-Fipe, que só mede a cidade de São Paulo, {fmt(I['ipcfipe']['doze_meses'], 2)}% até "
    f"{per(I['ipcfipe']['mes'])}. Os índices gerais da FGV seguem outro caminho, porque 60% do peso está "
    f"nos preços ao produtor, puxados por commodities e câmbio. O IGP-M chegou a "
    f"{fmt(extremos['igpm'][0]['igpm'], 2)}% em {per(extremos['igpm'][0]['mes'])} e a "
    f"{fmt(extremos['igpm'][1]['igpm'], 2)}% em {per(extremos['igpm'][1]['mes'])}, sem que o IPCA "
    f"saísse de {fmt(extremos['ipca'][1]['ipca'], 2)}% a {fmt(extremos['ipca'][0]['ipca'], 2)}% no período. Agora os IGPs voltaram a ficar acima: o IGP-M acumula "
    f"{fmt(I['igpm']['doze_meses'], 2)}%, contra {fmt(I['igpm']['doze_meses_ano_anterior'], 2)}% um ano "
    f"antes. Compomos em 12 meses as variações mensais do IGP-M, do IGP-DI e do IPC-Fipe; o IPCA do "
    f"SIDRA confere com a série 13522 do SGS em todos os meses desde 2010.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png4, "registros": ix,
                       "numeros": [I[k]["doze_meses"] for k in t.ORDEM]
                       + [extremos["igpm"][0]["igpm"]]}],
)

# ------------------------------------------------------------------ 5. núcleos
nc = t.nucleos_12m("201501")
N = nc[-1]
NA = next(r for r in nc if r["mes"] == t._mes_antes(N["mes"], 12))
n25 = [r for r in nc if r["mes"] >= "202501"]
n_acima = sum(r["media5"] > r["teto"] for r in n25)
pico = max(n25, key=lambda r: r["media5"])
desde_fev = [r for r in nc if r["mes"] >= f"{N['mes'][:4]}02"]
fev = [r["media5"] for r in desde_fev]
linhas5 = [[f"{t.NUCLEOS[k][1]}{' (RPM)' if k in t.NUCLEOS_RPM else ''}", str(t.NUCLEOS[k][0]),
            fmt(NA[k], 2), fmt(N[k], 2), fmt(N[k] - NA[k], 2)]
           for k in sorted(t.NUCLEOS, key=lambda k: -N[k])]
linhas5 += [["Média dos cinco do RPM", "", fmt(NA["media5"], 2), fmt(N["media5"], 2),
             fmt(N["media5"] - NA["media5"], 2)],
            ["Média dos cinco, sem arredondar", "", "", fmt(N["media5"], 4), ""],
            ["Menor dos cinco", "", fmt(NA["min5"], 2), fmt(N["min5"], 2), ""],
            ["Maior dos cinco", "", fmt(NA["max5"], 2), fmt(N["max5"], 2), ""],
            [f"Média dos cinco: pico desde 2025 ({per(pico['mes'])})", "", "",
             fmt(pico["media5"], 2), ""],
            [f"Média dos cinco: menor e maior desde {per(desde_fev[0]['mes'])}", "",
             fmt(min(fev), 2), fmt(max(fev), 2), ""],
            ["IPCA", "13522", fmt(NA["ipca"], 2), fmt(N["ipca"], 2), fmt(N["ipca"] - NA["ipca"], 2)],
            ["Meta", "13521", fmt(NA["meta"], 2), fmt(N["meta"], 2), ""],
            ["Teto", "", fmt(NA["teto"], 2), fmt(N["teto"], 2), ""],
            ["Média dos cinco menos a meta", "", fmt(NA["media5"] - NA["meta"], 2),
             fmt(N["media5"] - N["meta"], 2), ""]]
tab5 = tabela_livre(["Núcleo", "Código SGS", per(NA["mes"]), per(N["mes"]), "Variação (p.p.)"],
                    linhas5, f"{IND}: núcleos do IPCA em 12 meses, em %",
                    N["fonte"], sinal=[False, False, False, False, True],
                    totais=[9], neutras=list(range(10, len(linhas5))))
png5 = gn.grafico(nc, GRAF / f"nucleos-{N['mes']}.png")

sec5 = analise(
    "A tendência: núcleos de inflação", t.nucleos_12m, nc,
    f"Os núcleos tiram do IPCA os preços mais voláteis ou reponderam a cesta para mostrar a tendência. "
    f"O Relatório de Política Monetária acompanha a média de cinco deles: EX0, EX3, MS, DP e P55. Em "
    f"{ext(N['mes'])}, essa média acumulava {fmt(N['media5'], 2)}% em 12 meses "
    f"({fmt(N['media5'], 4)}%, {posicao_teto(N['media5'], N['teto'])}, de {fmt(N['teto'], 2)}%) e "
    f"estava {fmt(abs(N['media5'] - N['meta']), 2)} p.p. {lado(N['media5'], N['meta'])} meta. Os "
    f"cinco iam de {fmt(N['min5'], 2)}% ({nomes_com(N['min5'], t.NUCLEOS_RPM)}) a "
    f"{fmt(N['max5'], 2)}% ({nomes_com(N['max5'], t.NUCLEOS_RPM)}), e nenhum dos nove núcleos ficava "
    f"abaixo de {fmt(N['min9'], 2)}% ({nomes_com(N['min9'], t.NUCLEOS)}). Em um ano, a média "
    f"{mudou(NA['media5'], N['media5'])} de "
    f"{fmt(NA['media5'], 2)}% para {fmt(N['media5'], 2)}%, mas desde fevereiro oscila entre "
    f"{fmt(min(fev), 2)}% e {fmt(max(fev), 2)}%. Desde janeiro de 2025, ficou acima do teto em "
    f"{n_acima} dos {len(n25)} meses, com pico de {fmt(pico['media5'], 2)}% em {per(pico['mes'])}. Com "
    f"o IPCA cheio em {fmt(N['ipca'], 2)}%, colado nos núcleos, a alta do índice reflete a tendência, "
    f"não um choque passageiro.",
    PASTA, tabela=tab5, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png5, "registros": nc,
                       "numeros": [N["ipca"], N["media5"], N["min5"], N["max5"], N["meta"]]}],
)

# ------------------------------------------------------------------ 6. segmentos
sg = t.segmentos_12m("201001")
SG = sg[-1]
SA = next(r for r in sg if r["mes"] == t._mes_antes(SG["mes"], 12))
ordem6 = ["ipca", "livres", "monitorados", "alimentacao_domicilio", "servicos",
          "servicos_subjacentes", "industriais", "comercializaveis", "nao_comercializaveis"]
nome6 = {k: n for k, (_, n) in t.SEGMENTOS.items()} | {"ipca": "IPCA"}
cod6 = {k: str(c) for k, (c, _) in t.SEGMENTOS.items()} | {"ipca": "13522"}
linhas6 = [[nome6[k], cod6[k], fmt(SA[k], 2), fmt(SG[k], 2), fmt(SG[k] - SA[k], 2)] for k in ordem6]
tab6 = tabela_livre(["Segmento", "Código SGS", per(SA["mes"]), per(SG["mes"]), "Variação (p.p.)"],
                    linhas6, f"{IND}: segmentos do IPCA (NT 57 do BCB) em 12 meses, em %",
                    SG["fonte"], sinal=[False, False, False, False, True])
pngs6 = gs.graficos(sg, GRAF)
sec6 = analise(
    "De onde vem a alta: segmentos do IPCA", t.segmentos_12m, sg,
    f"A Nota Técnica 57 do Banco Central divide o IPCA em preços livres e monitorados (os que dependem "
    f"de órgão público ou agência reguladora) e os livres em alimentação no domicílio, serviços e bens "
    f"industriais. Em 12 meses até {ext(SG['mes'])}, os livres subiram {fmt(SG['livres'], 2)}% e os "
    f"monitorados {fmt(SG['monitorados'], 2)}%. Dentro dos livres, alimentação no domicílio "
    f"({fmt(SG['alimentacao_domicilio'], 2)}%) e serviços ({fmt(SG['servicos'], 2)}%) subiram quase o "
    f"dobro dos bens industriais ({fmt(SG['industriais'], 2)}%). As direções em um ano são opostas: a "
    f"comida acelerou {fmt(SG['alimentacao_domicilio'] - SA['alimentacao_domicilio'], 2)} p.p., e os "
    f"serviços subjacentes, que tiram os itens voláteis, desaceleraram de "
    f"{fmt(SA['servicos_subjacentes'], 2)}% para {fmt(SG['servicos_subjacentes'], 2)}%. Os não "
    f"comercializáveis, pouco expostos ao comércio externo, sobem "
    f"{fmt(SG['nao_comercializaveis'], 2)}%, contra {fmt(SG['comercializaveis'], 2)}% dos "
    f"comercializáveis. As taxas mostram quanto cada segmento subiu, não quanto contribuiu para o IPCA.",
    PASTA, tabela=tab6, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": p_, "registros": sg, "numeros": [SG[k] for k in ordem6]}
                      for p_ in pngs6],
)

# ------------------------------------------------------------------ 7. difusão
df = [r for r in t.difusao("200901") if r["mes"] >= "201001"]
D = {r["mes"]: r for r in df}
DU = df[-1]
media_dif = sum(r["difusao"] for r in df) / len(df)
rc = t.recalcular_difusao(DU["mes"])[0]
linhas7 = [[per(m), fmt(D[m]["difusao"], 2), fmt(D[m]["media_mesmo_mes_10a"], 2),
            fmt(D[m]["media_12m"], 2)] for m in sorted(D)[-3:]]
linhas7 += [[f"Média de {per(df[0]['mes'])} a {per(DU['mes'])}", fmt(media_dif, 2), "", ""],
            [f"Recálculo de {per(DU['mes'])}: {rc['positivos']} de {rc['subitens_pesquisados']} "
             f"subitens com alta", fmt(rc["calculada"], 4), "", ""],
            ["Diferença entre o recálculo e o SGS (p.p.)", fmt(rc["diferenca"], 4), "", ""]]
tab7 = tabela_livre(["Mês", "Difusão (%)", "Média do mesmo mês, 10 anos antes (%)",
                     "Média de 12 meses (%)"], linhas7,
                    f"{IND}: difusão do IPCA, % dos subitens com alta no mês",
                    "Banco Central, SGS, série 21379; IBGE, SIDRA, tabela 7060 (variável 63)",
                    neutras=list(range(len(linhas7))))
png7 = gd.grafico(df, GRAF / f"difusao-{DU['mes']}.png")
ant = [D[m] for m in sorted(D)[-3:-1]]
sec7 = analise(
    "Espalhada ou concentrada: difusão", t.difusao, df,
    f"A difusão é a porcentagem dos subitens do IPCA que subiram no mês, sem os pesos: um nível, que "
    f"não se acumula. Em {ext(DU['mes'])}, {rc['positivos']} dos {rc['subitens_pesquisados']} subitens "
    f"subiram, {fmt(DU['difusao'], 2)}%, {lado(DU['difusao'], DU['media_mesmo_mes_10a'])} média dos "
    f"mesmos meses nos dez anos anteriores ({fmt(DU['media_mesmo_mes_10a'], 2)}%). Nos dois meses "
    f"anteriores, "
    + " e ".join(f"{per(r['mes'])} ficou {lado(r['difusao'], r['media_mesmo_mes_10a'])} sua média "
                 f"({fmt(r['difusao'], 2)}%, contra {fmt(r['media_mesmo_mes_10a'], 2)}%)" for r in ant)
    + f". A média de 12 meses, {fmt(DU['media_12m'], 2)}%, está "
    f"{lado(DU['media_12m'], media_dif)} média desde 2010 ({fmt(media_dif, 2)}%)"
    + (": a alta não está mais espalhada que o habitual." if DU["media_12m"] <= media_dif else
       ": a alta está mais espalhada que o habitual.")
    + f" Recalculamos o mês com os "
    f"subitens da tabela 7060 do SIDRA e chegamos a {fmt(rc['calculada'], 4)}%; a diferença para o "
    f"SGS, {fmt(rc['diferenca'], 4)} p.p., é arredondamento.",
    PASTA, tabela=tab7, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png7, "registros": df,
                       "numeros": [DU["difusao"], DU["media_12m"], media_dif]}],
)

# ------------------------------------------------------------------ 0. leitura conjunta
pn = t.painel_inflacao(U1["mes"])
P = {r["medida"]: r for r in pn}
dist = P["Média dos cinco núcleos"]["atual"] - P["Meta"]["atual"]
linhas0 = [[r["medida"], fmt(r["ano_antes"], 2), fmt(r["atual"], 2),
            "" if r["medida"] == "Meta" else fmt(r["variacao"], 2)] for r in pn]
linhas0.append(["Média dos cinco núcleos menos a meta", "", fmt(dist, 2), ""])
tab0 = tabela_livre(["Medida", per(t._mes_antes(U1["mes"], 12)), per(U1["mes"]),
                     "Variação (p.p.)"], linhas0,
                    f"{IND}: as medidas de preços em 12 meses, em % (difusão: média de 12 meses, "
                    f"em % dos subitens)",
                    "Banco Central, SGS, séries 13522, 13521, 21379 e 189; núcleos e segmentos da "
                    "NT 57 (12 meses: composição nossa)",
                    sinal=[False, False, False, True], neutras=[1, len(linhas0) - 1])
g = {k: P[k]["atual"] for k in P}
v = {k: P[k]["variacao"] for k in P}
sec0 = analise(
    "Leitura conjunta", t.painel_inflacao, pn,
    f"As medidas contam uma história coerente. O nível está alto: o IPCA acumula "
    f"{fmt(g['IPCA'], 2)}% em 12 meses, e a média dos núcleos, que mede a tendência, "
    f"{fmt(g['Média dos cinco núcleos'], 2)}%, {fmt(dist, 2)} p.p. acima da meta de "
    f"{fmt(g['Meta'], 2)}%. Como o índice cheio está colado nos núcleos, a alta não é choque "
    f"passageiro e tende a persistir. A melhora do último ano é lenta: a média dos núcleos recuou "
    f"{fmt(abs(v['Média dos cinco núcleos']), 2)} p.p. e os serviços subjacentes "
    f"{fmt(abs(v['Serviços subjacentes']), 2)} p.p., mas os serviços ainda sobem {fmt(g['Serviços'], 2)}%. "
    f"A composição mudou: a alimentação no domicílio acelerou "
    f"{fmt(v['Alimentação no domicílio'], 2)} p.p., para {fmt(g['Alimentação no domicílio'], 2)}%, "
    f"enquanto bens industriais ({fmt(g['Bens industriais'], 2)}%), comercializáveis "
    f"({fmt(g['Comercializáveis'], 2)}%) e monitorados ({fmt(g['Monitorados'], 2)}%) seguram o "
    f"índice. A alta não está mais espalhada que o habitual: a difusão média de 12 meses é de "
    f"{fmt(g['Difusão, média de 12 meses'], 2)}%. O risco vem do atacado: o IGP-M passou de "
    f"{fmt(P['IGP-M']['ano_antes'], 2)}% para {fmt(g['IGP-M'], 2)}% em 12 meses, e a alta dos preços "
    f"ao produtor pode chegar aos bens e à comida nos próximos meses.",
    PASTA, tabela=tab0, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Tendência: o IPCA em 12 meses foi de {fmt(U1['ipca_12m'], 2)}% em {ext(U1['mes'])}, acima do "
    f"teto de {fmt(U1['teto'], 2)}% pelo {U1['seguidos_fora']}º mês seguido, e a média dos cinco "
    f"núcleos, {fmt(N['media5'], 2)}%, está {fmt(N['media5'] - N['meta'], 2)} p.p. acima da meta: a "
    f"alta tende a persistir.",
    f"Composição: alimentação no domicílio ({fmt(SG['alimentacao_domicilio'], 2)}%) e serviços "
    f"({fmt(SG['servicos'], 2)}%) puxam; bens industriais ({fmt(SG['industriais'], 2)}%) e "
    f"monitorados ({fmt(SG['monitorados'], 2)}%) seguram. No mês, o IPCA subiu "
    f"{fmt(fecho['indice_geral'], 2)}%, com {sobe['grupo']} contribuindo "
    f"{fmt(sobe['contribuicao'], 2)} p.p.",
    f"Risco: a difusão média ({fmt(DU['media_12m'], 2)}%) está abaixo do habitual, mas o IGP-M "
    f"acelerou de {fmt(I['igpm']['doze_meses_ano_anterior'], 2)}% para "
    f"{fmt(I['igpm']['doze_meses'], 2)}% em 12 meses, e a pressão no atacado pode chegar ao "
    f"consumidor.",
]

if __name__ == "__main__":
    arquivos = gerar(PASTA, IND, [{"mes": U1["mes"]}], resumo, [sec0, sec1, sec5, sec6, sec7, sec2, sec3, sec4],
                     titulo=f"Inflação no Brasil, dados até {ext(U1['mes'])}",
                     nome=f"relatorio-inflacao-{U1['mes']}")
    for a in arquivos:
        print(a)
