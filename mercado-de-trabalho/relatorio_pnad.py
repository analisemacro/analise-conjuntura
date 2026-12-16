"""Relatório de conjuntura do mercado de trabalho (PNAD Contínua) do último trimestre móvel.

Usa as tools de pnad_tools.py e as skills graficos-conjuntura e relatorio-conjuntura. Os
números do texto saem dos registros, formatados pela mesma função dos gráficos e das
tabelas. As variações são as duas do Anexo A: contra o trimestre de três meses antes (t-3) e
contra o mesmo trimestre do ano anterior (t-12); taxas em p.p., níveis e rendimentos em %.
Toda série com ajuste sazonal é cálculo nosso pelo X-13, porque o IBGE não a publica.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "mercado-de-trabalho"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.relatorio  # noqa: E402,F401  (põe a skill relatorio-conjuntura no caminho)

import pnad_tools as p  # noqa: E402
from montar import MESES_EXTENSO, _resumo_docstring, analise, gerar, tabela_livre  # noqa: E402
from estilo import fmt  # noqa: E402

PASTA = SAIDA / "relatorio" / "pnad"  # um relatório por subpasta: o bloco tem mais de um
IND = "PNAD Contínua"
TELEFONE = ("202003", "202106", "coleta por telefone")
AJUSTE = "ajuste sazonal nosso, X-13"
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def tri_extenso(mes: str) -> str:
    """'202609' -> 'julho a setembro de 2026' (o trimestre móvel que termina no mês)."""
    ini = p._deslocar(mes, 2)
    ano = f" de {ini[:4]}" if ini[:4] != mes[:4] else ""
    return f"{MESES_EXTENSO[int(ini[4:]) - 1]}{ano} a {MESES_EXTENSO[int(mes[4:]) - 1]} de {mes[:4]}"


def tri_curto(mes: str) -> str:
    """'202609' -> 'jul-set/2026'."""
    ini = p._deslocar(mes, 2)
    return f"{MESES[int(ini[4:]) - 1]}-{MESES[int(mes[4:]) - 1]}/{mes[:4]}"


def inteiro(v: float) -> str:
    return fmt(v, 0)


def var(v: float, medida: str) -> str:
    """'caiu 0,2 p.p.', 'cresceu 1,2%' ou 'ficou estável'."""
    if fmt(v) == fmt(0):
        return "ficou estável"
    sufixo = " p.p." if medida == "p.p." else "%"
    return f"{'subiu' if v > 0 else 'caiu'} {fmt(abs(v))}{sufixo}"


def janelas(nomes: list[str]) -> dict[str, dict]:
    return {n: p.comparar_janelas(n)[0] for n in nomes}


# ------------------------------------------------------------------ coleta
RESUMO_IND = ["ocupados", "desocupados", "forca_trabalho", "desocupacao", "participacao",
              "nivel_ocupacao", "informalidade", "subutilizacao", "rendimento_habitual",
              "massa_habitual"]
EXTRA_IND = ["com_carteira", "sem_carteira", "conta_propria", "desalento",
             "rendimento_efetivo", "rendimento_com_carteira", "rendimento_sem_carteira",
             "rendimento_conta_propria"]
J = janelas(RESUMO_IND + EXTRA_IND)
T = J["desocupacao"]["mes"]
T3, T12 = p._deslocar(T, 3), p._deslocar(T, 12)
TRI, TRI3, TRI12 = tri_extenso(T), tri_extenso(T3), tri_extenso(T12)
C, C3, C12 = tri_curto(T), tri_curto(T3), tri_curto(T12)

niveis = p.coletar_pnad(["ocupados", "desocupados"])
posicao = p.emprego_por_posicao("201303")
taxas = p.taxas_pnad()
subut = p.subutilizacao_pnad()
renda = p.renda_pnad("201303")
renda_pos = p.renda_por_posicao()
ds_desoc = p.dessazonalizar("desocupacao")
ds_ocup = p.dessazonalizar("ocupados")
ds_massa = p.dessazonalizar("massa_habitual")

COL = ["Indicador", "Unidade", C, f"Contra {C3}", f"Contra {C12}"]
SINAL = [False, False, False, True, True]
UNID = {"mil pessoas": "mil pessoas; var. em %", "%": "%; dif. em p.p.",
        "R$, real": "R$ reais; var. em %", "R$ milhões, real": "R$ milhões reais; var. em %"}


def linha(nome: str, rotulo: str) -> list[str]:
    j = J[nome]
    valor = fmt(j["valor"]) if j["medida"] == "p.p." else inteiro(j["valor"])
    return [rotulo, UNID[j["unidade"]], valor, fmt(j["diferenca_t3"]), fmt(j["diferenca_t12"])]


def titulo_tab(descricao: str) -> str:
    return f"{IND}, {TRI}: {descricao}"


def fonte_de(nomes: list[str]) -> str:
    return p._fonte(*(p.INDICADORES[n][0] for n in nomes))


# ------------------------------------------------------------------ 1. o trimestre em números
ROT1 = {"ocupados": "Ocupados", "desocupados": "Desocupados", "forca_trabalho": "Força de trabalho",
        "desocupacao": "Taxa de desocupação", "participacao": "Taxa de participação",
        "nivel_ocupacao": "Nível da ocupação", "informalidade": "Taxa de informalidade",
        "subutilizacao": "Taxa composta de subutilização",
        "rendimento_habitual": "Rendimento médio real habitual",
        "massa_habitual": "Massa de rendimento real habitual"}
tab1 = tabela_livre(COL, [linha(n, ROT1[n]) for n in RESUMO_IND],
                    titulo_tab("o trimestre em números, com as variações contra "
                               f"{TRI3} e contra {TRI12}"),
                    fonte_de(RESUMO_IND), sinal=SINAL)
d, o, rh, m = J["desocupacao"], J["ocupados"], J["rendimento_habitual"], J["massa_habitual"]
pa, nv = J["participacao"], J["nivel_ocupacao"]
sec1 = analise(
    "O trimestre em números", p.comparar_janelas, [d],
    f"Em {TRI}, a taxa de desocupação ficou em {fmt(d['valor'])}%: {var(d['diferenca_t3'], 'p.p.')} "
    f"contra {TRI3} e {var(d['diferenca_t12'], 'p.p.')} contra {TRI12}. O número de ocupados chegou "
    f"a {inteiro(o['valor'])} mil, com variação de {fmt(o['diferenca_t3'])}% contra {TRI3} e de "
    f"{fmt(o['diferenca_t12'])}% contra {TRI12}. A participação variou {fmt(pa['diferenca_t12'])} p.p. "
    f"e o nível da ocupação {fmt(nv['diferenca_t12'])} p.p. contra {TRI12}: lemos a desocupação "
    f"junto com essas duas taxas, porque a taxa também cai quando gente sai da força de trabalho. "
    f"O rendimento médio real habitual variou {fmt(rh['diferenca_t12'])}% e a massa real "
    f"{fmt(m['diferenca_t12'])}% contra {TRI12}. Comparamos cada trimestre móvel com o de três "
    f"meses antes e com o do ano anterior, sem meses em comum, e nunca com o trimestre móvel do "
    f"mês anterior.",
    PASTA, tabela=tab1, sem_grafico=True, indicador=IND,
)

# ------------------------------------------------------------------ 2. emprego
milhoes = [{"mes": r["mes"], "recorte": r["indicador"], "valor": round(r["valor"] / 1000, 3),
            "fonte": r["fonte"]} for r in niveis]
ROT2 = {"ocupados": "Ocupados", "com_carteira": "Com carteira (setor privado)",
        "sem_carteira": "Sem carteira (setor privado)", "conta_propria": "Conta própria",
        "desocupados": "Desocupados"}
NOMES2 = {"ocupados": "Ocupados", "desocupados": "Desocupados",
          "com_carteira_interanual": "Com carteira", "sem_carteira_interanual": "Sem carteira",
          "conta_propria_interanual": "Conta própria"}
tab2 = tabela_livre(COL, [linha(n, ROT2[n]) for n in ROT2],
                    titulo_tab("ocupados por posição e desocupados, com as variações"),
                    fonte_de(list(ROT2)), sinal=SINAL)
cc, sc, cp = J["com_carteira"], J["sem_carteira"], J["conta_propria"]
de = J["desocupados"]
grupos = {"com carteira": cc["diferenca_t12"], "sem carteira": sc["diferenca_t12"],
          "por conta própria": cp["diferenca_t12"]}
maior = max(grupos, key=grupos.get)
so_ocup = [r for r in milhoes if r["recorte"] == "ocupados"]
so_desoc = [r for r in milhoes if r["recorte"] == "desocupados"]
sec2 = analise(
    "Emprego", p.coletar_pnad, so_ocup,
    f"Em {TRI}, havia {inteiro(o['valor'])} mil ocupados e {inteiro(de['valor'])} mil desocupados. "
    f"Contra {TRI12}, os ocupados variaram {fmt(o['diferenca_t12'])}% e os desocupados "
    f"{fmt(de['diferenca_t12'])}%. Por posição, os empregados do setor privado com carteira "
    f"variaram {fmt(cc['diferenca_t12'])}%, os sem carteira {fmt(sc['diferenca_t12'])}% e os "
    f"trabalhadores por conta própria {fmt(cp['diferenca_t12'])}% na mesma comparação: o maior "
    f"crescimento em 12 meses foi o dos trabalhadores {maior}."
    + (f" Contra {TRI3}, o número de empregados com carteira ficou estável ({fmt(cc['diferenca_t3'])}%)."
       if fmt(cc["diferenca_t3"]) == fmt(0) else
       f" Contra {TRI3}, os com carteira variaram {fmt(cc['diferenca_t3'])}%."),
    PASTA, tabela=tab2,
    indicador=IND, campo="valor", unidade="milhões de pessoas", nomes=NOMES2, sombra=TELEFONE,
    descricao="Ocupados, trimestre móvel pelo último mês",
    titulo_grafico=f"Ocupados somam {fmt(o['valor'] / 1000)} milhões em {C}",
    outros_graficos=[{
        "registros": so_desoc, "campo": "valor", "unidade": "milhões de pessoas",
        "sombra": TELEFONE, "descricao": "Desocupados, trimestre móvel pelo último mês",
        "titulo": f"Desocupados somam {fmt(de['valor'] / 1000)} milhões em {C}",
    }, {
        "registros": posicao, "tool": p.emprego_por_posicao,
        "campo": ["com_carteira_interanual", "sem_carteira_interanual", "conta_propria_interanual"],
        "unidade": "%", "nomes": NOMES2, "sombra": TELEFONE,
        "descricao": f"Ocupados por posição, variação contra o mesmo trimestre do ano anterior",
        "titulo": f"Em 12 meses, o emprego {maior} cresce mais: {fmt(grupos[maior])}%",
    }],
)

# ------------------------------------------------------------------ 3. taxas
u_ds = {r["mes"]: r["ajustada"] for r in ds_desoc}
aj = {"valor": u_ds[T], "t3": u_ds[T] - u_ds[T3], "t12": u_ds[T] - u_ds[T12]}
ROT3 = {"desocupacao": "Desocupação (IBGE)", "participacao": "Participação",
        "nivel_ocupacao": "Nível da ocupação", "subutilizacao": "Subutilização (composta)",
        "desalento": "Desalento"}
linhas3 = [linha("desocupacao", ROT3["desocupacao"]),
           [f"Desocupação com {AJUSTE}", "%; dif. em p.p.", fmt(aj["valor"]), fmt(aj["t3"]),
            fmt(aj["t12"])]]
linhas3 += [linha(n, ROT3[n]) for n in ["participacao", "nivel_ocupacao", "subutilizacao", "desalento"]]
tab3 = tabela_livre(COL, linhas3, titulo_tab("taxas do mercado de trabalho, em %, e diferenças em p.p."),
                    fonte_de(list(ROT3)) + "; ajuste sazonal X-13ARIMA-SEATS: Análise Macro",
                    sinal=SINAL)
su, dl = J["subutilizacao"], J["desalento"]
NOMES3 = {"original": "Original (IBGE)", "ajustada": "Com ajuste sazonal (nosso, X-13)",
          "participacao": "Participação", "nivel_ocupacao": "Nível da ocupação",
          "subutilizacao": "Subutilização", "desalento": "Desalento"}
sec3 = analise(
    "Taxas", p.dessazonalizar, [r for r in ds_desoc],
    f"A taxa de desocupação de {TRI} foi de {fmt(d['valor'])}%. Com o ajuste sazonal que fazemos "
    f"pelo X-13, já que o IBGE não publica a série ajustada, a taxa fica em {fmt(aj['valor'])}%, "
    f"com diferença de {fmt(aj['t3'])} p.p. contra {TRI3}. A taxa de participação ficou em "
    f"{fmt(pa['valor'])}% e o nível da ocupação em {fmt(nv['valor'])}%, com diferenças de "
    f"{fmt(pa['diferenca_t12'])} p.p. e {fmt(nv['diferenca_t12'])} p.p. contra {TRI12}. A taxa "
    f"composta de subutilização, que soma desocupados, subocupados e força potencial, ficou em "
    f"{fmt(su['valor'])}% ({fmt(su['diferenca_t12'])} p.p. contra {TRI12}), e o desalento em "
    f"{fmt(dl['valor'])}% ({fmt(dl['diferenca_t12'])} p.p.).",
    PASTA, tabela=tab3,
    indicador=IND, campo=["original", "ajustada"], unidade="%", nomes=NOMES3, sombra=TELEFONE,
    descricao="Taxa de desocupação, original e com ajuste sazonal nosso pelo X-13",
    titulo_grafico=f"Desocupação em {fmt(d['valor'])}%; {fmt(aj['valor'])}% com ajuste sazonal",
    outros_graficos=[
        {"registros": taxas, "tool": p.taxas_pnad, "campo": ["participacao", "nivel_ocupacao"],
         "unidade": "%", "nomes": NOMES3, "sombra": TELEFONE,
         "descricao": "Taxa de participação e nível da ocupação",
         "titulo": f"Participação em {fmt(pa['valor'])}% e nível da ocupação em {fmt(nv['valor'])}%"},
        {"registros": subut, "tool": p.subutilizacao_pnad, "campo": ["subutilizacao", "desalento"],
         "unidade": "%", "nomes": NOMES3, "sombra": TELEFONE,
         "descricao": "Taxa composta de subutilização e taxa de desalento",
         "titulo": f"Subutilização em {fmt(su['valor'])}%; desalento em {fmt(dl['valor'])}%"},
    ],
)

# ------------------------------------------------------------------ 4. renda
ROT4 = {"rendimento_habitual": "Rendimento real habitual", "rendimento_efetivo": "Rendimento real efetivo",
        "massa_habitual": "Massa real habitual", "rendimento_com_carteira": "Habitual, com carteira",
        "rendimento_sem_carteira": "Habitual, sem carteira",
        "rendimento_conta_propria": "Habitual, conta própria"}
tab4 = tabela_livre(COL, [linha(n, ROT4[n]) for n in ROT4],
                    titulo_tab("rendimento e massa real, a preços de setembro de 2026"),
                    fonte_de(list(ROT4)), sinal=SINAL)
re_, rc, rs, rp = (J[n] for n in ["rendimento_efetivo", "rendimento_com_carteira",
                                  "rendimento_sem_carteira", "rendimento_conta_propria"])
NOMES4 = {"rendimento_habitual": "Habitual", "rendimento_efetivo": "Efetivo",
          "rendimento_habitual_interanual": "Rendimento habitual",
          "rendimento_efetivo_interanual": "Rendimento efetivo",
          "massa_habitual_interanual": "Massa habitual",
          "rendimento_com_carteira": "Com carteira", "rendimento_sem_carteira": "Sem carteira",
          "rendimento_conta_propria": "Conta própria"}
ult_renda = renda[-1]
sec4 = analise(
    "Renda", p.renda_pnad, renda,
    f"Em {TRI}, o rendimento médio real habitual foi de R$ {inteiro(rh['valor'])}, com variação "
    f"real de {fmt(rh['diferenca_t12'])}% contra {TRI12} e de {fmt(rh['diferenca_t3'])}% contra "
    f"{TRI3}. O rendimento efetivo, que inclui décimo terceiro e bônus e se refere ao mês anterior "
    f"ao da entrevista, foi de R$ {inteiro(re_['valor'])} ({fmt(re_['diferenca_t12'])}% contra "
    f"{TRI12}). A massa real habitual, rendimento vezes ocupados, variou {fmt(m['diferenca_t12'])}% "
    f"na mesma comparação. Por posição, o rendimento habitual dos empregados com carteira foi de "
    f"R$ {inteiro(rc['valor'])}, o dos sem carteira de R$ {inteiro(rs['valor'])} e o dos "
    f"trabalhadores por conta própria de R$ {inteiro(rp['valor'])}. Os valores estão a preços de "
    f"setembro de 2026 e mudam de nível a cada divulgação; por isso comparamos taxas.",
    PASTA, tabela=tab4,
    indicador=IND, campo=["rendimento_habitual_interanual", "rendimento_efetivo_interanual",
                          "massa_habitual_interanual"],
    unidade="%", nomes=NOMES4, sombra=TELEFONE,
    descricao="Variação real contra o mesmo trimestre do ano anterior",
    titulo_grafico=(f"Massa real cresce {fmt(m['diferenca_t12'])}% e rendimento habitual "
                    f"{fmt(rh['diferenca_t12'])}% em 12 meses"),
    outros_graficos=[
        {"registros": renda, "tool": p.renda_pnad,
         "campo": ["rendimento_habitual", "rendimento_efetivo"], "unidade": "R$, a preços de set/2026",
         "nomes": NOMES4, "sombra": TELEFONE,
         "descricao": "Rendimento médio real habitual e efetivo",
         "titulo": f"Rendimento real habitual em R$ {inteiro(rh['valor'])}"},
        {"registros": renda_pos, "tool": p.renda_por_posicao,
         "campo": ["rendimento_com_carteira", "rendimento_conta_propria", "rendimento_sem_carteira"],
         "unidade": "R$, a preços de set/2026", "nomes": NOMES4, "sombra": TELEFONE,
         "descricao": "Rendimento médio real habitual por posição na ocupação",
         "titulo": "Com carteira recebe mais que conta própria e sem carteira"},
    ],
)

# ------------------------------------------------------------------ 5. ajuste sazonal
def em_escala(regs, divisor):
    return [{"mes": r["mes"], "original": round(r["original"] / divisor, 3),
             "ajustada": None if r["ajustada"] is None else round(r["ajustada"] / divisor, 3),
             "fonte": r["fonte"]} for r in regs]


def ajuste(regs):
    s = {r["mes"]: r for r in regs}
    a, o_ = s[T]["ajustada"], s[T]["original"]
    return {"original": o_, "ajustada": a, "sazonal": regs[-1]["sazonalidade"],
            "t3": (a / s[T3]["ajustada"] - 1) * 100, "t12": (a / s[T12]["ajustada"] - 1) * 100,
            "o3": (o_ / s[T3]["original"] - 1) * 100}


ao, am = ajuste(ds_ocup), ajuste(ds_massa)
linhas5 = [
    ["Ocupados, original (IBGE)", "mil pessoas; var. em %", inteiro(ao["original"]),
     fmt(ao["o3"]), fmt(J["ocupados"]["diferenca_t12"])],
    [f"Ocupados, com {AJUSTE}", "mil pessoas; var. em %", inteiro(ao["ajustada"]),
     fmt(ao["t3"]), fmt(ao["t12"])],
    ["Massa real, original (IBGE)", "R$ milhões; var. em %", inteiro(am["original"]),
     fmt(am["o3"]), fmt(J["massa_habitual"]["diferenca_t12"])],
    [f"Massa real, com {AJUSTE}", "R$ milhões; var. em %", inteiro(am["ajustada"]),
     fmt(am["t3"]), fmt(am["t12"])],
]
tab5 = tabela_livre(COL, linhas5, titulo_tab("ocupados e massa real, originais e com ajuste sazonal"),
                    "IBGE, SIDRA, tabelas 6318 e 6392; ajuste sazonal X-13ARIMA-SEATS: Análise Macro",
                    sinal=SINAL)


def frase_sazonal(nome: str, a: dict) -> str:
    if not a["sazonal"]:
        return (f"Para {nome}, o X-13 não encontrou sazonalidade significativa, e a série ajustada "
                f"sai igual à original.")
    return (f"Na série de {nome} com o nosso ajuste, a variação contra {TRI3} é de "
            f"{fmt(a['t3'])}%, ante {fmt(a['o3'])}% na série original.")


NOMES5 = {"original": "Original (IBGE)", "ajustada": "Com ajuste sazonal (nosso, X-13)"}
sec5 = analise(
    "Ajuste sazonal da ocupação e da massa", p.dessazonalizar, em_escala(ds_ocup, 1000),
    f"O IBGE não publica a PNAD Contínua com ajuste sazonal; ajustamos as duas séries pelo "
    f"X-13ARIMA-SEATS, com as opções automáticas, para ler a tendência sem o calendário. "
    + frase_sazonal("ocupados", ao) + " " + frase_sazonal("massa real habitual", am)
    + f" Contra {TRI3}, a comparação com ajuste tira o efeito da época do ano; contra {TRI12}, as "
    f"duas séries já comparam o mesmo trimestre.",
    PASTA, tabela=tab5,
    indicador=IND, campo=["original", "ajustada"], unidade="milhões de pessoas", nomes=NOMES5,
    sombra=TELEFONE, descricao="Ocupados, original e com ajuste sazonal nosso pelo X-13",
    titulo_grafico=(f"Ocupados com ajuste sazonal variam {fmt(ao['t3'])}% contra {C3}"
                    if ao["sazonal"] else "Ocupados: o X-13 não encontra sazonalidade"),
    outros_graficos=[{
        "registros": em_escala(ds_massa, 1000), "campo": ["original", "ajustada"],
        "unidade": "R$ bilhões, a preços de set/2026", "nomes": NOMES5, "sombra": TELEFONE,
        "descricao": "Massa de rendimento real habitual, original e com ajuste sazonal nosso pelo X-13",
        "titulo": (f"Massa real com ajuste sazonal varia {fmt(am['t3'])}% contra {C3}"
                   if am["sazonal"] else "Massa real: o X-13 não encontra sazonalidade"),
    }],
)

# ------------------------------------------------------------------ resumo
resumo = [
    f"Desocupação: {fmt(d['valor'])}% em {TRI}, {var(d['diferenca_t3'], 'p.p.')} contra {TRI3} e "
    f"{var(d['diferenca_t12'], 'p.p.')} contra {TRI12}; com o nosso ajuste sazonal pelo X-13, "
    f"{fmt(aj['valor'])}%.",
    f"Emprego: {inteiro(o['valor'])} mil ocupados, {fmt(o['diferenca_t12'])}% acima de {TRI12}; "
    f"os empregados com carteira variaram {fmt(cc['diferenca_t12'])}% e os sem carteira "
    f"{fmt(sc['diferenca_t12'])}%.",
    f"Renda: o rendimento médio real habitual variou {fmt(rh['diferenca_t12'])}% e a massa real "
    f"{fmt(m['diferenca_t12'])}% contra {TRI12}.",
]

if __name__ == "__main__":
    print(f"Último trimestre móvel: {TRI}")
    arquivos = gerar(PASTA, IND, [d], resumo, [sec1, sec2, sec3, sec4, sec5],
                     tabela_resumo=None, titulo=f"Mercado de trabalho, {TRI}",
                     nome=f"relatorio-mercado-de-trabalho-{T}")
    for a in arquivos:
        print(a)
