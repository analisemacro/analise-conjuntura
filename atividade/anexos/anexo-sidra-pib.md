# Anexo A · As fontes do PIB: tabelas e parâmetros do SIDRA, SGS e Focus

Fonte: catálogo do IBGE (`https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/metadados`),
conferido em outubro de 2026. Use só estes códigos. Se precisar de outro, consulte o
endereço de metadados da tabela em vez de supor.

## Endereço da API

```
https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]&classificacao=11255[{categorias}]
```

- `inicio` e `fim` no formato AAAATT (ex.: 201401 = 1º trimestre de 2014). Para trazer até o
  último divulgado, use `fim` = 209904.
- `categorias`: códigos separados por vírgula, ou `all`.
- `N1[all]` = Brasil.
- Valores ausentes chegam como "...", "-" ou "X" e devem ser descartados.
- A série começa em 199601 nas tabelas com a classificação 11255; a 6726 e a 2072 começam em 200001.
- As tabelas 6727, 6726 e 2072 não têm classificação: o endereço termina em `localidades=N1[all]`, sem o parâmetro `classificacao`.

## Tabelas e variáveis

| Tabela | Conteúdo | Variável | Unidade |
|---|---|---|---|
| 1620 | Índice de volume encadeado, sem ajuste sazonal | 583 | Média 1995 = 100 |
| 1621 | Índice de volume encadeado, com ajuste sazonal | 584 | Média 1995 = 100 |
| 1846 | Valores a preços correntes | 585 | R$ milhões |
| 5932 | Taxas publicadas pelo IBGE | 6561 interanual; 6562 acumulada em 4 trimestres; 6563 acumulada no ano; 6564 contra o trimestre anterior (com ajuste) | % |
| 6612 | Valores encadeados a preços de 1995, sem ajuste sazonal | 9318 | R$ milhões de 1995 |
| 6613 | Valores encadeados a preços de 1995, com ajuste sazonal | 9319 | R$ milhões de 1995 |
| 6727 | Taxa de investimento do trimestre (sem classificação, só total) | 2517 | % |
| 6726 | Taxa de poupança do trimestre (sem classificação, só total; desde 2000) | 9774 | % |
| 2072 | Contas econômicas trimestrais (sem classificação; desde 2000): 933 PIB, 936 renda nacional bruta, 938 renda disponível bruta, 939 consumo final, 940 poupança bruta, 941 formação bruta de capital, 943 capacidade/necessidade de financiamento | 933 a 943 | R$ milhões |

## Classificação 11255 (setores e componentes)

| Código | Nome curto | Ótica |
|---|---|---|
| 90687 | agropecuaria | oferta |
| 90691 | industria | oferta |
| 90692 | extrativa | oferta (subsetor da indústria) |
| 90693 | transformacao | oferta (subsetor da indústria) |
| 90695 | eletricidade | oferta (subsetor da indústria) |
| 90694 | construcao | oferta (subsetor da indústria) |
| 90696 | servicos | oferta |
| 90697 | comercio | oferta (subsetor dos serviços) |
| 90698 | transporte | oferta (subsetor dos serviços) |
| 90699 | informacao | oferta (subsetor dos serviços) |
| 90700 | financeiro | oferta (subsetor dos serviços) |
| 90702 | imobiliario | oferta (subsetor dos serviços) |
| 90701 | outros_servicos | oferta (subsetor dos serviços) |
| 90703 | adm_publica | oferta (subsetor dos serviços) |
| 90705 | va | valor adicionado |
| 90706 | impostos | oferta |
| 90707 | pib | total |
| 93404 | familias | demanda |
| 93405 | governo | demanda |
| 93406 | fbcf | demanda |
| 102880 | estoques | demanda |
| 93407 | exportacao | demanda |
| 93408 | importacao | demanda |

Os subsetores somam o setor: extrativa + transformacao + eletricidade + construcao = industria;
comercio + transporte + informacao + financeiro + imobiliario + outros_servicos + adm_publica = servicos.

## Outras fontes usadas nas comparações

| Fonte | O que traz | Endereço | Observações |
|---|---|---|---|
| SGS do BCB, série 24363 | IBC-Br com ajuste sazonal, mensal, índice (2002 = 100) | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.24363/dados?formato=json&dataInicial=01/01/2003` | Datas em DD/MM/AAAA; o valor chega como texto |
| SGS do BCB, série 24364 | IBC-Br sem ajuste sazonal, mensal | `.../bcdata.sgs.24364/dados?formato=json` | Para comparações interanuais |
| Expectativas do BCB (Focus) | Mediana das projeções anuais do mercado para o PIB | `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais?$format=json&$filter=Indicador eq 'PIB Total' and DataReferencia eq '2026'` | Campos `Data` (dia da pesquisa), `DataReferencia` (ano projetado), `Mediana`, `Media`; uma linha por dia, usar a última `Data` anterior à divulgação |

## Regras que evitam erro

- A tabela 1621 e a 6613 **não trazem impostos (90706)**: a margem dos impostos não existe.
- A variação de estoque (102880) **existe só na tabela 1846**, a preços correntes.
- Crescimento usa volume (1620, 1621); peso e razões entre componentes usam valores
  correntes (1846).
- Comparação com o trimestre anterior usa a série com ajuste (1621); as demais comparações
  usam a série sem ajuste (1620).
- O último trimestre é o último que a API devolve, nunca uma data fixa no código.
- A taxa de investimento da 6727 é a do trimestre isolado (FBCF / PIB do próprio trimestre); a
  da aula soma 4 trimestres. As duas só coincidem na média do ano.
- O IBC-Br é mensal: para comparar com o PIB, tirar a média dos três meses de cada trimestre.
- A classificação 11255 é do SIDRA. O SGS e o Focus têm códigos próprios, listados acima.
