"""Tools para coletar e analisar a PNAD Contínua mensal (trimestre móvel, IBGE).

Os códigos de tabelas, variáveis e classificações seguem o Anexo A (anexos/anexo-sidra-pnad.md) e as
fórmulas seguem o Anexo B (anexos/anexo-analises-pnad.md). O desenho é o das aulas anteriores
(pib_tools, pmc_tools, pms_tools, pimpf_tools): registros em lista de dicionários, sem
DataFrame, e o campo "fonte" em cada registro.

O período é o último mês do trimestre móvel: "202609" é julho a setembro de 2026. Cada
trimestre móvel se compara com o de três meses antes (t-3) e com o mesmo trimestre do ano
anterior (t-12); nunca com o do mês anterior (t-1), que tem dois meses em comum.
"""

import time
from pathlib import Path
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto: pacote comum/
from comum import datas, rede, taxas  # noqa: E402
from comum import x13 as comum_x13  # noqa: E402

URL_SIDRA = ("https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/"
             "{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]")
FIM_ABERTO = "209912"      # traz até o último trimestre móvel divulgado
INICIO_SERIE = "201203"    # janeiro a março de 2012 (a informalidade começa em 201512)

# Nome -> (tabela, variável, classificação, categoria, unidade), Anexo A
INDICADORES = {
    "populacao": (6022, 606, None, None, "mil pessoas"),
    "pia": (6318, 1641, 629, 32385, "mil pessoas"),
    "forca_trabalho": (6318, 1641, 629, 32386, "mil pessoas"),
    "ocupados": (6318, 1641, 629, 32387, "mil pessoas"),
    "desocupados": (6318, 1641, 629, 32446, "mil pessoas"),
    "fora_forca": (6318, 1641, 629, 32447, "mil pessoas"),
    "forca_potencial": (6438, 1641, 604, 31752, "mil pessoas"),
    "desalentados": (6438, 1641, 604, 46254, "mil pessoas"),
    "subocupados": (6438, 1641, 604, 31751, "mil pessoas"),
    "com_carteira": (6320, 4090, 11913, 31722, "mil pessoas"),
    "sem_carteira": (6320, 4090, 11913, 31723, "mil pessoas"),
    "conta_propria": (6320, 4090, 11913, 96171, "mil pessoas"),
    "desocupacao": (6381, 4099, None, None, "%"),
    "participacao": (5944, 4096, None, None, "%"),
    "nivel_ocupacao": (6379, 4097, None, None, "%"),
    "informalidade": (8513, 12466, None, None, "%"),
    "subocupacao": (6785, 9819, None, None, "%"),
    "desalento": (6807, 9869, None, None, "%"),
    "desocupacao_subocupacao": (6439, 4114, None, None, "%"),
    "desocupacao_potencial": (6440, 4116, None, None, "%"),
    "subutilizacao": (6441, 4118, None, None, "%"),
    "rendimento_habitual": (6390, 5933, None, None, "R$, real"),
    "rendimento_habitual_nominal": (6390, 5929, None, None, "R$, nominal"),
    "rendimento_efetivo": (6387, 5935, None, None, "R$, real"),
    "massa_habitual": (6392, 6293, None, None, "R$ milhões, real"),
    "massa_habitual_nominal": (6392, 6288, None, None, "R$ milhões, nominal"),
    "rendimento_com_carteira": (6389, 5932, 11913, 31722, "R$, real"),
    "rendimento_sem_carteira": (6389, 5932, 11913, 31723, "R$, real"),
    "rendimento_conta_propria": (6389, 5932, 11913, 96171, "R$, real"),
}

ESTRUTURA = ["populacao", "pia", "forca_trabalho", "ocupados", "desocupados", "fora_forca",
             "forca_potencial", "desalentados", "subocupados"]
TAXAS = ["desocupacao", "participacao", "nivel_ocupacao", "informalidade"]
SUBUTILIZACAO = ["desocupacao", "subocupacao", "desalento", "desocupacao_subocupacao",
                 "desocupacao_potencial", "subutilizacao"]
RENDA = ["rendimento_habitual", "rendimento_efetivo", "massa_habitual"]
RENDA_POSICAO = ["rendimento_com_carteira", "rendimento_sem_carteira", "rendimento_conta_propria"]
POSICOES = ["com_carteira", "sem_carteira", "conta_propria"]


# ---------------------------------------------------------------- auxiliares

_deslocar = datas.deslocar_mes


_taxa = taxas.taxa


def _diferenca(atual: float | None, base: float | None) -> float | None:
    """Diferença em pontos percentuais, ou None se faltar algum termo."""
    if atual is None or base is None:
        return None
    return round(atual - base, 2)


def _eh_taxa(indicador: str) -> bool:
    return INDICADORES[indicador][4] == "%"


def _fonte(*tabelas: int) -> str:
    tabelas = sorted(set(tabelas))
    if len(tabelas) == 1:
        return f"IBGE, SIDRA, tabela {tabelas[0]}"
    return f"IBGE, SIDRA, tabelas {', '.join(str(t) for t in tabelas[:-1])} e {tabelas[-1]}"


def _validar(indicadores: list[str]) -> None:
    desconhecidos = [i for i in indicadores if i not in INDICADORES]
    if desconhecidos:
        raise ValueError(f"indicadores desconhecidos: {desconhecidos}; use os nomes do Anexo A")


def _baixar(url, tentativas=5):
    return rede.json_(url, tentativas=tentativas)


def _series(registros: list[dict]) -> dict[str, dict[str, float]]:
    """Reorganiza os registros de coletar_pnad em {indicador: {mes: valor}}."""
    saida: dict[str, dict[str, float]] = {}
    for r in registros:
        saida.setdefault(r["indicador"], {})[r["mes"]] = r["valor"]
    return saida


def _ultimo(series: dict[str, dict[str, float]], indicadores: list[str]) -> str:
    """Último mês com dado em todos os indicadores."""
    return min(max(series[i]) for i in indicadores)


# ---------------------------------------------------------------- tools

def coletar_pnad(indicadores: list[str], inicio: str = INICIO_SERIE) -> list[dict]:
    """Busca na API do SIDRA os indicadores da PNAD Contínua mensal, pelo nome do Anexo A.

    É a base das outras tools: todas coletam os dados por aqui. Indicadores da mesma tabela
    e variável vão numa consulta só; a classificação só entra nas tabelas que a têm (6318,
    6438, 6320 e 6389).

    Parâmetros:
        indicadores: nomes do Anexo A (ex.: ["ocupados", "desocupacao"]).
        inicio: primeiro trimestre móvel, pelo último mês, no formato AAAAMM (padrão:
            201203, janeiro a março de 2012). A série vai até o último divulgado.

    Retorna:
        Lista de registros {"mes": "AAAAMM" (mês final do trimestre móvel), "indicador",
        "valor": float, "unidade", "fonte": "IBGE, SIDRA, tabela N"}, ordenada por
        indicador e mês. Valores ausentes ("...", "..", "-", "X") são descartados.
    """
    _validar(indicadores)
    consultas: dict[tuple, list[str]] = {}
    for nome in indicadores:
        tabela, variavel, classificacao, _, _ = INDICADORES[nome]
        consultas.setdefault((tabela, variavel, classificacao), []).append(nome)

    registros = []
    for (tabela, variavel, classificacao), nomes in consultas.items():
        url = URL_SIDRA.format(tabela=tabela, inicio=inicio, fim=FIM_ABERTO, variavel=variavel)
        por_categoria = {}
        if classificacao:
            por_categoria = {str(INDICADORES[n][3]): n for n in nomes}
            url += f"&classificacao={classificacao}[{','.join(por_categoria)}]"
        for resultado in _baixar(url)[0]["resultados"]:
            if classificacao:
                codigo = next(iter(resultado["classificacoes"][0]["categoria"]))
                nome = por_categoria[codigo]
            else:
                nome = nomes[0]
            for mes, valor in resultado["series"][0]["serie"].items():
                try:
                    registros.append({"mes": mes, "indicador": nome, "valor": float(valor),
                                      "unidade": INDICADORES[nome][4], "fonte": _fonte(tabela)})
                except (TypeError, ValueError):
                    continue  # "...", "..", "-", "X"
    registros.sort(key=lambda r: (r["indicador"], r["mes"]))
    return registros


def estrutura_pnad(mes: str | None = None) -> list[dict]:
    """Devolve a estrutura do mercado de trabalho num trimestre móvel, em mil pessoas.

    População, 14 anos ou mais (pia), força de trabalho, ocupados, desocupados, fora da
    força, força de trabalho potencial, desalentados e subocupados por insuficiência de
    horas. Força de trabalho = ocupados + desocupados; fora da força = pia − força de
    trabalho; a força potencial e os desalentados estão dentro de fora da força; os
    subocupados estão dentro dos ocupados.

    Parâmetros:
        mes: mês final do trimestre móvel, AAAAMM; None para o último divulgado.

    Retorna:
        Lista de registros {"mes", "indicador", "valor", "unidade", "fonte"}, um por
        indicador, na ordem da árvore (população primeiro).
    """
    inicio = mes or _deslocar(time.strftime("%Y%m"), 24)
    series = _series(coletar_pnad(ESTRUTURA, inicio))
    t = mes or _ultimo(series, ESTRUTURA)
    registros = []
    for nome in ESTRUTURA:
        if t not in series.get(nome, {}):
            raise ValueError(f"{nome} sem dado no trimestre móvel {t}")
        tabela = INDICADORES[nome][0]
        registros.append({"mes": t, "indicador": nome, "valor": series[nome][t],
                          "unidade": "mil pessoas", "fonte": _fonte(tabela)})
    return registros


def _painel(indicadores: list[str], inicio: str) -> list[dict]:
    """Um registro por trimestre móvel, com um campo por indicador (None se faltar)."""
    series = _series(coletar_pnad(indicadores, inicio))
    fonte = _fonte(*(INDICADORES[i][0] for i in indicadores))
    meses = sorted({m for s in series.values() for m in s})
    return [{"mes": m, **{i: series.get(i, {}).get(m) for i in indicadores}, "fonte": fonte}
            for m in meses]


def taxas_pnad(inicio: str = INICIO_SERIE) -> list[dict]:
    """Devolve as taxas do mercado de trabalho por trimestre móvel, em %.

    - desocupacao: desocupados / força de trabalho (tabela 6381);
    - participacao: força de trabalho / 14 anos ou mais (5944);
    - nivel_ocupacao: ocupados / 14 anos ou mais (6379);
    - informalidade: taxa de informalidade dos ocupados (8513), que começa em 201512.

    Uma queda da desocupação pode vir de gente saindo da força de trabalho: leia a taxa junto
    com a participação e o nível da ocupação.

    Parâmetros:
        inicio: primeiro trimestre móvel, AAAAMM (padrão: 201203).

    Retorna:
        Lista de registros {"mes", "desocupacao", "participacao", "nivel_ocupacao",
        "informalidade", "fonte"}, em %, com None onde a série ainda não existe.
    """
    return _painel(TAXAS, inicio)


def subutilizacao_pnad(inicio: str = INICIO_SERIE) -> list[dict]:
    """Devolve as medidas de subutilização da força de trabalho por trimestre móvel, em %.

    - desocupacao: taxa de desocupação (6381);
    - subocupacao: subocupados por insuficiência de horas / força de trabalho (6785);
    - desalento: desalentados / (força de trabalho + desalentados) (6807);
    - desocupacao_subocupacao: taxa combinada de desocupação e subocupação (6439);
    - desocupacao_potencial: taxa combinada de desocupação e força potencial (6440);
    - subutilizacao: taxa composta de subutilização (6441).

    Parâmetros:
        inicio: primeiro trimestre móvel, AAAAMM (padrão: 201203).

    Retorna:
        Lista de registros {"mes", "desocupacao", "subocupacao", "desalento",
        "desocupacao_subocupacao", "desocupacao_potencial", "subutilizacao", "fonte"}, em %.
    """
    return _painel(SUBUTILIZACAO, inicio)


def _com_interanual(indicadores: list[str], inicio: str) -> list[dict]:
    """Painel com a variação contra t-12 de cada indicador: X[t] / X[t-12] − 1."""
    coleta = max(_deslocar(inicio, 12), INICIO_SERIE)
    painel = _painel(indicadores, coleta)
    por_mes = {r["mes"]: r for r in painel}
    saida = []
    for r in painel:
        if r["mes"] < inicio:
            continue
        base = por_mes.get(_deslocar(r["mes"], 12), {})
        registro = {"mes": r["mes"]}
        for i in indicadores:
            registro[i] = r[i]
            registro[f"{i}_interanual"] = _taxa(r[i], base.get(i))
        registro["fonte"] = r["fonte"]
        saida.append(registro)
    return saida


def renda_pnad(inicio: str = "201303") -> list[dict]:
    """Devolve o rendimento e a massa real por trimestre móvel, com a variação interanual.

    - rendimento_habitual: rendimento médio real habitual de todos os trabalhos, R$ (6390);
    - rendimento_efetivo: rendimento médio real efetivo, R$ (6387); inclui décimo terceiro e
      bônus e se refere ao mês anterior ao da entrevista;
    - massa_habitual: massa de rendimento real habitual, R$ milhões (6392);
    - *_interanual: X[t] / X[t-12] − 1, contra o mesmo trimestre do ano anterior, em %.

    Os valores reais estão a preços do último mês divulgado (IPCA): a série inteira muda de
    nível a cada divulgação, por isso compare taxas, não níveis de divulgações diferentes.

    Parâmetros:
        inicio: primeiro trimestre móvel do resultado, AAAAMM (padrão: 201303, o primeiro
            com variação interanual).

    Retorna:
        Lista de registros {"mes", "rendimento_habitual", "rendimento_habitual_interanual",
        "rendimento_efetivo", "rendimento_efetivo_interanual", "massa_habitual",
        "massa_habitual_interanual", "fonte"}.
    """
    return _com_interanual(RENDA, inicio)


def renda_por_posicao(inicio: str = INICIO_SERIE) -> list[dict]:
    """Devolve o rendimento médio real habitual por posição na ocupação, em R$.

    Empregados no setor privado com carteira, sem carteira e trabalhadores por conta
    própria (tabela 6389, classificação 11913), a preços do último mês divulgado.

    Parâmetros:
        inicio: primeiro trimestre móvel, AAAAMM (padrão: 201203).

    Retorna:
        Lista de registros {"mes", "rendimento_com_carteira", "rendimento_sem_carteira",
        "rendimento_conta_propria", "fonte"}, em R$.
    """
    return _painel(RENDA_POSICAO, inicio)


def emprego_por_posicao(inicio: str = "201303") -> list[dict]:
    """Devolve os ocupados por posição na ocupação e a variação interanual de cada grupo.

    Empregados no setor privado com carteira, sem carteira e trabalhadores por conta
    própria (tabela 6320, classificação 11913), em mil pessoas; *_interanual =
    X[t] / X[t-12] − 1, contra o mesmo trimestre do ano anterior, em %.

    Parâmetros:
        inicio: primeiro trimestre móvel do resultado, AAAAMM (padrão: 201303).

    Retorna:
        Lista de registros {"mes", "com_carteira", "com_carteira_interanual",
        "sem_carteira", "sem_carteira_interanual", "conta_propria",
        "conta_propria_interanual", "fonte"}.
    """
    return _com_interanual(POSICOES, inicio)


def comparar_janelas(indicador: str, mes: str | None = None) -> list[dict]:
    """Compara um trimestre móvel com o de três meses antes e com o do ano anterior.

    - t-3: o trimestre sem nenhum mês em comum (202609 contra 202606), a margem da PNAD;
    - t-12: o mesmo trimestre do ano anterior (202609 contra 202509), livre de sazonalidade.
    Nunca contra t-1, que tem dois meses em comum. Para taxas, a diferença é X[t] − X[t-k],
    em p.p.; para níveis e rendimentos, X[t] / X[t-k] − 1, em %.

    Parâmetros:
        indicador: um nome do Anexo A (ex.: "desocupacao", "ocupados").
        mes: mês final do trimestre móvel t, AAAAMM; None para o último divulgado.

    Retorna:
        Lista com um registro {"mes", "indicador", "valor", "mes_t3", "valor_t3",
        "diferenca_t3", "mes_t12", "valor_t12", "diferenca_t12", "medida" ("p.p." ou "%"),
        "unidade", "fonte"}.
    """
    _validar([indicador])
    inicio = _deslocar(mes, 12) if mes else _deslocar(time.strftime("%Y%m"), 30)
    serie = _series(coletar_pnad([indicador], inicio)).get(indicador, {})
    t = mes or max(serie)
    if t not in serie:
        raise ValueError(f"{indicador} sem dado no trimestre móvel {t}")
    comparar = _diferenca if _eh_taxa(indicador) else _taxa
    t3, t12 = _deslocar(t, 3), _deslocar(t, 12)
    return [{
        "mes": t, "indicador": indicador, "valor": serie[t],
        "mes_t3": t3, "valor_t3": serie.get(t3),
        "diferenca_t3": comparar(serie[t], serie.get(t3)),
        "mes_t12": t12, "valor_t12": serie.get(t12),
        "diferenca_t12": comparar(serie[t], serie.get(t12)),
        "medida": "p.p." if _eh_taxa(indicador) else "%",
        "unidade": INDICADORES[indicador][4], "fonte": _fonte(INDICADORES[indicador][0]),
    }]


_executavel_x13 = comum_x13.executavel


_ler_tabela_x13 = comum_x13.ler_tabela


def dessazonalizar(indicador: str = "desocupacao", inicio: str = INICIO_SERIE,
                   x13: str | None = None) -> list[dict]:
    """Ajusta um indicador pelo X-13ARIMA-SEATS (US Census Bureau), chamado direto do Python.

    Escreve a especificação com as opções automáticas: transform auto, regression com
    aictest de dias úteis e Páscoa, outlier, automdl e seats; roda o executável e lê a tabela
    s11 (série com ajuste sazonal). Os dados entram em linhas de até dez valores, porque a
    especificação limita o tamanho das linhas. O IBGE não publica a PNAD com ajuste: a série
    ajustada é cálculo nosso. Se o X-13 não encontra sazonalidade significativa, a ajustada
    sai igual à original.

    Parâmetros:
        indicador: um nome do Anexo A (padrão: "desocupacao").
        inicio: primeiro trimestre móvel da série, AAAAMM (padrão: 201203).
        x13: caminho do executável x13as (ou da pasta dele); None para usar X13PATH.

    Retorna:
        Lista de registros {"mes", "indicador", "original", "ajustada", "sazonalidade",
        "fonte"}, na unidade do indicador. sazonalidade é False quando a ajustada sai igual à
        original (o X-13 não encontrou sazonalidade significativa). A fonte diz que o ajuste
        é da Análise Macro.
    """
    _validar([indicador])
    _executavel_x13(x13)  # falha cedo se o X-13 não estiver instalado
    serie = _series(coletar_pnad([indicador], inicio)).get(indicador, {})
    meses = sorted(serie)
    # a série precisa ser contínua: corta no primeiro buraco
    continuos = [meses[0]]
    for m in meses[1:]:
        if m != _deslocar(continuos[-1], -1):
            break
        continuos.append(m)
    valores = [serie[m] for m in continuos]
    ajustada = comum_x13.ajustar(continuos, valores, f"PNAD Continua {indicador}", x13)
    fonte = f"{_fonte(INDICADORES[indicador][0])}; ajuste sazonal X-13ARIMA-SEATS: Análise Macro"
    # sem sazonalidade significativa, o X-13 devolve a ajustada igual à original
    sazonal = any(abs(ajustada[m] - serie[m]) > 1e-6 * max(1.0, abs(serie[m]))
                  for m in continuos if m in ajustada)
    return [{"mes": m, "indicador": indicador, "original": serie[m],
             "ajustada": round(ajustada[m], 2) if m in ajustada else None,
             "sazonalidade": sazonal, "fonte": fonte}
            for m in continuos]
