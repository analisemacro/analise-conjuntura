"""Relatório de conjuntura do emprego formal (Novo CAGED) do mês de referência.

Usa as tools de caged_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. O mês
de referência é o último presente no Ipeadata e no SGS. Os meses se comparam pelo saldo em
12 meses ou pelo saldo com ajuste sazonal, nunca um mês contra o anterior. O ajuste sazonal
do saldo é cálculo nosso pelo X-13. Só séries agregadas do Anexo A, sem microdados.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "mercado-de-trabalho"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import caged_tools as c  # noqa: E402
from montar import MESES_EXTENSO, analise, gerar, tabela_livre, tabela_serie  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio" / "caged"  # um relatório por subpasta: o bloco tem mais de um
IND = "Novo CAGED"
NOMES = {"agropecuaria": "Agropecuária", "industria": "Indústria", "construcao": "Construção",
         "comercio": "Comércio", "servicos": "Serviços",
         "admissoes": "Admissões", "desligamentos": "Desligamentos",
         "original": "Original", "ajustada": "Com ajuste sazonal (nosso, X-13)",
         "caged": "CAGED, estoque (média de 3 meses)", "pnad": "PNAD, empregados com carteira",
         "saldo_sem_ajuste": "Declarado no prazo", "saldo_com_ajuste": "Com declarações fora do prazo"}


def inteiro(v: float) -> str:
    return fmt(v, 0)


def mil(v: float) -> float:
    return round(v / 1000, 3)


# ------------------------------------------------------------------ coleta
T = c.mes_referencia()
ROT = periodo({"mes": T})
EXT = f"{MESES_EXTENSO[int(T[4:]) - 1]} de {T[:4]}"
T12 = c._deslocar(T, 12)
ROT12 = periodo({"mes": T12})

fluxos = c.fluxos_caged()
revisoes = c.revisoes_caged()
estoque = c.estoque_caged()
setores = c.setores_caged("202012")
estados = c.estados_caged(T, 12)
ds = c.dessazonalizar("saldo")
comp = c.caged_e_pnad("202103")

F = fluxos[-1]
F12 = next(r for r in fluxos if r["mes"] == T12)
E = estoque[-1]
AJ = {r["mes"]: r["ajustada"] for r in ds}
S = {r["setor"]: r for r in setores if r["mes"] == T}
FONTE_IPEA = F["fonte"]
FONTE_X13 = ds[0]["fonte"]

# ------------------------------------------------------------------ 1. o mês em números
linhas1 = [
    ["Admissões", "vínculos", "Ipeadata", inteiro(F["admissoes"])],
    ["Desligamentos", "vínculos", "Ipeadata", inteiro(F["desligamentos"])],
    ["Saldo do mês", "vínculos", "Ipeadata", inteiro(F["saldo"])],
    ["Saldo em 12 meses", "vínculos", "Ipeadata", inteiro(F["saldo_12m"])],
    ["Saldo com ajuste sazonal (nosso, X-13)", "vínculos", "Ipeadata e X-13", inteiro(AJ[T])],
    ["Estoque", "vínculos", "SGS", inteiro(E["estoque"])],
    ["Variação do estoque em 12 meses", "%", "SGS", fmt(E["variacao_12m"])],
] + [[f"Saldo em 12 meses: {NOMES[s].lower()}", "vínculos", "SGS", inteiro(S[s]["saldo_12m"])]
     for s in c.GRUPAMENTOS]
tab1 = tabela_livre(["Indicador", "Unidade", "Fonte", ROT], linhas1,
                    f"{IND}, {EXT}: o mês em números",
                    f"{FONTE_IPEA}; Banco Central, SGS; ajuste sazonal X-13ARIMA-SEATS: Análise Macro",
                    sinal=[False, False, False, True])
sec1 = analise(
    "O mês em números", c.fluxos_caged, fluxos,
    f"O mês de referência é {EXT}, o último presente nas duas fontes: o Ipeadata, de onde vêm "
    f"admissões, desligamentos e saldo, e o SGS do Banco Central, de onde vem o estoque. Em {ROT}, "
    f"foram {inteiro(F['admissoes'])} admissões e {inteiro(F['desligamentos'])} desligamentos, "
    f"um saldo de {inteiro(F['saldo'])} vínculos. Como o saldo tem sazonalidade forte, comparamos "
    f"meses pelo saldo em 12 meses, de {inteiro(F['saldo_12m'])} vínculos, e pelo saldo com o "
    f"nosso ajuste sazonal, de {inteiro(AJ[T])} vínculos. O estoque de empregos formais chegou a "
    f"{inteiro(E['estoque'])} vínculos, {fmt(E['variacao_12m'])}% acima de {ROT12}.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 2. fluxos e saldo
fl_mil = [{"mes": r["mes"], "admissoes": mil(r["admissoes"]), "desligamentos": mil(r["desligamentos"]),
           "saldo_12m": None if r["saldo_12m"] is None else mil(r["saldo_12m"]), "fonte": r["fonte"]}
          for r in fluxos]
ds_mil = [{"mes": r["mes"], "original": mil(r["original"]), "ajustada": mil(r["ajustada"]),
           "fonte": r["fonte"]} for r in ds]
ult6 = fluxos[-6:]
linhas2 = [[periodo(r), inteiro(r["admissoes"]), inteiro(r["desligamentos"]), inteiro(r["saldo"]),
            inteiro(r["saldo_12m"]), inteiro(AJ[r["mes"]])] for r in ult6]
tab2 = tabela_livre(["Mês", "Admissões", "Desligamentos", "Saldo", "Saldo em 12 meses",
                     "Saldo com ajuste (nosso, X-13)"], linhas2,
                    f"{IND}, {EXT}: fluxos e saldo nos últimos seis meses, em vínculos",
                    f"{FONTE_IPEA}; ajuste sazonal X-13ARIMA-SEATS: Análise Macro",
                    sinal=[False, False, False, True, True, True])
ini6 = ult6[0]
sec2 = analise(
    "Fluxos e saldo", c.fluxos_caged, fl_mil,
    f"Em 12 meses até {ROT}, o saldo somou {inteiro(F['saldo_12m'])} vínculos, ante "
    f"{inteiro(F12['saldo_12m'])} nos 12 meses até {ROT12}. Com o ajuste sazonal que fazemos pelo "
    f"X-13, já que o Ministério do Trabalho não publica o saldo dessazonalizado, o saldo de {ROT} "
    f"foi de {inteiro(AJ[T])} vínculos, ante {inteiro(AJ[ini6['mes']])} em {periodo(ini6)}. O saldo "
    f"original de {ROT}, de {inteiro(F['saldo'])} vínculos, carrega o efeito da época do ano, e por "
    f"isso não o comparamos com o do mês anterior.",
    PASTA, tabela=tab2,
    indicador=IND, campo=["admissoes", "desligamentos"], unidade="mil vínculos", nomes=NOMES,
    descricao="Admissões e desligamentos por mês",
    titulo_grafico=f"Admissões superam desligamentos em {ROT}",
    outros_graficos=[
        {"registros": fl_mil, "campo": "saldo_12m", "unidade": "mil vínculos", "nomes": NOMES,
         "descricao": "Saldo acumulado em 12 meses",
         "titulo": f"Saldo em 12 meses soma {fmt(mil(F['saldo_12m']))} mil vínculos"},
        {"registros": ds_mil, "tool": c.dessazonalizar, "campo": ["original", "ajustada"],
         "unidade": "mil vínculos", "nomes": NOMES,
         "descricao": "Saldo mensal, original e com ajuste sazonal nosso pelo X-13",
         "titulo": f"Com ajuste sazonal, o saldo de {ROT} é de {fmt(mil(AJ[T]))} mil vínculos"},
    ],
)

# ------------------------------------------------------------------ 3. estoque
est_milhoes = [{"mes": r["mes"], "estoque": round(r["estoque"] / 1e6, 3), "fonte": r["fonte"]}
               for r in estoque]
cp = {r["mes"]: r for r in comp}
ult = comp[-1]
_ini3 = c._deslocar(ult["mes"], 2)  # o trimestre móvel vai de t-2 a t
TRI_ULT = (f"{MESES_EXTENSO[int(_ini3[4:]) - 1]}"
           + (f" de {_ini3[:4]}" if _ini3[:4] != ult["mes"][:4] else "")
           + f" a {MESES_EXTENSO[int(ult['mes'][4:]) - 1]} de {ult['mes'][:4]}")
linhas3 = [[periodo(r), inteiro(r["estoque"]), fmt(r["variacao_12m"]),
            fmt(cp[r["mes"]]["caged"]) if r["mes"] in cp else "–",
            fmt(cp[r["mes"]]["pnad"]) if r["mes"] in cp else "–"] for r in estoque[-6:]]
tab3 = tabela_livre(["Mês", "Estoque (vínculos)", "Variação em 12 meses (%)",
                     "CAGED, média de 3 meses (%)", "PNAD, com carteira (%)"], linhas3,
                    f"{IND}, {EXT}: estoque e comparação com a PNAD Contínua",
                    "Banco Central, SGS, série 28763; IBGE, SIDRA, tabela 6320",
                    sinal=[False, False, True, True, True])
sec3 = analise(
    "Estoque", c.estoque_caged, est_milhoes,
    f"Em {ROT}, o estoque de empregos formais era de {inteiro(E['estoque'])} vínculos, com variação "
    f"de {fmt(E['variacao_12m'])}% em 12 meses. Para comparar com a PNAD Contínua, usamos a mesma "
    f"medida e a mesma janela: no trimestre de {TRI_ULT}, a média do estoque do "
    f"CAGED cresceu {fmt(ult['caged'])}% em 12 meses, e os empregados do setor privado com carteira "
    f"da PNAD, {fmt(ult['pnad'])}%. O CAGED conta vínculos declarados pelos empregadores; a PNAD "
    f"conta pessoas, pela entrevista.",
    PASTA, tabela=tab3,
    indicador=IND, campo="estoque", unidade="milhões de vínculos",
    descricao="Estoque de empregos formais no fim do mês",
    titulo_grafico=f"Estoque de empregos formais chega a {fmt(E['estoque'] / 1e6)} milhões",
    outros_graficos=[{
        "registros": comp, "tool": c.caged_e_pnad, "campo": ["caged", "pnad"], "unidade": "%",
        "nomes": NOMES, "descricao": "Variação em 12 meses, trimestre móvel pelo último mês",
        "titulo": (f"CAGED cresce {fmt(ult['caged'])}% e PNAD com carteira {fmt(ult['pnad'])}% "
                   f"em 12 meses"),
    }],
)

# ------------------------------------------------------------------ 4. setores e estados
set_mil = [{"mes": r["mes"], "setor": r["setor"], "saldo_12m": mil(r["saldo_12m"]),
            "estoque": r["estoque"], "variacao_12m": r["variacao_12m"], "fonte": r["fonte"]}
           for r in setores if r["saldo_12m"] is not None]
est_mil = [{"mes": r["mes"], "setor": r["estado"], "saldo_12m": mil(r["saldo"]),
            "fonte": r["fonte"]} for r in estados]
linhas4 = [[NOMES[s], inteiro(S[s]["estoque"]), inteiro(S[s]["saldo_12m"]),
            fmt(S[s]["variacao_12m"])] for s in c.GRUPAMENTOS]
linhas4.append(["Total", inteiro(E["estoque"]),
                inteiro(E["estoque"] - next(r["estoque"] for r in estoque if r["mes"] == T12)),
                fmt(E["variacao_12m"])])
tab4 = tabela_livre(["Grupamento", "Estoque (vínculos)", "Saldo em 12 meses (vínculos)",
                     "Variação em 12 meses (%)"], linhas4,
                    f"{IND}, {EXT}: estoque e saldo em 12 meses por grupamento",
                    "Banco Central, SGS, séries 28763 a 28772", sinal=[False, False, True, True],
                    totais=[len(linhas4) - 1])
maior = max(c.GRUPAMENTOS, key=lambda s: S[s]["saldo_12m"])
menor = min(c.GRUPAMENTOS, key=lambda s: S[s]["saldo_12m"])
e1, e2, en = estados[0], estados[1], estados[-1]
regiao_neg = [r for r in estados if r["saldo"] < 0]
sec4 = analise(
    "Setores e estados", c.setores_caged, set_mil,
    f"Pelo estoque do SGS, {NOMES[maior].lower()} somou o maior saldo em 12 meses até {ROT}: "
    f"{inteiro(S[maior]['saldo_12m'])} vínculos, alta de {fmt(S[maior]['variacao_12m'])}% no "
    f"estoque. {NOMES[menor]} teve o menor, {inteiro(S[menor]['saldo_12m'])} vínculos "
    f"({fmt(S[menor]['variacao_12m'])}%). Entre os estados, pelo Ipeadata, {e1['estado']} "
    f"({e1['regiao']}) teve o maior saldo em 12 meses, {fmt(mil(e1['saldo']))} mil vínculos, e "
    f"{e2['estado']} o segundo, {fmt(mil(e2['saldo']))} mil. "
    + (f"{en['estado']} ({en['regiao']}) foi o único estado com saldo negativo em 12 meses."
       if len(regiao_neg) == 1 else
       f"{len(regiao_neg)} estados tiveram saldo negativo em 12 meses." if regiao_neg else
       f"Todos os estados tiveram saldo positivo; o menor foi o de {en['estado']} "
       f"({en['regiao']}), {fmt(mil(en['saldo']))} mil.")
    + " O saldo dos grupamentos sai do estoque, que já incorpora declarações posteriores, e por "
    "isso fica perto do saldo do Ipeadata, mas não é igual.",
    PASTA, tabela=tab4,
    indicador=IND, campo="saldo_12m", unidade="mil vínculos", nomes=NOMES,
    descricao="Saldo em 12 meses por grupamento, pelo estoque",
    titulo_grafico=f"{NOMES[maior]} lidera o saldo em 12 meses; {NOMES[menor].lower()} fica no fim",
    outros_graficos=[{
        "registros": est_mil, "tool": c.estados_caged, "campo": "saldo_12m", "tipo": "categorias",
        "nomes": {uf: uf for uf in c.UFS.values()},
        "unidade": "mil vínculos", "descricao": f"Saldo em 12 meses até {ROT}, por estado",
        "titulo": f"{e1['estado']} tem o maior saldo em 12 meses; {en['estado']} o menor",
    }],
)

# ------------------------------------------------------------------ 5. revisão
rev12 = revisoes[-12:]
rev_mil = [{"mes": r["mes"], "revisao": mil(r["revisao"]), "fonte": r["fonte"]} for r in rev12]
linhas5 = [[periodo(r), inteiro(r["saldo_sem_ajuste"]), inteiro(r["saldo_com_ajuste"]),
            inteiro(r["revisao"])] for r in rev12]
soma_rev = sum(r["revisao"] for r in rev12)
linhas5.append(["Soma dos 12 meses", inteiro(sum(r["saldo_sem_ajuste"] for r in rev12)),
                inteiro(sum(r["saldo_com_ajuste"] for r in rev12)), inteiro(soma_rev)])
tab5 = tabela_livre(["Mês", "Declarado no prazo", "Com declarações fora do prazo", "Revisão"],
                    linhas5, f"{IND}, {EXT}: revisão do saldo nos últimos 12 meses, em vínculos",
                    rev12[0]["fonte"], sinal=[False, True, True, True], totais=[len(linhas5) - 1])
R = rev12[-1]
iguais = [periodo(r) for r in rev12 if r["revisao"] == 0]
sec5 = analise(
    "Revisão do saldo", c.revisoes_caged, rev_mil,
    f"A série sem ajuste guarda o saldo declarado no prazo; a série com ajuste incorpora as "
    f"declarações entregues depois e as exclusões, no mês a que se referem. Nos 12 meses até {ROT}, "
    f"a revisão somou {inteiro(soma_rev)} vínculos. Em {ROT}, o saldo declarado no prazo foi de "
    f"{inteiro(R['saldo_sem_ajuste'])} vínculos e o saldo com as declarações fora do prazo, de "
    f"{inteiro(R['saldo_com_ajuste'])}"
    + (f"; em {', '.join(iguais)}, as duas séries são iguais." if iguais else ".")
    + " Aqui, ajuste quer dizer as declarações fora do prazo, e não o ajuste sazonal.",
    PASTA, tabela=tab5,
    indicador=IND, campo="revisao", tipo="barras", unidade="mil vínculos",
    descricao="Revisão do saldo: com declarações fora do prazo menos declarado no prazo",
    titulo_grafico=f"Revisões somam {fmt(mil(soma_rev))} mil vínculos em 12 meses",
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Saldo: {inteiro(F['saldo'])} vínculos em {EXT}, o mês de referência; em 12 meses, "
    f"{inteiro(F['saldo_12m'])}, e com o nosso ajuste sazonal pelo X-13, {inteiro(AJ[T])} no mês.",
    f"Estoque: {inteiro(E['estoque'])} vínculos, {fmt(E['variacao_12m'])}% acima de {ROT12}; a "
    f"média de três meses cresceu {fmt(ult['caged'])}%, ante {fmt(ult['pnad'])}% dos empregados "
    f"com carteira da PNAD.",
    f"Setores: {NOMES[maior].lower()} somou {inteiro(S[maior]['saldo_12m'])} vínculos em 12 meses e "
    f"{NOMES[menor].lower()} {inteiro(S[menor]['saldo_12m'])}.",
]

if __name__ == "__main__":
    print(f"Mês de referência: {EXT}")
    arquivos = gerar(PASTA, IND, fluxos, resumo, [sec1, sec2, sec3, sec4, sec5],
                     titulo=f"Emprego formal, {EXT}", nome=f"relatorio-emprego-formal-{T}")
    for a in arquivos:
        print(a)
