# Anexo: fontes da análise de inflação

Pergunta: os principais índices de preços do Brasil mostram a mesma evolução da inflação?
Dados consultados em 25/11/2026. Tools em `inflacao_tools.py`; gráfico e tabela em `grafico_indices.py`.

## A. Tabelas, variáveis e códigos

### IBGE, SIDRA (API v3, `servicodados.ibge.gov.br/api/v3/agregados/{tabela}`)

Variáveis conferidas em `/api/v3/agregados/{tabela}/metadados`. Nível territorial: Brasil (`N1[all]`).

| Índice | Tabela | Variação mensal | Variação em 12 meses | Início da tabela |
|---|---|---|---|---|
| IPCA | 1737 | 63 | 2265 | dez/1979 |
| INPC | 1736 | 44 | 2292 | abr/1979 |
| IPCA-15 | 3065 | 355 | 1120 | mai/2000 |

As três tabelas trazem ainda o número-índice (2266, 2289, 1117), a variação em 3 meses
(2263, 2290, 1118), em 6 meses (2264, 2291, 1119) e no ano (69, 68, 356).

### Banco Central, SGS (`api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados`)

A API do SGS não tem rota de metadados e os códigos não estão no catálogo de dados abertos do BCB.
Nome e unidade foram conferidos no webservice antigo do SGS
(`www3.bcb.gov.br/wssgs/services/FachadaWSSGS?method=getUltimoValorXML&codigoSerie={código}`).
Toda consulta à API leva `dataInicial` e `dataFinal` e é repetida até cinco vezes.

| Código | Nome no SGS | Unidade | Último mês | Uso |
|---|---|---|---|---|
| 189 | Índice geral de preços do mercado (IGP-M) | Var. % mensal | out/2026 | composto em 12 meses |
| 190 | Índice geral de preços-disponibilidade interna (IGP-DI) | Var. % mensal | out/2026 | composto em 12 meses |
| 193 | Índice de preços ao consumidor-São Paulo (IPC-Fipe) | Var. % mensal | set/2026 | composto em 12 meses |
| 7450 | Índice de Preços por Atacado-Mercado (IPA-M) | Var. % mensal | out/2026 | só na conferência do 189 |
| 7453 | Índice de Preços ao Consumidor-Mercado (IPC-M) | Var. % mensal | out/2026 | só na conferência do 189 |
| 7456 | Índice Nacional de Custo da Construção-Mercado (INCC-M) | Var. % mensal | out/2026 | só na conferência do 189 |
| 13522 | Índice nacional de preços ao consumidor - amplo (IPCA) - em 12 meses | % | out/2026 | conferência do IPCA |

**Achado:** 7450, 7453 e 7456 não são índices cheios. São os três componentes do IGP-M
(atacado, consumidor e construção). Os seis índices do gráfico são IPCA, INPC, IPCA-15, IGP-M,
IGP-DI e IPC-Fipe.

## B. Cálculos e conferências

**Composição em 12 meses** (IGP-M, IGP-DI, IPC-Fipe): para o mês t,
`[(1 + v(t-11)/100) × … × (1 + v(t)/100) − 1] × 100`. Só compõe janelas de 12 meses seguidos.
O primeiro valor do gráfico, jan/2010, usa as mensais desde fev/2009.

**IPCA, SIDRA contra SGS 13522:** nos 202 meses de jan/2010 a out/2026, a variável 2265 é
igual à série 13522 em todos os meses (diferença máxima 0,00 p.p.). A composição nossa das
mensais do SIDRA (variável 63) difere no máximo 0,01 p.p., arredondamento das taxas mensais.

**IGP-M, identificação do 189:** 0,6 × IPA-M + 0,3 × IPC-M + 0,1 × INCC-M acompanha o 189,
com diferença média de 0,08 p.p. por mês e máxima de 0,60 p.p. (a FGV pondera índices, não taxas,
e os pesos efetivos mudam com os preços relativos). Em out/2026: 1,47% publicado contra 1,33%
ponderado.

## C. Resultados

### Último mês de cada índice

| Índice | Instituto | Último mês | Variação no mês (%) | Em 12 meses (%) | 12 meses, um ano antes (%) |
|---|---|---|---:|---:|---:|
| IPCA | IBGE | out/2026 | 0,14 | 4,63 | 4,68 |
| INPC | IBGE | out/2026 | 0,22 | 4,49 | 4,49 |
| IPCA-15 | IBGE | out/2026 | 0,32 | 4,62 | 4,94 |
| IGP-M | FGV | out/2026 | 1,47 | 5,25 | 0,92 |
| IGP-DI | FGV | out/2026 | 1,15 | 5,00 | 0,73 |
| IPC-Fipe | Fipe | set/2026 | 0,51 | 3,41 | 5,41 |

O IPC-Fipe de outubro ainda não estava no SGS em 25/11/2026.

### Máximo e mínimo em 12 meses, jan/2010 a out/2026

| Índice | Máximo | Mínimo |
|---|---|---|
| IPCA | 12,13% (abr/2022) | 1,88% (mai/2020) |
| INPC | 12,47% (abr/2022) | 1,56% (mar/2018) |
| IPCA-15 | 12,20% (mai/2022) | 1,92% (jun/2020) |
| IGP-M | 37,06% (mai/2021) | −7,71% (jul/2023) |
| IGP-DI | 36,55% (mai/2021) | −7,45% (jul/2023) |
| IPC-Fipe | 12,29% (mai/2022) | 1,28% (abr/2018) |

### Resposta

Não. Os índices ao consumidor (IPCA, INPC, IPCA-15 e, com mais ruído, o IPC-Fipe) andam juntos:
em out/2026 os três do IBGE estão entre 4,49% e 4,63%. Os IGPs seguem outro caminho, porque
60% do peso está nos preços ao produtor (IPA), puxados por commodities e câmbio. O IGP-M chegou a
37,06% em mai/2021, quando o IPCA estava em 8,06%, e a −7,71% em jul/2023, com o IPCA
em 3,99%. Em 93 dos 202 meses o IGP-M e o IPCA ficaram mais de 3 p.p. afastados. No último dado
os IGPs voltaram a ficar acima: 5,25% (IGP-M) contra 0,92% um ano antes.

---

# Parte 2: pesos e contribuições dos grupos do IPCA

Pergunta: quanto cada grupo pesa no IPCA, e quais grupos puxaram o IPCA do mês para cima e quais
puxaram para baixo? Dados consultados em 25/11/2026. Tools em `inflacao_tools.py` (`ipca_estrutura`,
`pesos_grupos`, `conferir_pesos`, `maiores_subitens`, `contribuicoes_grupos`); gráficos e tabelas em
`grafico_grupos.py`.

## A. Tabela, variáveis e códigos

**SIDRA, tabela 7060**: "IPCA - Variação mensal, acumulada no ano, acumulada em 12 meses e peso
mensal, para o índice geral, grupos, subgrupos, itens e subitens de produtos e serviços (a partir de
janeiro/2020)". Pesos da POF 2017-2018. Último mês nos metadados: out/2026. Nível: Brasil (`N1[all]`).

| Variável | Nome | Unidade | Uso |
|---|---|---|---|
| 63 | IPCA - Variação mensal | % | variação do mês |
| 66 | IPCA - Peso mensal | % | peso |
| 69 | IPCA - Variação acumulada no ano | % | não usada |
| 2265 | IPCA - Variação acumulada em 12 meses | % | não usada |

**Classificação 315** ("Geral, grupo, subgrupo, item e subitem"), 457 categorias, conferidas nos
metadados (`/api/v3/agregados/7060/metadados`):

| Nível nos metadados | Conteúdo | Categorias | Código no nome |
|---|---|---:|---|
| 0 | Índice geral (id 7169) | 1 | — |
| 1 | Grupos | 9 | 1 dígito (1. Alimentação e bebidas … 9. Comunicação) |
| 2 | Subgrupos | 19 | 2 dígitos |
| 3 | Itens | 51 | 4 dígitos |
| 4 | Subitens | 377 | 7 dígitos |

O nome de cada categoria traz o código antes do ponto ("1101002.Arroz"). A hierarquia sai do
prefixo: o subitem 1101002 pertence ao item 1101, ao subgrupo 11 e ao grupo 1.

Consulta: `/api/v3/agregados/7060/periodos/{AAAAMM|AAAAMM|...}/variaveis/63|66?localidades=N1[all]&classificacao=315[all]`.

## B. Fórmula e conferências

**Contribuição** do grupo g para o IPCA do mês t, em pontos percentuais:

    contribuição(g, t) = peso(g, t−1) × variação(g, t) / 100

O peso do mês anterior é o que pondera a variação do mês, porque o IBGE atualiza o peso de cada
mês pela variação de preço relativa do próprio mês. A soma das contribuições dos 9 grupos deve
igualar a variação do índice geral.

**Pesos, out/2026:** os 9 grupos somam 100,0002. Nos 51 itens, a soma dos pesos dos subitens
iguala o peso do item com diferença máxima de 0,0002 (os 51 itens cobrem os 377 subitens; casos
de 0,0002: Pescados, Panificados, Alimentação fora do domicílio). As diferenças vêm do
arredondamento dos pesos a quatro casas.

**Soma das contribuições contra o índice geral:**

| Mês | Soma dos grupos (p.p.) | Índice geral (%) | Diferença (p.p.) |
|---|---:|---:|---:|
| nov/2025 | 0,1754 | 0,18 | −0,0046 |
| dez/2025 | 0,3303 | 0,33 | 0,0003 |
| jan/2026 | 0,3253 | 0,33 | −0,0047 |
| fev/2026 | 0,7016 | 0,70 | 0,0016 |
| mar/2026 | 0,8768 | 0,88 | −0,0032 |
| abr/2026 | 0,6652 | 0,67 | −0,0048 |
| mai/2026 | 0,5823 | 0,58 | 0,0023 |
| jun/2026 | 0,1589 | 0,16 | −0,0011 |
| jul/2026 | 0,0649 | 0,07 | −0,0051 |
| ago/2026 | −0,3182 | −0,32 | 0,0018 |
| set/2026 | 0,8279 | 0,82 | 0,0079 |
| out/2026 | 0,1461 | 0,14 | 0,0061 |

A diferença máxima é de 0,0079 p.p. (set/2026). A variação de cada grupo sai com duas casas, e
o arredondamento de 0,005 p.p. em grupos de peso perto de 20 basta para isso.

## C. Resultados

### Pesos dos grupos, out/2026 (pesam a variação de nov/2026)

| Grupo | Peso (%) |
|---|---:|
| Alimentação e bebidas | 21,51 |
| Transportes | 20,17 |
| Habitação | 15,49 |
| Saúde e cuidados pessoais | 13,74 |
| Despesas pessoais | 10,35 |
| Educação | 6,16 |
| Vestuário | 4,61 |
| Comunicação | 4,50 |
| Artigos de residência | 3,47 |
| Soma | 100,00 |

### Os 10 subitens de maior peso, out/2026

| # | Subitem | Código | Grupo | Peso (%) | Variação no mês (%) |
|---:|---|---|---|---:|---:|
| 1 | Gasolina | 5104001 | Transportes | 5,15 | −0,56 |
| 2 | Energia elétrica residencial | 2202003 | Habitação | 4,26 | −1,92 |
| 3 | Plano de saúde | 6203001 | Saúde e cuidados pessoais | 4,15 | 0,42 |
| 4 | Aluguel residencial | 2101001 | Habitação | 3,64 | 0,27 |
| 5 | Refeição | 1201001 | Alimentação e bebidas | 3,62 | 0,39 |
| 6 | Automóvel novo | 5102001 | Transportes | 2,92 | −0,47 |
| 7 | Empregado doméstico | 7101010 | Despesas pessoais | 2,76 | 0,62 |
| 8 | Emplacamento e licença | 5102004 | Transportes | 2,56 | 0,00 |
| 9 | Condomínio | 2101002 | Habitação | 2,23 | 0,24 |
| 10 | Lanche | 1201003 | Alimentação e bebidas | 1,95 | 0,32 |
| | Soma dos 10 | | | 33,25 | |

### Contribuições de out/2026 (pesos de set/2026)

| Grupo | Peso em set/2026 (%) | Variação em out/2026 (%) | Contribuição (p.p.) |
|---|---:|---:|---:|
| Alimentação e bebidas | 21,51 | 1,04 | 0,22 |
| Despesas pessoais | 10,41 | 0,36 | 0,04 |
| Comunicação | 4,51 | 0,71 | 0,03 |
| Vestuário | 4,62 | 0,38 | 0,02 |
| Artigos de residência | 3,48 | 0,44 | 0,02 |
| Saúde e cuidados pessoais | 13,84 | 0,09 | 0,01 |
| Educação | 6,21 | 0,07 | 0,00 |
| Habitação | 15,26 | −0,51 | −0,08 |
| Transportes | 20,16 | −0,59 | −0,12 |
| Soma | | | 0,15 (índice geral 0,14) |

### Soma das contribuições mensais, nov/2025 a out/2026

| Grupo | p.p. |
|---|---:|
| Alimentação e bebidas | 1,20 |
| Saúde e cuidados pessoais | 0,72 |
| Transportes | 0,65 |
| Habitação | 0,61 |
| Despesas pessoais | 0,58 |
| Educação | 0,36 |
| Comunicação | 0,16 |
| Vestuário | 0,15 |
| Artigos de residência | 0,10 |
| Soma dos grupos | 4,54 |

A soma das contribuições mensais (4,54) não é o IPCA em 12 meses (4,63): o acumulado compõe as
taxas mensais, a soma não.

### Resposta

Alimentação e bebidas (21,51%) e Transportes (20,17%) somam 41,7% do IPCA; com Habitação
(15,49%), passam da metade. Os 10 maiores subitens pesam 33,25%, e a gasolina sozinha 5,15%.
Em out/2026 o IPCA subiu 0,14%: Alimentação e bebidas contribuiu com 0,22 p.p. (alta de 1,04%),
e Transportes (−0,12 p.p.) e Habitação (−0,08 p.p.) puxaram para baixo, com a gasolina
(−0,56%) e a energia elétrica (−1,92%) entre os subitens de maior peso. Nos 12 meses,
Alimentação e bebidas tem a maior contribuição somada, 1,20 p.p.

---

# Parte 3: IPCA e meta de inflação

Pergunta: a inflação está dentro do intervalo da meta? Dados consultados em 25/11/2026. Tool
`ipca_meta` em `inflacao_tools.py`; gráfico em `grafico_meta.py`.

## A. Códigos

Nome e unidade conferidos no webservice do SGS (`FachadaWSSGS?method=getUltimoValorXML`).

| Código | Nome no SGS | Unidade | Periodicidade | Último dado |
|---|---|---|---|---|
| 13522 | Índice nacional de preços ao consumidor - amplo (IPCA) - em 12 meses | % | mensal | out/2026: 4,63 |
| 13521 | Meta para a inflação | % | anual (datada de 1º de janeiro) | 2026: 3,00 |

A meta anual é repetida nos 12 meses do ano. Piso = meta − tolerância; teto = meta + tolerância.
Um mês está fora do intervalo quando o IPCA em 12 meses fica abaixo do piso ou acima do teto
(no limite exato conta como dentro).

## B. Intervalo de cada período

| Período | Meta (%) | Tolerância (p.p.) | Piso (%) | Teto (%) |
|---|---:|---:|---:|---:|
| 2006 a 2016 | 4,50 | 2,0 | 2,50 | 6,50 |
| 2017 e 2018 | 4,50 | 1,5 | 3,00 | 6,00 |
| 2019 | 4,25 | 1,5 | 2,75 | 5,75 |
| 2020 | 4,00 | 1,5 | 2,50 | 5,50 |
| 2021 | 3,75 | 1,5 | 2,25 | 5,25 |
| 2022 | 3,50 | 1,5 | 2,00 | 5,00 |
| 2023 | 3,25 | 1,5 | 1,75 | 4,75 |
| 2024 | 3,00 | 1,5 | 1,50 | 4,50 |
| 2025 em diante (meta contínua) | 3,00 | 1,5 | 1,50 | 4,50 |

## C. Resultados

De jan/2006 a out/2026 (250 meses), 99 meses ficaram fora do intervalo: 82 acima do teto e 17
abaixo do piso (jul/2017 a mai/2018, out/2019 e abr a ago/2020).

| Ano | Meses acima do teto | Meses abaixo do piso |
|---|---:|---:|
| 2006 a 2010 | 0 | 0 |
| 2011 | 8 | 0 |
| 2012 | 0 | 0 |
| 2013 | 2 | 0 |
| 2014 | 5 | 0 |
| 2015 | 12 | 0 |
| 2016 | 11 | 0 |
| 2017 | 0 | 6 |
| 2018 | 0 | 5 |
| 2019 | 0 | 1 |
| 2020 | 0 | 5 |
| 2021 | 10 | 0 |
| 2022 | 12 | 0 |
| 2023 | 4 | 0 |
| 2024 | 4 | 0 |
| 2025 | 10 | 0 |
| 2026 (até out) | 4 | 0 |

**Meses seguidos fora do intervalo desde 2025** (a contagem começa em jan/2025, como pedido):

| Sequência | Meses | Lado | IPCA em 12 meses (%) |
|---|---:|---|---|
| jan/2025 a out/2025 | 10 | acima | de 4,56 a 5,53 (abr/2025) |
| mai/2026 a jun/2026 | 2 | acima | 4,72 e 4,64 |
| set/2026 a out/2026 | 2 | acima | 4,58 e 4,63 (em curso) |

A primeira sequência começou antes de 2025: o IPCA já estava acima do teto em out, nov e dez/2024
(4,76, 4,87 e 4,83). Contando desde out/2024, ela soma 13 meses.

### Resposta

Não. Em out/2026 o IPCA em 12 meses está em 4,63%, acima do teto de 4,50%, há 2 meses seguidos.
Desde a meta contínua, o índice passou 14 dos 22 meses acima do teto e nenhum abaixo do piso.

---

# Parte 4: segmentos do IPCA (NT 57 do BCB)

Pergunta: a inflação dos últimos 12 meses veio dos preços livres ou dos monitorados e, dentro dos
livres, da comida, dos serviços ou dos bens industriais? Dados consultados em 26/11/2026. Tool
`segmentos_12m` em `inflacao_tools.py`; gráficos em `grafico_segmentos.py`.

## A. Códigos

Nome e unidade conferidos no webservice do SGS (`FachadaWSSGS?method=getUltimoValorXML`); a
correspondência com as séries da NT 57 está na Tabela 11 da nota ("Código das séries novas e
anteriores no SGS"). Todas em variação % mensal, último dado out/2026.

| Código | Nome no SGS | Segmento (NT 57) | Código anterior |
|---|---|---|---|
| 11428 | IPCA - Itens livres | Livres | 29670 |
| 4449 | IPCA - Administrados | Administrados (monitorados) | 29668 |
| 27864 | IPCA - Alimentação no domicílio | Alimentação no domicílio | — |
| 10844 | IPCA - Serviços | Serviços | 29669 |
| 27863 | IPCA - Industriais | Bens industriais | 29671 |
| 29683 | IPCA - EX3 Serviços | Serviços subjacentes | série nova |
| 4447 | IPCA - Comercializáveis | Comercializáveis | 29666 |
| 4448 | IPCA - Não comercializáveis | Não comercializáveis | 29667 |
| 13522 | IPCA - em 12 meses | referência no gráfico 1 | — |

**Achado:** o SGS não usa o nome "serviços subjacentes". A NT 57 (p. 6 e 8) diz que a série,
antes só citada no Relatório de Política Monetária, passou a ser divulgada como "EX3 Serviços"
(29683): é o núcleo de serviços que compõe o núcleo EX3.

## B. Definições (NT 57, seção 2.1.1)

- **Administrados e livres**: administrados são os componentes sob influência, potencial ou
  efetiva, de órgão público ou agência reguladora (energia elétrica, transporte público, planos
  de saúde); livres são os demais.
- **Alimentação no domicílio, serviços e bens industriais**: cada produto com preço livre cai em
  um, e só um, desses segmentos. Alimentação no domicílio é o subgrupo 11 do IPCA; serviços reúne
  os produtos intangíveis; bens industriais, os tangíveis fora da alimentação no domicílio.
- **Serviços subjacentes (EX3 Serviços)**: o núcleo de serviços do EX2/EX3, que exclui os
  componentes voláteis ou de reajuste infrequente.
- **Comercializáveis e não comercializáveis**: outra divisão dos livres. Não comercializáveis têm
  baixo potencial de exportação ou importação (como serviços de cabeleireiro e médicos);
  comercializáveis são os demais.

## C. Cálculo

Cada série é composta em 12 meses a partir das variações mensais:
`[(1 + v(t−11)/100) × … × (1 + v(t)/100) − 1] × 100`, com mensais desde fev/2009 para o primeiro
valor em jan/2010.

## D. Resultados em out/2026 (12 meses, %)

| Segmento | out/2026 | out/2025 |
|---|---:|---:|
| IPCA | 4,63 | 4,68 |
| Livres | 4,87 | 4,86 |
| Monitorados | 3,84 | 4,19 |
| Alimentação no domicílio | 5,72 | 4,53 |
| Serviços | 5,65 | 6,17 |
| Serviços subjacentes | 5,26 | 6,29 |
| Bens industriais | 3,12 | 3,05 |
| Comercializáveis | 3,16 | 4,56 |
| Não comercializáveis | 6,17 | 5,09 |

### Resposta

Os preços livres (4,87%) subiram mais que os monitorados (3,84%) e ficaram acima do IPCA (4,63%).
Dentro dos livres, a alta veio da alimentação no domicílio (5,72%) e dos serviços (5,65%); os bens
industriais subiram 3,12%. Em um ano, a alimentação acelerou (de 4,53% para 5,72%) e os serviços
desaceleraram (de 6,17% para 5,65%; os subjacentes, de 6,29% para 5,26%). Os não comercializáveis
(6,17%) sobem quase o dobro dos comercializáveis (3,16%).

Ressalva: as taxas mostram quanto cada segmento subiu, não quanto contribuiu para o IPCA. Para
dizer de onde veio a inflação em pontos percentuais, é preciso ponderar pelos pesos de cada
segmento, que o SGS não publica nessas séries (sairiam da tabela 7060 com os vetores de agregação
do anexo da NT 57).

---

# Parte 5: difusão do IPCA

Pergunta: a inflação do mês está espalhada pela cesta ou concentrada em poucos subitens? Dados
consultados em 26/11/2026. Tools `difusao` e `recalcular_difusao` em `inflacao_tools.py`; gráfico
em `grafico_difusao.py`.

## A. Série e unidade

| Código | Nome no SGS | Unidade | Periodicidade | Último dado |
|---|---|---|---|---|
| 21379 | Índice Nacional de Preços ao Consumidor Amplo (IPCA) - Índice de difusão | % | mensal | out/2026: 61,27 |

A unidade é **% dos subitens**, não variação de preço. A difusão é um nível: não se acumula em 12
meses e não se compara em nível com os núcleos. Na NT 57 (seção 2.6) é a porcentagem dos
subitens com variação positiva no mês, sem pesos, contando só os subitens pesquisados no mês
(os não pesquisados aparecem como "..." no IBGE). A série tem a mesma metodologia desde o início
(NT 57, seção 3.2), por isso o código não mudou.

## B. Médias

- **Média de 12 meses**: média aritmética dos 12 últimos meses (como nos gráficos da NT 57).
- **Média do mesmo mês nos dez anos anteriores**: para out/2026, a média dos outubros de 2016
  a 2025. A difusão tem sazonalidade, e é contra ela que o mês deve ser lido.

## C. Recálculo pela tabela 7060 contra o SGS

Fórmula: difusão = subitens com variação > 0 ÷ subitens com variação publicada × 100
(tabela 7060, variável 63, subitens = nível 4 da classificação 315). Zero não conta como alta.

| Mês | Pesquisados | Com alta | Sem variação | Com queda | Calculada (%) | SGS (%) | Diferença (p.p.) |
|---|---:|---:|---:|---:|---:|---:|---:|
| ago/2026 | 377 | 205 | 18 | 154 | 54,3767 | 54,38 | −0,0033 |
| set/2026 | 377 | 207 | 26 | 144 | 54,9072 | 54,91 | −0,0028 |
| out/2026 | 377 | 231 | 31 | 115 | 61,2732 | 61,27 | 0,0032 |

O cálculo reproduz o SGS. A diferença, menor que 0,005 p.p., é só o arredondamento do SGS a duas
casas.

## D. Resultados

| Medida | out/2026 (%) |
|---|---:|
| Difusão no mês | 61,27 |
| Média do mesmo mês, 2016 a 2025 | 60,49 |
| Média de 12 meses | 59,39 |
| Média de jan/2010 a out/2026 | 61,13 |
| Máximo desde 2010 | 78,25 (abr/2022) |
| Mínimo desde 2010 | 41,82 (jul/2017) |

Outubros de 2016 a 2025: 58,98; 56,57; 60,31; 59,79; 68,17; 66,84; 67,90; 52,52; 61,54; 52,25.

### Resposta

Em out/2026, a alta está espalhada: 231 dos 377 subitens subiram (61,27%), um pouco acima da média
dos outubros dos dez anos anteriores (60,49%) e perto da média desde 2010 (61,13%). A difusão
saltou depois de agosto (54,38%) e setembro (54,91%), que estavam abaixo das médias desses meses
(57,40% e 55,96%). A média de 12 meses (59,39%) segue abaixo da média do período: a inflação dos
últimos 12 meses foi um pouco mais concentrada que o habitual, longe dos picos de 2016 e 2022.

---

# Parte 6: núcleos de inflação

Pergunta: a tendência da inflação está perto da meta, e a alta do IPCA cheio vai persistir? Dados
consultados em 26/11/2026. Tool `nucleos_12m` em `inflacao_tools.py`; gráfico em
`grafico_nucleos.py`.

## A. Códigos (NT 57, Tabela 11, coluna "Nova")

Nome e unidade conferidos no webservice do SGS. Todos em variação % mensal, último dado out/2026.

| Núcleo | Código | Código anterior | Nome no SGS | No RPM |
|---|---|---|---|---|
| EX-FE | 28751 | 29682 | Núcleo Ex-alimentação e energia (EX-FE) | |
| EX0 | 11427 | 29677 | Núcleo por exclusão - EX0 | sim |
| EX1 | 16121 | 29678 | Núcleo por exclusão - EX1 | |
| EX2 | 27838 | 29679 | Núcleo por exclusão - EX2 | |
| EX3 | 27839 | 29680 | Núcleo por exclusão - EX3 | sim |
| DP | 16122 | 29681 | Núcleo de dupla ponderação | sim |
| MA | 11426 | — | Núcleo médias aparadas sem suavização | |
| MS | 4466 | 29675 | Núcleo médias aparadas com suavização | sim |
| P55 | 28750 | — | Núcleo Percentil 55 | sim |

MA e P55 não mudaram de metodologia e mantiveram o código (NT 57, nota 28). Meta: série 13521;
IPCA em 12 meses: 13522 (Parte 3).

## B. Método

- **Exclusão** (NT 57, seção 2.1.1): EX-FE tira alimentação e energia (COICOP); EX0 são os livres
  sem alimentação no domicílio (serviços + bens industriais); EX1 tira combustíveis e alimentos
  voláteis; EX2 junta núcleos de alimentação no domicílio, serviços e bens industriais; EX3 é o
  EX2 sem alimentação no domicílio.
- **DP**: reponderação dos subitens pela volatilidade. **MA/MS**: médias aparadas, sem e com
  suavização dos itens de reajuste infrequente. **P55**: variação do subitem no 55º percentil da
  distribuição ponderada.
- **12 meses**: composição nossa das variações mensais, `[∏(1 + v/100) − 1] × 100`, com mensais
  desde fev/2014 para jan/2015.
- **Média dos cinco**: média aritmética simples, em 12 meses, de EX0, EX3, MS, DP e P55. **Faixa**:
  do menor ao maior desses cinco no mês. A faixa dos nove núcleos também está calculada
  (`min9`, `max9`).
- **Meta e intervalo**: os da Parte 3 (tolerância de 2 p.p. até 2016 e 1,5 p.p. desde 2017).

## C. Resultados

### Out/2026, em 12 meses (%)

| Medida | out/2026 | out/2025 |
|---|---:|---:|
| EX0 | 4,68 | 4,97 |
| EX3 | 4,67 | 5,09 |
| P55 | 4,66 | 4,88 |
| MS | 4,41 | 4,76 |
| DP | 4,07 | 4,81 |
| Média dos cinco | 4,50 (4,4968) | 4,90 |
| Menor e maior dos cinco | 4,07 a 4,68 | 4,76 a 5,09 |
| Outros: EX-FE, EX1, EX2, MA | 4,48; 4,18; 4,14; 3,69 | 5,01; 5,15; 5,62; 3,90 |
| Menor e maior dos nove | 3,69 a 4,68 | 3,90 a 5,62 |
| IPCA | 4,63 | 4,68 |
| Meta (piso, teto) | 3,00 (1,50; 4,50) | 3,00 (1,50; 4,50) |

### Média dos cinco nos últimos 13 meses (%)

| Mês | Média | IPCA |
|---|---:|---:|
| out/2025 | 4,90 | 4,68 |
| dez/2025 | 4,61 | 4,26 |
| fev/2026 | 4,47 | 3,81 |
| abr/2026 | 4,38 | 4,39 |
| jun/2026 | 4,44 | 4,64 |
| ago/2026 | 4,36 | 4,22 |
| out/2026 | 4,50 | 4,63 |

Desde jan/2025, a média dos cinco ficou acima do teto em 14 dos 22 meses; o pico foi 5,27% em
abr/2025.

### Resposta

A tendência não está perto da meta. A média dos cinco núcleos está em 4,50% (4,4968%), no teto do
intervalo e 1,50 p.p. acima da meta de 3%; nenhum dos nove núcleos está abaixo de 3,69%. A média
caiu de 4,90% para 4,50% em um ano, mas está parada entre 4,36% e 4,53% desde fevereiro. Como o
IPCA cheio (4,63%) está colado nos núcleos, a alta do índice não vem de choques pontuais: reflete a
tendência, e por isso tende a persistir enquanto os núcleos não recuarem. Os núcleos de exclusão
EX0 e EX3 (4,68% e 4,67%), que tiram alimentos e energia, estão no topo da faixa: sem a comida, a
pressão continua, e vem dos serviços (5,65% em 12 meses, contra 3,12% dos bens industriais; Parte 4).
