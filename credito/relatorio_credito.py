"""Relatório de conjuntura do mercado de crédito do mês de referência.

Usa as tools de credito_tools.py e as skills graficos-conjuntura e relatorio-conjuntura.
Cada análise termina no último mês comum às suas séries, e o texto diz qual é. O saldo é
estoque (variação entre duas datas); as concessões são fluxo (soma de 12 meses, valores
reais a preços do mês de referência). O ajuste sazonal das concessões é nosso, pelo X-13.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "credito"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import credito_tools as c  # noqa: E402
from montar import analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Crédito"
NOMES = {
    "nominal": "Nominal", "real": "Real", "real_sa": "Real, com ajuste sazonal (nosso, X-13)",
    "pf": "Pessoas físicas", "pj": "Pessoas jurídicas", "livres": "Recursos livres",
    "direcionadas": "Recursos direcionados", "saldo_pib": "Saldo em % do PIB",
    "variacao_total": "Total", "variacao_pf": "Pessoas físicas", "variacao_pj": "Pessoas jurídicas",
    "publicos": "Bancos públicos", "privados": "Bancos privados",
    "juros_total": "Taxa média de juros", "spread_total": "Spread", "selic": "Selic",
    "juros_pf": "Pessoas físicas", "juros_pj": "Pessoas jurídicas",
    "inadimplencia_total": "Total", "inadimplencia_pf": "Pessoas físicas",
    "inadimplencia_pj": "Pessoas jurídicas", "rotativo": "Rotativo do cartão",
    "consignado": "Consignado", "veiculos": "Veículos", "endividamento": "Endividamento",
    "endividamento_sem_habitacional": "Endividamento sem habitacional",
    "comprometimento_renda": "Comprometimento da renda", "real_12m": "Concessões reais em 12 meses",
}


from comum.datas import mes_extenso as ext  # noqa: E402


def bi(v: float) -> float:
    """R$ milhões -> R$ bilhões."""
    return round(v / 1000, 3)


def tri(v: float) -> float:
    """R$ milhões -> R$ trilhões."""
    return round(v / 1e6, 4)


def dif(a, b) -> str:
    return "–" if a is None or b is None else fmt(a - b)


def subiu(v: float, unidade: str = " p.p.") -> str:
    if fmt(v) == fmt(0):
        return "ficou estável"
    return f"{'subiu' if v > 0 else 'caiu'} {fmt(abs(v))}{unidade}"


# ------------------------------------------------------------------ coleta
ef = c.estoque_e_fluxo()[0]
T = ef["mes"]
ROT, ROT1, ROT12 = periodo({"mes": T}), periodo({"mes": c._deslocar(T, 1)}), periodo({"mes": c._deslocar(T, 12)})
conc = c.concessoes_credito()
seg = c.concessoes_segmentos()
saldo = c.saldo_credito()
bancos = c.bancos_publicos_privados()
juros = c.juros_spread_selic()
jpfpj = c.juros_pf_pj()
inad = c.inadimplencia_credito()
modal = c.modalidades_pf()
fam = c.familias_credito()

por_mes = lambda regs: {r["mes"]: r for r in regs}  # noqa: E731
CO, SA, JU, JP, IN, BA = (por_mes(x) for x in (conc, saldo, juros, jpfpj, inad, bancos))
F = fam[-1]
TF = F["mes"]
FA = por_mes(fam)
FONTE_X13 = "ajuste sazonal X-13ARIMA-SEATS: Análise Macro"


def ultimos(regs, n=6):
    return [r for r in regs if r["mes"] <= T][-n:]


# ------------------------------------------------------------------ 1. o mês em números
co = CO[T]
linhas1 = [
    ["Concessões no mês", "R$ bilhões", ROT, fmt(bi(ef["concessoes"]))],
    ["Concessões em 12 meses", "R$ bilhões", ROT, fmt(bi(ef["concessoes_12m"]))],
    ["Concessões reais em 12 meses, variação", "%", ROT, fmt(co["variacao_12m"])],
    ["Saldo", "R$ bilhões", ROT, fmt(bi(ef["saldo"]))],
    ["Saldo, variação em 12 meses", "%", ROT, fmt(ef["variacao_saldo_12m"])],
    ["Saldo em % do PIB", "% do PIB", ROT, fmt(SA[T]["saldo_pib"])],
    ["Taxa média de juros", "% ao ano", ROT, fmt(JU[T]["juros_total"])],
    ["Spread", "p.p.", ROT, fmt(JU[T]["spread_total"])],
    ["Inadimplência", "% do saldo", ROT, fmt(IN[T]["inadimplencia_total"])],
    ["Endividamento das famílias", "% da renda em 12 meses", periodo(F), fmt(F["endividamento"])],
    ["Comprometimento da renda", "% da renda", periodo(F), fmt(F["comprometimento_renda"])],
]
tab1 = tabela_livre(["Indicador", "Unidade", "Mês", "Valor"], linhas1,
                    f"{IND}, {ext(T)}: o mês em números",
                    "Banco Central, SGS; IBGE, SIDRA, tabela 1737",
                    sinal=[False, False, False, False])
sec1 = analise(
    "O mês em números", c.estoque_e_fluxo, [ef],
    f"O mês de referência é {ext(T)}, o último com dado em todas as séries de crédito; as séries "
    f"das famílias vão até {ext(TF)}. O saldo, o estoque que os tomadores devem no fim do mês, "
    f"chegou a R$ {fmt(bi(ef['saldo']))} bilhões, {fmt(ef['variacao_saldo_12m'])}% acima de {ROT12}. "
    f"As concessões, o fluxo de empréstimos novos, somaram R$ {fmt(bi(ef['concessoes']))} bilhões no "
    f"mês e R$ {fmt(bi(ef['concessoes_12m']))} bilhões em 12 meses. O saldo nunca se soma no tempo; "
    f"as concessões, sim.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 2. concessões
conc_bi = [{"mes": r["mes"], "nominal": bi(r["nominal"]), "real": bi(r["real"]),
            "real_sa": bi(r["real_sa"]), "real_12m": None if r["real_12m"] is None else tri(r["real_12m"]),
            "variacao_12m": r["variacao_12m"], "fonte": r["fonte"]} for r in conc]
seg_bi = [{"mes": r["mes"], "recorte": r["recorte"], "real_sa": bi(r["real_sa"]),
           "fonte": r["fonte"]} for r in seg]
S = {r["recorte"]: r for r in seg if r["mes"] == T}
ORDEM = ["pf", "pj", "livres", "direcionadas"]
linhas2 = [[NOMES[k], fmt(bi(S[k]["real"])), fmt(bi(S[k]["real_sa"])), fmt(S[k]["variacao_12m"])]
           for k in ORDEM]
linhas2.append(["Total", fmt(bi(co["real"])), fmt(bi(co["real_sa"])), fmt(co["variacao_12m"])])
tab2 = tabela_livre(["Segmento", "Real no mês (R$ bi)", "Real com ajuste, nosso (R$ bi)",
                     "Soma de 12 meses, variação (%)"], linhas2,
                    f"{IND}, {ext(T)}: concessões a preços de {ext(T)}",
                    f"Banco Central, SGS, séries 20631 a 20685; IBGE, SIDRA, tabela 1737; {FONTE_X13}",
                    sinal=[False, False, False, True], totais=[4])
maior = max(ORDEM, key=lambda k: S[k]["variacao_12m"])
menor = min(ORDEM, key=lambda k: S[k]["variacao_12m"])
sec2 = analise(
    "Concessões", c.concessoes_credito, conc_bi,
    f"A preços de {ext(T)}, corrigidas pelo IPCA, as concessões reais somaram "
    f"R$ {fmt(tri(co['real_12m']))} trilhões nos 12 meses até {ROT}, {fmt(co['variacao_12m'])}% acima "
    f"dos 12 meses anteriores. No mês, com o ajuste sazonal que fazemos pelo X-13, já que o Banco "
    f"Central não publica as concessões dessazonalizadas, foram R$ {fmt(bi(co['real_sa']))} bilhões. "
    f"Pela soma de 12 meses, a maior variação foi a de {NOMES[maior].lower()}, "
    f"{fmt(S[maior]['variacao_12m'])}%, e a menor a de {NOMES[menor].lower()}, "
    f"{fmt(S[menor]['variacao_12m'])}%. Não comparamos um mês com o anterior sem o ajuste: dias "
    f"úteis e calendário de pagamentos mudam o volume de cada mês.",
    PASTA, tabela=tab2,
    indicador=IND, campo=["nominal", "real_sa"], inicio="201103", unidade="R$ bilhões",
    nomes={**NOMES, "nominal": "Nominal", "real_sa": f"Real a preços de {ROT}, com ajuste sazonal (nosso, X-13)"},
    descricao="Concessões de crédito no mês",
    titulo_grafico=f"Concessões reais com ajuste sazonal somam R$ {fmt(bi(co['real_sa']))} bilhões em {ROT}",
    outros_graficos=[
        {"registros": conc_bi, "campo": "real_12m", "unidade": f"R$ trilhões, a preços de {ROT}",
         "nomes": NOMES, "descricao": "Concessões reais somadas em 12 meses",
         "titulo": f"Concessões reais em 12 meses crescem {fmt(co['variacao_12m'])}%"},
        {"registros": seg_bi, "tool": c.concessoes_segmentos, "campo": "real_sa",
         "unidade": f"R$ bilhões, a preços de {ROT}", "nomes": NOMES,
         "descricao": "Concessões reais com ajuste sazonal nosso pelo X-13, por segmento",
         "titulo": f"{NOMES[maior]} lideram o crescimento das concessões em 12 meses"},
    ],
)

# ------------------------------------------------------------------ 3. saldo
s = SA[T]
b = BA[T]
linhas3 = [[periodo(r), fmt(r["saldo_pib"]), fmt(r["variacao_total"]), fmt(r["variacao_pf"]),
            fmt(r["variacao_pj"]), fmt(BA[r["mes"]]["publicos"])] for r in ultimos(saldo)]
tab3 = tabela_livre(["Mês", "Saldo (% do PIB)", "Total (%)", "PF (%)", "PJ (%)",
                     "Bancos públicos (% do saldo)"], linhas3,
                    f"{IND}, {ext(T)}: saldo em % do PIB, variação nominal em 12 meses e "
                    f"participação dos bancos públicos",
                    "Banco Central, SGS, séries 2007, 2043, 20539, 20540, 20541 e 20622",
                    sinal=[False, False, True, True, True, False])
sec3 = analise(
    "Saldo da carteira", c.saldo_credito, saldo,
    f"Em {ROT}, o saldo de crédito equivalia a {fmt(s['saldo_pib'])}% do PIB. Em 12 meses, o saldo "
    f"nominal cresceu {fmt(s['variacao_total'])}%: {fmt(s['variacao_pf'])}% o de pessoas físicas e "
    f"{fmt(s['variacao_pj'])}% o de pessoas jurídicas. A variação compara o saldo de duas datas, "
    f"{ROT12} e {ROT}. Os bancos públicos detinham {fmt(b['publicos'])}% da soma dos saldos dos "
    f"bancos públicos e privados, e os privados {fmt(b['privados'])}%.",
    PASTA, tabela=tab3,
    indicador=IND, campo="saldo_pib", unidade="% do PIB", nomes=NOMES,
    descricao="Saldo das operações de crédito",
    titulo_grafico=f"Saldo de crédito chega a {fmt(s['saldo_pib'])}% do PIB",
    outros_graficos=[
        {"registros": saldo, "campo": ["variacao_pf", "variacao_pj", "variacao_total"], "unidade": "%",
         "nomes": NOMES, "descricao": "Saldo nominal, variação em 12 meses",
         "titulo": (f"Saldo de PF cresce {fmt(s['variacao_pf'])}% em 12 meses; "
                    f"PJ, {fmt(s['variacao_pj'])}%")},
        {"registros": bancos, "tool": c.bancos_publicos_privados, "campo": ["privados", "publicos"],
         "unidade": "% da soma dos dois saldos", "nomes": NOMES,
         "descricao": "Participação no saldo de crédito",
         "titulo": f"Bancos públicos têm {fmt(b['publicos'])}% do saldo"},
    ],
)

# ------------------------------------------------------------------ 4. juros, spread e Selic
j, j1, j12 = JU[T], JU[c._deslocar(T, 1)], JU[c._deslocar(T, 12)]
jp, jp12 = JP[T], JP[c._deslocar(T, 12)]
linhas4 = []
for nome, rot_, reg, r1, r12 in [
        ("juros_total", "Taxa média de juros (% a.a.)", j, j1, j12),
        ("spread_total", "Spread (p.p.)", j, j1, j12),
        ("selic", "Selic (% a.a.)", j, j1, j12),
        ("juros_pf", "Juros, pessoas físicas (% a.a.)", jp, JP[c._deslocar(T, 1)], jp12),
        ("juros_pj", "Juros, pessoas jurídicas (% a.a.)", jp, JP[c._deslocar(T, 1)], jp12)]:
    linhas4.append([rot_, fmt(reg[nome]), dif(reg[nome], r1[nome]), dif(reg[nome], r12[nome])])
tab4 = tabela_livre(["Taxa", ROT, f"Contra {ROT1} (p.p.)", f"Contra {ROT12} (p.p.)"], linhas4,
                    f"{IND}, {ext(T)}: juros, spread e Selic",
                    "Banco Central, SGS, séries 4189, 20714, 20715, 20716 e 20783",
                    sinal=[False, False, True, True])
sec4 = analise(
    "Juros, spread e Selic", c.juros_spread_selic, juros,
    f"Em {ROT}, a taxa média de juros das operações contratadas foi de {fmt(j['juros_total'])}% ao "
    f"ano, e a Selic, de {fmt(j['selic'])}% ao ano. O spread, a taxa menos o custo de captação, ficou "
    f"em {fmt(j['spread_total'])} p.p. Contra {ROT12}, a taxa média "
    f"{subiu(j['juros_total'] - j12['juros_total'])} e a Selic {subiu(j['selic'] - j12['selic'])}. "
    f"Pessoas físicas pagaram {fmt(jp['juros_pf'])}% ao ano e pessoas jurídicas "
    f"{fmt(jp['juros_pj'])}%.",
    PASTA, tabela=tab4,
    indicador=IND, campo=["juros_total", "spread_total", "selic"], unidade="% ao ano e p.p.",
    nomes=NOMES, descricao="Taxa média de juros, spread e Selic",
    titulo_grafico=f"Juros em {fmt(j['juros_total'])}% ao ano com a Selic em {fmt(j['selic'])}%",
    outros_graficos=[{
        "registros": jpfpj, "tool": c.juros_pf_pj, "campo": ["juros_pf", "juros_pj"],
        "unidade": "% ao ano", "nomes": NOMES, "descricao": "Taxa média de juros por tomador",
        "titulo": f"Pessoas físicas pagam {fmt(jp['juros_pf'])}% ao ano; empresas, {fmt(jp['juros_pj'])}%",
    }],
)

# ------------------------------------------------------------------ 5. inadimplência
i, i12 = IN[T], IN[c._deslocar(T, 12)]
linhas5 = [[periodo(r), fmt(r["inadimplencia_total"]), fmt(r["inadimplencia_pf"]),
            fmt(r["inadimplencia_pj"])] for r in ultimos(inad)]
linhas5.append([f"Diferença contra {ROT12} (p.p.)",
                dif(i["inadimplencia_total"], i12["inadimplencia_total"]),
                dif(i["inadimplencia_pf"], i12["inadimplencia_pf"]),
                dif(i["inadimplencia_pj"], i12["inadimplencia_pj"])])
tab5 = tabela_livre(["Mês", "Total (%)", "PF (%)", "PJ (%)"], linhas5,
                    f"{IND}, {ext(T)}: inadimplência acima de 90 dias, em % do saldo",
                    "Banco Central, SGS, séries 21082, 21083 e 21084",
                    sinal=[False, False, False, False], totais=[len(linhas5) - 1])
sec5 = analise(
    "Inadimplência", c.inadimplencia_credito, inad,
    f"Em {ROT}, {fmt(i['inadimplencia_total'])}% do saldo tinha atraso acima de 90 dias: "
    f"{fmt(i['inadimplencia_pf'])}% em pessoas físicas e {fmt(i['inadimplencia_pj'])}% em pessoas "
    f"jurídicas. Contra {ROT12}, a inadimplência total "
    f"{subiu(i['inadimplencia_total'] - i12['inadimplencia_total'])}. A inadimplência é um indicador "
    f"atrasado: sobe meses depois de o crédito ficar mais caro e a renda apertar.",
    PASTA, tabela=tab5,
    indicador=IND, campo=["inadimplencia_pf", "inadimplencia_pj", "inadimplencia_total"],
    unidade="% do saldo", nomes=NOMES, descricao="Inadimplência acima de 90 dias",
    titulo_grafico=f"Inadimplência total em {fmt(i['inadimplencia_total'])}% do saldo",
)

# ------------------------------------------------------------------ 6. modalidades de PF
TM = max(r["mes"] for r in modal)
M = {(r["recorte"], r["mes"]): r for r in modal}
linhas6 = [[NOMES[m], fmt(M[(m, TM)]["juros"]),
            dif(M[(m, TM)]["juros"], M[(m, c._deslocar(TM, 12))]["juros"]),
            fmt(M[(m, TM)]["inadimplencia"]),
            dif(M[(m, TM)]["inadimplencia"], M[(m, c._deslocar(TM, 12))]["inadimplencia"])]
           for m in c.MODALIDADES]
tab6 = tabela_livre(["Modalidade", "Juros (% a.a.)", f"Contra {ROT12} (p.p.)",
                     "Inadimplência (%)", f"Contra {ROT12} (p.p.)"], linhas6,
                    f"{IND}, {ext(TM)}: juros e inadimplência das modalidades de pessoas físicas",
                    "Banco Central, SGS, séries 20747, 20749, 21119, 21121, 21127 e 22022",
                    sinal=[False, False, True, False, True])
ro, cs, ve = (M[(m, TM)] for m in c.MODALIDADES)
sec6 = analise(
    "Modalidades de pessoas físicas", c.modalidades_pf, modal,
    f"Em {periodo({'mes': TM})}, os juros do rotativo do cartão foram de {fmt(ro['juros'])}% ao ano, "
    f"ante {fmt(cs['juros'])}% no consignado e {fmt(ve['juros'])}% em veículos. A inadimplência "
    f"também é maior no rotativo: {fmt(ro['inadimplencia'])}% do saldo, contra "
    f"{fmt(ve['inadimplencia'])}% em veículos e {fmt(cs['inadimplencia'])}% no consignado, em que a "
    f"parcela é descontada da folha. Os gráficos usam escala logarítmica, porque o rotativo passa "
    f"de 400% ao ano.",
    PASTA, tabela=tab6,
    indicador=IND, campo="juros", unidade="% ao ano", nomes=NOMES, log=True,
    descricao="Taxa média de juros, pessoas físicas, recursos livres",
    titulo_grafico=f"Rotativo cobra {fmt(ro['juros'])}% ao ano; consignado, {fmt(cs['juros'])}%",
    outros_graficos=[{
        "registros": modal, "campo": "inadimplencia", "unidade": "% do saldo", "nomes": NOMES,
        "log": True, "descricao": "Inadimplência, pessoas físicas, recursos livres",
        "titulo": f"Inadimplência do rotativo em {fmt(ro['inadimplencia'])}% do saldo",
    }],
)

# ------------------------------------------------------------------ 7. famílias
F12 = FA[c._deslocar(TF, 12)]
linhas7 = [[periodo(r), fmt(r["endividamento"]), fmt(r["endividamento_sem_habitacional"]),
            fmt(r["comprometimento_renda"])] for r in fam[-6:]]
linhas7.append([f"Diferença contra {periodo(F12)} (p.p.)",
                dif(F["endividamento"], F12["endividamento"]),
                dif(F["endividamento_sem_habitacional"], F12["endividamento_sem_habitacional"]),
                dif(F["comprometimento_renda"], F12["comprometimento_renda"])])
tab7 = tabela_livre(["Mês", "Endividamento (%)", "Sem habitacional (%)", "Comprometimento (%)"],
                    linhas7, f"{IND}, {ext(TF)}: endividamento e comprometimento da renda das famílias",
                    "Banco Central, SGS, séries 29034, 29037 e 29038",
                    sinal=[False, False, False, False], totais=[len(linhas7) - 1])
sec7 = analise(
    "Endividamento das famílias", c.familias_credito, fam,
    f"As séries das famílias vão até {ext(TF)}, um mês antes das demais. Nesse mês, a dívida das "
    f"famílias com o sistema financeiro equivalia a {fmt(F['endividamento'])}% da renda acumulada em "
    f"12 meses, e a {fmt(F['endividamento_sem_habitacional'])}% sem o crédito habitacional. O "
    f"pagamento de juros e amortizações comprometia {fmt(F['comprometimento_renda'])}% da renda, "
    f"na série com o ajuste sazonal do próprio Banco Central. Contra {periodo(F12)}, o "
    f"comprometimento {subiu(F['comprometimento_renda'] - F12['comprometimento_renda'])}.",
    PASTA, tabela=tab7,
    indicador=IND, campo=["endividamento", "endividamento_sem_habitacional", "comprometimento_renda"],
    unidade="% da renda", nomes=NOMES, descricao="Endividamento e comprometimento da renda das famílias",
    titulo_grafico=(f"Famílias devem {fmt(F['endividamento'])}% da renda e comprometem "
                    f"{fmt(F['comprometimento_renda'])}%"),
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Volume: em {ext(T)}, o saldo de crédito cresceu {fmt(ef['variacao_saldo_12m'])}% em 12 meses e "
    f"chegou a {fmt(s['saldo_pib'])}% do PIB; as concessões reais em 12 meses cresceram "
    f"{fmt(co['variacao_12m'])}%.",
    f"Preço: a taxa média de juros ficou em {fmt(j['juros_total'])}% ao ano, com spread de "
    f"{fmt(j['spread_total'])} p.p. e Selic de {fmt(j['selic'])}% ao ano.",
    f"Risco: a inadimplência ficou em {fmt(i['inadimplencia_total'])}% do saldo, e as famílias "
    f"comprometiam {fmt(F['comprometimento_renda'])}% da renda em {ext(TF)}.",
]

if __name__ == "__main__":
    print(f"Mês de referência: {ext(T)}")
    for sec in (sec1, sec2, sec3, sec4, sec5, sec6, sec7):
        sec["leitura"] = sec["leitura"].replace("p.p..", "p.p.")
    arquivos = gerar(PASTA, IND, [ef], resumo, [sec1, sec2, sec3, sec4, sec5, sec6, sec7],
                     titulo=f"Crédito, {ext(T)}", nome=f"relatorio-credito-{T}")
    for a in arquivos:
        print(a)
