"""Padrão dos gráficos de conjuntura da Análise Macro.

Uso:
    from estilo import grafico
    grafico(registros, "PIB")             # registros = saída de uma tool

O tipo de gráfico sai dos campos dos registros:
    contribuicao                      -> barras empilhadas, total como losango
    margem                            -> barras
    vários setores/componentes        -> painéis lado a lado
    demais (nível, taxa no tempo)     -> linha (até duas séries)
"""

from __future__ import annotations

import re
import unicodedata

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from matplotlib.ticker import FuncFormatter

# ------------------------------------------------------------------ paleta (única permitida)
NAVY = "#1c2d4f"    # série principal e títulos
CIANO = "#18a0d7"   # segunda série
AMBAR = "#f59e0b"   # só para destacar o último valor
CINZA = "#64748b"   # textos secundários
GRADE = "#dbe6f0"   # grade
FUNDO = "#ffffff"   # fundo branco, legível em qualquer lugar
PALETA = {NAVY, CIANO, AMBAR, CINZA, GRADE, FUNDO}

# Preenchimentos para empilhadas: só cores da paleta, variando com hachura
ESTILOS_BARRA = [
    dict(color=NAVY),
    dict(color=CIANO),
    dict(color=CINZA),
    dict(facecolor=GRADE, edgecolor=NAVY, hatch="////", linewidth=0),
    dict(facecolor=GRADE, edgecolor=CIANO, hatch="\\\\\\\\", linewidth=0),
    dict(facecolor=GRADE, edgecolor=CINZA, hatch="....", linewidth=0),
    dict(facecolor=FUNDO, edgecolor=NAVY, hatch="xxxx", linewidth=0),
    dict(facecolor=FUNDO, edgecolor=CIANO, hatch="xxxx", linewidth=0),
    dict(facecolor=FUNDO, edgecolor=CINZA, hatch="xxxx", linewidth=0),
]

LARGURA_PX, ALTURA_PX, DPI = 1170, 540, 100

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

NOMES = {
    "pib": "PIB", "va": "Valor adicionado", "agropecuaria": "Agropecuária",
    "industria": "Indústria", "servicos": "Serviços", "impostos": "Impostos",
    "extrativa": "Extrativa", "transformacao": "Transformação", "eletricidade": "Eletricidade",
    "construcao": "Construção", "comercio": "Comércio", "transporte": "Transporte",
    "informacao": "Informação", "financeiro": "Financeiro", "imobiliario": "Imobiliário",
    "outros_servicos": "Outros serviços", "adm_publica": "Adm. pública",
    "familias": "Famílias", "governo": "Governo", "fbcf": "FBCF", "estoques": "Estoques",
    "exportacao": "Exportação", "importacao": "Importação", "residuo": "Resíduo",
    "margem": "Margem", "interanual": "Interanual", "acumulada_4t": "Acumulada em 4 trimestres",
    "acumulada_ano": "Acumulada no ano", "taxa_investimento": "Taxa de investimento",
    "valor": "Valor", "total": "Total",
    # PMC
    "restrito": "Varejo restrito", "ampliado": "Varejo ampliado",
    "combustiveis": "Combustíveis", "hiper_alimentos": "Hiper e supermercados",
    "tecidos_vestuario": "Tecidos e vestuário", "moveis_eletro": "Móveis e eletro",
    "farmacia_perfumaria": "Farmácia e perfumaria", "livros_papelaria": "Livros e papelaria",
    "informatica_escritorio": "Informática e escritório",
    "outros_pessoal_domestico": "Outros artigos", "veiculos_pecas": "Veículos e peças",
    "material_construcao": "Material de construção", "atacado_alimentos": "Atacado alimentar",
    "acumulada_12m": "Acumulada em 12 meses", "indice": "Índice",
    "mm3": "Média móvel de 3 meses", "mm6": "Média móvel de 6 meses",
    "volume": "Volume", "receita": "Receita nominal", "difusao": "Difusão",
}

UNIDADES = {
    "contribuicao": "p.p.", "margem": "%", "interanual": "%", "acumulada_4t": "%",
    "acumulada_ano": "%", "taxa_investimento": "% do PIB", "valor": "índice",
    "acumulada_12m": "%", "indice": "índice", "mm3": "índice", "mm6": "índice",
    "difusao": "%",
}

DESCRICOES = {
    "contribuicao": "Contribuição para a variação interanual",
    "margem": "Variação contra o período anterior, com ajuste sazonal",
    "acumulada_12m": "Variação acumulada em 12 meses",
    "indice": "Número-índice com ajuste sazonal",
    "mm3": "Médias móveis do número-índice com ajuste sazonal",
    "difusao": "Parcela dos segmentos com variação interanual positiva",
    "interanual": "Variação contra o mesmo período do ano anterior",
    "acumulada_4t": "Variação acumulada em 4 trimestres",
    "acumulada_ano": "Variação acumulada no ano",
    "taxa_investimento": "FBCF sobre o PIB, acumulados em 4 trimestres",
    "valor": "Nível",
}

CAMPOS_PERIODO = ("trimestre", "mes", "data")
CAMPOS_GRUPO = ("setor", "componente", "atividade", "recorte")
TOTAIS = ("pib", "total", "geral")
CAMPOS_TEXTO = {"fonte", "ano", "trimestres_divulgados"}


# ------------------------------------------------------------------ formatação

def fmt(valor: float, casas: int = 1) -> str:
    """Vírgula decimal e ponto de milhar: 1.98 -> '2,0', 3790 -> '3.790,0'; zero sem sinal."""
    texto = f"{valor:,.{casas}f}"
    if float(texto.replace(",", "")) == 0:
        texto = f"{0:.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def periodo(registro: dict) -> str:
    """Rótulo do período conforme a frequência: 2026T2 (trimestral) ou set/2026 (mensal)."""
    if "trimestre" in registro:
        t = str(registro["trimestre"])
        return f"{t[:4]}T{int(t[4:])}"
    bruto = str(registro.get("mes") or registro.get("data"))
    if "/" in bruto:                       # SGS: DD/MM/AAAA
        _, mes, ano = bruto.split("/")
    elif "-" in bruto:                     # AAAA-MM(-DD)
        ano, mes = bruto.split("-")[:2]
    else:                                  # AAAAMM
        ano, mes = bruto[:4], bruto[4:6]
    return f"{MESES[int(mes) - 1]}/{ano}"


def _chave_periodo(registro: dict) -> str:
    rotulo = periodo(registro)
    if "T" in rotulo:
        return rotulo
    mes, ano = rotulo.split("/")
    return f"{ano}{MESES.index(mes) + 1:02d}"


LOG: list = []     # [True] quando grafico(log=True): eixo y em escala logarítmica
SOMBRA: list = []  # (início, fim, rótulo) passado a grafico(sombra=...), vale só naquela chamada


def _escala(ax):
    """Escala logarítmica no eixo y, com os rótulos no formato da casa."""
    if LOG:
        from matplotlib.ticker import LogLocator
        ax.set_yscale("log")
        ax.yaxis.set_major_locator(LogLocator(base=10, subs=(1.0, 2.0, 5.0)))
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
        ax.yaxis.set_minor_formatter(FuncFormatter(lambda v, _: ""))


def _sombrear(ax, registros):
    """Faixa cinza-clara sobre os períodos de SOMBRA (ex.: coleta por telefone)."""
    if not SOMBRA:
        return
    inicio, fim, rotulo = SOMBRA
    pos = [i for i, r in enumerate(registros) if inicio <= _chave_periodo(r) <= fim]
    if not pos:
        return
    ax.axvspan(min(pos) - 0.5, max(pos) + 0.5, color=GRADE, alpha=0.7, zorder=0, linewidth=0)
    if rotulo:
        ax.text((min(pos) + max(pos)) / 2, 1.0, rotulo, transform=ax.get_xaxis_transform(),
                ha="center", va="bottom", fontsize=7.5, color=CINZA)


NOMES_LOCAIS: dict[str, str] = {}  # nomes passados a grafico(nomes=...), valem só naquela chamada


def _nome(chave: str) -> str:
    if chave in NOMES_LOCAIS:
        return NOMES_LOCAIS[chave]
    return NOMES.get(chave, chave.replace("_", " ").capitalize())


def _grupo(registros: list[dict]) -> str | None:
    """Campo que separa as séries: o primeiro com mais de um valor distinto."""
    for g in CAMPOS_GRUPO:
        if g in registros[0] and len({r.get(g) for r in registros}) > 1:
            return g
    return None


def _slug(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")


def _campos_numericos(registros: list[dict]) -> list[str]:
    campos = []
    for r in registros:
        for k, v in r.items():
            if k in CAMPOS_PERIODO or k in CAMPOS_GRUPO or k in CAMPOS_TEXTO or k == "peso":
                continue
            if isinstance(v, (int, float)) and k not in campos:
                campos.append(k)
    return campos


def _fonte(registros: list[dict]) -> str:
    fontes = sorted({x.strip() for r in registros if r.get("fonte")
                     for x in r["fonte"].split(";") if x.strip()})
    if not fontes:
        raise ValueError("os registros não trazem o campo 'fonte'; a tool precisa informá-la")
    codigos: dict[tuple[str, str], list[str]] = {}
    soltas = []
    for f in fontes:
        m = re.match(r"(.*?)(tabelas?|séries?) (.+)", f)
        if not m:
            soltas.append(f)
            continue
        base, tipo, resto = m.groups()
        tipo = "tabela" if tipo.startswith("tabela") else "série"
        for c in re.split(r",\s*|\s+e\s+", resto):
            if c.strip() not in codigos.setdefault((base, tipo), []):
                codigos[(base, tipo)].append(c.strip())
    partes = []
    for (base, tipo), cs in codigos.items():
        cs = sorted(cs)
        lista = cs[0] if len(cs) == 1 else ", ".join(cs[:-1]) + " e " + cs[-1]
        plural = {"tabela": "tabelas", "série": "séries"}[tipo] if len(cs) > 1 else tipo
        partes.append(f"{base}{plural} {lista}")
    return "; ".join(partes + soltas)


# ------------------------------------------------------------------ moldura comum

def _figura(ncols: int = 1, nrows: int = 1):
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "axes.unicode_minus": False,
    })
    fig, eixos = plt.subplots(nrows, ncols, figsize=(LARGURA_PX / DPI, ALTURA_PX / DPI),
                              dpi=DPI, sharey=True, squeeze=False)
    fig.patch.set_facecolor(FUNDO)
    eixos = [ax for linha in eixos for ax in linha]
    for ax in eixos:
        ax.set_facecolor(FUNDO)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        for lado in ("left", "bottom"):
            ax.spines[lado].set_color(CINZA)
        ax.tick_params(colors=CINZA, labelsize=9)
        ax.grid(axis="y", color=GRADE, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    return fig, eixos


def _moldura(fig, titulo: str, subtitulo: str, fonte: str, legenda: bool = False):
    fig.text(0.012, 0.955, titulo, ha="left", va="top", fontsize=17, fontweight="bold", color=NAVY)
    fig.text(0.012, 0.885, subtitulo, ha="left", va="top", fontsize=10.5, color=CINZA)
    fig.text(0.012, 0.025, f"Elaboração: Análise Macro · dados: {fonte}",
             ha="left", va="bottom", fontsize=8.5, color=CINZA)
    topo = 0.74 if legenda else 0.82
    fig.subplots_adjust(left=0.06, right=0.95, top=topo, bottom=0.14, wspace=0.12)


def _rotulos_x(ax, rotulos: list[str], maximo: int = 12):
    passo = max(1, -(-len(rotulos) // maximo))
    posicoes = list(range(len(rotulos) - 1, -1, -passo))[::-1]  # o último período sempre rotulado
    ax.set_xticks(posicoes)
    ax.set_xticklabels([rotulos[i] for i in posicoes])


def _anotar_ultimo(ax, x, y, texto: str | None = None, deslocamento=(6, 0)):
    ax.scatter([x], [y], color=AMBAR, s=36, zorder=6, edgecolor="none")
    ax.annotate(texto or fmt(y), (x, y), xytext=deslocamento, textcoords="offset points",
                ha="left", va="center", fontsize=10, fontweight="bold", color=NAVY, zorder=7)


# ------------------------------------------------------------------ tipos

def _linha(registros, indicador, campos, titulo, subtitulo, fonte, arquivo):
    registros = sorted(registros, key=_chave_periodo)
    rotulos = [periodo(r) for r in registros]
    fig, (ax,) = _figura()
    pontas = []
    for campo, cor, estilo_linha in zip(campos[:3], (NAVY, CIANO, CINZA), ("-", "-", "--")):
        pontos = [(i, r[campo]) for i, r in enumerate(registros) if r.get(campo) is not None]
        xs, ys = zip(*pontos)
        ax.plot(xs, ys, color=cor, linestyle=estilo_linha,
                linewidth=2.2 if cor == NAVY else 1.8, label=_nome(campo))
        pontas.append((xs[-1], ys[-1], cor))
    # pontas próximas: espalha os rótulos na vertical, na ordem dos valores
    ordem = sorted(range(len(pontas)), key=lambda i: pontas[i][1])
    passo = 9
    for posicao, i in enumerate(ordem):
        x, y, cor = pontas[i]
        dy = 0 if len(pontas) == 1 else (posicao - (len(pontas) - 1) / 2) * 2 * passo / max(1, len(pontas) - 1)
        _anotar_ultimo(ax, x, y, deslocamento=(6, dy))
        ax.texts[-1].set_color(cor)
    _sombrear(ax, registros)
    _escala(ax)
    _rotulos_x(ax, rotulos)
    ax.set_xlim(-0.5, len(rotulos) + 1.5)
    if len(campos) > 1:
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, frameon=False,
                  fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, titulo, subtitulo, fonte, legenda=len(campos) > 1)
    return _salvar(fig, arquivo)


def _barras(registros, indicador, campo, titulo, subtitulo, fonte, arquivo):
    registros = sorted([r for r in registros if r.get(campo) is not None], key=_chave_periodo)
    rotulos = [periodo(r) for r in registros]
    valores = [r[campo] for r in registros]
    fig, (ax,) = _figura()
    cores = [NAVY] * (len(valores) - 1) + [AMBAR]
    ax.bar(range(len(valores)), valores, color=cores, width=0.7)
    ax.axhline(0, color=CINZA, linewidth=0.8)
    ult = valores[-1]
    ax.annotate(fmt(ult), (len(valores) - 1, ult), xytext=(0, 5 if ult >= 0 else -5),
                textcoords="offset points", ha="center", va="bottom" if ult >= 0 else "top",
                fontsize=10, fontweight="bold", color=NAVY)
    _rotulos_x(ax, rotulos)
    _moldura(fig, titulo, subtitulo, fonte)
    return _salvar(fig, arquivo)


def _empilhadas(registros, indicador, titulo, subtitulo, fonte, arquivo):
    grupo = _grupo(registros)
    total_nome = next((t for t in TOTAIS if any(r[grupo] == t for r in registros)), None)
    periodos = sorted({_chave_periodo(r) for r in registros})
    rotulo_de = {_chave_periodo(r): periodo(r) for r in registros}
    componentes = []
    for r in registros:
        if r[grupo] != total_nome and r[grupo] not in componentes:
            componentes.append(r[grupo])
    valor = {(_chave_periodo(r), r[grupo]): r["contribuicao"] for r in registros}

    fig, (ax,) = _figura()
    base_pos = [0.0] * len(periodos)
    base_neg = [0.0] * len(periodos)
    alcas = []
    for comp, estilo in zip(componentes, ESTILOS_BARRA):
        vals = [valor.get((p, comp), 0.0) or 0.0 for p in periodos]
        bases = [bp if v >= 0 else bn for v, bp, bn in zip(vals, base_pos, base_neg)]
        ax.bar(range(len(periodos)), vals, bottom=bases, width=0.72, **estilo)
        for i, v in enumerate(vals):
            if v >= 0:
                base_pos[i] += v
            else:
                base_neg[i] += v
        alcas.append(Patch(label=_nome(comp), **estilo))
    ax.axhline(0, color=CINZA, linewidth=0.8)

    if total_nome:
        totais = [valor.get((p, total_nome)) for p in periodos]
        xs = [i for i, v in enumerate(totais) if v is not None]
        ys = [totais[i] for i in xs]
        ax.scatter(xs[:-1], ys[:-1], marker="D", s=46, color=NAVY, edgecolor=GRADE,
                   linewidth=1.2, zorder=5)
        ax.scatter([xs[-1]], [ys[-1]], marker="D", s=70, color=AMBAR, edgecolor=NAVY,
                   linewidth=1.0, zorder=6)
        ax.annotate(fmt(ys[-1]), (xs[-1], ys[-1]), xytext=(9, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=10.5, fontweight="bold", color=NAVY, zorder=7)
        alcas.append(Line2D([], [], marker="D", linestyle="none", color=NAVY,
                            markeredgecolor=GRADE, markersize=7, label=_nome(total_nome) if total_nome == "total" else f"{_nome(total_nome)} (total)"))

    _rotulos_x(ax, [rotulo_de[p] for p in periodos])
    ax.set_xlim(-0.6, len(periodos) - 0.4 + 0.8)
    if len(componentes) > len(ESTILOS_BARRA):
        raise ValueError(f"no máximo {len(ESTILOS_BARRA)} componentes nas barras empilhadas")
    ax.legend(handles=alcas, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=min(len(alcas), 6),
              frameon=False, fontsize=9, labelcolor=CINZA, handlelength=1.2, columnspacing=1.2)
    _moldura(fig, titulo, subtitulo, fonte, legenda=True)
    return _salvar(fig, arquivo)


def _paineis(registros, indicador, campos, titulo, subtitulo, fonte, arquivo, maximo=12):
    """Um painel por grupo, mesmo eixo y; até duas séries por painel (navy e ciano)."""
    grupo = _grupo(registros)
    grupos = []
    for r in registros:
        if r[grupo] not in grupos:
            grupos.append(r[grupo])
    grupos = grupos[:maximo]
    nrows = 1 if len(grupos) <= 5 else 2
    ncols = -(-len(grupos) // nrows)
    fig, eixos = _figura(ncols, nrows)
    for ax in eixos[len(grupos):]:
        ax.set_visible(False)
    duas = len(campos) > 1
    for ax, g in zip(eixos, grupos):
        serie = sorted([r for r in registros if r[grupo] == g], key=_chave_periodo)
        if not any(r.get(campos[0]) is not None for r in serie):
            ax.set_title(f"{_nome(g)} (sem dados)", loc="left", fontsize=9.5, color=CINZA)
            continue
        pequeno = not duas  # uma série: o último valor vai no título do painel
        ultimo_v = next((r[campos[0]] for r in reversed(serie) if r.get(campos[0]) is not None), None)
        ax.set_title(f"{_nome(g)}\n{fmt(ultimo_v)}" if pequeno else _nome(g), loc="left",
                     fontsize=10.5 if nrows == 1 else 8.5, fontweight="bold", color=NAVY,
                     linespacing=1.3)
        valores = [r[c] for r in serie for c in campos[:2] if r.get(c) is not None]
        if min(valores) <= 0 <= max(valores):
            ax.axhline(0, color=CINZA, linewidth=0.6)
        ultimos = [serie[-1].get(c) for c in campos[:2] if serie[-1].get(c) is not None]
        for k, campo in enumerate(campos[:2]):
            cor = (NAVY, CIANO)[k] if duas else (CIANO if g in TOTAIS else NAVY)
            pontos = [(i, r[campo]) for i, r in enumerate(serie) if r.get(campo) is not None]
            xs, ys = zip(*pontos)
            ax.plot(xs, ys, color=cor, linewidth=1.8, label=_nome(campo))
            if pequeno:
                ax.scatter([xs[-1]], [ys[-1]], color=AMBAR, s=30, zorder=6, edgecolor="none")
                continue
            dy = 12 if (not duas or ys[-1] >= max(ultimos)) else -12
            _anotar_ultimo(ax, xs[-1], ys[-1], deslocamento=(-4, dy))
            ax.texts[-1].set_ha("right")
            if duas:
                ax.texts[-1].set_color(cor)
        _sombrear(ax, serie)
        _escala(ax)
        rotulos = [periodo(r) for r in serie]
        ax.set_xticks([0, len(rotulos) - 1])
        ax.set_xticklabels([rotulos[0], rotulos[-1]], fontsize=8 if nrows > 1 else 8.5)
        ax.get_xticklabels()[0].set_ha("left")
        ax.get_xticklabels()[-1].set_ha("right")
    if duas:
        eixos[0].legend(loc="lower left", bbox_to_anchor=(0, 1.12), ncol=2, frameon=False,
                        fontsize=9.5, labelcolor=CINZA)
    _moldura(fig, titulo, subtitulo, fonte)
    fig.subplots_adjust(top=0.70 if duas else (0.74 if nrows > 1 else 0.76),
                        hspace=0.75 if nrows > 1 else 0.45)
    return _salvar(fig, arquivo)


def _categorias(registros, indicador, campo, titulo, subtitulo, fonte, arquivo):
    """Barras horizontais de um período só, uma por grupo, do maior valor para o menor.

    Sem âmbar (não há último período); o valor de cada barra fica ao lado dela.
    """
    grupo = next(g for g in CAMPOS_GRUPO if g in registros[0])
    chave = max(_chave_periodo(r) for r in registros)
    linhas = sorted([r for r in registros if _chave_periodo(r) == chave and r.get(campo) is not None],
                    key=lambda r: r[campo])
    fig, (ax,) = _figura()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color=GRADE, linewidth=0.8)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt(v)))
    ys = range(len(linhas))
    valores = [r[campo] for r in linhas]
    ax.barh(list(ys), valores, color=[NAVY if v >= 0 else CINZA for v in valores], height=0.7)
    ax.axvline(0, color=CINZA, linewidth=0.8)
    ax.set_yticks(list(ys))
    ax.set_yticklabels([_nome(r[grupo]) for r in linhas], fontsize=7.5 if len(linhas) > 15 else 9)
    alcance = max(valores) - min(min(valores), 0)
    for y, v in zip(ys, valores):
        ax.annotate(fmt(v), (v, y), xytext=(3 if v >= 0 else -3, 0), textcoords="offset points",
                    ha="left" if v >= 0 else "right", va="center",
                    fontsize=7 if len(linhas) > 15 else 8.5, color=NAVY)
    ax.set_xlim(min(min(valores), 0) - 0.04 * alcance, max(valores) + 0.1 * alcance)
    _moldura(fig, titulo, subtitulo, fonte)
    fig.subplots_adjust(left=0.08)
    return _salvar(fig, arquivo)


def _salvar(fig, arquivo):
    fig.savefig(arquivo, dpi=DPI, facecolor=FUNDO)
    plt.close(fig)
    return arquivo


# ------------------------------------------------------------------ titulo automático

def _titulo_automatico(registros, indicador, tipo, campo):
    """Leitura simples do último período, usada quando o título não é passado."""
    ultimo = max(_chave_periodo(r) for r in registros)
    rot = next(periodo(r) for r in registros if _chave_periodo(r) == ultimo)
    if tipo == "empilhadas":
        grupo = _grupo(registros)
        comps = [r for r in registros if _chave_periodo(r) == ultimo
                 and r[grupo] not in TOTAIS + ("residuo",)]
        maior = max(comps, key=lambda r: r["contribuicao"])
        return f"{_nome(maior[grupo])} puxa o {indicador} em {rot}"
    vals = [r for r in registros if _chave_periodo(r) == ultimo and r.get(campo) is not None]
    v = vals[-1][campo]
    verbo = "cresce" if v > 0 else "recua" if v < 0 else "fica estável"
    return f"{indicador} {verbo} {fmt(abs(v))}{'%' if UNIDADES.get(campo) == '%' else ''} em {rot}"


# ------------------------------------------------------------------ entrada única

def grafico(registros: list[dict], indicador: str, *, titulo: str | None = None,
            campo: str | list[str] | None = None, tipo: str | None = None,
            unidade: str | None = None, inicio: str | None = None,
            arquivo: str | None = None, descricao: str | None = None,
            nomes: dict[str, str] | None = None,
            sombra: tuple[str, str, str] | None = None, log: bool = False) -> str:
    """Desenha o gráfico de conjuntura no padrão Análise Macro e devolve o caminho do PNG.

    Parâmetros:
        registros: lista de registros devolvida por uma tool (com campo 'fonte').
        indicador: nome do indicador (ex.: "PIB", "IPCA", "Produção industrial").
        titulo: a leitura do gráfico (ex.: "Exportações puxam a demanda"). Se omitido,
            gera uma leitura simples a partir do último período.
        campo: campo numérico a desenhar, ou uma lista: até três séries na linha (navy,
            ciano e cinza tracejado) e até duas em cada painel. Padrão: o
            primeiro campo numérico dos registros.
        tipo: "linha", "barras", "empilhadas", "paineis" ou "categorias" (barras
            horizontais de um período só, uma por grupo, ex.: estados). Padrão: deduzido.
        unidade: unidade do subtítulo (%, p.p., índice, R$ milhões). Padrão: pelo campo.
        inicio: primeiro período a mostrar, no formato da chave (AAAATT ou AAAAMM).
        arquivo: caminho do PNG. Padrão: <indicador>-<tipo>.png na pasta atual.
        descricao: o que é a medida, no subtítulo. Padrão: pelo campo.
        nomes: rótulos próprios para grupos e campos (ex.: {"familias": "Prestados às
            famílias"}), quando o nome curto coincide com o de outro indicador.
        sombra: (início, fim, rótulo) de um intervalo a sombrear nas linhas e nos painéis,
            ex.: ("202003", "202106", "coleta por telefone").
        log: True para o eixo y em escala logarítmica (séries de ordens de grandeza
            diferentes, como os juros do rotativo e do consignado); o subtítulo avisa.
    """
    if not registros:
        raise ValueError("lista de registros vazia")
    NOMES_LOCAIS.clear()
    NOMES_LOCAIS.update(nomes or {})
    SOMBRA[:] = list(sombra) if sombra else []
    LOG[:] = [True] if log else []
    if log and descricao:
        descricao = f"{descricao} (escala logarítmica)"
    try:
        return _grafico(registros, indicador, titulo, campo, tipo, unidade, inicio, arquivo,
                        descricao)
    finally:
        NOMES_LOCAIS.clear()
        SOMBRA.clear()
        LOG.clear()


def _grafico(registros, indicador, titulo, campo, tipo, unidade, inicio, arquivo, descricao):
    fonte = _fonte(registros)
    if inicio:
        registros = [r for r in registros if _chave_periodo(r) >= inicio]

    numericos = _campos_numericos(registros)
    campos = [campo] if isinstance(campo, str) else list(campo or numericos[:1])
    tem_grupo = _grupo(registros) is not None
    if tipo is None:
        if "contribuicao" in numericos:
            tipo = "empilhadas"
        elif campos[0] == "margem" and not tem_grupo:
            tipo = "barras"
        elif tem_grupo:
            tipo = "paineis"
        else:
            tipo = "linha"
    if tipo == "empilhadas":
        campos = ["contribuicao"]

    principal = campos[0]
    unidade = unidade or UNIDADES.get(principal, "")
    descricao = descricao or DESCRICOES.get(principal, _nome(principal))
    subtitulo = f"{descricao} · {indicador}, em {unidade}" if unidade else f"{descricao} · {indicador}"
    titulo = titulo or _titulo_automatico(registros, indicador, tipo, principal)
    arquivo = arquivo or f"{_slug(indicador)}-{tipo}.png"

    if tipo == "empilhadas":
        return _empilhadas(registros, indicador, titulo, subtitulo, fonte, arquivo)
    if tipo == "barras":
        return _barras(registros, indicador, principal, titulo, subtitulo, fonte, arquivo)
    if tipo == "categorias":
        return _categorias(registros, indicador, principal, titulo, subtitulo, fonte, arquivo)
    if tipo == "paineis":
        return _paineis(registros, indicador, campos, titulo, subtitulo, fonte, arquivo)
    return _linha(registros, indicador, campos, titulo, subtitulo, fonte, arquivo)
