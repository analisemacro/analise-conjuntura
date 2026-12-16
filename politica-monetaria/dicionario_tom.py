"""Índice de tom das atas do Copom por dicionário, nas atas em inglês (determinístico).

Método no espírito de Apel, Blix Grimaldi e Hull (2022): o tom vem de pares formados por um
TERMO econômico e um MODIFICADOR de direção na mesma frase. As listas abaixo são nossas (não são
as do artigo), fixas e versionadas aqui; o mesmo texto dá sempre o mesmo índice.

Por que inglês: os dicionários de referência para bancos centrais (Apel e Grimaldi; Loughran e
McDonald) foram escritos em inglês. O BCB publica as atas em inglês com a mesma numeração de
parágrafos da versão em português, o que permite comparar parágrafo a parágrafo com a
classificação manual (tom_atas.json) sem traduzir o dicionário.

Regras:
  - texto em minúsculas, frases separadas por ". ", "; " e ": ";
  - um modificador conta para o termo mais próximo a até JANELA palavras, na mesma frase, e
    cada modificador conta uma vez;
  - sinal = sinal do grupo do termo × sinal do modificador (+1 hawkish, −1 dovish);
  - negação ("not", "no", "nor", "without") até 3 palavras antes do modificador inverte o sinal;
  - parágrafo: H (pares hawkish) e D (dovish); rótulo = sinal de H − D;
  - ata: saldo = soma dos rótulos (mesma escala da classificação manual) e índice
    (H − D)/(H + D), de −1 a +1.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import minutes_tools as m

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
VERSAO = "dicionario-tom-v3 (27/11/2026)"
JANELA = 4

GRUPOS = {  # grupo: (sinal, termos)
    "precos": (+1, {"inflation", "inflationary", "price", "prices", "cost", "costs", "wage",
                    "wages", "expectations", "ipca"}),
    "atividade": (+1, {"activity", "growth", "demand", "economy", "gdp", "consumption", "credit",
                       "employment", "labor"}),
    "desemprego": (-1, {"unemployment"}),
    "riscos": (+1, {"risk", "risks", "asymmetry"}),
    "juros": (+1, {"rate", "rates", "selic", "restriction"}),
}
# modificadores por radical (a palavra começa com o radical)
HAWKISH = ("increas", "rise", "rising", "rose", "risen", "higher", "high", "elevat", "accelerat",
           "upward", "upside", "pressur", "persist", "strong", "robust", "resilien", "tight",
           "heat", "overheat", "de-anchor", "deanchor", "unanchor", "deteriorat", "above",
           "hike", "rais")
DOVISH = ("decreas", "declin", "fall", "fell", "lower", "low", "decelerat", "downward",
          "downside", "moderat", "eas", "slow", "weak", "reduc", "cool", "benign", "disinflat",
          "below", "soft", "contain", "cut", "flexibiliz")
# no grupo de juros só contam ações sobre a taxa (não o nível "restritivo" de manutenção)
JUROS_MOD = {"hike", "rais", "increas", "tight", "cut", "reduc", "lower", "eas", "flexibiliz"}
NEGACAO = {"not", "no", "nor", "without"}
# exclusões: expressões que contêm termo+modificador mas não indicam direção
EXCLUIR = ("interest rate path", "exchange rate", "upside and to the downside",
           "upside and downside", "unemployment rate remains at historically low",
           "middle east",                     # v2: "east" casava com o radical "eas"
           "cost of disinflation", "costs of disinflation",   # v2: custo não é preço aqui
           "earmarked credit")                # v2: crédito direcionado é tema fiscal
# v3: frases conceituais repetidas em toda ata, que não descrevem o cenário do momento
CONCEITUAIS = ("cost of disinflation", "neutral interest rate", "risk premium")
# v2: frases que enumeram riscos hipotéticos não são avaliação do cenário
ENUMERACAO = re.compile(r"^\s*(among|regarding) the (upside|downside) risks")


def _sinal_mod(palavra: str) -> int:
    # radicais mais longos primeiro, para "lower" não cair em "low" com outro sinal
    for r in sorted(HAWKISH + DOVISH, key=len, reverse=True):
        if palavra.startswith(r):
            return 1 if r in HAWKISH else -1
    return 0


def _radical(palavra: str) -> str:
    return next(r for r in sorted(HAWKISH + DOVISH, key=len, reverse=True) if palavra.startswith(r))


def pares(texto: str) -> list[dict]:
    """Pares termo–modificador encontrados no texto, com o sinal de cada um."""
    t = texto.lower()
    for e in EXCLUIR:
        t = t.replace(e, " ")
    saida = []
    for frase in re.split(r"\.\s|;\s|:\s", t):
        if (ENUMERACAO.match(frase) or re.match(r"^\s*(and\s+)?\(?(i|ii|iii|iv|v)\)", frase)
                or re.match(r"^\s*\d+\s+[a-z]", frase)            # v3: nota de rodapé do PDF
                or any(c in frase for c in CONCEITUAIS)):        # v3: frase conceitual fixa
            continue
        tok = re.findall(r"[a-z][a-z\-]*", frase)
        termos = [(i, g) for i, w in enumerate(tok) for g, (_, ws) in GRUPOS.items() if w in ws]
        if not termos:
            continue
        for j, w in enumerate(tok):
            s = _sinal_mod(w)
            if not s:
                continue
            perto = [(abs(i - j), i, g) for i, g in termos if 0 < abs(i - j) <= JANELA]
            if not perto:
                continue
            _, i, g = min(perto)
            if g == "juros" and _radical(w) not in JUROS_MOD:
                continue
            neg = any(x in NEGACAO for x in tok[max(0, j - 3):j])
            sinal = GRUPOS[g][0] * s * (-1 if neg else 1)
            saida.append({"termo": tok[i], "grupo": g, "modificador": w, "negacao": neg,
                          "sinal": sinal, "trecho": " ".join(tok[max(0, min(i, j) - 2):max(i, j) + 3])})
    return saida


def frases(texto: str) -> list[str]:
    """Frases do parágrafo (mesmo corte usado em pares), em minúsculas e sem espaços extras."""
    return [re.sub(r"\s+", " ", f).strip() for f in re.split(r"\.\s", texto.lower()) if f.strip()]


def tom_ata(reuniao: int, so_novo: bool = False) -> dict:
    """Tom de uma ata em inglês: pares por parágrafo, rótulo, saldo e índice.

    so_novo=True pontua só as frases que não aparecem, idênticas, na ata anterior (o texto
    repetido de reunião em reunião fica fora).
    """
    anteriores = set()
    if so_novo:
        anteriores = {f for x in m.paragrafos_minutes(reuniao - 1) for f in frases(x["texto"])}
    regs = []
    for x in m.paragrafos_minutes(reuniao):
        if x["texto"].startswith("The following members"):
            continue                                   # votação fica fora, como no manual
        decisao = x["texto"].startswith("Copom decided")   # v3: decisão não é tom
        texto = ". ".join(f for f in frases(x["texto"]) if f not in anteriores)
        ps = [] if decisao else pares(texto)
        h, d = sum(q["sinal"] > 0 for q in ps), sum(q["sinal"] < 0 for q in ps)
        regs.append({"paragrafo": x["numero"], "H": h, "D": d,
                     "rotulo": (h > d) - (h < d), "pares": ps})
    H, D = sum(r["H"] for r in regs), sum(r["D"] for r in regs)
    return {"reuniao": reuniao, "H": H, "D": D, "indice": (H - D) / (H + D) if H + D else 0.0,
            "saldo": sum(r["rotulo"] for r in regs), "versao": VERSAO,
            "fonte": f"Banco Central, Copom minutes {reuniao} (PDF); dicionário {VERSAO}",
            "paragrafos": regs}


def kappa(a: list[int], b: list[int]) -> float:
    """Kappa de Cohen entre duas listas de rótulos (−1, 0, +1)."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in (-1, 0, 1))
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


if __name__ == "__main__":
    manual = {(x["reuniao"], q["paragrafo"]): q["rotulo"]
              for x in json.loads((RAIZ / "tom_atas.json").read_text(encoding="utf-8"))
              for q in x["paragrafos"]}
    manual_saldo = {x["reuniao"]: x["saldo"]
                    for x in json.loads((RAIZ / "tom_atas.json").read_text(encoding="utf-8"))}
    atas = [tom_ata(n) for n in range(275, 283)]
    novos = {n: tom_ata(n, so_novo=True) for n in range(275, 283)}
    a, b = [], []
    for x in atas:
        for q in x["paragrafos"]:
            k = (x["reuniao"], q["paragrafo"])
            if k in manual:
                a.append(manual[k]); b.append(q["rotulo"])
        x["saldo_manual"] = manual_saldo[x["reuniao"]]
        nv = novos[x["reuniao"]]
        x["novo"] = {"H": nv["H"], "D": nv["D"], "indice": nv["indice"], "saldo": nv["saldo"],
                     "paragrafos": nv["paragrafos"]}
    comp = {"paragrafos_comparados": len(a),
            "concordancia": sum(x == y for x, y in zip(a, b)) / len(a), "kappa": kappa(a, b),
            "matriz": {f"manual {i:+d}": {f"dicionario {j:+d}": sum(x == i and y == j
                                                                     for x, y in zip(a, b))
                                          for j in (-1, 0, 1)} for i in (-1, 0, 1)}}
    (RAIZ / "tom_dicionario.json").write_text(
        json.dumps({"comparacao_com_manual": comp, "atas": atas}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    for x in atas:
        print(x["reuniao"], f"H {x['H']:3d} D {x['D']:3d} índice {x['indice']:+.2f} "
              f"saldo {x['saldo']:+d} manual {x['saldo_manual']:+d} | só texto novo: "
              f"H {x['novo']['H']:2d} D {x['novo']['D']:2d} índice {x['novo']['indice']:+.2f} "
              f"saldo {x['novo']['saldo']:+d}")
    print(json.dumps(comp, ensure_ascii=False))
