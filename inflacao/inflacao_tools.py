"""Tools de inflação: os seis principais índices de preços do Brasil em 12 meses.

IBGE (SIDRA, API v3): IPCA (tabela 1737), INPC (1736) e IPCA-15 (3065), já publicados em 12 meses.
FGV e Fipe (SGS do Banco Central, variação % mensal): IGP-M (189), IGP-DI (190) e IPC-Fipe (193),
compostos em 12 meses aqui. Os códigos 7450, 7453 e 7456 são os componentes do IGP-M (IPA-M,
IPC-M e INCC-M), usados só para conferir a identificação do 189. A série 13522 (IPCA em 12 meses,
SGS) confere o IPCA do SIDRA. Códigos e variáveis estão em anexos/anexo-fontes-inflacao.md.

Todas as funções devolvem listas de dicionários com o campo "fonte"; meses no formato AAAAMM.
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, ibge, rede, sgs  # noqa: E402

SIDRA = {  # indice: (tabela, variável mensal, variável 12 meses, nome)
    "ipca": (1737, 63, 2265, "IPCA"),
    "inpc": (1736, 44, 2292, "INPC"),
    "ipca15": (3065, 355, 1120, "IPCA-15"),
}
SGS = {  # indice: (código, nome, instituto)
    "igpm": (189, "IGP-M", "FGV"),
    "igpdi": (190, "IGP-DI", "FGV"),
    "ipcfipe": (193, "IPC-Fipe", "Fipe"),
}
COMPONENTES_IGPM = {"ipam": (7450, "IPA-M", 0.6), "ipcm": (7453, "IPC-M", 0.3),
                    "inccm": (7456, "INCC-M", 0.1)}
IPCA_12M_SGS = 13522
NOMES = {k: v[3] for k, v in SIDRA.items()} | {k: v[1] for k, v in SGS.items()}
ORDEM = ["ipca", "inpc", "ipca15", "igpm", "igpdi", "ipcfipe"]
TENTATIVAS = 5


def _get(url, params=None):
    return rede.json_(url, params, timeout=90)


def _sgs(codigo, inicio, fim):
    return tuple(sorted(sgs.serie_mensal(codigo, inicio, fim).items()))


def _sidra(tabela, variavel, inicio, fim):
    return tuple(sorted(ibge.serie(tabela, variavel, inicio, fim).items()))


def _hoje() -> str:
    return date.today().strftime("%Y%m")


_mes_antes = datas.deslocar_mes


def compor_12m(mensais: list[tuple[str, float]]) -> list[tuple[str, float]]:
    """Variação em 12 meses a partir das variações % mensais: prod(1 + v/100) - 1, em %."""
    saida = []
    for i in range(11, len(mensais)):
        janela = mensais[i - 11:i + 1]
        if _mes_antes(janela[-1][0], 11) != janela[0][0]:
            continue  # buraco na série: não compõe
        fator = 1.0
        for _, v in janela:
            fator *= 1 + v / 100
        saida.append((janela[-1][0], (fator - 1) * 100))
    return saida


def coletar_sidra(indice: str, inicio: str = "200901", fim: str | None = None) -> list[dict]:
    """Variação mensal e em 12 meses de um índice do IBGE (ipca, inpc ou ipca15), do SIDRA.

    Parâmetros:
        indice: "ipca", "inpc" ou "ipca15".
        inicio, fim: meses AAAAMM (fim padrão: mês corrente).
    Devolve [{mes, mensal, doze_meses, fonte}].
    """
    tabela, v_mes, v_12, nome = SIDRA[indice]
    fim = fim or _hoje()
    mensal = dict(_sidra(tabela, v_mes, inicio, fim))
    doze = dict(_sidra(tabela, v_12, inicio, fim))
    fonte = f"IBGE, SIDRA, tabela {tabela} (variáveis {v_mes} e {v_12})"
    return [{"mes": m, "mensal": mensal.get(m), "doze_meses": doze[m], "fonte": fonte}
            for m in sorted(doze)]


def coletar_sgs(indice: str, inicio: str = "200801", fim: str | None = None) -> list[dict]:
    """Variação mensal de um índice da FGV ou da Fipe no SGS, composta em 12 meses.

    Parâmetros:
        indice: "igpm", "igpdi", "ipcfipe" ou um componente do IGP-M ("ipam", "ipcm", "inccm").
        inicio: primeiro mês AAAAMM das mensais (o primeiro 12 meses sai 11 meses depois).
        fim: último mês AAAAMM (padrão: mês corrente).
    Devolve [{mes, mensal, doze_meses, fonte}] a partir do 12º mês.
    """
    codigo, nome = (SGS.get(indice) or COMPONENTES_IGPM[indice])[:2]
    mensais = list(_sgs(codigo, inicio, fim or _hoje()))
    m = dict(mensais)
    fonte = f"FGV e Fipe via Banco Central, SGS, série {codigo} (12 meses: composição nossa)"
    return [{"mes": mes, "mensal": m[mes], "doze_meses": v, "fonte": fonte}
            for mes, v in compor_12m(mensais)]


def indices_12m(inicio: str = "201001") -> list[dict]:
    """Os seis índices em 12 meses, um registro por mês, a partir de `inicio` (AAAAMM).

    Campos: mes, ipca, inpc, ipca15, igpm, igpdi, ipcfipe (None quando o índice ainda não saiu
    naquele mês) e fonte.
    """
    antes = _mes_antes(inicio, 11)
    series = {k: {r["mes"]: r["doze_meses"] for r in coletar_sidra(k, inicio)} for k in SIDRA}
    series |= {k: {r["mes"]: r["doze_meses"] for r in coletar_sgs(k, antes)} for k in SGS}
    meses = sorted({m for s in series.values() for m in s if m >= inicio})
    fonte = ("IBGE, SIDRA, tabelas 1737, 1736 e 3065; FGV e Fipe via Banco Central, SGS, "
             "séries 189, 190 e 193 (12 meses: composição nossa)")
    return [{"mes": m, **{k: series[k].get(m) for k in ORDEM}, "fonte": fonte} for m in meses]


def ultimo_mes() -> list[dict]:
    """Último mês disponível de cada índice: variação mensal, em 12 meses e 12 meses antes.

    Devolve [{indice, nome, mes, mensal, doze_meses, doze_meses_ano_anterior, fonte}], na ordem
    IPCA, INPC, IPCA-15, IGP-M, IGP-DI, IPC-Fipe.
    """
    saida = []
    for k in ORDEM:
        regs = coletar_sidra(k) if k in SIDRA else coletar_sgs(k)
        u = regs[-1]
        ano_antes = next((r for r in regs if r["mes"] == _mes_antes(u["mes"], 12)), None)
        saida.append({"indice": k, "nome": NOMES[k], "mes": u["mes"], "mensal": u["mensal"],
                      "doze_meses": u["doze_meses"],
                      "doze_meses_ano_anterior": ano_antes and ano_antes["doze_meses"],
                      "fonte": u["fonte"]})
    return saida


def conferir_ipca(inicio: str = "201001") -> list[dict]:
    """Confere o IPCA em 12 meses do SIDRA (variável 2265) contra a série 13522 do SGS e
    contra a composição nossa das variações mensais do SIDRA (variável 63).

    Devolve [{mes, sidra, sgs_13522, composto, dif_sgs, dif_composto, fonte}].
    """
    sidra = coletar_sidra("ipca", _mes_antes(inicio, 11))
    composto = dict(compor_12m([(r["mes"], r["mensal"]) for r in sidra]))
    sgs = dict(_sgs(IPCA_12M_SGS, inicio, _hoje()))
    saida = []
    for r in sidra:
        m = r["mes"]
        if m < inicio or m not in sgs:
            continue
        saida.append({"mes": m, "sidra": r["doze_meses"], "sgs_13522": sgs[m],
                      "composto": composto.get(m),
                      "dif_sgs": round(r["doze_meses"] - sgs[m], 2),
                      "dif_composto": round(r["doze_meses"] - composto[m], 2),
                      "fonte": "IBGE, SIDRA, tabela 1737; Banco Central, SGS, série 13522"})
    return saida


def conferir_igpm(inicio: str = "201001") -> list[dict]:
    """Confere a identificação do código 189: o IGP-M mensal contra 0,6 IPA-M + 0,3 IPC-M +
    0,1 INCC-M (séries 7450, 7453 e 7456). A ponderação da FGV é sobre índices, não sobre
    taxas, então a diferença mensal é pequena mas não nula.

    Devolve [{mes, igpm, ponderado, diferenca, fonte}].
    """
    fim = _hoje()
    igpm = dict(_sgs(189, inicio, fim))
    comp = {k: dict(_sgs(c, inicio, fim)) for k, (c, _, _) in COMPONENTES_IGPM.items()}
    saida = []
    for m, v in sorted(igpm.items()):
        if all(m in s for s in comp.values()):
            pond = sum(p * comp[k][m] for k, (_, _, p) in COMPONENTES_IGPM.items())
            saida.append({"mes": m, "igpm": v, "ponderado": round(pond, 2),
                          "diferenca": round(v - pond, 2),
                          "fonte": "Banco Central, SGS, séries 189, 7450, 7453 e 7456"})
    return saida


# ------------------------------------------------------------------ IPCA por grupo (tabela 7060)

TABELA_POF = 7060          # IPCA desde jan/2020, pesos da POF 2017-2018
VAR_MENSAL, VAR_PESO = 63, 66
CLASSIFICACAO = 315        # geral (7169), grupos, subgrupos, itens e subitens
NIVEIS = {0: "geral", 1: "grupo", 2: "subgrupo", 3: "item", 4: "subitem"}


@lru_cache(maxsize=None)
def _metadados_7060() -> dict:
    return _get(f"https://servicodados.ibge.gov.br/api/v3/agregados/{TABELA_POF}/metadados")


def _categorias_7060() -> dict:
    """{id: (código, nome, nível)} da classificação 315, a partir dos metadados."""
    cl = next(c for c in _metadados_7060()["classificacoes"] if c["id"] == CLASSIFICACAO)
    saida = {}
    for c in cl["categorias"]:
        if c["nivel"]:
            cod, _, nome = c["nome"].partition(".")
        else:
            cod, nome = "", c["nome"]
        saida[c["id"]] = (cod, nome.strip(), c["nivel"])
    return saida


@lru_cache(maxsize=None)
def _dados_7060(periodos: str) -> tuple:
    """(variável, categoria, mês, valor) de todas as categorias nos períodos 'AAAAMM|AAAAMM'."""
    url = (f"https://servicodados.ibge.gov.br/api/v3/agregados/{TABELA_POF}/periodos/{periodos}"
           f"/variaveis/{VAR_MENSAL}|{VAR_PESO}")
    dados = _get(url, {"localidades": "N1[all]", "classificacao": f"{CLASSIFICACAO}[all]"})
    saida = []
    for var in dados:
        for res in var["resultados"]:
            cat = int(next(iter(res["classificacoes"][0]["categoria"])))
            for mes, v in res["series"][0]["serie"].items():
                if v not in ("...", "-", "X", ""):
                    saida.append((int(var["id"]), cat, mes, float(v)))
    return tuple(saida)


def ultimo_mes_7060() -> str:
    """Último mês publicado na tabela 7060 (AAAAMM), pelos metadados."""
    return str(_metadados_7060()["periodicidade"]["fim"])


def ipca_estrutura(fim: str | None = None, meses: int = 13) -> list[dict]:
    """Peso e variação mensal de todas as categorias do IPCA nos `meses` meses até `fim`.

    Devolve [{mes, id, codigo, nome, nivel ("geral", "grupo", "subgrupo", "item", "subitem"),
    variacao, peso, fonte}]; só categorias com algum dado no mês.
    """
    fim = fim or ultimo_mes_7060()
    periodos = "|".join(_mes_antes(fim, k) for k in range(meses - 1, -1, -1))
    cats = _categorias_7060()
    valores: dict = {}
    for var, cat, mes, v in _dados_7060(periodos):
        valores.setdefault((mes, cat), {})[var] = v
    fonte = f"IBGE, SIDRA, tabela {TABELA_POF} (variáveis {VAR_MENSAL} e {VAR_PESO})"
    return [{"mes": mes, "id": cat, "codigo": cats[cat][0], "nome": cats[cat][1],
             "nivel": NIVEIS[cats[cat][2]], "variacao": d.get(VAR_MENSAL),
             "peso": d.get(VAR_PESO), "fonte": fonte}
            for (mes, cat), d in sorted(valores.items())]


def pesos_grupos(mes: str | None = None) -> list[dict]:
    """Peso dos 9 grupos no mês, em ordem decrescente, mais a linha "soma".

    Devolve [{mes, grupo, peso, fonte}].
    """
    mes = mes or ultimo_mes_7060()
    regs = [r for r in ipca_estrutura(mes, 1) if r["nivel"] == "grupo"]
    saida = [{"mes": mes, "grupo": r["nome"], "peso": r["peso"], "fonte": r["fonte"]}
             for r in sorted(regs, key=lambda r: -r["peso"])]
    saida.append({"mes": mes, "grupo": "soma", "peso": round(sum(r["peso"] for r in regs), 4),
                  "fonte": regs[0]["fonte"]})
    return saida


def conferir_pesos(mes: str | None = None) -> list[dict]:
    """Confere no mês a soma dos pesos dos grupos (100) e, para cada item, a soma dos pesos dos
    seus subitens (subitem de 7 dígitos cujo código começa pelo código de 4 dígitos do item).

    Devolve [{mes, nivel, codigo, nome, peso, soma_filhos, n_filhos, diferenca, fonte}]: uma
    linha para o índice geral (filhos = grupos) e uma por item.
    """
    mes = mes or ultimo_mes_7060()
    regs = [r for r in ipca_estrutura(mes, 1) if r["peso"] is not None]
    geral = next(r for r in regs if r["nivel"] == "geral")
    grupos = [r for r in regs if r["nivel"] == "grupo"]
    saida = [{"mes": mes, "nivel": "geral", "codigo": "", "nome": geral["nome"],
              "peso": geral["peso"], "soma_filhos": round(sum(g["peso"] for g in grupos), 4),
              "n_filhos": len(grupos), "fonte": geral["fonte"]}]
    subitens = [r for r in regs if r["nivel"] == "subitem"]
    for it in (r for r in regs if r["nivel"] == "item"):
        filhos = [s for s in subitens if s["codigo"].startswith(it["codigo"])]
        saida.append({"mes": mes, "nivel": "item", "codigo": it["codigo"], "nome": it["nome"],
                      "peso": it["peso"], "soma_filhos": round(sum(s["peso"] for s in filhos), 4),
                      "n_filhos": len(filhos), "fonte": it["fonte"]})
    for r in saida:
        r["diferenca"] = round(r["peso"] - r["soma_filhos"], 4)
    return saida


def maiores_subitens(n: int = 10, mes: str | None = None) -> list[dict]:
    """Os n subitens de maior peso no mês.

    Devolve [{mes, subitem, codigo, grupo, peso, variacao, fonte}].
    """
    mes = mes or ultimo_mes_7060()
    regs = ipca_estrutura(mes, 1)
    grupos = {r["codigo"]: r["nome"] for r in regs if r["nivel"] == "grupo"}
    subs = sorted((r for r in regs if r["nivel"] == "subitem" and r["peso"] is not None),
                  key=lambda r: -r["peso"])[:n]
    return [{"mes": mes, "subitem": r["nome"], "codigo": r["codigo"],
             "grupo": grupos[r["codigo"][0]], "peso": r["peso"], "variacao": r["variacao"],
             "fonte": r["fonte"]} for r in subs]


def contribuicoes_grupos(fim: str | None = None, meses: int = 12) -> list[dict]:
    """Contribuição de cada grupo para o IPCA do mês: peso(t-1) × variação(t) / 100, em p.p.

    Para cada um dos `meses` meses até `fim`, devolve um registro por grupo
    {mes, grupo, peso_anterior, variacao, contribuicao, fonte} e um de fechamento
    {mes, grupo: "soma", contribuicao (soma dos 9 grupos), indice_geral, diferenca, fonte}.
    """
    fim = fim or ultimo_mes_7060()
    regs = ipca_estrutura(fim, meses + 1)
    por = {(r["mes"], r["nivel"], r["nome"]): r for r in regs}
    lista_meses = sorted({r["mes"] for r in regs})[1:]
    grupos = [r["nome"] for r in regs if r["nivel"] == "grupo" and r["mes"] == fim]
    geral = next(r["nome"] for r in regs if r["nivel"] == "geral")
    fonte = regs[0]["fonte"] + "; contribuição: cálculo nosso"
    saida = []
    for m in lista_meses:
        ant = _mes_antes(m, 1)
        soma = 0.0
        for g in grupos:
            peso, var = por[(ant, "grupo", g)]["peso"], por[(m, "grupo", g)]["variacao"]
            soma += peso * var / 100
            saida.append({"mes": m, "grupo": g, "peso_anterior": peso, "variacao": var,
                          "contribuicao": peso * var / 100, "fonte": fonte})
        ig = por[(m, "geral", geral)]["variacao"]
        saida.append({"mes": m, "grupo": "soma", "contribuicao": soma, "indice_geral": ig,
                      "diferenca": soma - ig, "fonte": fonte})
    return saida


# ------------------------------------------------------------------ meta de inflação

META_SGS = 13521           # meta para a inflação, %, anual (um valor por ano, em janeiro)


def tolerancia(ano: int) -> float:
    """Intervalo de tolerância em p.p.: 2 de 2006 a 2016, 1,5 desde 2017."""
    return 2.0 if ano <= 2016 else 1.5


def ipca_meta(inicio: str = "200601", fim: str | None = None) -> list[dict]:
    """IPCA em 12 meses (SGS 13522) contra a meta do ano (SGS 13521) repetida nos 12 meses.

    Devolve [{mes, ipca_12m, meta, tolerancia, piso, teto, fora ("acima", "abaixo" ou None),
    seguidos_fora, fonte}]. `seguidos_fora` conta os meses seguidos fora do intervalo terminando
    no mês, só a partir de jan/2025 (meta contínua); antes de 2025 vale None.
    """
    fim = fim or _hoje()
    ipca = _sgs(IPCA_12M_SGS, inicio, fim)
    metas = {m[:4]: v for m, v in _sgs(META_SGS, inicio[:4] + "01", fim[:4] + "12")}
    saida, seguidos = [], 0
    for mes, v in ipca:
        ano = int(mes[:4])
        meta, tol = metas[mes[:4]], tolerancia(ano)
        piso, teto = meta - tol, meta + tol
        fora = "acima" if v > teto else "abaixo" if v < piso else None
        if ano >= 2025:
            seguidos = seguidos + 1 if fora else 0
        saida.append({"mes": mes, "ipca_12m": v, "meta": meta, "tolerancia": tol, "piso": piso,
                      "teto": teto, "fora": fora,
                      "seguidos_fora": seguidos if ano >= 2025 else None,
                      "fonte": "Banco Central, SGS, séries 13522 e 13521"})
    return saida


# ------------------------------------------------------------------ segmentos do IPCA (NT 57 do BCB)

SEGMENTOS = {  # chave: (código SGS, nome)
    "livres": (11428, "Livres"),
    "monitorados": (4449, "Monitorados"),
    "alimentacao_domicilio": (27864, "Alimentação no domicílio"),
    "servicos": (10844, "Serviços"),
    "industriais": (27863, "Bens industriais"),
    "servicos_subjacentes": (29683, "Serviços subjacentes"),
    "comercializaveis": (4447, "Comercializáveis"),
    "nao_comercializaveis": (4448, "Não comercializáveis"),
}


def segmentos_12m(inicio: str = "201001", fim: str | None = None) -> list[dict]:
    """Os oito segmentos do IPCA da NT 57 do BCB, em variação acumulada em 12 meses.

    Compõe em 12 meses as variações % mensais do SGS: prod(1 + v/100) - 1. Junta o IPCA cheio
    em 12 meses (série 13522) como referência.

    Parâmetros:
        inicio: primeiro mês AAAAMM com valor em 12 meses (as mensais começam 11 meses antes).
        fim: último mês AAAAMM (padrão: mês corrente).
    Devolve [{mes, livres, monitorados, alimentacao_domicilio, servicos, industriais,
    servicos_subjacentes, comercializaveis, nao_comercializaveis, ipca, fonte}].
    """
    fim = fim or _hoje()
    antes = _mes_antes(inicio, 11)
    series = {k: dict(compor_12m(list(_sgs(c, antes, fim)))) for k, (c, _) in SEGMENTOS.items()}
    series["ipca"] = dict(_sgs(IPCA_12M_SGS, inicio, fim))
    meses = sorted({m for s in series.values() for m in s if m >= inicio})
    codigos = ", ".join(str(c) for c, _ in SEGMENTOS.values())
    fonte = (f"Banco Central, SGS, séries {codigos} (12 meses: composição nossa); "
             "Banco Central, SGS, série 13522")
    return [{"mes": m, **{k: s.get(m) for k, s in series.items()}, "fonte": fonte} for m in meses]


# ------------------------------------------------------------------ difusão

DIFUSAO_SGS = 21379        # IPCA - Índice de difusão, %, mensal (nível, não se acumula)


def difusao(inicio: str = "200001", fim: str | None = None) -> list[dict]:
    """Difusão do IPCA (SGS 21379): % dos subitens com variação positiva no mês, sem pesos.

    É um nível: não se acumula em 12 meses. Acrescenta a média móvel de 12 meses (média
    aritmética, como na NT 57) e a média do mesmo mês nos dez anos anteriores.

    Devolve [{mes, difusao, media_12m, media_mesmo_mes_10a, fonte}]; as médias valem None
    enquanto não há meses suficientes.
    """
    fim = fim or _hoje()
    serie = dict(_sgs(DIFUSAO_SGS, inicio, fim))
    meses = sorted(serie)
    saida = []
    for i, m in enumerate(meses):
        janela = [serie[x] for x in meses[max(0, i - 11):i + 1]]
        anteriores = [serie.get(f"{int(m[:4]) - k}{m[4:]}") for k in range(1, 11)]
        saida.append({
            "mes": m, "difusao": serie[m],
            "media_12m": sum(janela) / 12 if len(janela) == 12 else None,
            "media_mesmo_mes_10a": (sum(anteriores) / 10 if None not in anteriores else None),
            "fonte": "Banco Central, SGS, série 21379",
        })
    return saida


def recalcular_difusao(mes: str | None = None) -> list[dict]:
    """Recalcula a difusão do mês com os subitens da tabela 7060 do SIDRA (variável 63) e compara
    com a série 21379 do SGS.

    Conta só os subitens pesquisados no mês (com variação publicada); difusão = positivos /
    pesquisados × 100.

    Devolve [{mes, subitens_pesquisados, positivos, zero, negativos, calculada, sgs, diferenca,
    fonte}].
    """
    mes = mes or ultimo_mes_7060()
    subs = [r for r in ipca_estrutura(mes, 1) if r["nivel"] == "subitem" and r["variacao"] is not None]
    pos = sum(r["variacao"] > 0 for r in subs)
    zero = sum(r["variacao"] == 0 for r in subs)
    calc = pos / len(subs) * 100
    sgs = dict(_sgs(DIFUSAO_SGS, mes, mes)).get(mes)
    return [{"mes": mes, "subitens_pesquisados": len(subs), "positivos": pos, "zero": zero,
             "negativos": len(subs) - pos - zero, "calculada": calc, "sgs": sgs,
             "diferenca": None if sgs is None else calc - sgs,
             "fonte": "IBGE, SIDRA, tabela 7060 (variável 63); Banco Central, SGS, série 21379"}]


# ------------------------------------------------------------------ núcleos (NT 57, Tabela 11)

NUCLEOS = {  # chave: (código SGS novo, nome)
    "exfe": (28751, "EX-FE"), "ex0": (11427, "EX0"), "ex1": (16121, "EX1"),
    "ex2": (27838, "EX2"), "ex3": (27839, "EX3"), "dp": (16122, "DP"),
    "ma": (11426, "MA"), "ms": (4466, "MS"), "p55": (28750, "P55"),
}
NUCLEOS_RPM = ["ex0", "ex3", "ms", "dp", "p55"]  # os cinco acompanhados no RPM


def nucleos_12m(inicio: str = "201501", fim: str | None = None) -> list[dict]:
    """Os nove núcleos do IPCA compostos em 12 meses, com a média, o menor e o maior dos cinco do
    Relatório de Política Monetária (EX0, EX3, MS, DP, P55), o IPCA em 12 meses (13522) e a meta
    do ano (13521) com piso e teto.

    Devolve [{mes, exfe, ex0, ex1, ex2, ex3, dp, ma, ms, p55, media5, min5, max5, min9, max9, ipca,
    meta, piso, teto, fonte}].
    """
    fim = fim or _hoje()
    antes = _mes_antes(inicio, 11)
    series = {k: dict(compor_12m(list(_sgs(c, antes, fim)))) for k, (c, _) in NUCLEOS.items()}
    meta = {r["mes"]: r for r in ipca_meta(inicio, fim)}
    codigos = ", ".join(str(c) for c, _ in NUCLEOS.values())
    fonte = (f"Banco Central, SGS, séries {codigos} (12 meses: composição nossa); "
             "Banco Central, SGS, séries 13522 e 13521")
    saida = []
    for m in sorted(meta):
        if not all(m in s for s in series.values()):
            continue
        v = {k: series[k][m] for k in NUCLEOS}
        cinco = [v[k] for k in NUCLEOS_RPM]
        saida.append({"mes": m, **v, "media5": sum(cinco) / 5, "min5": min(cinco),
                      "max5": max(cinco), "min9": min(v.values()), "max9": max(v.values()),
                      "ipca": meta[m]["ipca_12m"], "meta": meta[m]["meta"],
                      "piso": meta[m]["piso"], "teto": meta[m]["teto"], "fonte": fonte})
    return saida


# ------------------------------------------------------------------ painel conjunto

def painel_inflacao(mes: str | None = None) -> list[dict]:
    """Leitura conjunta: as medidas de preços no mês e um ano antes, lado a lado.

    Junta o IPCA em 12 meses (13522) e a meta (13521), a média dos cinco núcleos do RPM
    (nucleos_12m), os segmentos da NT 57 (segmentos_12m), a média de 12 meses da difusão (21379)
    e o IGP-M em 12 meses (189 composto). Taxas em 12 meses, em %; difusão em % dos subitens.

    Devolve [{medida, grupo ("cheio", "tendência", "segmento", "dispersão", "atacado"), mes,
    atual, ano_antes, variacao (p.p.), fonte}].
    """
    mes = mes or ipca_meta("202401")[-1]["mes"]
    antes = _mes_antes(mes, 12)
    nuc = {r["mes"]: r for r in nucleos_12m(antes, mes)}
    seg = {r["mes"]: r for r in segmentos_12m(antes, mes)}
    dif = {r["mes"]: r for r in difusao(_mes_antes(antes, 12), mes)}
    igpm = {r["mes"]: r for r in coletar_sgs("igpm", _mes_antes(antes, 11), mes)}
    linhas = [("IPCA", "cheio", seg, "ipca", "Banco Central, SGS, série 13522"),
              ("Meta", "cheio", nuc, "meta", "Banco Central, SGS, série 13521"),
              ("Média dos cinco núcleos", "tendência", nuc, "media5", nuc[mes]["fonte"])]
    linhas += [(n, "segmento", seg, k, seg[mes]["fonte"]) for k, (_, n) in SEGMENTOS.items()]
    linhas += [("Difusão, média de 12 meses", "dispersão", dif, "media_12m", dif[mes]["fonte"]),
               ("IGP-M", "atacado", igpm, "doze_meses", igpm[mes]["fonte"])]
    return [{"medida": nome, "grupo": g, "mes": mes, "atual": d[mes][c], "ano_antes": d[antes][c],
             "variacao": d[mes][c] - d[antes][c], "fonte": f} for nome, g, d, c, f in linhas]
