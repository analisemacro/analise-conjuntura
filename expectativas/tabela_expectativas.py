"""Tabela: medianas do Focus para IPCA, PIB, câmbio e Selic no ano corrente e no seguinte, na
última data de cálculo e quatro semanas antes. Grava tabelas/expectativas-<data>.md.
"""

from pathlib import Path

import expectativas_tools as e

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "expectativas"  # gráficos, tabelas e relatório gerados
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


from comum.datas import data_br as br  # noqa: E402


def num(v: float, casas: int = 2) -> str:
    t = f"{v:.{casas}f}".replace(".", ",")
    return t.replace("-", "−") if v < 0 and float(f"{v:.{casas}f}") != 0 else t.lstrip("-")


if __name__ == "__main__":
    r = e.comparar_quatro_semanas()
    agora, antes = r[0]["data_agora"], r[0]["data_antes"]
    linhas = [f"Focus, estatísticas anuais, baseCalculo 0. Datas de cálculo: {br(antes)} e {br(agora)}.",
              "", f"| Indicador | Unidade | Ano | Data de cálculo | Mediana | Data de cálculo | "
              f"Mediana | Diferença | Respondentes ({br(antes)}) | Respondentes ({br(agora)}) |",
              "|---|---|---|---|---:|---|---:|---:|---:|---:|"]
    for x in r:
        dif = x["diferenca"]
        sinal = "+" if dif > 0.00005 else ""
        linhas.append(f"| {x['indicador']} | {x['unidade']} | {x['ano']} | {br(x['data_antes'])} | "
                      f"{num(x['mediana_antes'])} | {br(x['data_agora'])} | {num(x['mediana_agora'])} | "
                      f"{sinal}{num(dif)} | {x['respondentes_antes']} | {x['respondentes_agora']} |")
    linhas += ["", "Diferença = mediana em " + br(agora) + " − mediana em " + br(antes)
               + " (p.p. para IPCA, PIB e Selic; R$/US$ para o câmbio). Medianas com duas casas; "
               "a diferença é calculada com as medianas sem arredondar (por isso o PIB de 2026 dá "
               "−0,07, e não −0,06)."]
    pasta = SAIDA / "tabelas"
    pasta.mkdir(exist_ok=True)
    arq = pasta / f"expectativas-{agora}.md"
    arq.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print("\n".join(linhas))
    print(arq)
