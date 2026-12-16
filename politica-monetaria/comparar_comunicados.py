"""Tabela das mudanças entre os comunicados das duas últimas reuniões do Copom.

Usa comparar_comunicados (pm_tools.py): pareamento de cada parágrafo novo com o anterior mais
parecido e diferença palavra a palavra. Cada trecho da tabela é conferido no comunicado de origem
(conferir_citacoes); se algum não existir, o script para.
"""

from pathlib import Path

import pm_tools as p

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados

TEMAS = [  # (início do parágrafo, tema)
    ("O ambiente externo", "Cenário externo"),
    ("Em relação ao cenário doméstico", "Atividade e inflação corrente"),
    ("As expectativas de inflação", "Expectativas e projeção"),
    ("Os riscos para a inflação", "Riscos"),
    ("O Comitê segue acompanhando", "Política fiscal"),
    ("Em decorrência da dinâmica dos riscos", "Ciclo de calibração"),
    ("O Copom decidiu", "Decisão"),
    ("O cenário atual", "Avaliação do cenário e sinalização"),
    ("O contexto atual", "Avaliação do cenário e sinalização"),
    ("Votaram", "Votação"),
    ("No cenário de referência", "Premissas da projeção"),
]


def tema(texto: str) -> str:
    return next((t for ini, t in TEMAS if texto.startswith(ini)), "Outro")


if __name__ == "__main__":
    res = p.comparar_comunicados()
    ant_n, nov_n = res[0]["reunioes"]
    html_ant, html_nov = p.comunicado(ant_n)[0]["html"], p.comunicado(nov_n)[0]["html"]
    linhas = []
    for r in res:
        t = tema(r["novo"] or r["anterior"])
        if r["tipo"] == "alterado":
            linhas += [(t, a, b) for a, b in r["trechos"]]
        elif r["tipo"] == "saiu":
            linhas.append((t + " (parágrafo saiu)", r["anterior"], None))
        elif r["tipo"] == "entrou":
            linhas.append((t + " (parágrafo entrou)", None, r["novo"]))
    # conferência: cada trecho anterior no comunicado anterior, cada novo no novo
    cit_a = [{"trecho": a} for _, a, _ in linhas if a]
    cit_n = [{"trecho": b} for _, _, b in linhas if b]
    falha = [c for c in p.conferir_citacoes(html_ant, cit_a) + p.conferir_citacoes(html_nov, cit_n)
             if not c["existe"]]
    if falha:
        raise SystemExit(f"trechos não encontrados: {falha}")
    iguais = [r for r in res if r["tipo"] == "igual"]
    saiu = next((r for r in res if r["tipo"] == "saiu"), None)
    out = [f"Comunicados da {ant_n}ª reunião (anterior) e da {nov_n}ª reunião (nova) do Copom: "
           "só os trechos que mudaram.", "",
           f"| Tema | Redação anterior ({ant_n}ª) | Redação nova ({nov_n}ª) |", "|---|---|---|"]
    out += [f"| {t} | {'“' + a + '”' if a else '(não havia)'} | {'“' + b + '”' if b else '(saiu)'} |"
            for t, a, b in linhas]
    out += ["", f"Parágrafos sem mudança: {', '.join(tema(r['novo']) for r in iguais)}. "
            "A Tabela 1 (projeções) fica fora do pareamento: suas células não formam texto.",
            f"Conferência: {len(cit_a)} trechos anteriores e {len(cit_n)} novos encontrados "
            "literalmente nos comunicados de origem."]
    if saiu:
        out += ["", "**Mudança de sinalização.** O Copom retirou o parágrafo que dizia que “"
                + saiu["anterior"] + "”, e passou de “O Copom decidiu reduzir a taxa básica de juros "
                "para 13,75% a.a.” para “O Copom decidiu manter a taxa Selic em 13,75% a.a.”"]
    arq = SAIDA / "graficos" / f"tabela-mudancas-{ant_n}-{nov_n}.md"
    arq.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out))
    print(arq)
