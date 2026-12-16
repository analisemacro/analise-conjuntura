"""Junta os relatórios dos especialistas num relatório de conjuntura só, com uma abertura.

Lê o dados.json de cada relatório (inflação, PNAD e CAGED), copia os gráficos para
saida/conjuntura/, confere os números da abertura e renderiza em HTML e PDF pelo Quarto, com o
mesmo modelo da skill relatorio-conjuntura.

Uso, da raiz do projeto:
    python conjuntura/juntar.py --secoes   # imprime o resumo e as leituras de cada seção
    python conjuntura/juntar.py            # confere a abertura e gera o relatório

A abertura é escrita em saida/conjuntura/abertura.md antes da segunda chamada. Cada número
dela (decimal com vírgula ou inteiro com ponto de milhar) precisa estar nas seções: nas
tabelas, nos números dos gráficos, nos resumos ou nas leituras.
"""

import datetime as dt
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "saida" / "conjuntura"
SKILL = RAIZ / ".claude" / "skills" / "relatorio-conjuntura"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]

# (chave, pasta do relatório, prefixo do arquivo, seção, subseção)
PARTES = [
    ("inflacao", "inflacao/relatorio", "relatorio-inflacao-", "Inflação", None),
    ("pnad", "mercado-de-trabalho/relatorio/pnad", "relatorio-mercado-de-trabalho-",
     "Mercado de trabalho", "PNAD Contínua"),
    ("caged", "mercado-de-trabalho/relatorio/caged", "relatorio-emprego-formal-",
     "Mercado de trabalho", "Emprego formal (Novo CAGED)"),
]
NUMERO = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+,\d+")


def carregar() -> list[dict]:
    """Os dados de cada parte, com o mês (AAAAMM) do relatório mais recente da pasta."""
    partes = []
    for chave, pasta, prefixo, secao, sub in PARTES:
        p = RAIZ / "saida" / pasta
        qmds = sorted(p.glob(f"{prefixo}*.qmd"))
        if not qmds:
            raise FileNotFoundError(f"nenhum relatório em {p}: rode o especialista antes")
        mes = qmds[-1].stem.removeprefix(prefixo)
        titulo = re.search(r'title: "(.*)"', (p / "_relatorio.yml").read_text(encoding="utf-8"))
        partes.append({"chave": chave, "pasta": p, "mes": mes, "secao": secao, "sub": sub,
                       "titulo": titulo.group(1),
                       "dados": json.loads((p / "dados.json").read_text(encoding="utf-8"))})
    return partes


def permitidos(partes: list[dict]) -> set[str]:
    """Todos os números das seções, sem sinal."""
    textos = []
    for parte in partes:
        d = parte["dados"]
        textos += d["resumo"]
        for t in [d.get("tabela_resumo")] + [a.get("tabela") for a in d["analises"]]:
            if t:
                textos += [c for linha in t["linhas"] for c in linha]
        for a in d["analises"]:
            textos.append(a["leitura"])
            textos += [str(n) for n in a.get("numeros_grafico") or []]
    return {n for texto in textos for n in NUMERO.findall(texto)}


def mostrar_secoes(partes: list[dict]) -> None:
    """Imprime o que a abertura pode usar: o título, o resumo e as leituras de cada parte."""
    for parte in partes:
        print(f"=== {parte['titulo']} ({parte['mes']})")
        for ponto in parte["dados"]["resumo"]:
            print(f"- {ponto}")
        for a in parte["dados"]["analises"]:
            print(f"\n[{a['titulo']}]\n{a['leitura']}")
        print()


def conferir_abertura(texto: str, partes: list[dict]) -> None:
    """Para se algum número da abertura não estiver nas seções."""
    ok = permitidos(partes)
    faltam = [n for n in NUMERO.findall(texto) if n not in ok]
    if faltam:
        raise SystemExit("números da abertura que não estão nas seções: " + ", ".join(faltam))


def copiar_graficos(partes: list[dict]) -> None:
    """Copia os PNG de cada parte para saida/conjuntura/graficos/<parte>/ e ajusta os caminhos."""
    for parte in partes:
        destino = SAIDA / "graficos" / parte["chave"]
        if destino.exists():
            shutil.rmtree(destino)
        destino.mkdir(parents=True)
        for a in parte["dados"]["analises"]:
            pngs = a.get("graficos") or ([a["grafico"]] if a.get("grafico") else [])
            novos = []
            for png in pngs:
                shutil.copy(parte["pasta"] / png, destino / Path(png).name)
                novos.append(f"graficos/{parte['chave']}/{Path(png).name}")
            a["graficos"] = novos


def mes_extenso(aaaamm: str) -> str:
    return f"{MESES[int(aaaamm[4:]) - 1]} de {aaaamm[:4]}"


CORPO = r'''
# ------------------------------------------------------------ relatório de conjuntura
conj = json.load(open("conjuntura.json", encoding="utf-8"))
print("## Abertura {.unnumbered}\n")
print(conj["abertura"] + "\n")

secao_atual = None
for parte in conj["partes"]:
    d = parte["dados"]
    if parte["secao"] != secao_atual:
        print(f"# {parte['secao']}\n")
        secao_atual = parte["secao"]
    nivel = "##"
    if parte["sub"]:
        print(f"## {parte['sub']}\n")
        nivel = "###"
    print(f"*{parte['titulo']}.*\n")
    print(f"{nivel} Resumo {{.unnumbered}}\n")
    for ponto in d["resumo"]:
        print(f"- {ponto}")
    print()
    if d.get("tabela_resumo"):
        tabela(d["tabela_resumo"])
    for analise in d["analises"]:
        print(f"{nivel} {analise['titulo']}\n")
        for png in analise["graficos"]:
            print(f"![]({png}){{width=100%}}\n")
        print(f"{analise['leitura']}\n")
        if analise.get("tabela"):
            tabela(analise["tabela"])

print("# Nota metodológica {.unnumbered}\n")
for parte in conj["partes"]:
    for item in parte["dados"]["metodologia"]:
        print(f"- **{item['analise']}** ({item['tool']}): {item['metodo']}")
print("\n# Fontes {.unnumbered}\n")
for fonte in sorted({f for p in conj["partes"] for f in p["dados"]["fontes"]}):
    print(f"- {fonte}")
print(f"\nElaboração: Análise Macro. Dados coletados em {conj['coleta']}.")
```
'''


def gerar(partes: list[dict], abertura: str) -> list[Path]:
    """Escreve os dados e o .qmd em saida/conjuntura/ e renderiza em HTML e PDF."""
    copiar_graficos(partes)
    inf = next(p for p in partes if p["chave"] == "inflacao")
    trab = [p for p in partes if p["secao"] == "Mercado de trabalho"]
    mes_trab = max(p["mes"] for p in trab)
    nome = f"relatorio-conjuntura-{max(p['mes'] for p in partes)}"
    titulo = (f"Inflação e mercado de trabalho: IPCA até {mes_extenso(inf['mes'])}, "
              f"emprego até {mes_extenso(mes_trab)}")
    conj = {"abertura": abertura,
            "coleta": min(p["dados"]["coleta"] for p in partes),
            "partes": [{k: p[k] for k in ("secao", "sub", "titulo", "dados")} for p in partes]}
    (SAIDA / "conjuntura.json").write_text(json.dumps(conj, ensure_ascii=False, indent=2),
                                           encoding="utf-8")
    (SAIDA / "_relatorio.yml").write_text(
        f'title: "{titulo}"\nsubtitle: "Relatório de conjuntura"\nauthor: "Análise Macro"\n'
        f'date: "{dt.date.today().isoformat()}"\ndate-format: "D [de] MMMM [de] YYYY"\n',
        encoding="utf-8")
    # o modelo da skill até as funções de tabela; o corpo é o deste relatório
    modelo = (SKILL / "relatorio.qmd").read_text(encoding="utf-8")
    cabeca = modelo.split("# ------------------------------------------------------------ resumo")[0]
    cabeca = cabeca.replace('dados = json.load(open("dados.json", encoding="utf-8"))\n', "")
    (SAIDA / f"{nome}.qmd").write_text(cabeca.rstrip() + "\n\n" + CORPO.lstrip("\n"),
                                       encoding="utf-8")
    shutil.copytree(SKILL / "assets", SAIDA / "assets", dirs_exist_ok=True)
    gerados = []
    for formato, ext in (("html", "html"), ("typst", "pdf")):
        subprocess.run(["quarto", "render", f"{nome}.qmd", "--to", formato], cwd=SAIDA,
                       check=True)
        gerados.append(SAIDA / f"{nome}.{ext}")
    return gerados


def main() -> None:
    partes = carregar()
    SAIDA.mkdir(parents=True, exist_ok=True)
    if "--secoes" in sys.argv:
        mostrar_secoes(partes)
        return
    arquivo = SAIDA / "abertura.md"
    if not arquivo.exists():
        raise SystemExit(f"falta a abertura em {arquivo}")
    abertura = arquivo.read_text(encoding="utf-8").strip()
    conferir_abertura(abertura, partes)
    for caminho in gerar(partes, abertura):
        print(caminho)


if __name__ == "__main__":
    main()
