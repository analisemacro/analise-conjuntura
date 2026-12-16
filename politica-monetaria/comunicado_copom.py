"""Tabela do comunicado do Copom: tópico, afirmação em uma frase e o trecho literal que a sustenta.

Regra: a afirmação só resume o que o trecho diz; o trecho é copiado do comunicado e conferido por
código (conferir_citacoes, em pm_tools.py) contra o texto baixado da API do site do BCB. Se algum
trecho não existir, o script para.
"""

import json
from pathlib import Path

import pm_tools as p

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados

CITACOES = [
    {"topico": "Decisão",
     "afirmacao": "O Copom manteve a Selic em 13,75% ao ano.",
     "trecho": "O Copom decidiu manter a taxa Selic em 13,75% a.a."},
    {"topico": "Decisão",
     "afirmacao": "O Comitê considera a decisão compatível com a convergência da inflação para "
                  "o redor da meta no horizonte relevante.",
     "trecho": "entende que essa decisão é compatível com a estratégia de convergência da "
               "inflação para o redor da meta ao longo do horizonte relevante"},
    {"topico": "Decisão",
     "afirmacao": "Os sete membros listados votaram pela decisão.",
     "trecho": "Votaram por essa decisão os seguintes membros do Comitê: Gabriel Muricca Galípolo "
               "(presidente), Ailton de Aquino Santos, Gilneu Francisco Astolfi Vivan, Izabela "
               "Moreira Correa, Nilton José Schneider David, Paulo Picchetti, e Rodrigo Alves "
               "Teixeira."},
    {"topico": "Cenário externo",
     "afirmacao": "O ambiente externo piorou, com conflitos no Oriente Médio pressionando o "
                  "petróleo e política monetária mais restritiva nas economias avançadas.",
     "trecho": "O ambiente externo tornou-se mais adverso em função do prolongamento dos "
               "conflitos armados no Oriente Médio, com impactos altistas sobre o preço do "
               "petróleo e derivados, e da política monetária mais restritiva nas economias "
               "avançadas."},
    {"topico": "Cenário externo",
     "afirmacao": "Esse cenário exige cautela dos países emergentes.",
     "trecho": "Tal cenário exige cautela por parte de países emergentes em ambiente marcado por "
               "elevação da volatilidade de preços de ativos e commodities."},
    {"topico": "Atividade",
     "afirmacao": "A atividade econômica moderou de forma mais acentuada, sobretudo nos setores "
                  "mais cíclicos.",
     "trecho": "o conjunto dos indicadores divulgados desde a última reunião aponta para uma "
               "moderação mais acentuada da atividade econômica, principalmente em setores mais "
               "cíclicos"},
    {"topico": "Atividade",
     "afirmacao": "O mercado de trabalho segue resiliente, com sinais de desaquecimento na margem.",
     "trecho": "O mercado de trabalho permanece resiliente, porém apresentando sinais de "
               "desaquecimento na margem."},
    {"topico": "Inflação",
     "afirmacao": "A inflação cheia e a média dos núcleos aceleraram e estão acima do teto da meta.",
     "trecho": "a inflação cheia e a média das medidas subjacentes aceleraram, situando-se acima "
               "do limite superior do intervalo de tolerância da meta"},
    {"topico": "Expectativas e projeção",
     "afirmacao": "As expectativas do Focus para 2026 e 2027 se afastaram mais da meta, para 5,2% "
                  "e 4,8%.",
     "trecho": "As expectativas de inflação para 2026 e 2027 apuradas pela pesquisa Focus "
               "distanciaram-se adicionalmente em relação à meta desde a última reunião, "
               "situando-se em 5,2% e 4,8%, respectivamente."},
    {"topico": "Expectativas e projeção",
     "afirmacao": "A projeção do Copom para o 2º trimestre de 2028 subiu para 3,5%, com os choques "
                  "de oferta.",
     "trecho": "A projeção de inflação do Copom para o segundo trimestre de 2028, atual horizonte "
               "relevante de política monetária, elevou-se para 3,5% no cenário de referência "
               "(Tabela 1), com a incorporação dos choques de oferta materializados desde a "
               "última reunião."},
    {"topico": "Riscos",
     "afirmacao": "Os riscos para a inflação estão acima do usual, com assimetria para cima.",
     "trecho": "Os riscos para a inflação, tanto de alta quanto de baixa, permanecem mais "
               "elevados que o usual, com assimetria altista."},
    {"topico": "Riscos",
     "afirmacao": "O primeiro risco de alta é a desancoragem prolongada das expectativas.",
     "trecho": "(i) uma desancoragem das expectativas de inflação por período mais prolongado"},
    {"topico": "Riscos",
     "afirmacao": "Outro risco de alta é a inflação de serviços mais resiliente, com hiato do "
                  "produto positivo.",
     "trecho": "(ii) uma maior resiliência na inflação de serviços do que a projetada em função "
               "de um hiato do produto positivo"},
    {"topico": "Riscos",
     "afirmacao": "O primeiro risco de baixa é uma desaceleração doméstica mais forte que a "
                  "projetada.",
     "trecho": "(i) uma eventual desaceleração da atividade econômica doméstica mais acentuada do "
               "que a projetada"},
    {"topico": "Sinalização",
     "afirmacao": "O Comitê acompanha os efeitos da política fiscal doméstica sobre a política "
                  "monetária e os ativos, o que reforça a cautela.",
     "trecho": "O Comitê segue acompanhando como os desenvolvimentos da política fiscal doméstica "
               "impactam a política monetária e os ativos financeiros, reforçando a postura de "
               "cautela em cenário de maior incerteza."},
    {"topico": "Sinalização",
     "afirmacao": "O Comitê descreve a Selic como substancialmente contracionista e o cenário "
                  "como desafiador, pedindo serenidade e cautela.",
     "trecho": "O contexto atual, caracterizado por taxa Selic substancialmente contracionista, "
               "aumento significativo das incertezas em torno do cenário base, expectativas de "
               "inflação mais elevadas, e desaceleração da atividade econômica doméstica mais "
               "acentuada, apresenta um cenário desafiador para a política monetária, demandando "
               "serenidade e cautela na sua condução."},
    {"topico": "Sinalização",
     "afirmacao": "O Comitê vai acompanhar o cenário para manter a restrição adequada até a "
                  "convergência da inflação à meta.",
     "trecho": "O Comitê seguirá acompanhando a evolução do cenário, para manter a restrição "
               "adequada de forma a assegurar a convergência da inflação à meta."},
]


if __name__ == "__main__":
    com = p.comunicado()[0]
    pasta = RAIZ / "dados"
    pasta.mkdir(exist_ok=True)
    (pasta / f"comunicado-{com['reuniao']}.html").write_text(com["html"], encoding="utf-8")
    (pasta / f"comunicado-{com['reuniao']}.txt").write_text(com["texto"], encoding="utf-8")
    res = p.conferir_citacoes(com["html"], CITACOES)
    faltam = [r for r in res if not r["existe"]]
    for r in res:
        print(("OK   " if r["existe"] else "FALTA"), r["posicao"], r["topico"], "|", r["trecho"][:70])
    if faltam:
        raise SystemExit(f"{len(faltam)} trecho(s) não estão no comunicado")
    linhas = [f"Comunicado da {com['reuniao']}ª reunião do Copom ({com['data']}): {com['titulo'].rstrip('.')}.",
              "", "| Tópico | Afirmação | Trecho do comunicado |", "|---|---|---|"]
    linhas += [f"| {r['topico']} | {r['afirmacao']} | “{r['trecho']}” |" for r in res]
    linhas += ["", f"Conferência: {len(res)} de {len(res)} trechos encontrados literalmente no "
                   "texto baixado (tags HTML e espaços normalizados)."]
    saida = SAIDA / "graficos" / f"tabela-comunicado-{com['reuniao']}.md"
    saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    (pasta / f"citacoes-{com['reuniao']}.json").write_text(
        json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(saida)
