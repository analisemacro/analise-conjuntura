"""Relatório do setor externo: transações correntes, financiamento e poupança, investimento direto,
produtos do comércio e reservas e câmbio.

Usa as tools de externo_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os gráficos
vêm dos scripts grafico_*.py, rodados a cada execução, e entram como PNG pronto. Cada seção tem o
seu período, dito no texto: balanço de pagamentos, Comtrade, contas nacionais e câmbio saem em datas
diferentes.
"""

import runpy
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "setor-externo"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import externo_tools as x  # noqa: E402
from montar import analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Setor externo"


from comum.datas import mes_extenso as ext  # noqa: E402


def per(mes: str) -> str:
    return periodo({"mes": mes})


def rodar(script: str) -> None:
    """Roda o script de gráfico, que grava os PNGs em graficos/."""
    runpy.run_path(str(RAIZ / script), run_name="__main__")


def png(nome: str) -> str:
    return str(SAIDA / "graficos" / nome)


# ------------------------------------------------------------------ 1. transações correntes
rodar("grafico_transacoes.py")
c1 = x.comparar_ano()
C = {r["conta"]: r for r in c1}
S, B = C["saldo"], C["balanca"]
U1, A1 = S["mes"], S["mes_anterior"]
PIB = {r["mes"]: r["saldo_pib"] for r in x.saldo_pib()}
ac = x.acumulado_12m()
linhas1 = [[r["nome"], fmt(r["ano_antes"]), fmt(r["atual"]), fmt(r["mudanca"])] for r in c1]
linhas1.append(["Transações correntes (% do PIB)", fmt(PIB[A1], 2), fmt(PIB[U1], 2),
                fmt(PIB[U1] - PIB[A1], 2)])
tab1 = tabela_livre(["Conta", per(A1), per(U1), "Mudança"], linhas1,
                    f"{IND}, {ext(U1)}: transações correntes em 12 meses, em US$ bilhões",
                    f"{S['fonte']}; Banco Central, SGS, série 23079",
                    sinal=[False, False, False, True], totais=[0])
sec1 = analise(
    "Transações correntes", x.comparar_ano, c1,
    f"Em 12 meses até {per(U1)}, o déficit em transações correntes foi de US$ {fmt(-S['atual'])} "
    f"bilhões, ou {fmt(-PIB[U1], 2)}% do PIB, ante US$ {fmt(-S['ano_antes'])} bilhões "
    f"({fmt(-PIB[A1], 2)}%) um ano antes. A balança comercial é o componente que mais mudou: o "
    f"superávit subiu US$ {fmt(B['mudanca'])} bilhões, mais que a melhora de US$ {fmt(S['mudanca'])} "
    f"bilhões do saldo, porque a renda primária ({fmt(C['renda_primaria']['mudanca'])}) e os serviços "
    f"({fmt(C['servicos']['mudanca'])}) pioraram. A soma dos quatro componentes reproduz o saldo em "
    f"todas as janelas de 12 meses desde dezembro de 1995, a menos do arredondamento.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png(f"transacoes-correntes-componentes-{U1}.png"), "registros": ac,
         "numeros": [S["atual"]]},
        {"arquivo": png(f"transacoes-correntes-pib-{U1}.png"), "registros": x.saldo_pib(),
         "numeros": []}],
)

# ------------------------------------------------------------------ 2. financiamento e poupança
rodar("grafico_financiamento.py")
f2, p2 = x.financiamento_12m(), x.poupanca_investimento()
F, FA, P, PA = f2[-1], f2[-13], p2[-1], p2[-5]
NOMES2 = [("idp", "Entrada: investimento direto no país"), ("carteira_pas", "Entrada: carteira"),
          ("outros_pas", "Entrada: outros investimentos"), ("entradas", "Total das entradas"),
          ("ide", "Saída: investimento direto no exterior"), ("carteira_ativos", "Saída: carteira"),
          ("outros_ativos", "Saída: outros investimentos"), ("reservas", "Saída: reservas"),
          ("derivativos", "Saída: derivativos"), ("saidas", "Total das saídas"),
          ("financiamento", "Financiamento líquido")]
linhas2 = [[n, fmt(FA[k]), fmt(F[k])] for k, n in NOMES2]


def tri(r: dict) -> str:
    return f"{r['trimestre'][:4]}T{int(r['trimestre'][4:])}"


linhas2 += [[f"Poupança bruta, {tri(PA)} e {tri(P)} (% do PIB)", fmt(PA["poupanca"], 2),
             fmt(P["poupanca"], 2)],
            [f"Formação bruta de capital, {tri(PA)} e {tri(P)} (% do PIB)", fmt(PA["fbc"], 2),
             fmt(P["fbc"], 2)],
            ["Poupança menos investimento (pontos do PIB)", fmt(PA["diferenca"], 2),
             fmt(P["diferenca"], 2)],
            ["IDP menos investimento direto no exterior", fmt(FA["idp"] - FA["ide"]),
             fmt(F["idp"] - F["ide"])]]
tab2 = tabela_livre(["Conta", per(FA["mes"]), per(F["mes"])], linhas2,
                    f"{IND}: financiamento em 12 meses (US$ bilhões) e poupança (soma de quatro "
                    f"trimestres)", f"{F['fonte']}; {P['fonte']}", neutras=list(range(len(linhas2))))
sec2 = analise(
    "Quem financia o déficit e a poupança do país", x.financiamento_12m, f2,
    f"Em 12 meses até {per(F['mes'])}, as entradas de capital somaram US$ {fmt(F['entradas'])} bilhões "
    f"e as saídas, US$ {fmt(F['saidas'])} bilhões; o financiamento líquido foi de "
    f"US$ {fmt(F['financiamento'])} bilhões. O investimento direto no país, de US$ {fmt(F['idp'])} "
    f"bilhões, supera sozinho o déficit em transações correntes; descontado o investimento direto no "
    f"exterior, sobram US$ {fmt(F['idp'] - F['ide'])} bilhões, que não o cobrem. Em um ano, as entradas de "
    f"outros investimentos passaram de US$ {fmt(FA['outros_pas'])} para US$ {fmt(F['outros_pas'])} "
    f"bilhões, e as reservas, de {fmt(FA['reservas'])} para {fmt(F['reservas'])}. Os derivativos são "
    f"entrada líquida, por isso a barra deles é positiva entre as saídas. O déficit tem contrapartida na "
    f"poupança: em quatro trimestres até {tri(P)}, o país poupou {fmt(P['poupanca'], 2)}% do PIB e "
    f"investiu {fmt(P['fbc'], 2)}%, ante {fmt(PA['poupanca'], 2)}% e {fmt(PA['fbc'], 2)}% um ano antes. "
    f"A distância caiu mais porque o investimento recuou do que porque a poupança subiu. Ela não "
    f"coincide com o saldo em % do PIB da seção anterior: as datas e as fontes são outras.",
    PASTA, tabela=tab2, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png(f"financiamento-{F['mes']}.png"), "registros": f2, "numeros": []},
        {"arquivo": png(f"poupanca-investimento-{P['trimestre']}.png"), "registros": p2,
         "numeros": []}],
)

# ------------------------------------------------------------------ 3. investimento direto
rodar("grafico_idp.py")
i3 = x.investimento_direto()
I, IA = i3[-1], i3[-13]
IT = [("idp", "IDP (US$ bi)", 1), ("capital", "Participação no capital (US$ bi)", 1),
      ("lucros", "Lucros reinvestidos (US$ bi)", 1),
      ("intercompanhia", "Empréstimos intercompanhia (US$ bi)", 1),
      ("novo", "Dinheiro novo: capital + intercompanhia (US$ bi)", 1),
      ("deficit", "Déficit em transações correntes (US$ bi)", 1),
      ("idp_pib", "IDP (% do PIB)", 2), ("liquido_pib", "IDP − investimento no exterior (% do PIB)", 2),
      ("deficit_pib", "Déficit (% do PIB)", 2), ("cobertura", "Cobertura: IDP ÷ déficit (%)", 1),
      ("cobertura_liquida", "Cobertura: IDP − investimento no exterior (%)", 1),
      ("cobertura_nova", "Cobertura: dinheiro novo (%)", 1)]
linhas3 = [[n, fmt(IA[k], c), fmt(I[k], c)] for k, n, c in IT]
linhas3.append(["Dinheiro novo no IDP (%)", fmt(IA["novo"] / IA["idp"] * 100),
                fmt(I["novo"] / I["idp"] * 100)])
linhas3.append(["Lucros reinvestidos no IDP (%)", fmt(IA["lucros"] / IA["idp"] * 100),
                fmt(I["lucros"] / I["idp"] * 100)])
tab3 = tabela_livre(["Medida", per(IA["mes"]), per(I["mes"])], linhas3,
                    f"{IND}, {ext(I['mes'])}: investimento direto e cobertura do déficit em 12 meses",
                    I["fonte"], neutras=list(range(len(linhas3))))
sec3 = analise(
    "Investimento direto e cobertura do déficit", x.investimento_direto, i3,
    f"O IDP de 12 meses até {per(I['mes'])} equivale a {fmt(I['idp_pib'], 2)}% do PIB e cobre "
    f"{fmt(I['cobertura'])}% do déficit, ante {fmt(IA['cobertura'])}% um ano antes. A cobertura subiu "
    f"porque o déficit caiu, de US$ {fmt(IA['deficit'])} para US$ {fmt(I['deficit'])} bilhões: o IDP foi "
    f"de US$ {fmt(IA['idp'])} para US$ {fmt(I['idp'])} bilhões. Descontado o investimento direto no "
    f"exterior, o líquido é de {fmt(I['liquido_pib'], 2)}% do PIB e cobre "
    f"{fmt(I['cobertura_liquida'])}%. Chamamos de dinheiro novo a participação no capital mais os "
    f"empréstimos intercompanhia, porque os lucros reinvestidos são gerados no país e não remetidos: "
    f"foram US$ {fmt(I['novo'])} bilhões, {fmt(I['novo'] / I['idp'] * 100)}% do IDP, que cobrem "
    f"{fmt(I['cobertura_nova'])}% do déficit. Os lucros reinvestidos não são publicados de 1999 a "
    f"2009, período sombreado no gráfico das partes; o nível do IDP antes de 2010 não se compara com o "
    f"de depois. O PIB em dólares é o quociente entre as séries 24419 e 23079, interpolado nos meses em "
    f"que o saldo é pequeno demais para a divisão.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png(f"idp-cobertura-{I['mes']}.png"), "registros": i3, "numeros": []},
        {"arquivo": png(f"idp-partes-{I['mes']}.png"), "registros": i3, "numeros": []}],
)

# ------------------------------------------------------------------ 4. produtos
rodar("grafico_produtos.py")
CURTO = runpy.run_path(str(RAIZ / "grafico_produtos.py"), run_name="nomes")["CURTO"]
u4 = x.ultimo_mes_comtrade()
X4, M4 = x.comercio_capitulos("X", u4), x.comercio_capitulos("M", u4)
tot = {f: sum(r["valor"] for r in q) / 1e9 for f, q in (("X", X4), ("M", M4))}
p10 = {f: sum(r["participacao"] for r in q[:10]) for f, q in (("X", X4), ("M", M4))}


def nm(r: dict) -> str:
    return f"{CURTO.get(r['capitulo'], r['descricao'])} ({r['capitulo']})"


linhas4 = [[nm(a), fmt(a["valor"] / 1e9), fmt(a["participacao"]), nm(b), fmt(b["valor"] / 1e9),
            fmt(b["participacao"])] for a, b in zip(X4[:10], M4[:10])]
linhas4.append(["Dez maiores", fmt(sum(r["valor"] for r in X4[:10]) / 1e9), fmt(p10["X"]),
                "Dez maiores", fmt(sum(r["valor"] for r in M4[:10]) / 1e9), fmt(p10["M"])])
linhas4.append(["Total", fmt(tot["X"]), "100,0", "Total", fmt(tot["M"]), "100,0"])
tab4 = tabela_livre(["Exportações (FOB)", "US$ bi", "%", "Importações (CIF)", "US$ bi", "%"], linhas4,
                    f"{IND}: dez maiores capítulos do Sistema Harmonizado, {per(X4[0]['inicio'])} a "
                    f"{per(u4)}", X4[0]["fonte"], totais=[10, 11],
                    alinhar=["left", "right", "right", "left", "right", "right"])
sec4 = analise(
    "Produtos que concentram o comércio", x.comercio_capitulos, X4,
    f"Nos 12 meses de {per(X4[0]['inicio'])} a {per(u4)}, os dez maiores capítulos do Sistema Harmonizado "
    f"somam {fmt(p10['X'])}% das exportações e {fmt(p10['M'])}% das importações. Nas exportações lideram "
    + ", ".join(f"{CURTO[r['capitulo']].lower()} ({fmt(r['participacao'])}%)" for r in X4[:3])
    + f" e {CURTO[X4[3]['capitulo']].lower()} ({fmt(X4[3]['participacao'])}%); nas importações, "
    + ", ".join(f"{CURTO[r['capitulo']].lower()} ({fmt(r['participacao'])}%)" for r in M4[:3])
    + f" e {CURTO[M4[3]['capitulo']].lower()} ({fmt(M4[3]['participacao'])}%). As exportações são FOB "
    f"(US$ {fmt(tot['X'])} bilhões) e as importações, CIF (US$ {fmt(tot['M'])} bilhões): a diferença "
    f"entre elas não é o saldo comercial da primeira seção. Os nomes curtos dos capítulos são nossos.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png(f"capitulos-exportacoes-{u4}.png"), "registros": X4, "numeros": []},
        {"arquivo": png(f"capitulos-importacoes-{u4}.png"), "registros": M4, "numeros": []}],
)

# ------------------------------------------------------------------ 5. reservas e câmbio
rodar("grafico_reservas.py")
r5 = x.reservas_cambio()
R, RA, RO = r5[-1], r5[-13], r5[-2]
m5 = [q for q in r5 if q["meses_importacao"] is not None]
MI, MA = m5[-1], m5[-13]
MX = max(m5, key=lambda q: q["meses_importacao"])
linhas5 = [["Reservas (US$ bi)", per(R["mes"]), fmt(R["reservas"]), per(RA["mes"]), fmt(RA["reservas"])],
           ["Importação média mensal de bens (US$ bi)", per(MI["mes"]), fmt(MI["importacao_media"]),
            per(MA["mes"]), fmt(MA["importacao_media"])],
           ["Reservas em meses de importação", per(MI["mes"]), fmt(MI["meses_importacao"]),
            per(MA["mes"]), fmt(MA["meses_importacao"])],
           ["Máximo das reservas em meses de importação", per(MX["mes"]), fmt(MX["meses_importacao"]),
            "", ""],
           ["Dólar médio (R$)", per(R["mes"]), fmt(R["dolar"], 2), per(RA["mes"]), fmt(RA["dolar"], 2)],
           ["Dólar médio do mês anterior (R$)", per(RO["mes"]), fmt(RO["dolar"], 2), "", ""]]
tab5 = tabela_livre(["Medida", "Mês", "Valor", "Um ano antes", "Valor"], linhas5,
                    f"{IND}: reservas e câmbio, último mês completo e um ano antes", R["fonte"],
                    neutras=list(range(len(linhas5))))
sec5 = analise(
    "Reservas e câmbio", x.reservas_cambio, r5,
    f"As reservas no conceito liquidez somavam US$ {fmt(R['reservas'])} bilhões no último dia útil de "
    f"{per(R['mes'])}, ante US$ {fmt(RA['reservas'])} bilhões um ano antes. Em {per(MI['mes'])}, último mês "
    f"com dado de importação, pagavam {fmt(MI['meses_importacao'])} meses da importação média de bens, "
    f"ante {fmt(MA['meses_importacao'])} em {per(MA['mes'])} e {fmt(MX['meses_importacao'])} no máximo da "
    f"série, em {per(MX['mes'])}. A folga encolheu porque a importação média subiu de "
    f"US$ {fmt(MA['importacao_media'])} para US$ {fmt(MI['importacao_media'])} bilhões por mês. O "
    f"indicador olha só a importação de bens: não mede a dívida externa de curto prazo nem o capital que "
    f"pode sair, e sozinho não diz se o país resiste a uma parada do financiamento. O dólar médio foi "
    f"de R$ {fmt(RA['dolar'], 2)} em {per(RA['mes'])} para R$ {fmt(R['dolar'], 2)} em {per(R['mes'])}; em "
    f"{per(RO['mes'])} ainda estava em R$ {fmt(RO['dolar'], 2)}, e a alta veio toda no último mês.",
    PASTA, tabela=tab5, sem_grafico=True, indicador=IND,
    graficos_prontos=[
        {"arquivo": png(f"reservas-{R['mes']}.png"), "registros": r5, "numeros": []},
        {"arquivo": png(f"reservas-meses-importacao-{MI['mes']}.png"), "registros": r5, "numeros": []},
        {"arquivo": png(f"dolar-{R['mes']}.png"), "registros": r5, "numeros": []}],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Déficit: as transações correntes ficaram em −{fmt(-PIB[U1], 2)}% do PIB em 12 meses até "
    f"{per(U1)}, ante −{fmt(-PIB[A1], 2)}% um ano antes, com a balança comercial explicando a melhora.",
    f"Financiamento: o investimento direto cobre {fmt(I['cobertura'])}% do déficit, mas "
    f"{fmt(I['cobertura_liquida'])}% descontado o investimento no exterior e {fmt(I['cobertura_nova'])}% só "
    f"com dinheiro novo; o país poupa {fmt(P['poupanca'], 2)}% do PIB e investe {fmt(P['fbc'], 2)}%.",
    f"Reservas e câmbio: as reservas pagam {fmt(MI['meses_importacao'])} meses de importação de bens, ante "
    f"{fmt(MA['meses_importacao'])} um ano antes, e o dólar médio foi a R$ {fmt(R['dolar'], 2)} em "
    f"{per(R['mes'])}.",
]

if __name__ == "__main__":
    arquivos = gerar(PASTA, IND, [{"mes": U1}], resumo, [sec1, sec2, sec3, sec4, sec5],
                     titulo=f"Setor externo do Brasil, dados até {ext(U1)}",
                     nome=f"relatorio-setor-externo-{U1}")
    for a in arquivos:
        print(a)
