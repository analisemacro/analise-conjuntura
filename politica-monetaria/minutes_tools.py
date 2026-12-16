"""Atas do Copom em inglês (Copom minutes): lista, download do PDF e parágrafos numerados.

Rota: https://www.bcb.gov.br/api/servico/sitebcb/copomminutes/ultimas?quantidade=2000&filtro=
(campo conteudo: Titulo, DataReferencia, Url do PDF). O texto vem do PDF, extraído com o pymupdf,
que é determinístico: o mesmo arquivo dá sempre o mesmo texto.
"""

from __future__ import annotations

import re
from pathlib import Path

import requests

import pm_tools as p

ROTA_MINUTES = "https://www.bcb.gov.br/api/servico/sitebcb/copomminutes/ultimas"
PASTA = Path(__file__).resolve().parent / "dados" / "minutes"


def lista_minutes() -> list[dict]:
    """Atas em inglês: [{reuniao, data, titulo, url_pdf, fonte}], da mais recente para a mais
    antiga. O número da reunião sai do título ("282nd Meeting ...", "42nd Copom minutes")."""
    saida = []
    for x in p._get(ROTA_MINUTES, {"quantidade": 2000, "filtro": ""})["conteudo"]:
        m = re.match(r"(\d+)", x["Titulo"])
        if m:
            saida.append({"reuniao": int(m.group(1)), "data": x["DataReferencia"][:10],
                          "titulo": x["Titulo"], "url_pdf": "https://www.bcb.gov.br" + x["Url"],
                          "fonte": "Banco Central, site, Copom minutes (inglês)"})
    return saida


def baixar_pdf(reuniao: int) -> Path:
    """Baixa o PDF da ata em inglês para dados/minutes/minutes-N.pdf (se ainda não existir)."""
    PASTA.mkdir(parents=True, exist_ok=True)
    destino = PASTA / f"minutes-{reuniao}.pdf"
    if not destino.exists():
        item = next(x for x in lista_minutes() if x["reuniao"] == reuniao)
        r = requests.get(item["url_pdf"], timeout=120, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        destino.write_bytes(r.content)
    return destino


_CABECALHO = re.compile(r"^(bcb\.gov\.br|Interno|\d+|\d+(st|nd|rd|th) Meeting|COPOM|"
                        r"(January|February|March|April|May|June|July|August|September|October|"
                        r"November|December) \d.*)$")


def paragrafos_minutes(reuniao: int) -> list[dict]:
    """Parágrafos numerados da ata em inglês.

    Tira as linhas de cabeçalho e rodapé das páginas (bcb.gov.br, Interno, número da página,
    "282nd Meeting", "COPOM", data), junta as linhas e corta o texto em cada "N. " no início de
    linha, de 1 em diante e em sequência. Títulos de seção ("A) ...") encerram o parágrafo.

    Devolve [{reuniao, numero, texto, fonte}].
    """
    import pymupdf
    doc = pymupdf.open(baixar_pdf(reuniao))
    linhas = [ln.strip() for pg in doc for ln in pg.get_text().splitlines()]
    linhas = [ln for ln in linhas if ln and not _CABECALHO.match(ln)]
    saida, atual, esperado = [], None, 1
    for ln in linhas:
        m = re.match(rf"^{esperado}\.\s+(.*)", ln)
        if m:
            if atual:
                saida.append(atual)
            atual = {"reuniao": reuniao, "numero": esperado, "partes": [m.group(1)]}
            esperado += 1
        elif atual and re.match(r"^[A-D]\)\s", ln):
            saida.append(atual)
            atual = None
        elif atual:
            atual["partes"].append(ln)
    if atual:
        saida.append(atual)
    for x in saida:
        texto = " ".join(x.pop("partes"))
        texto = re.sub(r"(\w)-\s+(\w)", r"\1-\2", texto)         # palavra com hífen quebrada na linha
        x["texto"] = re.sub(r"\s+", " ", texto.replace("’", "'")).strip()
        x["fonte"] = f"Banco Central, site, Copom minutes, {reuniao}ª reunião (PDF)"
    return saida
