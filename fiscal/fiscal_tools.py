"""Tools para analisar as contas públicas pelo SICONFI (Tesouro Nacional).

Primeira etapa: a despesa com pessoal do Poder Executivo dos 26 estados e do DF contra os
limites da LRF, pelo anexo 1 do Relatório de Gestão Fiscal (rota /rgf). Rota, linhas,
colunas e artigos no Anexo A (anexos/anexo-fontes-fiscais.md). O desenho é o das aulas anteriores:
registros em lista de dicionários, sem DataFrame, e o campo "fonte" em cada registro.
"""

import time
import urllib.parse
import urllib.request
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, rede, sgs  # noqa: E402

URL_RGF = "https://apidatalake.tesouro.gov.br/ords/siconfi/tt/rgf"

# Código IBGE -> sigla da UF (os 26 estados e o DF)
UFS = {
    11: "RO", 12: "AC", 13: "AM", 14: "RR", 15: "PA", 16: "AP", 17: "TO",
    21: "MA", 22: "PI", 23: "CE", 24: "RN", 25: "PB", 26: "PE", 27: "AL", 28: "SE", 29: "BA",
    31: "MG", 32: "ES", 33: "RJ", 35: "SP", 41: "PR", 42: "SC", 43: "RS",
    50: "MS", 51: "MT", 52: "GO", 53: "DF",
}
DTP = "DespesaComPessoalTotal"
RCL = "ReceitaCorrenteLiquidaAjustada"
LIMITES = {
    "maximo": "LimiteMaximoDespesaComPessoalTotal",
    "prudencial": "LimitePrudencialDespesaComPessoalTotal",
    "alerta": "LimiteDeAlertaDespesaComPessoalTotal",
}
PERCENTUAL = "% sobre a RCL Ajustada"
VALOR = "Valor"
FONTE = "Tesouro Nacional, SICONFI, RGF Anexo 01, Poder Executivo"

_CACHE: dict[tuple, list[dict]] = {}


def _baixar(url, tentativas=5):
    return rede.json_(url, tentativas=tentativas)


def coletar_rgf(id_ente: int, ano: int, quadrimestre: int, anexo: str = "RGF-Anexo 01",
                poder: str = "E") -> list[dict]:
    """Baixa um anexo do Relatório de Gestão Fiscal de um estado (rota /rgf do SICONFI).

    A API traz um ente por chamada; a resposta fica guardada na sessão.

    Parâmetros:
        id_ente: código IBGE da UF, dois dígitos (35 = SP, 53 = DF).
        ano: exercício (an_exercicio).
        quadrimestre: 1 (jan-abr), 2 (mai-ago) ou 3 (set-dez) (nr_periodo).
        anexo: no_anexo (padrão: "RGF-Anexo 01", despesa com pessoal).
        poder: co_poder (padrão: "E", Executivo).

    Retorna:
        Lista de registros {"ano", "quadrimestre", "uf", "id_ente", "cod_conta", "conta",
        "coluna", "valor", "fonte"}; lista vazia se o ente não publicou.
    """
    chave = (id_ente, ano, quadrimestre, anexo, poder)
    if chave not in _CACHE:
        parametros = {"an_exercicio": ano, "in_periodicidade": "Q", "nr_periodo": quadrimestre,
                      "co_tipo_demonstrativo": "RGF", "no_anexo": anexo, "co_esfera": "E",
                      "co_poder": poder, "id_ente": id_ente}
        itens, offset = [], 0
        while True:
            url = f"{URL_RGF}?{urllib.parse.urlencode({**parametros, 'offset': offset})}"
            pagina = _baixar(url)
            itens += pagina.get("items", [])
            if not pagina.get("hasMore"):
                break
            offset += len(pagina["items"])
        _CACHE[chave] = [{
            "ano": ano, "quadrimestre": quadrimestre, "uf": UFS.get(id_ente, str(id_ente)),
            "id_ente": id_ente, "cod_conta": i["cod_conta"], "conta": i["conta"],
            "coluna": i["coluna"], "valor": i["valor"], "fonte": FONTE,
        } for i in itens]
    return _CACHE[chave]


def ultimo_quadrimestre_comum(ano: int | None = None, voltar: int = 6) -> tuple[int, int]:
    """O último quadrimestre em que os 27 entes publicaram o anexo 1 do Executivo.

    Procura do quadrimestre corrente para trás, até `voltar` quadrimestres; nunca fixa a data.

    Parâmetros:
        ano: ano de partida (padrão: o ano corrente).
        voltar: quantos quadrimestres testar.

    Retorna:
        (ano, quadrimestre).
    """
    ano = ano or int(time.strftime("%Y"))
    q = (int(time.strftime("%m")) - 1) // 4 + 1 if ano == int(time.strftime("%Y")) else 3
    for _ in range(voltar):
        faltam = [uf for codigo, uf in UFS.items() if not _linha(coletar_rgf(codigo, ano, q), DTP, PERCENTUAL)]
        if not faltam:
            return ano, q
        q -= 1
        if q == 0:
            ano, q = ano - 1, 3
    raise RuntimeError("nenhum quadrimestre com os 27 entes nos últimos períodos testados")


def _linha(registros: list[dict], cod_conta: str, coluna: str) -> float | None:
    for r in registros:
        if r["cod_conta"] == cod_conta and r["coluna"] == coluna:
            return r["valor"]
    return None


def _faixa(dtp: float, alerta: float, prudencial: float, maximo: float) -> str:
    if dtp >= maximo:
        return "acima_maximo"
    if dtp >= prudencial:
        return "prudencial"
    if dtp >= alerta:
        return "alerta"
    return "abaixo_alerta"


def pessoal_estados(ano: int | None = None, quadrimestre: int | None = None) -> list[dict]:
    """A despesa total com pessoal do Executivo dos 27 entes contra os limites da LRF.

    - publicado: coluna "% sobre a RCL Ajustada" da linha DespesaComPessoalTotal;
    - recalculado: Valor de DespesaComPessoalTotal / Valor de ReceitaCorrenteLiquidaAjustada
      × 100; diferenca = recalculado − publicado, em p.p.;
    - limites: coluna "% sobre a RCL Ajustada" das linhas de limite máximo (art. 20, II, "c"),
      prudencial (art. 22, parágrafo único) e de alerta (art. 59, § 1º, II);
    - faixa: "abaixo_alerta", "alerta" (entre alerta e prudencial), "prudencial" (entre
      prudencial e máximo) ou "acima_maximo", pelo percentual publicado e pelos limites
      do próprio estado (BA, GO e PA, por exemplo, têm máximo de 48,6%);
    - limites_em_fracao: True quando o ente publicou os limites como fração (0,49) e eles
      foram multiplicados por 100.

    Parâmetros:
        ano, quadrimestre: o período; None nos dois para o último quadrimestre em que os 27
            publicaram.

    Retorna:
        Lista de registros {"ano", "quadrimestre", "uf", "id_ente", "dtp_valor",
        "rcl_ajustada", "publicado", "recalculado", "diferenca", "alerta", "prudencial",
        "maximo", "limites_em_fracao", "faixa", "fonte"}, do maior percentual para o menor.
    """
    if ano is None or quadrimestre is None:
        ano, quadrimestre = ultimo_quadrimestre_comum()
    registros = []
    for codigo, uf in UFS.items():
        rgf = coletar_rgf(codigo, ano, quadrimestre)
        dtp_valor, rcl = _linha(rgf, DTP, VALOR), _linha(rgf, RCL, VALOR)
        publicado = _linha(rgf, DTP, PERCENTUAL)
        lim = {k: _linha(rgf, v, PERCENTUAL) for k, v in LIMITES.items()}
        # alguns entes publicam os limites como fração (0,49 em vez de 49): passa para %
        fracao = all(v is not None and v < 1 for v in lim.values())
        if fracao:
            lim = {k: round(v * 100, 2) for k, v in lim.items()}
        recalculado = round(dtp_valor / rcl * 100, 2) if dtp_valor and rcl else None
        registros.append({
            "ano": ano, "quadrimestre": quadrimestre, "uf": uf, "id_ente": codigo,
            "dtp_valor": dtp_valor, "rcl_ajustada": rcl, "publicado": publicado,
            "recalculado": recalculado,
            "diferenca": None if recalculado is None or publicado is None else round(recalculado - publicado, 2),
            **lim, "limites_em_fracao": fracao, "faixa": _faixa(publicado, lim["alerta"], lim["prudencial"], lim["maximo"]),
            "fonte": f"{FONTE}, {quadrimestre}º quadrimestre de {ano}",
        })
    registros.sort(key=lambda r: -r["publicado"])
    return registros


# ================================================================ RTN: Governo Central

URL_CKAN = ("https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show"
            "?id=resultado-do-tesouro-nacional")
PIB_12M = 4382   # SGS: PIB acumulado nos últimos 12 meses, valores correntes, R$ milhões
LINHAS_RTN = {"receita_liquida": "3. RECEITA LÍQUIDA", "despesa_total": "4. DESPESA TOTAL"}


def url_rtn() -> str:
    """O endereço do .xlsx mensal do RTN, pelo package_show do CKAN do Tesouro Transparente.

    O nome do arquivo muda a cada divulgação (ex.: seriehistoricajul26.xlsx); nunca fixe o
    endereço no código.

    Retorna:
        A URL do recurso XLSX "Resultado do Tesouro Nacional - Série Histórica - Mensal".
    """
    pacote = _baixar(URL_CKAN)["result"]
    for r in pacote["resources"]:
        if (r.get("format") or "").upper() == "XLSX" and "Mensal" in r["name"]:
            return r["url"]
    raise RuntimeError("recurso XLSX mensal não encontrado no conjunto do RTN")


def coletar_rtn(linhas: dict[str, str] | None = None, aba: str = "1.1") -> list[dict]:
    """Lê linhas de uma aba do RTN (Resultado do Tesouro Nacional, série histórica mensal).

    A aba 1.1 traz o resultado primário do Governo Central em R$ milhões correntes, com um
    mês por coluna (a linha de cabeçalho tem as datas). A linha é achada pelo início do
    rótulo na primeira coluna, sem depender da posição.

    Parâmetros:
        linhas: {nome: início do rótulo}; padrão: receita líquida ("3. RECEITA LÍQUIDA") e
            despesa total ("4. DESPESA TOTAL").
        aba: nome da aba (padrão: "1.1").

    Retorna:
        Lista de registros {"mes": "AAAAMM", "linha", "valor", "arquivo", "fonte"}, em R$
        milhões correntes, ordenada por linha e mês.
    """
    import io
    import openpyxl
    linhas = linhas or LINHAS_RTN
    url = url_rtn()
    if ("rtn", url) not in _CACHE:
        with urllib.request.urlopen(url, timeout=300) as resposta:
            _CACHE[("rtn", url)] = resposta.read()
    livro = openpyxl.load_workbook(io.BytesIO(_CACHE[("rtn", url)]), read_only=True, data_only=True)
    tabela = list(livro[aba].iter_rows(values_only=True))
    cabecalho = next(r for r in tabela if r[0] and str(r[0]).strip().startswith("Discrimina"))
    meses = [(j, c.strftime("%Y%m")) for j, c in enumerate(cabecalho) if hasattr(c, "strftime")]
    arquivo = url.rsplit("/", 1)[-1]
    registros = []
    for nome, rotulo in linhas.items():
        linha = next((r for r in tabela if r[0] and str(r[0]).strip().startswith(rotulo)), None)
        if linha is None:
            raise ValueError(f"linha '{rotulo}' não encontrada na aba {aba}")
        for j, mes in meses:
            if isinstance(linha[j], (int, float)):
                registros.append({"mes": mes, "linha": nome, "valor": float(linha[j]),
                                  "arquivo": arquivo,
                                  "fonte": f"Tesouro Nacional, RTN, {arquivo}, aba {aba}"})
    return registros


def pib_12m() -> dict[str, float]:
    """PIB acumulado em 12 meses, valores correntes, R$ milhões (SGS 4382): {mes: valor}."""
    if ("sgs", PIB_12M) not in _CACHE:
        _CACHE[("sgs", PIB_12M)] = sgs.serie_mensal(PIB_12M, "198001")  # a série inteira
    return _CACHE[("sgs", PIB_12M)]


def receita_despesa_pib(inicio: str = "199712") -> list[dict]:
    """Receita líquida e despesa total do Governo Central em 12 meses, em % do PIB.

    Para cada mês t: soma de t-11 a t de cada linha da aba 1.1 do RTN (R$ milhões correntes)
    dividida pelo PIB acumulado em 12 meses do SGS (4382) do mesmo mês, × 100. O
    resultado = receita − despesa, em % do PIB, mostra o primário; a variação de cada linha
    mostra se ele mudou pela receita ou pela despesa.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 199712, o primeiro com 12 meses desde 1997).

    Retorna:
        Lista de registros {"mes", "receita_liquida", "despesa_total", "resultado",
        "receita_12m", "despesa_12m", "pib_12m", "fonte"}: as três primeiras em % do PIB,
        as somas em R$ milhões; só os meses com RTN e PIB.
    """
    rtn = coletar_rtn()
    serie = {n: {r["mes"]: r["valor"] for r in rtn if r["linha"] == n} for n in LINHAS_RTN}
    pib = pib_12m()
    fonte = f"{rtn[0]['fonte']}; Banco Central, SGS, série {PIB_12M}"

    def soma12(s, t):
        janela = [_mes_antes(t, k) for k in range(12)]
        return sum(s[m] for m in janela) if all(m in s for m in janela) else None

    registros = []
    for t in sorted(serie["receita_liquida"]):
        rec, des = soma12(serie["receita_liquida"], t), soma12(serie["despesa_total"], t)
        if t < inicio or rec is None or des is None or t not in pib:
            continue
        registros.append({"mes": t, "receita_liquida": round(rec / pib[t] * 100, 2),
                          "despesa_total": round(des / pib[t] * 100, 2),
                          "resultado": round((rec - des) / pib[t] * 100, 2),
                          "receita_12m": rec, "despesa_12m": des, "pib_12m": pib[t],
                          "fonte": fonte})
    return registros


_mes_antes = datas.deslocar_mes


# ================================================================ NFSP: setor público consolidado

# SGS, catálogo de dados abertos do Banco Central: NFSP sem desvalorização cambial (% PIB),
# fluxo acumulado em 12 meses, total, setor público consolidado
NFSP = {"primario": 5793, "juros": 5760, "nominal": 5727}


def nfsp_pib(inicio: str = "200201", fim: str | None = None) -> list[dict]:
    """Primário, juros nominais e resultado nominal do setor público consolidado, em % do PIB.

    Séries do SGS (NFSP sem desvalorização cambial, fluxo acumulado em 12 meses, % do PIB):
    5793 (resultado primário), 5760 (juros nominais) e 5727 (resultado nominal). Na NFSP,
    positivo é déficit. A tool inverte o sinal do primário e do nominal, para que superávit
    fique positivo; os juros ficam como vêm (positivo é despesa de juros). Assim:
    nominal = primário − juros, e "diferenca" confere a identidade (arredondamento do BC).
    A chamada da API usa sempre dataInicial e dataFinal.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (as séries começam em 200211).
        fim: último mês, AAAAMM; None para o mês corrente.

    Retorna:
        Lista de registros {"mes", "primario", "juros", "nominal", "diferenca", "fonte"}, em %
        do PIB: primario e nominal com superávit positivo, juros com despesa positiva,
        diferenca = nominal − (primario − juros), em p.p.
    """
    fim = fim or time.strftime("%Y%m")
    series = {}
    for nome, codigo in NFSP.items():
        series[nome] = sgs.serie_mensal(codigo, inicio, fim)
    meses = sorted(set.intersection(*(set(s) for s in series.values())))
    registros = []
    for m in meses:
        primario = -series["primario"][m]   # NFSP: positivo é déficit -> superávit positivo
        nominal = -series["nominal"][m]
        juros = series["juros"][m]
        registros.append({"mes": m, "primario": round(primario, 2), "juros": round(juros, 2),
                          "nominal": round(nominal, 2),
                          "diferenca": round(nominal - (primario - juros), 2),
                          "fonte": "Banco Central, SGS, séries 5727, 5760 e 5793"})
    return registros


# SGS: NFSP sem desvalorização cambial (% PIB), fluxo acumulado em 12 meses, resultado
# primário, total; o grupo é a última parte do nome no catálogo
PRIMARIO_GRUPOS = {
    "governo_central": 5783,      # "Governo Federal e Banco Central"
    "regionais": 5786,            # "Governos estaduais e municipais"
    "estatais": 5789,             # "Empresas estatais"
    "consolidado": 5793,          # "Setor público consolidado"
}


def primario_grupos(inicio: str = "200201", fim: str | None = None) -> list[dict]:
    """O resultado primário de cada grupo do setor público, em 12 meses e % do PIB.

    Séries do SGS (NFSP sem desvalorização cambial, % PIB, fluxo acumulado em 12 meses,
    resultado primário, total): 5783 Governo Federal e Banco Central (o Governo Central),
    5786 governos estaduais e municipais, 5789 empresas estatais e 5793 setor público
    consolidado. Na NFSP, positivo é déficit: a tool inverte o sinal de todas, para que
    superávit fique positivo. "diferenca" = soma dos três grupos − consolidado, em p.p.
    A chamada da API usa sempre dataInicial e dataFinal.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (as séries começam em 200211).
        fim: último mês, AAAAMM; None para o mês corrente.

    Retorna:
        Lista de registros {"mes", "governo_central", "regionais", "estatais",
        "consolidado", "soma", "diferenca", "fonte"}, em % do PIB, superávit positivo.
    """
    fim = fim or time.strftime("%Y%m")
    series = {}
    for nome, codigo in PRIMARIO_GRUPOS.items():
        series[nome] = {m: -v for m, v in sgs.serie_mensal(codigo, inicio, fim).items()}  # superávit positivo
    meses = sorted(set.intersection(*(set(s) for s in series.values())))
    registros = []
    for m in meses:
        v = {n: series[n][m] for n in PRIMARIO_GRUPOS}
        soma = v["governo_central"] + v["regionais"] + v["estatais"]
        registros.append({"mes": m, **{n: round(x, 2) for n, x in v.items()},
                          "soma": round(soma, 2), "diferenca": round(soma - v["consolidado"], 2),
                          "fonte": "Banco Central, SGS, séries 5783, 5786, 5789 e 5793"})
    return registros


# ================================================================ Dívida e primário que estabiliza

DIVIDA = {
    "dbgg": 13762,        # Dívida bruta do governo geral (% PIB) - metodologia a partir de 2008
    "dlsp": 4513,         # Dívida líquida do setor público (% PIB) - total - setor público consolidado
}
DLSP_REAIS = 4478         # Dívida líquida do setor público - saldos em R$ milhões - total - consolidado
JUROS_12M_PIB = 5760      # NFSP sem desvalorização cambial (% PIB), 12 meses, juros nominais, consolidado
PRIMARIO_12M_PIB = 5793   # idem, resultado primário (positivo = déficit)
IPCA_MENSAL = 433         # IPCA, variação % no mês


def _sgs(codigo, inicio, fim=None):
    """Série do SGS {mes: valor}, pela coleta comum (dataInicial e dataFinal)."""
    return sgs.serie_mensal(codigo, inicio, fim)


def divida_pib(inicio: str = "200612", fim: str | None = None) -> list[dict]:
    """A dívida bruta do governo geral e a dívida líquida do setor público, em % do PIB.

    - dbgg: dívida bruta do governo geral (SGS 13762), metodologia utilizada a partir de 2008;
      cobre o governo geral (Governo Federal, INSS, estados e municípios), sem o Banco
      Central e as estatais;
    - dlsp: dívida líquida do setor público consolidado (SGS 4513): governo geral, Banco
      Central e estatais (exceto Petrobras e Eletrobras), descontados os ativos.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 200612).
        fim: último mês, AAAAMM; None para o mês corrente.

    Retorna:
        Lista de registros {"mes", "dbgg", "dlsp", "fonte"}, em % do PIB, nos meses com as duas.
    """
    s = {n: _sgs(c, inicio, fim) for n, c in DIVIDA.items()}
    meses = sorted(set(s["dbgg"]) & set(s["dlsp"]))
    return [{"mes": m, "dbgg": s["dbgg"][m], "dlsp": s["dlsp"][m],
             "fonte": "Banco Central, SGS, séries 4513 e 13762"} for m in meses]


def primario_estabilizador(inicio: str = "200301", fim: str | None = None) -> list[dict]:
    """O primário que estabiliza a dívida líquida, s* = (r − g) / (1 + g) × d, mês a mês.

    - d: dívida líquida do setor público em % do PIB (SGS 4513), no mês;
    - r: juro real implícito. Juros nominais de 12 meses em R$ (SGS 5760, % do PIB, × PIB de
      12 meses, SGS 4382) divididos pela dívida líquida em R$ de 12 meses antes (SGS 4478),
      descontado o IPCA de 12 meses (composto da variação mensal, SGS 433):
      r = (1 + juros / dívida[t−12]) / (1 + IPCA 12m) − 1;
    - g: crescimento real do PIB acumulado em quatro trimestres (taxas_pib da pib_tools,
      SIDRA 1620), do trimestre que contém o mês; nos meses depois do último trimestre
      divulgado, vale o último trimestre;
    - efetivo: primário do setor público consolidado em 12 meses, % do PIB (SGS 5793, sinal
      invertido, superávit positivo).
    folga = efetivo − estabilizador: positiva quando o primário basta para a dívida cair.

    Parâmetros:
        inicio: primeiro mês, AAAAMM (padrão: 200301).
        fim: último mês, AAAAMM; None para o mês corrente.

    Retorna:
        Lista de registros {"mes", "d", "r", "g", "ipca_12m", "estabilizador", "efetivo",
        "folga", "fonte"}: d, estabilizador, efetivo e folga em % do PIB; r, g e ipca_12m
        em %.
    """
    import sys as _sys
    from pathlib import Path as _Path
    _sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / "atividade"))
    import pib_tools

    coleta = _mes_antes(inicio, 24)
    d = _sgs(DIVIDA["dlsp"], inicio, fim)
    dlsp_r = _sgs(DLSP_REAIS, coleta, fim)
    juros_pib = _sgs(JUROS_12M_PIB, coleta, fim)
    primario = _sgs(PRIMARIO_12M_PIB, coleta, fim)
    pib = pib_12m()
    ipca = _sgs(IPCA_MENSAL, coleta, fim)
    g4 = {t["trimestre"]: t["acumulada_4t"] for t in pib_tools.taxas_pib()
          if t["acumulada_4t"] is not None}
    ultimo_tri = max(g4)

    registros = []
    for m in sorted(d):
        janela = [_mes_antes(m, k) for k in range(12)]
        if m < inicio or not all(x in ipca for x in janela):
            continue
        base = dlsp_r.get(_mes_antes(m, 12))
        if base is None or m not in juros_pib or m not in pib or m not in primario:
            continue
        tri = f"{m[:4]}{(int(m[4:]) - 1) // 3 + 1:02d}"
        g = g4.get(tri, g4[ultimo_tri] if tri > ultimo_tri else None)
        if g is None:
            continue
        ipca12 = 1.0
        for x in janela:
            ipca12 *= 1 + ipca[x] / 100
        juros_reais = juros_pib[m] / 100 * pib[m]
        r = (1 + juros_reais / base) / ipca12 - 1
        estab = (r - g / 100) / (1 + g / 100) * d[m]
        efetivo = -primario[m]
        registros.append({"mes": m, "d": d[m], "r": round(r * 100, 2), "g": g,
                          "ipca_12m": round((ipca12 - 1) * 100, 2),
                          "estabilizador": round(estab, 2), "efetivo": efetivo,
                          "folga": round(efetivo - estab, 2),
                          "fonte": "Banco Central, SGS, séries 433, 4382, 4478, 4513, 5760 e 5793; "
                                   "IBGE, SIDRA, tabela 1620"})
    return registros
