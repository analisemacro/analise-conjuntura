"""Tom das atas do Copom: rótulo de cada parágrafo (menos o da votação), citação literal que o
justifica, conferência por código e saldo de cada ata.

Classificação feita pelo agente (Claude), com o critério abaixo, registrado no anexo:
  +1 preocupado: inflação ou expectativas subindo, riscos com assimetria altista ou pedido de
     mais restrição;
  −1 tranquilo: inflação ou expectativas caindo, atividade desacelerando ou sinal de corte;
   0 neutro: nada disso; ou misto: sinais dos dois lados no mesmo parágrafo (as duas citações
     ficam registradas). Parágrafos da decisão contam como neutros: relatam a decisão, não o tom.
Cada citação é procurada no próprio parágrafo (normalizado); se faltar, o script para.
"""

import json
import re
from pathlib import Path

import pm_tools as p

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "politica-monetaria"  # gráficos, tabelas e relatório gerados
ATAS = range(275, 283)

# (+1 | -1 | 0, [citações de preocupação], [citações de tranquilidade]); ausente = neutro
MAIS = "exige-se uma restrição monetária maior e por mais tempo do que outrora seria apropriado"
MOD = "trajetória de moderação no crescimento da atividade econômica"
SETOR = "Mercados mais sensíveis às condições financeiras apresentam maior desaceleração"
OCUP = "o crescimento da taxa de ocupação vem apresentando desaceleração"
ASSIM = "com assimetria altista"
ASSIM2 = "com riscos assimétricos na direção altista para os preços"
DEMANDA = ("a inflação permanece pressionada pela demanda",
           "as evidências de transmissão da política monetária contracionista para a atividade "
           "econômica têm se acumulado gradualmente")
CHOQUE = ("reagir com firmeza caso esses efeitos se materializem",
          "não deve reagir aos efeitos primários de choques dessa natureza")
ACIMA = "situando-se em valores significativamente acima dos inicialmente esperados"
DESANC = "ficou evidente uma desancoragem adicional das expectativas de inflação"

R = {
    # ---- 275
    "275.2": (-1, [], [MOD]),
    "275.3": (-1, [], ["a inflação cheia e as medidas subjacentes seguiram apresentando algum arrefecimento"]),
    "275.5": (-1, [], ["A atividade econômica doméstica manteve trajetória de moderação no crescimento"]),
    "275.6": (-1, [], [SETOR]),
    "275.8": (0, [MAIS], ["seguiram trajetória de declínio"]),
    "275.9": (-1, [], ["As leituras recentes de inflação seguem indicando uma dinâmica melhor do que se previa no início do ano"]),
    "275.14": (-1, [], ["destacando o ganho de confiança que vem se acumulando com o processo de desinflação"]),
    "275.15": (0, ["os vetores inflacionários se mantêm adversos"],
               ["tem contribuído para se observar ganhos desinflacionários"]),
    "275.16": (0, ["não hesitará em retomar o ciclo de alta se julgar apropriado"],
               ["a diminuição da inflação corrente e a redução nas expectativas de inflação"]),
    "275.18": (1, ["não hesitará em retomar o ciclo de ajuste caso julgue apropriado"], []),
    # ---- 276
    "276.2": (-1, [], [MOD]),
    "276.3": (-1, [], ["a inflação cheia e as medidas subjacentes seguiram apresentando arrefecimento"]),
    "276.5": (-1, [], ["A atividade econômica doméstica manteve trajetória de moderação no crescimento"]),
    "276.6": (-1, [], [SETOR]),
    "276.8": (0, [MAIS], ["seguiram trajetória de declínio"]),
    "276.9": (-1, [], ["As leituras recentes indicam um arrefecimento da inflação"]),
    "276.14": (-1, [], ["ambiente de melhora do cenário inflacionário corrente e expectativas de inflação menos distantes da meta"]),
    "276.15": (-1, [], ["o Comitê julgou adequado sinalizar o início de um ciclo de redução da taxa de juros em sua próxima reunião"]),
    "276.16": (-1, [], ["a magnitude e a duração do ciclo de distensão monetária serão determinadas ao longo do tempo"]),
    "276.18": (-1, [], ["O Comitê antevê, em se confirmando o cenário esperado, iniciar a flexibilização da política monetária em sua próxima reunião"]),
    # ---- 277
    "277.2": (-1, [], ["evidenciou a desaceleração esperada da atividade econômica"]),
    "277.3": (-1, [], ["a inflação cheia e as medidas subjacentes seguiram apresentando algum arrefecimento"]),
    "277.5": (-1, [], ["A desaceleração do PIB no final de 2025"]),
    "277.9": (1, ["subiram após o início dos conflitos no Oriente Médio", MAIS], []),
    "277.10": (-1, [], ["As leituras recentes até o início dos conflitos indicavam algum arrefecimento da inflação"]),
    "277.15": (-1, [], ["concluindo que nesse momento a redução de 0,25% é a mais adequada"]),
    # ---- 278
    "278.2": (-1, [], [MOD]),
    "278.3": (1, ["a inflação cheia e as medidas subjacentes aceleraram, distanciando-se adicionalmente da meta"], []),
    "278.5": (-1, [], ["por meio da desaceleração do saldo de crédito"]),
    "278.9": (1, ["subiram após o início dos conflitos no Oriente Médio", DESANC, MAIS], []),
    "278.10": (1, [ACIMA], []),
    "278.13": (1, ["sendo o mais evidente a desancoragem adicional das expectativas de inflação para horizontes mais longos"], []),
    "278.15": (-1, [], ["a redução de 0,25p.p. na taxa básica de juros é a mais adequada"]),
    # ---- 279
    "279.2": (1, ["a inflação cheia e as medidas subjacentes aceleraram, distanciando-se adicionalmente da meta para a inflação, superando seu limite superior na última leitura"], []),
    "279.5": (-1, [], ["por meio da desaceleração do saldo de crédito"]),
    "279.9": (1, [DESANC, MAIS], []),
    "279.10": (1, [ACIMA], []),
    "279.13": (1, [ASSIM], []),
    "279.15": (-1, [], ["propiciou evidências da transmissão da política monetária sobre a desaceleração da atividade econômica"]),
    "279.16": (1, ["foi ressaltado que o cenário havia se deteriorado desde a última decisão"], []),
    "279.17": (1, ["evidenciando um distanciamento maior da meta"], []),
    "279.22": (1, [ASSIM2], []),
    # ---- 280
    "280.2": (-1, [], ["a inflação cheia desacelerou", "moderação gradual da atividade econômica"]),
    "280.5": (-1, [], ["Indicadores correntes apontam para desaceleração na passagem do primeiro para o segundo trimestre de 2026"]),
    "280.6": (-1, [], [OCUP]),
    "280.8": (-1, [], ["A inflação para os consumidores desacelerou nas leituras mais recentes do índice cheio"]),
    "280.9": (1, [MAIS], []),
    "280.12": (1, [ASSIM], []),
    "280.14": (0, [DEMANDA[0]], [DEMANDA[1]]),
    "280.15": (0, [CHOQUE[0]], [CHOQUE[1]]),
    "280.16": (1, [ASSIM2], []),
    # ---- 281
    "281.2": (-1, [], ["a inflação cheia e a média de medidas subjacentes desaceleraram"]),
    "281.5": (-1, [], ["confirmou a desaceleração apontada por outros indicadores"]),
    "281.6": (-1, [], ["consistente com um quadro de desaceleração do crescimento"]),
    "281.7": (-1, [], [OCUP]),
    "281.9": (0, ["as variações de preços aos produtores aceleraram"],
              ["As leituras mais recentes apontam para queda da inflação ao consumidor"]),
    "281.10": (1, [MAIS], []),
    "281.13": (1, [ASSIM], []),
    "281.15": (0, [DEMANDA[0]], [DEMANDA[1]]),
    "281.16": (0, [CHOQUE[0]], [CHOQUE[1]]),
    "281.17": (1, [ASSIM2], []),
    # ---- 282
    "282.1": (1, ["com impactos altistas sobre o preço do petróleo e derivados"], []),
    "282.2": (0, ["a inflação cheia e a média das medidas subjacentes aceleraram"],
              ["aponta para uma moderação mais acentuada da atividade econômica"]),
    "282.3": (1, ["distanciaram-se adicionalmente em relação à meta desde a última reunião",
                  "elevou-se para 3,5% no cenário de referência"], []),
    "282.5": (-1, [], ["a moderação da atividade econômica doméstica, demonstrada pelo resultado do PIB no segundo trimestre de 2026, pode acentuar-se"]),
    "282.6": (-1, [], [OCUP]),
    "282.8": (1, ["As leituras mais recentes mostraram aceleração da inflação ao consumidor"], []),
    "282.9": (1, ["elevaram-se, permanecendo acima da meta de inflação em todos os horizontes", MAIS], []),
    "282.10": (0, ["caracterizado por expectativas de inflação mais elevadas"],
               ["sugere a possibilidade de redução do risco de transmissão desses choques para efeitos secundários"]),
    "282.13": (1, [ASSIM], []),
    "282.15": (0, [DEMANDA[0]], [DEMANDA[1]]),
    "282.16": (0, [CHOQUE[0]], [CHOQUE[1]]),
    "282.18": (0, ["expectativas de inflação mais elevadas"],
               ["desaceleração da atividade econômica doméstica mais acentuada"]),
}


def selic_decidida(paragrafos: list[dict]) -> tuple[float, str]:
    """Selic e verbo da decisão, lidos no parágrafo 'O Copom decidiu ...'."""
    for x in paragrafos:
        m = re.match(r"O Copom decidiu (\w+) a taxa .*?(\d+,\d+)% a\.a\.", x["texto"])
        if m:
            return float(m.group(2).replace(",", ".")), m.group(1)
    raise ValueError("decisão não encontrada")


if __name__ == "__main__":
    saida, erros = [], []
    for n in ATAS:
        ps = p.ata(n)
        selic, verbo = selic_decidida(ps)
        regs = []
        for x in ps:
            if x["texto"].startswith("Votaram"):
                continue
            chave = f"{n}.{x['numero']}"
            rot, preoc, tranq = R.get(chave, (0, [], []))
            alvo = p.normalizar(x["texto"])
            for c in preoc + tranq:
                if p.normalizar(c) not in alvo:
                    erros.append(f"{chave}: “{c}”")
            tipo = ("misto" if preoc and tranq else "preocupado" if rot == 1
                    else "tranquilo" if rot == -1 else "neutro")
            if (rot == 1 and not preoc) or (rot == -1 and not tranq) or (tipo == "misto" and rot):
                erros.append(f"{chave}: rótulo {rot} incoerente com as citações")
            regs.append({"paragrafo": x["numero"], "secao": x["secao"], "rotulo": rot, "tipo": tipo,
                         "citacoes_preocupacao": preoc, "citacoes_tranquilidade": tranq})
        saida.append({"reuniao": n, "data": ps[0]["data"], "selic_decidida": selic,
                      "decisao": verbo, "paragrafos_classificados": len(regs),
                      "preocupados": sum(r["rotulo"] == 1 for r in regs),
                      "tranquilos": sum(r["rotulo"] == -1 for r in regs),
                      "mistos": sum(r["tipo"] == "misto" for r in regs),
                      "saldo": sum(r["rotulo"] for r in regs),
                      "classificacao": "feita pelo agente (Claude), critério no anexo",
                      "fonte": ps[0]["fonte"], "paragrafos": regs})
    sobra = set(R) - {f"{a['reuniao']}.{r['paragrafo']}" for a in saida for r in a["paragrafos"]}
    if erros or sobra:
        raise SystemExit("\n".join(erros + [f"chave sem parágrafo: {s}" for s in sobra]))
    (RAIZ / "tom_atas.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1),
                                        encoding="utf-8")
    for a in saida:
        print(a["reuniao"], a["data"], a["decisao"], a["selic_decidida"], "saldo", a["saldo"],
              f"(+{a['preocupados']} −{a['tranquilos']} misto {a['mistos']} de "
              f"{a['paragrafos_classificados']})")
