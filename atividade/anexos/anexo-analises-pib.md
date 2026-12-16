# Anexo B · As análises do PIB e como construir cada uma

As tabelas e os códigos estão no Anexo A (`anexo-sidra-pib.md`). Em todas as fórmulas,
`t` é o último trimestre divulgado e as taxas estão em %.

## As análises desta aula

| Análise | Como se constrói | Tabela |
|---|---|---|
| Valor corrente e volume | Somar os 4 trimestres de cada ano e dividir pelo primeiro ano × 100, nas duas séries | 1846 e 1620 |
| Trajetória | O índice com ajuste do PIB, sem transformação | 1621 |
| Margem | `X[t] / X[t-1] - 1` | 1621 |
| Interanual | `X[t] / X[t-4] - 1` | 1620 |
| Acumulada em 4 trimestres | soma de `t-3` a `t` dividida pela soma de `t-7` a `t-4`, menos 1 | 1620 |
| Acumulada no ano | soma dos trimestres do ano até `t` dividida pela soma dos mesmos trimestres do ano anterior, menos 1 | 1620 |
| Taxas por componente | As três primeiras taxas acima para cada setor (oferta) ou componente (demanda); os impostos ficam sem margem | 1621 e 1620 |
| Contribuições | peso = corrente do componente / corrente do PIB em `t-4`; contribuição = peso × variação interanual do volume do componente × 100; importação com sinal negativo; resíduo = variação do PIB − soma das contribuições | 1846 e 1620 |
| Taxa de investimento | FBCF / PIB × 100, os dois a preços correntes e somados em 4 trimestres | 1846 |
| Carrego | 4º trimestre do ano anterior / média do ano anterior − 1; crescimento dentro do ano = crescimento anual − carrego | 1621 |
| Verificação das taxas | comparar margem, interanual e acumuladas com as variáveis 6564, 6561, 6562 e 6563 | 5932 |

## Outras análises com as mesmas fontes (deck de exemplos)

Cada linha pode virar uma tool com o mesmo formato das seis da aula: uma função com
docstring, parâmetros tipados e retorno em lista de registros, usando `coletar_pib` para o
SIDRA e uma `coletar_sgs` ou `coletar_focus` para o BCB.

| Análise | Como se constrói | Fonte e códigos |
|---|---|---|
| Deflator implícito | deflator = corrente / encadeado × 100, no mesmo trimestre; inflação do PIB = deflator[t] / deflator[t-4] − 1 | 1846 e 6612, categoria 90707 |
| Grau de abertura | (exportacao + importacao) / pib × 100, os três a preços correntes e somados em 4 trimestres | 1846: 93407, 93408, 90707 |
| Peso de cada setor | corrente do setor / corrente do valor adicionado × 100, somados em 4 trimestres | 1846: 90687, 90691, 90696 sobre 90705 |
| Peso de cada componente da demanda | corrente do componente / corrente do PIB × 100, somados em 4 trimestres; importação como peso negativo | 1846: 93404 a 93408 e 102880 sobre 90707 |
| Distância do pico anterior | `X[t] / max(X[até t]) − 1`, no índice com ajuste; a série fica em 0 quando está no máximo histórico e negativa na recessão | 1621, 90707 |
| Hiato do produto | 100 × (log do índice com ajuste − tendência do filtro HP com λ = 1600), em p.p.; a tendência pode usar `statsmodels.tsa.filters.hp_filter.hpfilter` | 1621, 90707 |
| Subsetores da indústria | margem, interanual, acumulada e contribuição para os quatro subsetores; peso sobre o PIB corrente em `t-4` | 1620, 1621 e 1846: 90692, 90693, 90695, 90694 |
| Subsetores dos serviços | o mesmo para os sete subsetores | 1620, 1621 e 1846: 90697 a 90703 |
| Taxa de investimento do trimestre | a taxa publicada pelo IBGE, para comparar com a calculada na aula | 6727, variável 2517 |
| Poupança contra investimento | taxa de poupança e taxa de investimento na mesma figura; a diferença é a necessidade de financiamento externo | 6726 (9774) e 6727 (2517) |
| Renda e poupança do país | renda nacional bruta, renda disponível, consumo final e poupança bruta, as quatro sobre o PIB corrente, somadas em 4 trimestres | 2072: 936, 938, 939, 940 sobre 933 |
| PIB contra o Focus | crescimento anual observado (média do ano / média do ano anterior − 1, sem ajuste) contra a mediana do Focus para o mesmo ano, na última pesquisa antes da divulgação | 1620 (90707) e Expectativas do BCB, `PIB Total` |
| PIB contra o IBC-Br | média dos três meses do trimestre no IBC-Br com ajuste; margem do IBC-Br contra a margem do PIB; o IBC-Br sai antes e serve de prévia | SGS 24363 e 1621 |
| PIB contra o IBC-Br, interanual | o mesmo com a série sem ajuste e a variação contra o mesmo trimestre do ano anterior | SGS 24364 e 1620 |
| Absorção doméstica | nível: (familias + governo + fbcf + estoques) / pib × 100, correntes, em 4 trimestres; contribuição: variação do PIB − (contribuição da exportação + contribuição da importação) | 1846 (93404, 93405, 93406, 102880, 90707) e 1620 |
| Variação de estoques | estoques / pib × 100, correntes, em 4 trimestres; não existe em volume e fica no resíduo das contribuições | 1846, 102880 e 90707 |
| Exportações líquidas | nível: (exportacao − importacao) / pib × 100, correntes, em 4 trimestres; contribuição líquida: contribuição da exportação + contribuição da importação (negativa) | 1846 (93407, 93408, 90707) e 1620 |
| PIB cíclico e não cíclico | contribuição de cada grupo = soma das contribuições dos subsetores; cíclico: 90693, 90694, 90697, 90698, 90699, 90701; não cíclico: 90687, 90692, 90695, 90703, 90700, 90702; os impostos ficam fora dos dois grupos | 1620 e 1846 |
| Taxa anualizada | `(1 + margem/100)^4 − 1`, em %, na série com ajuste | 1621 |

Regras para essas análises:

- Razões entre componentes usam sempre valores correntes (1846, 2072) e somas de 4 trimestres,
  para tirar a sazonalidade sem ajuste.
- Níveis no tempo (pico anterior, hiato) usam o índice com ajuste (1621).
- A classificação dos subsetores está no Anexo A; a soma dos subsetores fecha no setor.
- A `coletar_sgs` da aula 04 busca as séries do SGS; a data do SGS vem como DD/MM/AAAA.
