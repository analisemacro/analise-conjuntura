"""Monta e renderiza o relatório de conjuntura a partir das tools.

Fluxo:
    1. rodar as tools e escrever as leituras (texto) olhando os números;
    2. montar cada seção com `analise(...)`, que desenha o gráfico pela skill
       graficos-conjuntura e guarda a tabela que sustenta o texto;
    3. chamar `gerar(...)`, que confere os números do texto, escreve dados.json e
       _relatorio.yml e renderiza relatorio.qmd em HTML e PDF.
"""

from __future__ import annotations

import datetime as dt
import inspect
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

PASTA_SKILL = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA_SKILL.parent / "graficos-conjuntura"))
from estilo import _chave_periodo, _fonte, _nome, fmt, grafico, periodo  # noqa: E402

MESES_EXTENSO = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
                 "agosto", "setembro", "outubro", "novembro", "dezembro"]
GRUPOS = ("setor", "componente", "atividade", "recorte")
TOTAIS = ("pib", "total", "geral")
# Campos que são taxas: na tabela, positivos em verde e negativos em vermelho
TAXAS = {"margem", "interanual", "acumulada_4t", "acumulada_ano", "acumulada_12m",
         "variacao", "contribuicao"}
ROTULOS_PADRAO = {"peso": "Peso (%)", "variacao": "Variação (%)",
                  "contribuicao": "Contribuição (p.p.)"}


# ------------------------------------------------------------------ período e título

def ultimo_periodo(registros: list[dict]) -> str:
    """Chave do último período (AAAATT ou AAAAMM) presente nos registros."""
    return max(_chave_periodo(r) for r in registros)


def periodo_extenso(registros: list[dict]) -> str:
    """'2º trimestre de 2026' ou 'setembro de 2026', a partir do último período."""
    chave = ultimo_periodo(registros)
    rotulo = next(periodo(r) for r in registros if _chave_periodo(r) == chave)
    if "T" in rotulo:
        ano, tri = rotulo.split("T")
        return f"{tri}º trimestre de {ano}"
    return f"{MESES_EXTENSO[int(chave[4:]) - 1]} de {chave[:4]}"


def titulo_relatorio(indicador: str, registros: list[dict]) -> str:
    """'PIB do 2º trimestre de 2026' ou 'IPCA de setembro de 2026'."""
    extenso = periodo_extenso(registros)
    return f"{indicador} {'do' if 'trimestre' in extenso else 'de'} {extenso}"


# ------------------------------------------------------------------ tabelas
#
# Uma tabela é um dicionário:
#   {"titulo": "PMS, agosto de 2026: taxas por atividade, volume, em %",
#    "colunas": [...], "linhas": [[str, ...], ...],   # células já formatadas (fmt)
#    "sinal": [bool, ...],     # colunas pintadas pelo sinal: verde > 0, vermelho < 0
#    "totais": [int, ...],     # linhas de total: em negrito, no fim, separadas por traço
#    "fonte": "IBGE, SIDRA, tabela 8688"}
# O relatorio.qmd desenha a mesma tabela em HTML e em typst.

def titulo_tabela(indicador: str, registros: list[dict], descricao: str,
                  unidade: str = "") -> str:
    """'PMS, agosto de 2026: taxas por atividade, volume, em %'."""
    texto = f"{indicador}, {periodo_extenso(registros)}: {descricao}"
    return f"{texto}, em {unidade}" if unidade else texto


def tabela_livre(colunas: list[str], linhas: list[list[str]], titulo: str, fonte: str,
                 sinal: list[bool] | None = None, totais: list[int] | None = None,
                 neutras: list[int] | None = None, alinhar: list[str] | None = None) -> dict:
    """Tabela montada à mão, no mesmo formato das outras (células já formatadas).

    neutras: linhas que não são taxas (ex.: uma correlação) e ficam sem a cor do sinal.
    alinhar: "left" ou "right" por coluna; colunas "left" além da primeira são texto longo
        (citações), alinhado à esquerda e com quebra de linha. Padrão: primeira à esquerda,
        demais à direita.
    """
    return {"titulo": titulo, "colunas": colunas, "linhas": linhas,
            "sinal": sinal or [False] * len(colunas), "totais": totais or [], "fonte": fonte,
            "neutras": neutras or [],
            "alinhar": alinhar or ["left"] + ["right"] * (len(colunas) - 1)}


def _celula(registro: dict, campo: str, inteiros=()) -> str:
    valor = registro.get(campo)
    if valor is None:
        return "–"
    return str(int(round(valor))) if campo in inteiros else fmt(valor)


def tabela_serie(registros: list[dict], campos: list[str], n: int = 4,
                 grupo: str | None = None, indicador: str | None = None,
                 descricao: str = "", unidade: str = "", legenda: str = "",
                 rotulos: dict[str, str] | None = None, inteiros: tuple = ()) -> dict:
    """Últimos n períodos em linhas, os campos em colunas (filtra um setor/componente).

    Com indicador e descricao, o título sai como 'PMS, agosto de 2026: descricao, em
    unidade'; sem eles, vale a legenda. As taxas ficam pintadas pelo sinal.
    """
    if grupo:
        registros = [r for r in registros if any(r.get(g) == grupo for g in GRUPOS)]
    registros = sorted(registros, key=_chave_periodo)
    ultimos = registros[-n:]
    rotulos = {**ROTULOS_PADRAO, **(rotulos or {})}
    linhas = [[periodo(r)] + [_celula(r, c, inteiros) for c in campos] for r in ultimos]
    titulo = titulo_tabela(indicador, registros, descricao, unidade) if indicador else legenda
    return tabela_livre(["Período"] + [rotulos.get(c, _nome(c)) for c in campos], linhas,
                        titulo, _fonte(registros), [False] + [c in TAXAS for c in campos])


def tabela_grupo(registros: list[dict], campos: list[str], indicador: str | None = None,
                 descricao: str = "", unidade: str = "", legenda: str = "",
                 rotulos: dict[str, str] | None = None,
                 nomes: dict[str, str] | None = None, cabecalho: str | None = None) -> dict:
    """Setores/atividades em linhas no último período, os campos em colunas.

    - o peso, quando os registros o trazem, vai na coluna ao lado do nome;
    - o resíduo vem depois das atividades e o total (pib, total, geral) fica na última
      linha, em negrito e separado;
    - as taxas ficam pintadas pelo sinal;
    - cabecalho: título da primeira coluna (padrão: o nome do campo de grupo, ex. "Setor").
    """
    chave = ultimo_periodo(registros)
    grupo = next(g for g in GRUPOS if g in registros[0])
    if any(r.get("peso") is not None for r in registros):
        campos = ["peso"] + [c for c in campos if c != "peso"]
    nomes = nomes or {}
    rotulos = {**ROTULOS_PADRAO, **(rotulos or {})}
    doperiodo = [r for r in registros if _chave_periodo(r) == chave]
    ordem = ([r for r in doperiodo if r[grupo] not in TOTAIS + ("residuo",)]
             + [r for r in doperiodo if r[grupo] == "residuo"]
             + [r for r in doperiodo if r[grupo] in TOTAIS])
    linhas = [[nomes.get(r[grupo], _nome(r[grupo]))] + [_celula(r, c) for c in campos]
              for r in ordem]
    totais = [i for i, r in enumerate(ordem) if r[grupo] in TOTAIS]
    titulo = titulo_tabela(indicador, registros, descricao, unidade) if indicador else legenda
    return tabela_livre([cabecalho or grupo.capitalize()] + [rotulos.get(c, _nome(c)) for c in campos],
                        linhas, titulo, _fonte(registros),
                        [False] + [c in TAXAS for c in campos], totais)


def _completar_tabela(tabela: dict | None, fonte: str) -> dict | None:
    """Tabelas antigas (só colunas, linhas e legenda) ganham título, fonte, sinal e totais."""
    if not tabela:
        return tabela
    tabela.setdefault("titulo", tabela.get("legenda", ""))
    tabela.setdefault("fonte", fonte)
    tabela.setdefault("sinal", [False] * len(tabela["colunas"]))
    tabela.setdefault("totais", [])
    tabela.setdefault("neutras", [])
    if not tabela["titulo"]:
        tabela["titulo"] = tabela.get("legenda", "")
    return tabela


# ------------------------------------------------------------------ seções

def analise(titulo: str, tool, registros: list[dict], leitura: str, pasta: str | Path,
            tabela: dict | None = None, outros_graficos: list[dict] | None = None,
            sem_grafico: bool = False, graficos_prontos: list[dict] | None = None,
            **opcoes_grafico) -> dict:
    """Uma seção do relatório: gráfico (skill graficos-conjuntura), leitura e tabela.

    Parâmetros:
        titulo: título da seção.
        tool: a função que gerou os registros (a docstring vira a nota metodológica).
        registros: saída da tool.
        leitura: parágrafo de leitura, na primeira pessoa do plural; só cita números que
            estão no gráfico ou na tabela da seção.
        pasta: pasta do relatório; o PNG vai para <pasta>/graficos/.
        tabela: saída de tabela_serie, tabela_grupo ou tabela_livre.
        outros_graficos: gráficos adicionais da mesma seção, cada um um dicionário com
            "registros" (e "tool", se vier de outra tool) e as opções de estilo.grafico.
        sem_grafico: True para uma seção só com texto e tabela.
        graficos_prontos: PNGs já desenhados no padrão da graficos-conjuntura (tipos que a
            skill não tem), cada um {"arquivo": caminho, "numeros": [valores anotados],
            "registros": registros de origem (para a fonte)}. O PNG é copiado para
            <pasta>/graficos/ e entra antes dos gráficos da skill; os números anotados
            entram na checagem do texto.
        opcoes_grafico: repassadas a estilo.grafico (indicador, campo, inicio...); o título
            do gráfico vai em titulo_grafico.
    """
    pasta = Path(pasta)
    (pasta / "graficos").mkdir(parents=True, exist_ok=True)
    base_png = f"graficos/{re.sub(r'[^a-z0-9]+', '-', _sem_acento(titulo).lower()).strip('-')}"
    indicador = opcoes_grafico.pop("indicador")
    pedidos = [] if sem_grafico else [{"registros": registros, **opcoes_grafico}]
    pedidos += list(outros_graficos or [])
    pngs, numeros, todos, tools = [], set(), [], [tool]
    for i, pedido in enumerate(pedidos):
        pedido = dict(pedido)
        regs = pedido.pop("registros")
        if pedido.get("tool") and pedido["tool"] not in tools:
            tools.append(pedido["tool"])
        pedido.pop("tool", None)
        pedido.pop("indicador", None)
        if "titulo_grafico" in pedido:
            pedido["titulo"] = pedido.pop("titulo_grafico")
        nome_png = f"{base_png}{'' if i == 0 else f'-{i + 1}'}.png"
        grafico(regs, indicador, arquivo=str(pasta / nome_png), **pedido)
        pngs.append(nome_png)
        numeros |= set(_numeros_grafico(regs, pedido))
        todos += regs
    for k, pronto in enumerate(graficos_prontos or []):
        destino = f"{base_png}-pronto-{k + 1}.png"
        shutil.copy(pronto["arquivo"], pasta / destino)
        pngs.insert(k, destino)
        numeros |= {fmt(v) for v in pronto.get("numeros", [])}
        todos += pronto.get("registros", [])
    todos = todos or registros
    fontes = sorted({r["fonte"] for r in todos if r.get("fonte")})
    return {
        "titulo": titulo, "grafico": pngs[0] if pngs else None, "graficos": pngs, "leitura": leitura,
        "tabela": _completar_tabela(tabela, _fonte(todos)),
        "tool": tool.__name__, "metodo": _resumo_docstring(tool),
        "tools_extras": [(t.__name__, _resumo_docstring(t)) for t in tools[1:]],
        "fontes": fontes, "numeros_grafico": sorted(numeros),
    }


def _sem_acento(texto: str) -> str:
    import unicodedata
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()


def _resumo_docstring(tool) -> str:
    """Docstring da tool, do início até a seção de parâmetros, numa linha só."""
    doc = inspect.getdoc(tool) or ""
    corpo = re.split(r"\n\s*(Parâmetros|Retorna|Sem parâmetros)", doc)[0]
    return " ".join(l.strip().lstrip("- ") for l in corpo.splitlines() if l.strip())


def _numeros_grafico(registros, opcoes) -> list[str]:
    """Números anotados no gráfico: os valores do último período no campo desenhado."""
    campo = opcoes.get("campo")
    campos = [campo] if isinstance(campo, str) else list(campo or [])
    if any("contribuicao" in r for r in registros):
        campos = ["contribuicao"]
    chave = ultimo_periodo(registros)
    return sorted({fmt(r[c]) for r in registros if _chave_periodo(r) == chave
                   for c in campos if r.get(c) is not None})


# ------------------------------------------------------------------ verificação

_NUMERO = re.compile(r"[−-]?\d{1,3}(?:\.\d{3})+,\d+|[−-]?\d+,\d+")


def verificar(dados: dict) -> list[str]:
    """Lista os números do texto que não aparecem em nenhum gráfico ou tabela.

    Confere os decimais com vírgula do resumo e das leituras, sem sinal (o texto diz
    "recuo de 0,4%" para um −0,4 da tabela).
    """
    def limpo(n: str) -> str:
        return n.lstrip("−-")

    permitidos = set()
    tabelas = [dados.get("tabela_resumo")] + [a.get("tabela") for a in dados["analises"]]
    for t in tabelas:
        if t:
            permitidos |= {limpo(c) for linha in t["linhas"] for c in linha}
    for a in dados["analises"]:
        permitidos |= {limpo(n) for n in a["numeros_grafico"]}

    problemas = []
    textos = [("Resumo", p) for p in dados["resumo"]] + \
             [(a["titulo"], a["leitura"]) for a in dados["analises"]]
    for onde, texto in textos:
        for n in _NUMERO.findall(texto):
            if limpo(n) not in permitidos:
                problemas.append(f"{onde}: {n} não está em gráfico nem tabela do relatório")
    return problemas


# ------------------------------------------------------------------ metodologia e fontes

def _metodologia(analises: list[dict]) -> list[dict]:
    """Uma entrada por tool, com as seções que a usam."""
    por_tool: dict[str, dict] = {}
    for a in analises:
        for nome, metodo in [(a["tool"], a["metodo"])] + [tuple(x) for x in a.get("tools_extras", [])]:
            item = por_tool.setdefault(nome, {"secoes": [], "metodo": metodo})
            if a["titulo"] not in item["secoes"]:
                item["secoes"].append(a["titulo"])
    return [{"analise": "; ".join(v["secoes"]), "tool": f"`{k}`", "metodo": v["metodo"]}
            for k, v in por_tool.items()]


def _fontes_por_tabela(fontes: list[str]) -> list[str]:
    """Desdobra 'IBGE, SIDRA, tabelas 1620 e 1846' em uma linha por tabela ou série."""
    saida = []
    partes = [x.strip() for f in fontes for x in f.split(";") if x.strip()]
    for f in partes:
        m = re.match(r"(.*?)(tabelas?|séries?) (.+)", f)
        if not m:
            saida.append(f)
            continue
        base, tipo, codigos = m.groups()
        singular = "tabela" if tipo.startswith("tabela") else "série"
        # nota final entre parênteses, ex. "(variáveis 63 e 66)": acompanha os códigos, não é dividida
        nota = re.search(r"\s*\(.*\)\s*$", codigos)
        sufixo = nota.group(0) if nota else ""
        codigos = codigos[:nota.start()] if nota else codigos
        for cod in re.split(r",\s*|\s+e\s+", codigos):
            saida.append(f"{base}{singular} {cod.strip()}{sufixo}")
    return sorted(set(saida))


# ------------------------------------------------------------------ geração

def gerar(pasta: str | Path, indicador: str, registros_periodo: list[dict],
          resumo: list[str], analises: list[dict], autor: str = "Análise Macro",
          tabela_resumo: dict | None = None, formatos: tuple[str, ...] = ("html", "typst"),
          nome: str | None = None, titulo: str | None = None) -> list[Path]:
    """Confere os números, escreve os dados e renderiza o relatório em HTML e PDF.

    Parâmetros:
        pasta: pasta de saída (recebe o .qmd, os dados, os gráficos e os arquivos finais).
        indicador: nome do indicador ("PIB", "IPCA").
        registros_periodo: registros de uma tool que definem o último período (o título).
        resumo: exatamente três pontos com as principais taxas.
        analises: lista de seções feitas com analise(...).
        autor: autor exibido no topo.
        tabela_resumo: tabela que sustenta os números do resumo.
        formatos: formatos do Quarto ("html", "typst").
        nome: nome-base dos arquivos finais; padrão: relatorio-<indicador>-<período>.
        titulo: título do relatório; padrão: "<indicador> de <período>".

    Retorna:
        Caminhos dos arquivos gerados (.html e .pdf).
    """
    if len(resumo) != 3:
        raise ValueError("o resumo tem exatamente três pontos")
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)

    fontes = sorted({f for a in analises for f in a["fontes"]})
    tabela_resumo = _completar_tabela(tabela_resumo, "; ".join(fontes))
    dados = {
        "indicador": indicador,
        "resumo": resumo,
        "tabela_resumo": tabela_resumo,
        "analises": analises,
        "metodologia": _metodologia(analises),
        "fontes": _fontes_por_tabela(fontes),
        "coleta": dt.date.today().strftime("%d/%m/%Y"),
    }
    problemas = verificar(dados)
    if problemas:
        raise ValueError("números sem lastro no relatório:\n  " + "\n  ".join(problemas))

    titulo = titulo or titulo_relatorio(indicador, registros_periodo)
    nome = nome or f"relatorio-{_sem_acento(indicador).lower()}-{ultimo_periodo(registros_periodo)}"
    (pasta / "dados.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    hoje = dt.date.today()
    (pasta / "_relatorio.yml").write_text(
        f'title: "{titulo}"\n'
        f'subtitle: "Relatório de conjuntura"\n'
        f'author: "{autor}"\n'
        f'date: "{hoje.isoformat()}"\n'
        f'date-format: "D [de] MMMM [de] YYYY"\n',
        encoding="utf-8")
    shutil.copy(PASTA_SKILL / "relatorio.qmd", pasta / f"{nome}.qmd")
    shutil.copytree(PASTA_SKILL / "assets", pasta / "assets", dirs_exist_ok=True)

    gerados = []
    for formato in formatos:
        subprocess.run(["quarto", "render", f"{nome}.qmd", "--to", formato],
                       cwd=pasta, check=True)
        gerados.append(pasta / f"{nome}.{'pdf' if formato == 'typst' else formato}")
    return gerados
