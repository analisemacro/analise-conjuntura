"""Tools de política monetária: Selic meta, Selic efetiva e reuniões do Copom.

SGS do Banco Central: 432 (meta Selic definida pelo Copom, % a.a., diária), 11 (Selic efetiva,
% a.d., diária) e 1178 (Selic anualizada base 252, % a.a., diária). Reuniões do Copom: API do site
do BCB, rota /api/servico/sitebcb/copom/atas. Códigos e rotas em anexos/anexo-fontes-pm.md.

Todas as funções devolvem listas de dicionários com o campo "fonte"; datas no formato AAAA-MM-DD.
"""

from __future__ import annotations

from datetime import date
from functools import lru_cache

import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import rede, sgs  # noqa: E402

SELIC_META, SELIC_DIA, SELIC_ANO = 432, 11, 1178
ROTA_COPOM = "https://www.bcb.gov.br/api/servico/sitebcb/copom/atas"
TENTATIVAS = 5
DIAS_UTEIS = 252


def _get(url, params=None):
    return rede.json_(url, params)


def _iso(d: str) -> str:
    dia, mes, ano = d.split("/")
    return f"{ano}-{mes}-{dia}"


def _sgs(codigo, inicio, fim):
    return tuple(sorted(sgs.serie_diaria(codigo, inicio, fim).items()))


def anualizar(taxa_dia: float, dias: int = DIAS_UTEIS) -> float:
    """% ao dia útil -> % ao ano: [(1 + d/100)^252 - 1] × 100."""
    return ((1 + taxa_dia / 100) ** dias - 1) * 100


def selic(inicio: str = "2000-01-01", fim: str | None = None) -> list[dict]:
    """Selic meta (432) e efetiva (11 anualizada por 252 dias úteis) em cada dia útil.

    A meta do SGS vai até a véspera da próxima reunião, inclusive datas futuras; a série é
    cortada em `fim` (padrão: hoje) e cada meta é atribuída aos dias com Selic efetiva.

    Devolve [{data, meta, efetiva_dia, efetiva, efetiva_1178, dif_1178, diferenca, fonte}]:
    efetiva e meta em % a.a.; dif_1178 = efetiva anualizada nossa − série 1178; diferenca =
    efetiva − meta, em p.p.
    """
    fim = fim or date.today().isoformat()
    meta = dict(_sgs(SELIC_META, inicio, fim))
    dia = _sgs(SELIC_DIA, inicio, fim)
    ano = dict(_sgs(SELIC_ANO, inicio, fim))
    saida = []
    for d, v in dia:
        if d not in meta:
            continue
        ef = anualizar(v)
        saida.append({"data": d, "meta": meta[d], "efetiva_dia": v, "efetiva": ef,
                      "efetiva_1178": ano.get(d),
                      "dif_1178": None if d not in ano else ef - ano[d],
                      "diferenca": ef - meta[d],
                      "fonte": "Banco Central, SGS, séries 432, 11 e 1178"})
    return saida


def reunioes_copom(inicio: str = "2000-01-01", fim: str | None = None) -> list[dict]:
    """Reuniões do Copom pela API do site do BCB (atas), com a data de referência (o último dia
    da reunião) entre `inicio` e `fim`.

    Devolve [{reuniao, data, publicacao_ata, titulo, fonte}] em ordem cronológica.
    """
    fim = fim or date.today().isoformat()
    dados = _get(ROTA_COPOM, {"quantidade": 400})["conteudo"]
    return sorted(({"reuniao": d["nroReuniao"], "data": d["dataReferencia"][:10],
                    "publicacao_ata": d["dataPublicacao"][:10], "titulo": d["titulo"],
                    "fonte": "Banco Central, site, API das atas do Copom"}
                   for d in dados if inicio <= d["dataReferencia"][:10] <= fim),
                  key=lambda r: r["data"])


def maior_diferenca(inicio: str = "2006-01-01", fim: str | None = None) -> list[dict]:
    """Os dias com a maior diferença, em módulo, entre a Selic efetiva anualizada e a meta, mais
    um resumo da diferença no período.

    Devolve [{tipo ("maior_positiva", "maior_negativa", "resumo"), data, meta, efetiva,
    diferenca, media, mediana, dias, fonte}].
    """
    regs = selic(inicio, fim)
    difs = sorted(r["diferenca"] for r in regs)
    pos, neg = max(regs, key=lambda r: r["diferenca"]), min(regs, key=lambda r: r["diferenca"])
    fonte = regs[0]["fonte"]
    saida = [{"tipo": t, "data": r["data"], "meta": r["meta"], "efetiva": r["efetiva"],
              "diferenca": r["diferenca"], "fonte": fonte}
             for t, r in (("maior_positiva", pos), ("maior_negativa", neg))]
    saida.append({"tipo": "resumo", "data": f"{regs[0]['data']} a {regs[-1]['data']}",
                  "media": sum(difs) / len(difs), "mediana": difs[len(difs) // 2],
                  "dias": len(difs), "fonte": fonte})
    return saida


# ------------------------------------------------------------------ juro real (Focus + SGS)

OLINDA = "https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/"
SELIC_MES, IPCA_12M = 4390, 13522
LAMBDA_HP = 14400
N_REUNIOES = 8


def _olinda(recurso: str, filtro: str, campos: str) -> list[dict]:
    """Consulta OData do Olinda montando a URL à mão (o servidor não aceita '$' codificado),
    paginando de 50 mil em 50 mil registros."""
    from urllib.parse import quote
    saida, pulo = [], 0
    while True:
        url = (f"{OLINDA}{recurso}?$format=json&$top=50000&$skip={pulo}"
               f"&$select={campos}&$filter={quote(filtro, safe='')}")
        lote = _get(url)["value"]
        saida += lote
        if len(lote) < 50000:
            return saida
        pulo += 50000


@lru_cache(maxsize=None)
def _focus_selic_ano(ano: int) -> tuple:
    regs = _olinda("ExpectativasMercadoSelic",
                   f"Data ge '{ano}-01-01' and Data le '{ano}-12-31' and baseCalculo eq 0",
                   "Data,Reuniao,Mediana")
    return tuple((r["Data"], r["Reuniao"], r["Mediana"]) for r in regs)


@lru_cache(maxsize=None)
def _focus_ipca12_ano(ano: int) -> tuple:
    regs = _olinda("ExpectativasMercadoInflacao12Meses",
                   f"Indicador eq 'IPCA' and Suavizada eq 'S' and baseCalculo eq 0 and "
                   f"Data ge '{ano}-01-01' and Data le '{ano}-12-31'", "Data,Mediana")
    return tuple((r["Data"], r["Mediana"]) for r in regs)


def _datas_reunioes() -> dict:
    """{(ano, n): data} a partir das atas: a n-ésima reunião de cada ano, em ordem de data."""
    por_ano: dict = {}
    for r in reunioes_copom("1998-01-01"):
        por_ano.setdefault(int(r["data"][:4]), []).append(r["data"])
    return {(a, i + 1): d for a, ds in por_ano.items() for i, d in enumerate(sorted(ds))}


def fisher(nominal: float, inflacao: float) -> float:
    """Juro real pela equação de Fisher: [(1 + i)/(1 + π) − 1] × 100, taxas em %."""
    return ((1 + nominal / 100) / (1 + inflacao / 100) - 1) * 100


def juro_real_exante_diario(inicio: str = "2006-01-01", fim: str | None = None) -> list[dict]:
    """Juro real ex-ante em cada dia de pesquisa do Focus.

    Selic esperada = média das medianas das oito próximas reuniões do Copom (as reuniões
    'Rn/AAAA' ainda não realizadas na data da pesquisa; a data de cada reunião vem das atas, e
    reunião sem ata é futura). IPCA esperado = mediana do IPCA 12 meses à frente, suavizada.
    Juro real = Fisher(Selic esperada, IPCA esperado). baseCalculo = 0 nas duas.

    Devolve [{data, selic_esperada, reunioes (lista), ipca_esperado, juro_real, fonte}].
    """
    fim = fim or date.today().isoformat()
    datas = _datas_reunioes()
    saida = []
    for ano in range(int(inicio[:4]), int(fim[:4]) + 1):
        ipca = dict(_focus_ipca12_ano(ano))
        por_dia: dict = {}
        for d, reuniao, med in _focus_selic_ano(ano):
            n, a = reuniao[1:].split("/")
            por_dia.setdefault(d, []).append(((int(a), int(n)), med))
        for d in sorted(por_dia):
            if not (inicio <= d <= fim) or d not in ipca:
                continue
            futuras = sorted(x for x in por_dia[d] if datas.get(x[0], "9999") > d)[:N_REUNIOES]
            if len(futuras) < N_REUNIOES:
                continue
            s = sum(m for _, m in futuras) / N_REUNIOES
            saida.append({"data": d, "selic_esperada": s,
                          "reunioes": [f"R{n}/{a}" for (a, n), _ in futuras],
                          "ipca_esperado": ipca[d], "juro_real": fisher(s, ipca[d]),
                          "fonte": "Banco Central, Focus (Olinda): ExpectativasMercadoSelic e "
                                   "ExpectativasMercadoInflacao12Meses"})
    return saida


def _mes_anterior(m: str) -> str:
    a, mm = int(m[:4]), int(m[4:]) - 1
    return f"{a - 1}12" if mm == 0 else f"{a}{mm:02d}"


def juro_real(inicio: str = "200601", fim: str | None = None) -> list[dict]:
    """Juro real ex-ante (média mensal dos dias de pesquisa), ex-post e tendência HP, só com
    meses completos.

    Ex-ante: média, no mês, do juro real diário de juro_real_exante_diario.
    Ex-post: Selic acumulada no mês (SGS 4390, % a.m.) composta em 12 meses, descontada pelo IPCA
    de 12 meses (SGS 13522) pela equação de Fisher.
    Tendência: filtro HP com λ = 14.400 sobre o ex-ante mensal (estimativa simples do neutro).

    Devolve [{mes, exante, selic_esperada, ipca_esperado, dias, expost, selic_12m, ipca_12m,
    hp, hiato (exante − hp), fonte}].
    """
    from statsmodels.tsa.filters.hp_filter import hpfilter
    ultimo_completo = _mes_anterior(date.today().strftime("%Y%m"))
    fim = min(fim or ultimo_completo, ultimo_completo)
    diario = juro_real_exante_diario(f"{inicio[:4]}-{inicio[4:]}-01")
    meses: dict = {}
    for r in diario:
        m = r["data"][:4] + r["data"][5:7]
        if inicio <= m <= fim:
            meses.setdefault(m, []).append(r)
    ini_sgs = f"{int(inicio[:4]) - 1}-{inicio[4:]}-01"
    selic_m = {d[:4] + d[5:7]: v for d, v in _sgs(SELIC_MES, ini_sgs, date.today().isoformat())}
    ipca12 = {d[:4] + d[5:7]: v for d, v in _sgs(IPCA_12M, ini_sgs, date.today().isoformat())}
    saida = []
    for m in sorted(meses):
        rs = meses[m]
        janela, x = [], m
        for _ in range(12):
            janela.append(selic_m.get(x))
            x = _mes_anterior(x)
        s12 = None
        if None not in janela:
            f = 1.0
            for v in janela:
                f *= 1 + v / 100
            s12 = (f - 1) * 100
        saida.append({"mes": m, "exante": sum(r["juro_real"] for r in rs) / len(rs),
                      "selic_esperada": sum(r["selic_esperada"] for r in rs) / len(rs),
                      "ipca_esperado": sum(r["ipca_esperado"] for r in rs) / len(rs),
                      "dias": len(rs), "selic_12m": s12, "ipca_12m": ipca12.get(m),
                      "expost": (fisher(s12, ipca12[m]) if s12 is not None and m in ipca12
                                 else None),
                      "fonte": "Banco Central, Focus (Olinda); Banco Central, SGS, séries 4390 e 13522"})
    _, tendencia = hpfilter([r["exante"] for r in saida], lamb=LAMBDA_HP)
    for r, h in zip(saida, tendencia):
        r["hp"] = float(h)
        r["hiato"] = r["exante"] - r["hp"]
    return saida


# ------------------------------------------------------------------ comunicado do Copom

ROTA_COMUNICADOS = "https://www.bcb.gov.br/api/servico/sitebcb/copom/comunicados"
ROTA_COMUNICADO = "https://www.bcb.gov.br/api/servico/sitebcb/copom/comunicados_detalhes"


def normalizar(texto: str) -> str:
    """Tira as tags HTML sem inserir quebra (uma palavra em <em> continua inteira), desfaz as
    entidades, remove caracteres de largura zero e junta os espaços em um só."""
    import html as _html
    import re as _re
    t = _html.unescape(_re.sub(r"<[^>]+>", "", texto))
    t = t.replace("​", "").replace("\xa0", " ")
    return _re.sub(r"\s+", " ", t).strip()


def comunicado(nro_reuniao: int | None = None) -> list[dict]:
    """Comunicado do Copom pela API do site do BCB.

    Sem `nro_reuniao`, usa a última reunião (rota copom/comunicados?quantidade=1). O texto vem do
    campo textoComunicado (HTML) da rota copom/comunicados_detalhes?nro_reuniao=N.

    Devolve [{reuniao, data, titulo, html, texto (normalizado), fonte}].
    """
    if nro_reuniao is None:
        nro_reuniao = _get(ROTA_COMUNICADOS, {"quantidade": 1})["conteudo"][0]["nro_reuniao"]
    c = _get(ROTA_COMUNICADO, {"nro_reuniao": nro_reuniao})["conteudo"][0]
    return [{"reuniao": c["nro_reuniao"], "data": c["dataReferencia"][:10], "titulo": c["titulo"],
             "html": c["textoComunicado"], "texto": normalizar(c["textoComunicado"]),
             "fonte": f"Banco Central, site, comunicado da {c['nro_reuniao']}ª reunião do Copom"}]


def conferir_citacoes(texto: str, citacoes: list[dict]) -> list[dict]:
    """Confere se cada trecho citado existe, literalmente, no texto do comunicado.

    A comparação usa os dois lados normalizados (normalizar): só espaços e tags são ignorados;
    letras, acentos e pontuação têm de ser idênticos.

    Devolve as citações com o campo `existe` (True/False) e a posição no texto.
    """
    alvo = normalizar(texto)
    return [{**c, "existe": normalizar(c["trecho"]) in alvo,
             "posicao": alvo.find(normalizar(c["trecho"]))} for c in citacoes]


# ------------------------------------------------------------------ comparação de comunicados

LIMIAR_PAR = 0.4   # semelhança mínima (0 a 1) para considerar dois parágrafos o mesmo
CONTEXTO = 4       # palavras inalteradas mantidas em volta de cada mudança


def paragrafos(html_texto: str) -> list[str]:
    """Parágrafos de texto do comunicado: divide o HTML em </p>, <br>, </tr> e </h*>, normaliza e
    descarta a Tabela 1 (do título 'Tabela 1' até antes da nota 'No cenário de referência'),
    cujas células não formam texto."""
    import re as _re
    partes = [normalizar(x) for x in _re.split(r"</p>|<br\s*/?>|</tr>|</h\d>", html_texto,
                                               flags=_re.I)]
    partes = [x for x in partes if x]
    saida, na_tabela = [], False
    for x in partes:
        if x.startswith("Tabela 1"):
            na_tabela = True
            continue
        if na_tabela and x.startswith("No cenário de referência"):
            na_tabela = False
        if not na_tabela:
            saida.append(x)
    return saida


def _semelhanca(a: str, b: str) -> float:
    from difflib import SequenceMatcher
    return SequenceMatcher(None, a.split(), b.split(), autojunk=False).ratio()


def _trechos_alterados(antes: str, depois: str) -> list[tuple[str, str]]:
    """Diferença palavra a palavra; mudanças separadas por até 2*CONTEXTO palavras iguais viram um
    só trecho, com CONTEXTO palavras de cada lado. Devolve [(trecho anterior, trecho novo)]."""
    from difflib import SequenceMatcher
    a, b = antes.split(), depois.split()
    ops = [o for o in SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if o[0] != "equal"]
    blocos = []
    for o in ops:
        if blocos and o[1] - blocos[-1][2] <= 2 * CONTEXTO:
            blocos[-1] = (blocos[-1][0], blocos[-1][1], o[2], blocos[-1][3], o[4])
        else:
            blocos.append((None, o[1], o[2], o[3], o[4]))
    saida = []
    for _, i1, i2, j1, j2 in blocos:
        ia, ib = max(0, i1 - CONTEXTO), min(len(a), i2 + CONTEXTO)
        ja, jb = max(0, j1 - CONTEXTO), min(len(b), j2 + CONTEXTO)
        saida.append((" ".join(a[ia:ib]), " ".join(b[ja:jb])))
    return saida


def comparar_comunicados(nova: int | None = None, anterior: int | None = None) -> list[dict]:
    """Compara o comunicado de duas reuniões parágrafo a parágrafo.

    Pareamento: cada parágrafo novo é ligado ao parágrafo anterior mais parecido (razão de
    semelhança do difflib sobre as palavras); abaixo de LIMIAR_PAR, o parágrafo é tratado como
    novo. Parágrafos anteriores que não foram escolhidos por nenhum novo saíram. Dentro de cada
    par, lista só os trechos que mudaram.

    Devolve [{tipo ("alterado", "igual", "entrou", "saiu"), ordem_nova, ordem_anterior,
    semelhanca, anterior, novo, trechos [(antes, depois)], reunioes, fonte}].
    """
    cn = comunicado(nova)[0]
    ca = comunicado(anterior if anterior is not None else cn["reuniao"] - 1)[0]
    pn, pa = paragrafos(cn["html"]), paragrafos(ca["html"])
    fonte = (f"Banco Central, site, comunicados da {ca['reuniao']}ª e da {cn['reuniao']}ª "
             "reuniões do Copom")
    usados, saida = set(), []
    for i, x in enumerate(pn):
        notas = [(_semelhanca(y, x), k) for k, y in enumerate(pa)]
        s, k = max(notas)
        base = {"ordem_nova": i + 1, "semelhanca": s, "novo": x,
                "reunioes": (ca["reuniao"], cn["reuniao"]), "fonte": fonte}
        if s < LIMIAR_PAR:
            saida.append({**base, "tipo": "entrou", "ordem_anterior": None, "anterior": None,
                          "trechos": []})
            continue
        usados.add(k)
        trechos = _trechos_alterados(pa[k], x)
        saida.append({**base, "tipo": "alterado" if trechos else "igual", "ordem_anterior": k + 1,
                      "anterior": pa[k], "trechos": trechos})
    for k, y in enumerate(pa):
        if k not in usados:
            saida.append({"tipo": "saiu", "ordem_nova": None, "ordem_anterior": k + 1,
                          "semelhanca": max(_semelhanca(y, x) for x in pn), "anterior": y,
                          "novo": None, "trechos": [], "reunioes": (ca["reuniao"], cn["reuniao"]),
                          "fonte": fonte})
    return saida


# ------------------------------------------------------------------ atas do Copom

ROTA_ATA = "https://www.bcb.gov.br/api/servico/sitebcb/copom/atas_detalhes"


def ata(nro_reuniao: int) -> list[dict]:
    """Parágrafos numerados da ata (campo textoAta da rota copom/atas_detalhes).

    Cada parágrafo vem de <p class="paragrafo">N. texto</p>; o texto é normalizado (normalizar).
    O título da seção em que o parágrafo está acompanha o registro.

    Devolve [{reuniao, data, numero, secao, texto, fonte}].
    """
    import re as _re
    c = _get(ROTA_ATA, {"nro_reuniao": nro_reuniao})["conteudo"][0]
    html = c["textoAta"]
    saida, secao = [], None
    for m in _re.finditer(r'<h3[^>]*>(.*?)</h3>|<p class="paragrafo">(.*?)</p>', html, _re.S):
        if m.group(1) is not None:
            secao = _re.sub(r"\s*\d+$", "", normalizar(_re.sub(r"<sup>.*?</sup>", "", m.group(1))))
            continue
        t = normalizar(m.group(2))
        n = _re.match(r"(\d+)\.\s*(.*)", t, _re.S)
        if n:
            saida.append({"reuniao": c["nroReuniao"], "data": c["dataReferencia"][:10],
                          "numero": int(n.group(1)), "secao": secao, "texto": n.group(2),
                          "fonte": f"Banco Central, site, ata da {c['nroReuniao']}ª reunião do Copom"})
    return saida
