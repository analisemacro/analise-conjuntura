"""Relatório de economia internacional: PIB do G20, preços ao consumidor, inflação e mercado de
trabalho dos EUA, taxas básicas e câmbio.

Usa as tools da pasta e as skills graficos-conjuntura e relatorio-conjuntura. Os gráficos vêm dos
scripts grafico_*.py, rodados a cada execução, e entram como PNG pronto. Cada seção tem o seu período,
dito no texto.
"""

import runpy
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "internacional"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import cambio_tools as cb  # noqa: E402
import eua_tools as eu  # noqa: E402
import internacional_tools as it  # noqa: E402
import juros_tools as ju  # noqa: E402
import ocde_precos as op  # noqa: E402
import trabalho_eua as tr  # noqa: E402
from montar import MESES_EXTENSO, analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Economia internacional"


def per(m: str) -> str:
    return periodo({"mes": m})


from comum.datas import trimestre_curto as tri  # noqa: E402


def lista(nomes: list[str]) -> str:
    return nomes[0] if len(nomes) == 1 else ", ".join(nomes[:-1]) + " e " + nomes[-1]


def rodar(script: str) -> None:
    runpy.run_path(str(RAIZ / script), run_name="__main__")


def pronto(nome: str, fonte: str, numeros=()) -> dict:
    return {"arquivo": str(SAIDA / "graficos" / nome), "registros": [{"fonte": fonte}],
            "numeros": list(numeros)}


# ------------------------------------------------------------------ 1. PIB
rodar("grafico_pib_g20.py")
c1, u1 = it.comparar_paises(), it.ultimos_trimestres()
Q = c1[0]["trimestre"]
P = {x["pais"]: x for x in c1}
ATE = {x["pais"]: x["interanual_ate"] for x in u1}
linhas1 = [[x["nome"], tri(ATE[x["pais"]]), fmt(x["interanual"], 2), fmt(x["trimestral"], 2),
            "" if x["pais"] == "BRA" else fmt(x["dif_brasil"], 2)] for x in c1]
tab1 = tabela_livre(["País", "Último trimestre", f"Interanual {tri(Q)}", f"Trimestral {tri(Q)}",
                     "Brasil − país"], linhas1,
                    f"{IND}, {tri(Q)}: variação do PIB real, em %, e distância do Brasil na interanual, "
                    f"em p.p.", it.FONTE, sinal=[False, False, True, True, True])
B, G = P["BRA"], P["G20"]
acima = [x["nome"] for x in c1 if x["dif_brasil"] < 0]
abaixo = [x["nome"] for x in c1 if x["dif_brasil"] > 0]
novos = [x["nome"] for x in u1 if x["interanual_ate"] > Q]
parados = [x["nome"] for x in u1 if x["interanual_ate"] == Q]
abaixo_t = [x["nome"] for x in c1 if x["dif_brasil_tri"] > 0]
sec1 = analise(
    "O Brasil e as principais economias", it.comparar_paises, c1,
    f"Comparamos os países no trimestre mais recente com dado para todos na OCDE, {tri(Q)}: "
    f"{lista(novos)} já têm trimestre mais novo, mas {lista(parados)} não. O PIB do Brasil cresceu "
    f"{fmt(B['interanual'], 2)}% sobre o mesmo trimestre do ano anterior, e o do G20, "
    f"{fmt(G['interanual'], 2)}%. O Brasil cresceu menos que {lista(acima)} e mais que {lista(abaixo)}. "
    f"Sobre o trimestre anterior, a alta foi de {fmt(B['trimestral'], 2)}%; nessa medida, ficam abaixo do "
    f"Brasil: {lista(abaixo_t)}. As séries da OCDE têm ajuste; a taxa interanual do IBGE usa a série sem ajuste "
    f"e pode diferir. No gráfico de linhas, o eixo é limitado e alguns valores de 2020 a 2022 saem "
    f"da escala.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
    graficos_prontos=[pronto(f"pib-g20-interanual-{Q}.png", it.FONTE),
                      pronto(f"pib-g20-equivalente-{Q}.png", it.FONTE)],
)

# ------------------------------------------------------------------ 2. preços
p2 = op.precos_ultimo()
V = {(x["pais"], x["indicador"]): x for x in p2}


def cel(p: str, e: str) -> str:
    x = V[p, e]
    return "—" if x["mes"] is None or x["parada"] else fmt(x["interanual"], 2)


def mes_grupos(p: str) -> str:
    ms = {V[p, e]["mes"] for e in list(op.INDICES)[1:] if V[p, e]["mes"] and not V[p, e]["parada"]}
    return lista([per(m) for m in sorted(ms)]) if ms else "—"


linhas2 = [[n, per(V[p, "_T"]["mes"]), cel(p, "_T"), cel(p, "_TXCP01_NRG"), cel(p, "CP01"),
            cel(p, "CP045_0722"), mes_grupos(p)] for p, n in op.PAISES.items()]
F2 = "OCDE, API SDMX, DF_G20_PRICES, DF_PRICES_ALL e DF_PRICES_C2018_ALL"
tab2 = tabela_livre(["País", "Mês", "Cheio", "Sem alim. e energia", "Alimentos", "Energia",
                     "Mês dos grupos"], linhas2,
                    f"{IND}: inflação ao consumidor, variação interanual mais recente, em %", F2,
                    neutras=list(range(len(linhas2))))
mes_br = V["BRA", "_T"]["mes"]
mesmo = [x for x in (V[p, "_T"] for p in op.PAISES) if x["mes"] == mes_br]
outros = [x for x in mesmo if x["pais"] != "BRA"]
br2 = V["BRA", "_T"]["interanual"]
mais = [x["nome"] for x in outros if x["interanual"] > br2]
menos = [x["nome"] for x in outros if x["interanual"] < br2]
atras = [f"{V[p, '_T']['nome']} ({per(V[p, '_T']['mes'])})" for p in op.PAISES
         if V[p, "_T"]["mes"] != mes_br]
sec2 = analise(
    "Inflação ao consumidor nos países", op.precos_ultimo, p2,
    f"Em {per(mes_br)}, a inflação cheia do Brasil em 12 meses foi de {fmt(br2, 2)}% na OCDE. Entre os "
    f"países com o mesmo mês, ficam acima do Brasil: {lista(mais)}; abaixo: {lista(menos)}. {lista(atras)} têm mês "
    f"mais antigo e não entram na comparação. Na área do euro, o cheio foi de {cel('EA', '_T')}% e, sem "
    f"alimentos e energia, {cel('EA', '_TXCP01_NRG')}%, com energia em {cel('EA', 'CP045_0722')}%; nos "
    f"Estados Unidos, a energia chegou a {cel('USA', 'CP045_0722')}%. Para Brasil e Índia, os dataflows "
    f"consultados só têm o índice cheio atual: as séries de alimentos pararam em 2019 e ficam como traço. "
    f"O núcleo da área do euro é do HICP e tem composição diferente da dos outros.",
    PASTA, tabela=tab2, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 3. inflação dos EUA
rodar("grafico_inflacao_eua.py")
r3, u3, f3 = eu.inflacao_eua(), eu.ultimos_eua(), eu.meses_sem_calculo()
E = {x["serie"]: x for x in u3}
v3 = {(x["serie"], x["mes"]): x["variacao_12m"] for x in r3}
mes_comum = min(x["ultimo_12m"] for x in u3)
antes3 = f"{int(mes_comum[:4]) - 1}{mes_comum[4:]}"
linhas3 = [[x["nome"], per(x["ultimo_12m"]), fmt(x["variacao_12m"], 2), fmt(x["distancia_meta"], 2),
            fmt(v3[x["serie"], antes3], 2), fmt(v3[x["serie"], mes_comum], 2)] for x in u3]
F3 = "BLS, API v1, CUUR0000SA0 e CUUR0000SA0L1E; BEA, índices de preços do PCE (2.8.4), no DBnomics"
tab3 = tabela_livre(["Série", "Último mês", "12 meses (%)", "Acima da meta (p.p.)", per(antes3),
                     per(mes_comum)], linhas3,
                    f"{IND}: inflação dos EUA em 12 meses contra a meta de 2%", F3,
                    neutras=list(range(len(linhas3))))
faltam = sorted({x["mes"] for x in f3})
sec3 = analise(
    "A inflação dos EUA e a meta do Fed", eu.inflacao_eua, r3,
    f"As quatro medidas estão acima da meta de 2%. O PCE em 12 meses foi de "
    f"{fmt(E['pce']['variacao_12m'], 2)}% em {per(E['pce']['ultimo_12m'])} e o núcleo, "
    f"{fmt(E['pce_nucleo']['variacao_12m'], 2)}%; o CPI sem ajuste sazonal, em "
    f"{per(E['cpi']['ultimo_12m'])}, foi de {fmt(E['cpi']['variacao_12m'], 2)}% e o núcleo, "
    f"{fmt(E['cpi_nucleo']['variacao_12m'], 2)}%, a medida mais próxima da meta, a "
    f"{fmt(E['cpi_nucleo']['distancia_meta'], 2)} ponto. O CPI não tem variação em "
    f"{lista([per(m) for m in faltam])}, porque o BLS não publicou o índice de out/2025; nada foi "
    f"interpolado. De {per(antes3)} a {per(mes_comum)}, o PCE foi de {fmt(v3['pce', antes3], 2)}% para "
    f"{fmt(v3['pce', mes_comum], 2)}%, e o núcleo do CPI, de {fmt(v3['cpi_nucleo', antes3], 2)}% para "
    f"{fmt(v3['cpi_nucleo', mes_comum], 2)}%.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
    graficos_prontos=[pronto(f"inflacao-eua-{max(x['mes'] for x in r3)}.png", F3)],
)

# ------------------------------------------------------------------ 4. mercado de trabalho dos EUA
rodar("grafico_trabalho_eua.py")
r4 = tr.mercado_trabalho()
T, TA = r4[-1], r4[-13]
mx4 = max((x for x in r4 if x["desemprego"] is not None), key=lambda x: x["desemprego"])


def ou(v, c):
    return "sem dado" if v is None else fmt(v, c)


linhas4 = [[periodo(x) + (" (preliminar)" if x["nota_emprego"] == "preliminary" else ""),
            ou(x["variacao"], 0), ou(x["media_3m"], 1), ou(x["desemprego"], 1)] for x in r4[-13:]]
tab4 = tabela_livre(["Mês", "Variação do emprego (mil)", "Média de 3 meses (mil)", "Desemprego (%)"],
                    linhas4, f"{IND}: mercado de trabalho dos EUA, últimos 13 meses", tr.FONTE,
                    neutras=list(range(len(linhas4))))
sem4 = tr.meses_sem_dado()
sec4 = analise(
    "O mercado de trabalho dos EUA", tr.mercado_trabalho, r4,
    f"A média de 3 meses da variação do emprego não agrícola foi de {fmt(TA['media_3m'], 1)} mil em "
    f"{periodo(TA)} para {fmt(T['media_3m'], 1)} mil em {periodo(T)}, e o desemprego está em "
    f"{fmt(T['desemprego'], 1)}%, abaixo do máximo desde 2022, {fmt(mx4['desemprego'], 1)}% em "
    f"{periodo(mx4)}. O mercado aquece a partir de um ponto fraco, com variações mensais que oscilam "
    f"muito, e os meses marcados como preliminares ainda podem ser revisados. Sem dado: "
    f"{lista([x['serie'].lower() + ' de ' + per(x['mes']) for x in sem4])}; a linha do gráfico é "
    f"interrompida nesse mês.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
    graficos_prontos=[pronto(f"payroll-eua-{T['mes']}.png", tr.FONTE),
                      pronto(f"desemprego-eua-{T['mes']}.png", tr.FONTE)],
)

# ------------------------------------------------------------------ 5. juros
rodar("grafico_juros.py")
d5 = ju.diferencial()
D, DA = d5[-1], d5[-13]
t5 = {(x["mes"], x["pais"]): x["taxa"] for x in ju.taxas_mensais()}
M5 = D["mes"]
ys = [x["diferencial"] for x in d5]
linhas5 = [[ju.BANCOS[p], fmt(t5[DA["mes"], p], 3), fmt(t5[M5, p], 3),
            "" if p == "BR" else fmt(t5[M5, "BR"] - t5[M5, p], 3)]
           for p in sorted(ju.BANCOS, key=lambda q: -t5[M5, q])]
linhas5 += [["Diferencial Selic − Fed", fmt(DA["diferencial"], 3), fmt(D["diferencial"], 3), ""],
            [f"Média do diferencial desde {periodo(d5[0])}", "", fmt(sum(ys) / len(ys), 2), ""]]
tab5 = tabela_livre(["Banco central", per(DA["mes"]), per(M5), "Selic − taxa (p.p.)"], linhas5,
                    f"{IND}, {per(M5)}: taxas básicas no último dia do mês, em % ao ano", ju.FONTE,
                    neutras=list(range(len(linhas5))))
topo = max(ju.BANCOS, key=lambda p: t5[M5, p])
sec5 = analise(
    "A Selic e os juros do mundo", ju.diferencial, d5,
    f"No último dia de {per(M5)}, a Selic estava em {fmt(D['selic'], 3)}% ao ano"
    + (", a mais alta das sete taxas, " if topo == "BR" else ", ")
    + f"e a taxa do Fed, no ponto médio do intervalo, em {fmt(D['fed'], 3)}%: um diferencial de "
    f"{fmt(D['diferencial'], 3)} p.p., ante {fmt(DA['diferencial'], 3)} p.p. um ano antes e média de "
    f"{fmt(sum(ys) / len(ys), 2)} p.p. desde {periodo(d5[0])}. Usamos o último dia com dado de cada mês e "
    f"só meses completos; o BIS ainda não fechou o mês seguinte. O Japão começa em 2016, quando a série "
    f"volta a ter taxa básica. A Selic do BIS é igual à série 432 do SGS nos dias comparados.",
    PASTA, tabela=tab5, sem_grafico=True, indicador=IND,
    graficos_prontos=[pronto(f"taxas-basicas-{M5}.png", ju.FONTE),
                      pronto(f"diferencial-selic-fed-{M5}.png", ju.FONTE)],
)

# ------------------------------------------------------------------ 6. câmbio
rodar("grafico_cambio.py")
r6, v6, s6 = cb.cambio(), cb.variacao_12m(), cb.estado_sgs()
U6 = r6[-1]["mes"]
M6 = v6[0]["mes"]
W = {x["serie"]: x for x in v6}
R6 = {x["mes"]: x for x in r6}
z6 = {k: (R6[U6][k] / R6[M6][k] - 1) * 100 for k in ("dxy", "dolar")}
linhas6 = [[x["nome"], fmt(x["ano_antes"], 2), fmt(x["atual"], 2), fmt(x["variacao"], 2),
            fmt(z6[x["serie"]], 2) if x["serie"] in z6 else "sem dado"] for x in v6]
tab6 = tabela_livre(["Série", per(str(int(M6) - 100)), per(M6), "12 meses (%)",
                     f"{per(M6)} a {per(U6)} (%)"], linhas6,
                    f"{IND}: câmbio efetivo, DXY e dólar, médias mensais", cb.FONTE,
                    sinal=[False, False, False, True, True])
sec6 = analise(
    "O real e o dólar no mundo", cb.cambio, r6,
    f"Alta do câmbio efetivo é valorização da moeda. Em 12 meses até {per(M6)}, o dólar efetivo variou "
    f"{fmt(W['eer_dolar']['variacao'], 2)}% e o DXY {fmt(W['dxy']['variacao'], 2)}%, enquanto o efetivo do "
    f"real variou {fmt(W['eer_real']['variacao'], 2)}% e o dólar em reais "
    f"{fmt(W['dolar']['variacao'], 2)}%: o movimento foi próprio do real. De {per(M6)} a {per(U6)}, o dólar "
    f"em reais variou {fmt(z6['dolar'], 2)}% e o DXY {fmt(z6['dxy'], 2)}%; a maior parte da alta não é "
    f"explicada pelo DXY, e o BIS ainda não publicou o câmbio efetivo desse mês. As séries mostram o que "
    f"andou junto, não a causa. O mês mais recente do SGS, {per(s6['mes'])}, está "
    f"{'incompleto' if s6['incompleto'] else 'completo'} e fica de fora. O DXY vem do Yahoo Finance, por "
    f"rota não oficial.",
    PASTA, tabela=tab6, sem_grafico=True, indicador=IND,
    graficos_prontos=[pronto(f"cambio-efetivo-{U6}.png", cb.FONTE),
                      pronto(f"dolar-reais-{U6}.png", cb.FONTE)],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Atividade e inflação: em {tri(Q)}, o PIB do Brasil cresceu {fmt(B['interanual'], 2)}% em um ano, "
    f"ante {fmt(G['interanual'], 2)}% no G20; a inflação cheia do Brasil foi de {fmt(br2, 2)}% em "
    f"{per(mes_br)}.",
    f"Estados Unidos: o PCE está em {fmt(E['pce']['variacao_12m'], 2)}% e o núcleo em "
    f"{fmt(E['pce_nucleo']['variacao_12m'], 2)}%, acima da meta de 2%; a média de 3 meses do emprego é de "
    f"{fmt(T['media_3m'], 1)} mil vagas e o desemprego, de {fmt(T['desemprego'], 1)}%.",
    f"Juros e câmbio: a Selic está {fmt(D['diferencial'], 3)} p.p. acima da taxa do Fed em {per(M5)}; o "
    f"dólar médio variou {fmt(z6['dolar'], 2)}% em reais de {per(M6)} a {per(U6)}, e o DXY "
    f"{fmt(z6['dxy'], 2)}%.",
]

if __name__ == "__main__":
    h = date.today()
    arquivos = gerar(PASTA, IND, [{"mes": U6}], resumo, [sec1, sec2, sec3, sec4, sec5, sec6],
                     titulo=f"Economia internacional, {h.day} de {MESES_EXTENSO[h.month - 1]} de {h.year}",
                     nome=f"relatorio-economia-internacional-{h:%Y%m%d}")
    for a in arquivos:
        print(a)
