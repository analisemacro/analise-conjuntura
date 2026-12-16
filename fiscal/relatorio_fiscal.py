"""Relatório das contas públicas do Brasil: as cinco etapas da análise fiscal.

Usa as tools de fiscal_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Cada
seção tem o seu período (o RGF é quadrimestral, o RTN tem um mês de defasagem a mais que o
SGS), e o texto diz qual é. Os gráficos de tipos que a skill não tem (faixas, área dos juros,
linhas por grupo) são desenhados pelos scripts grafico_*.py e entram como PNG pronto.
"""

import runpy
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "fiscal"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import fiscal_tools as f  # noqa: E402
from montar import analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt, periodo  # noqa: E402

PASTA = SAIDA / "relatorio"
IND = "Contas públicas"
FAIXAS = {"acima_maximo": "Acima do máximo", "prudencial": "Entre prudencial e máximo",
          "alerta": "Entre alerta e prudencial", "abaixo_alerta": "Abaixo do alerta"}


from comum.datas import mes_extenso as ext  # noqa: E402


def pronto(script: str, png: str) -> str:
    """Roda o script de gráfico do projeto e devolve o caminho do PNG que ele grava."""
    runpy.run_path(str(RAIZ / script), run_name="__main__")
    return str(SAIDA / "graficos" / png)


# ------------------------------------------------------------------ 1. pessoal dos estados
pes = f.pessoal_estados()
ANO, Q = pes[0]["ano"], pes[0]["quadrimestre"]
PER_RGF = f"{Q}º quadrimestre de {ANO}"
acima = [r for r in pes if r["faixa"] == "acima_maximo"]
prud = [r for r in pes if r["faixa"] == "prudencial"]
alerta = [r for r in pes if r["faixa"] == "alerta"]
P = {r["uf"]: r for r in pes}
linhas1 = [[r["uf"], fmt(r["publicado"], 2), fmt(r["recalculado"], 2), fmt(r["alerta"], 2),
            fmt(r["prudencial"], 2), fmt(r["maximo"], 2), FAIXAS[r["faixa"]]]
           for r in pes if r["faixa"] != "abaixo_alerta" or r["uf"] in ("SP", "BA")]
tab1 = tabela_livre(["UF", "Publicado (%)", "Recalculado (%)", "Alerta (%)", "Prudencial (%)",
                     "Máximo (%)", "Faixa"], linhas1,
                    f"{IND}, {PER_RGF}: despesa total com pessoal do Executivo em % da RCL ajustada, "
                    f"estados acima do alerta, São Paulo e Bahia",
                    pes[0]["fonte"])
png1 = pronto("grafico_pessoal.py", f"pessoal-estados-{ANO}q{Q}.png")
nomes_acima = ", ".join(r["uf"] for r in acima[:-1]) + f" e {acima[-1]['uf']}"
sec1 = analise(
    "Despesa com pessoal dos estados", f.pessoal_estados, pes,
    f"No {PER_RGF}, o último em que os 27 entes publicaram o Relatório de Gestão Fiscal, "
    f"{len(acima)} estados gastaram com pessoal do Executivo acima do limite máximo da LRF: "
    f"{nomes_acima}, com {fmt(acima[0]['publicado'], 2)}% da receita corrente líquida ajustada no "
    f"{acima[0]['uf']}. Outros {len(prud)} ficaram entre o limite prudencial e o máximo, e "
    f"{len(alerta)} entre o alerta e o prudencial. Recalculamos o percentual com a coluna de valores "
    f"(despesa total com pessoal sobre a RCL ajustada) e ele bateu com o publicado nos 27: "
    f"{fmt(P['SP']['recalculado'], 2)}% em São Paulo e {fmt(P['RN']['recalculado'], 2)}% no Rio Grande "
    f"do Norte. Cada estado é comparado com os próprios limites: Bahia, Goiás e Pará têm máximo de "
    f"{fmt(P['BA']['maximo'], 2)}%, e os demais, {fmt(P['SP']['maximo'], 2)}%.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png1, "registros": pes,
                       "numeros": [r["publicado"] for r in pes]}],
)

# ------------------------------------------------------------------ 2. receita e despesa
rd = f.receita_despesa_pib()
U2 = rd[-1]
R2 = {r["mes"]: r for r in rd}
dez = [m for m in sorted(R2) if m.endswith("12")] + ([U2["mes"]] if not U2["mes"].endswith("12") else [])
pioras = []
for a, b in zip(dez, dez[1:]):
    dr = R2[b]["resultado"] - R2[a]["resultado"]
    if dr < 0:
        pioras.append({"mes": b, "resultado": dr,
                       "receita": R2[b]["receita_liquida"] - R2[a]["receita_liquida"],
                       "despesa": R2[b]["despesa_total"] - R2[a]["despesa_total"]})
despesa_sobe = [x for x in pioras if x["despesa"] > 0]
receita_pesa = [x for x in pioras if -x["receita"] > x["despesa"]]
linhas2 = [[periodo(x) if x["mes"].endswith("12") is False else x["mes"][:4], fmt(x["resultado"]),
            fmt(x["receita"]), fmt(x["despesa"]),
            "receita" if x in receita_pesa else "despesa"] for x in pioras]
tab2 = tabela_livre(["Ano", "Resultado (p.p.)", "Receita líquida (p.p.)", "Despesa total (p.p.)",
                     "O que pesou mais"], linhas2,
                    f"{IND}, Governo Central: anos de piora do resultado, variação contra o dezembro "
                    f"anterior, em p.p. do PIB",
                    rd[0]["fonte"], sinal=[False, True, True, True, False])
e2 = receita_pesa[0] if receita_pesa else None
sec2 = analise(
    "Governo Central: receita e despesa", f.receita_despesa_pib, rd,
    f"Somamos 12 meses da receita líquida e da despesa total da aba 1.1 do Resultado do Tesouro "
    f"Nacional e dividimos pelo PIB de 12 meses. Em 12 meses até {periodo(U2)}, a receita líquida foi "
    f"de {fmt(U2['receita_liquida'])}% do PIB e a despesa de {fmt(U2['despesa_total'])}%. De um "
    f"dezembro para o outro, o resultado piorou em {len(pioras)} anos da série (contando "
    f"{periodo(U2)} contra o último dezembro), e a despesa subiu em {len(despesa_sobe)} deles. "
    + (f"Só em {e2['mes'][:4]} a queda da receita ({fmt(e2['receita'])} p.p.) pesou mais que a alta "
       f"da despesa ({fmt(e2['despesa'])} p.p.)." if len(receita_pesa) == 1 else
       f"A queda da receita pesou mais em {len(receita_pesa)} anos.")
    + " Em 2010, receita e despesa sobem juntas pela capitalização da Petrobras.",
    PASTA, tabela=tab2, indicador="Governo Central",
    campo=["despesa_total", "receita_liquida"], tipo="linha", unidade="% do PIB",
    nomes={"despesa_total": "Despesa total", "receita_liquida": "Receita líquida"},
    descricao="Receita líquida e despesa total acumuladas em 12 meses",
    titulo_grafico=(f"Despesa em {fmt(U2['despesa_total'])}% do PIB e receita em "
                    f"{fmt(U2['receita_liquida'])}% em 12 meses até {periodo(U2)}"),
)

# ------------------------------------------------------------------ 3. nominal, primário e juros
nf = f.nfsp_pib("200201")
U3 = nf[-1]
N = {r["mes"]: r for r in nf}
marcos = ["200812", "201512", "202012", "202312", U3["mes"]]
linhas3 = [[periodo(N[m]), fmt(N[m]["primario"]), fmt(N[m]["juros"]), fmt(N[m]["nominal"]),
            fmt(N[m]["juros"] / -N[m]["nominal"] * 100, 0) + "%" if N[m]["nominal"] < 0 else "–"]
           for m in marcos]
maxdif3 = max(abs(r["diferenca"]) for r in nf)
linhas3.append(["Maior diferença: nominal − (primário − juros)", "", "", fmt(maxdif3, 2), ""])
tab3 = tabela_livre(["12 meses até", "Primário", "Juros", "Nominal", "Juros no déficit"], linhas3,
                    f"{IND}, {ext(U3['mes'])}: setor público consolidado, em % do PIB, superávit positivo",
                    U3["fonte"], sinal=[False, True, False, True, False],
                    totais=[len(linhas3) - 1], neutras=[len(linhas3) - 1])
png3 = pronto("grafico_nfsp.py", f"nfsp-{U3['mes']}.png")
parte = U3["juros"] / -U3["nominal"] * 100
maxdif3 = max(abs(r["diferenca"]) for r in nf)
sec3 = analise(
    "Déficit nominal: primário e juros", f.nfsp_pib, nf,
    f"Em 12 meses até {periodo(U3)}, o setor público consolidado teve déficit nominal de "
    f"{fmt(-U3['nominal'])}% do PIB: juros nominais de {fmt(U3['juros'])}% e déficit primário de "
    f"{fmt(-U3['primario'])}%. Os juros respondem por {fmt(parte, 0)}% do déficit. Invertemos o sinal "
    f"da NFSP, em que positivo é déficit, para que superávit fique positivo; assim o nominal é o "
    f"primário menos os juros, e a identidade fecha com diferença máxima de {fmt(maxdif3, 2)} p.p. "
    f"Só em {N['202012']['mes'][:4]} o primário pesou mais que os juros no déficit.",
    PASTA, tabela=tab3, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png3, "registros": nf,
                       "numeros": [U3["primario"], U3["nominal"], U3["juros"]]}],
)

# ------------------------------------------------------------------ 4. primário por grupo
pg = f.primario_grupos("200201")
U4 = pg[-1]
G = {r["mes"]: r for r in pg}
GRUPOS = [("governo_central", "Governo Central"), ("regionais", "Estados e municípios"),
          ("estatais", "Empresas estatais")]
linhas4 = [[nome, fmt(G["202012"][k]), fmt(G["202312"][k]), fmt(U4[k])] for k, nome in GRUPOS]
linhas4.append(["Setor público consolidado", fmt(G["202012"]["consolidado"]),
                fmt(G["202312"]["consolidado"]), fmt(U4["consolidado"])])
maxdif4 = max(abs(r["diferenca"]) for r in pg)
linhas4.append(["Maior diferença: soma − consolidado (p.p.)", "", "", fmt(maxdif4, 2)])
tab4 = tabela_livre(["Grupo", periodo(G["202012"]), periodo(G["202312"]), periodo(U4)], linhas4,
                    f"{IND}, {ext(U4['mes'])}: primário em 12 meses por grupo, % do PIB, superávit positivo",
                    U4["fonte"], sinal=[False, True, True, True], totais=[3],
                    neutras=[4])
png4 = pronto("grafico_primario_grupos.py", f"primario-grupos-{U4['mes']}.png")
maxdif4 = max(abs(r["diferenca"]) for r in pg)
sec4 = analise(
    "Primário por grupo do setor público", f.primario_grupos, pg,
    f"O primário do setor público segue o do Governo Central. Em 12 meses até {periodo(U4)}, o "
    f"consolidado foi de {fmt(U4['consolidado'])}% do PIB: {fmt(U4['governo_central'])}% do Governo "
    f"Central, {fmt(U4['regionais'])}% dos estados e municípios e {fmt(U4['estatais'])}% das estatais. "
    f"Em {periodo(G['202012'])}, o Governo Central chegou a {fmt(G['202012']['governo_central'])}%, "
    f"enquanto estados e municípios tinham superávit de {fmt(G['202012']['regionais'])}%. A soma dos "
    f"três grupos difere do consolidado em no máximo {fmt(maxdif4, 2)} p.p., arredondamento do Banco "
    f"Central.",
    PASTA, tabela=tab4, sem_grafico=True, indicador=IND,
    graficos_prontos=[{"arquivo": png4, "registros": pg,
                       "numeros": [U4[k] for k in ("governo_central", "regionais", "estatais", "consolidado")]}],
)

# ------------------------------------------------------------------ 5. dívida e primário que estabiliza
dv = f.divida_pib()
U5 = dv[-1]
A5 = next(x for x in dv if x["mes"] == f._mes_antes(U5["mes"], 12))
ps = f.primario_estabilizador()
V = ps[-1]
mn = {k: min(dv, key=lambda x: x[k]) for k in ("dbgg", "dlsp")}
mx = {k: max(dv, key=lambda x: x[k]) for k in ("dbgg", "dlsp")}
linhas5 = [[nome, fmt(A5[k]), fmt(U5[k]), fmt(U5[k] - A5[k]),
            f"{fmt(mn[k][k])} ({periodo(mn[k])})", f"{fmt(mx[k][k])} ({periodo(mx[k])})"]
           for k, nome in (("dbgg", "Bruta do governo geral"), ("dlsp", "Líquida do setor público"))]
VA = next(x for x in ps if x["mes"] == A5["mes"])
for k, nome in (("d", "Dívida líquida usada em s*, d (% do PIB)"), ("r", "Juro real implícito, r (%)"),
                ("g", "Crescimento do PIB em 4 trimestres, g (%)"),
                ("estabilizador", "Primário que estabiliza, s* (% do PIB)"),
                ("efetivo", "Primário efetivo em 12 meses (% do PIB)")):
    linhas5.append([nome, fmt(VA[k]), fmt(V[k]), fmt(V[k] - VA[k]), "", ""])
tab5 = tabela_livre(["Dívida (% do PIB)", periodo(A5), periodo(U5), "Variação (p.p.)", "Mínimo", "Máximo"],
                    linhas5, f"{IND}, {ext(U5['mes'])}: dívida bruta e líquida, em % do PIB",
                    f"{U5['fonte']}; {V['fonte']}", sinal=[False, False, False, True, False, False])
sec5 = analise(
    "Dívida e o primário que estabiliza", f.divida_pib, dv,
    f"Em {periodo(U5)}, a dívida bruta do governo geral estava em {fmt(U5['dbgg'])}% do PIB e a líquida "
    f"do setor público em {fmt(U5['dlsp'])}%, altas de {fmt(U5['dbgg'] - A5['dbgg'])} p.p. e "
    f"{fmt(U5['dlsp'] - A5['dlsp'])} p.p. sobre {periodo(A5)}: as duas crescem mais rápido que o PIB. "
    f"A dívida líquida está no maior nível desde dezembro de 2006. O primário que estabiliza a dívida "
    f"líquida, s* = (r − g)/(1 + g) × d, era de {fmt(V['estabilizador'])}% do PIB, com dívida de "
    f"{fmt(V['d'])}%, juro real implícito de {fmt(V['r'])}% e crescimento do PIB em quatro trimestres de "
    f"{fmt(V['g'])}%; o primário efetivo foi de {fmt(V['efetivo'])}%. O juro implícito da dívida líquida "
    f"é alto porque os ativos que a reduzem rendem menos que o passivo.",
    PASTA, tabela=tab5, indicador="Dívida pública",
    campo=["dbgg", "dlsp"], tipo="linha", unidade="% do PIB",
    nomes={"dbgg": "Dívida bruta do governo geral", "dlsp": "Dívida líquida do setor público"},
    descricao="Dívida bruta do governo geral e dívida líquida do setor público consolidado",
    titulo_grafico=(f"Dívida bruta sobe {fmt(U5['dbgg'] - A5['dbgg'])} p.p. e líquida "
                    f"{fmt(U5['dlsp'] - A5['dlsp'])} p.p. do PIB em 12 meses até {periodo(U5)}"),
    outros_graficos=[{
        "registros": ps, "tool": f.primario_estabilizador, "campo": ["estabilizador", "efetivo"],
        "tipo": "linha", "unidade": "% do PIB",
        "nomes": {"estabilizador": "Primário que estabiliza a dívida líquida",
                  "efetivo": "Primário efetivo em 12 meses"},
        "descricao": "Primário que estabiliza a dívida líquida e primário efetivo",
        "titulo": (f"Para a dívida líquida parar de subir, o primário teria de ser de "
                   f"{fmt(V['estabilizador'])}% do PIB; foi de {fmt(V['efetivo'])}%"),
    }],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Dívida: a bruta do governo geral chegou a {fmt(U5['dbgg'])}% do PIB e a líquida do setor público "
    f"a {fmt(U5['dlsp'])}% em {ext(U5['mes'])}; para estabilizar a líquida, o primário teria de ser de "
    f"{fmt(V['estabilizador'])}% do PIB, e foi de {fmt(V['efetivo'])}%.",
    f"Déficit: dos {fmt(-U3['nominal'])}% do PIB de déficit nominal em 12 meses, {fmt(U3['juros'])} "
    f"pontos são juros; o primário, puxado pelo Governo Central, ficou em {fmt(U3['primario'])}%.",
    f"Estados: no {PER_RGF}, {nomes_acima} gastaram com pessoal acima do limite máximo da LRF.",
]

if __name__ == "__main__":
    arquivos = gerar(PASTA, IND, [{"mes": U5["mes"]}], resumo, [sec5, sec3, sec4, sec2, sec1],
                     titulo=f"Contas públicas do Brasil, dados até {ext(U5['mes'])}",
                     nome=f"relatorio-contas-publicas-{U5['mes']}")
    for a in arquivos:
        print(a)
