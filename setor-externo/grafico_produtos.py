"""Gráficos: os dez maiores capítulos do SH nas exportações e nas importações do Brasil em 12 meses,
com o valor e a participação. Usa comercio_capitulos (externo_tools.py) e o estilo da skill
graficos-conjuntura. Grava também a tabela dos dez maiores e a da conferência dos meses.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SAIDA = RAIZ.parent / "saida" / "setor-externo"  # gráficos, tabelas e relatório gerados
sys.path.insert(0, str(RAIZ.parent))  # raiz do projeto: pacote comum/
import comum.graficos  # noqa: E402,F401  (põe a skill graficos-conjuntura no caminho)

import externo_tools as x  # noqa: E402
from estilo import CIANO, GRADE, NAVY, _figura, _moldura, _salvar, fmt, periodo  # noqa: E402

# nomes curtos nossos; a descrição completa (inglês) vem da lista de referência do Comtrade
CURTO = {"02": "Carnes", "09": "Café, chá e especiarias", "12": "Soja e outras oleaginosas",
         "17": "Açúcares", "26": "Minérios", "27": "Combustíveis minerais",
         "29": "Químicos orgânicos", "30": "Farmacêuticos", "31": "Fertilizantes",
         "38": "Químicos diversos", "39": "Plásticos", "47": "Celulose",
         "72": "Ferro e aço", "84": "Máquinas e equipamentos mecânicos", "85": "Máquinas e equipamentos elétricos",
         "87": "Veículos e autopeças", "90": "Instrumentos ópticos e médicos"}


def nome(r: dict) -> str:
    return f"{CURTO.get(r['capitulo'], r['descricao'][5:45])} ({r['capitulo']})"


def grafico(regs: list[dict], arquivo: Path) -> Path:
    top = regs[:10][::-1]
    fluxo = x.FLUXOS[regs[0]["fluxo"]]
    fig, (ax,) = _figura()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ys = list(range(len(top)))
    vals = [r["valor"] / 1e9 for r in top]
    ax.barh(ys, vals, height=0.68, color=NAVY if regs[0]["fluxo"] == "X" else CIANO)
    for y, v, r in zip(ys, vals, top):
        ax.annotate(f"{fmt(v)} ({fmt(r['participacao'])}%)", (v, y), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=9, fontweight="bold",
                    color=NAVY)
    ax.set_yticks(ys)
    ax.set_yticklabels([nome(r) for r in top], fontsize=9.5)
    ax.xaxis.set_major_formatter(lambda v, _: fmt(v, 0))
    ax.set_xlim(0, max(vals) * 1.18)
    parte = sum(r["participacao"] for r in regs[:10])
    base = "FOB" if regs[0]["fluxo"] == "X" else "CIF"
    _moldura(fig, f"Dez capítulos somam {fmt(parte)}% das {fluxo.lower()} do Brasil",
             f"{fluxo} por capítulo do Sistema Harmonizado, {periodo({'mes': regs[0]['inicio']})} a "
             f"{periodo({'mes': regs[0]['fim']})} · em US\\$ bilhões, {base} (participação no total)",
             "UN Comtrade, prévia pública, dados informados pelo Brasil")
    fig.subplots_adjust(left=0.27)
    return _salvar(fig, str(arquivo))


if __name__ == "__main__":
    u = x.ultimo_mes_comtrade()
    conf = x.conferir_comtrade(u)
    if len(conf) != 24 or any(not c["capitulos"] for c in conf):
        raise SystemExit("faltam meses")
    for d in ("graficos", "tabelas"):
        (SAIDA / d).mkdir(exist_ok=True)
    out = []
    for f, rot in (("X", "exportacoes"), ("M", "importacoes")):
        regs = x.comercio_capitulos(f, u)
        print(grafico(regs, SAIDA / "graficos" / f"capitulos-{rot}-{u}.png"))
        out += [f"**{x.FLUXOS[f]}**, {periodo({'mes': regs[0]['inicio']})} a {periodo({'mes': u})}: "
                f"total de US$ {fmt(sum(r['valor'] for r in regs) / 1e9)} bilhões "
                f"({'FOB' if f == 'X' else 'CIF'}).", "",
                "| Capítulo | Nome curto | Descrição (Comtrade) | US$ bilhões | Participação (%) |",
                "|---|---|---|---:|---:|"]
        out += [f"| {r['capitulo']} | {CURTO.get(r['capitulo'], '')} | {r['descricao'][5:]} | "
                f"{fmt(r['valor'] / 1e9)} | {fmt(r['participacao'])} |" for r in regs[:10]]
        out += [f"| | Dez maiores | | {fmt(sum(r['valor'] for r in regs[:10]) / 1e9)} | "
                f"{fmt(sum(r['participacao'] for r in regs[:10]))} |", ""]
    out += ["**Conferência dos meses** (US$ bilhões; a soma dos capítulos é igual ao TOTAL em todos)",
            "", "| Mês | Exportações | Importações | Capítulos (X / M) |", "|---|---:|---:|---:|"]
    for cx, cm in zip(conf[::2], conf[1::2]):
        out.append(f"| {periodo(cx)} | {fmt(cx['soma'] / 1e9)} | {fmt(cm['soma'] / 1e9)} | "
                   f"{cx['capitulos']} / {cm['capitulos']} |")
    maxd = max(abs(c["diferenca"]) for c in conf)
    out += ["", f"Maior diferença entre a soma dos capítulos e o TOTAL: US$ {fmt(maxd, 2)}."]
    (SAIDA / "tabelas" / f"capitulos-{u}.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[-3:]))
