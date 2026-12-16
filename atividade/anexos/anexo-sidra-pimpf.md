# Anexo A · As fontes da PIM-PF: tabelas, variáveis, códigos e pesos

Fonte: catálogo do IBGE (`https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/metadados`)
e as tabelas de pesos da PIM-PF no FTP do IBGE, conferidos em novembro de 2026. Use só estes
códigos. Se precisar de outro, consulte o endereço de metadados da tabela em vez de supor.

## Endereço da API

```
https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]&classificacao={classificacao}[{codigos}]
```

- `inicio` e `fim` no formato AAAAMM. Para trazer até o último divulgado, use `fim` = 209912.
- A classificação é 544 na tabela 8888 (seções e atividades) e 543 na 8887 (grandes
  categorias). A PIM-PF não tem a classificação de tipo de índice: ela mede só quantidade.
- `N1[all]` = Brasil. A PIM-PF regional está em outras tabelas, fora desta aula.
- Valores ausentes chegam como "...", "-" ou "X" e devem ser descartados.
- Todas as séries começam em 200201.

## Tabelas e variáveis (base 2022 = 100, ponderação da PIA 2019)

| Tabela | Conteúdo | Classificação |
|---|---|---|
| 8888 | Indústria geral, extrativa, transformação e 24 atividades | 544 |
| 8887 | Grandes categorias econômicas | 543 |
| 8885 | Grupos e classes industriais selecionados | própria |
| 8886 | Insumos típicos da construção civil | própria |
| 8889 | Indicadores especiais | própria |

As tools usam duas variáveis, presentes em todas as tabelas:

| Variável | Conteúdo | Unidade |
|---|---|---|
| 12606 | Número-índice, sem ajuste sazonal | 2022 = 100 |
| 12607 | Número-índice com ajuste sazonal | 2022 = 100 |

Todas as taxas, contribuições, difusões e médias trimestrais saem desses dois índices.

## Classificação 544 (seções e atividades, CNAE 2.0) e pesos, em %

| Código | Nome curto | Seção ou atividade | Peso |
|---|---|---|---|
| 129314 | geral | 1 Indústria geral | 100,00 |
| 129315 | extrativa | 2 Indústrias extrativas | 14,56 |
| 129316 | transformacao | 3 Indústrias de transformação | 85,44 |
| 129317 | alimentos | 3.10 Produtos alimentícios | 15,09 |
| 129318 | bebidas | 3.11 Bebidas | 2,99 |
| 129319 | fumo | 3.12 Produtos do fumo | 0,42 |
| 129320 | texteis | 3.13 Produtos têxteis | 1,27 |
| 129321 | vestuario | 3.14 Vestuário e acessórios | 2,02 |
| 129322 | couro_calcados | 3.15 Couro, artigos para viagem e calçados | 1,44 |
| 129323 | madeira | 3.16 Produtos de madeira | 1,05 |
| 129324 | celulose_papel | 3.17 Celulose, papel e produtos de papel | 3,70 |
| 129325 | impressao | 3.18 Impressão e reprodução de gravações | 0,60 |
| 129326 | petroleo_biocombustiveis | 3.19 Coque, derivados do petróleo e biocombustíveis | 13,52 |
| 56689 | quimicos | 3.20 Produtos químicos | 7,44 |
| 129330 | farmaceuticos | 3.21 Farmoquímicos e farmacêuticos | 2,42 |
| 129331 | borracha_plastico | 3.22 Borracha e material plástico | 3,44 |
| 129332 | minerais_nao_metalicos | 3.23 Minerais não metálicos | 2,67 |
| 129333 | metalurgia | 3.24 Metalurgia | 4,94 |
| 129334 | produtos_de_metal | 3.25 Produtos de metal, exceto máquinas | 3,01 |
| 129335 | informatica_eletronicos | 3.26 Informática, eletrônicos e ópticos | 2,02 |
| 129336 | maquinas_eletricas | 3.27 Máquinas, aparelhos e materiais elétricos | 2,27 |
| 129337 | maquinas_equipamentos | 3.28 Máquinas e equipamentos | 3,84 |
| 129338 | veiculos | 3.29 Veículos automotores, reboques e carrocerias | 6,19 |
| 129339 | outros_transporte | 3.30 Outros equipamentos de transporte | 1,14 |
| 129340 | moveis | 3.31 Móveis | 1,15 |
| 129341 | produtos_diversos | 3.32 Produtos diversos | 1,22 |
| 129342 | manutencao | 3.33 Manutenção, reparação e instalação de máquinas | 1,59 |

## Classificação 543 (grandes categorias econômicas) e pesos, em %

| Código | Nome curto | Categoria | Peso | O que sinaliza |
|---|---|---|---|---|
| 129278 | bens_capital | 1 Bens de capital | 6,01 | Investimento das empresas |
| 129283 | bens_intermediarios | 2 Bens intermediários | 60,55 | Insumos: a cadeia produtiva |
| 129300 | bens_consumo | 3 Bens de consumo | 31,84 | Soma das duas abaixo |
| 129301 | duraveis | 31 Bens de consumo duráveis | 4,36 | Crédito e renda: carros, eletrodomésticos |
| 129305 | semi_nao_duraveis | 32 Semiduráveis e não duráveis | 27,48 | Renda corrente: alimentos, vestuário, combustíveis |
| 129311 | nao_especificados | 9 Bens não especificados | 1,60 | Fora das quatro categorias |

A tabela 8887 abre ainda cada categoria em subgrupos (110, 120, 210 a 280, 311 a 325), com os
códigos 129280 a 129310 no catálogo.

Os pesos vêm das tabelas 4 e 6 da pasta "Produtos selecionados 2023" da PIM-PF
(`ftp.ibge.gov.br/Industrias_Extrativas_e_de_Transformacao/Pesquisa_Industrial_Mensal_Producao_Fisica/`)
e têm como base o valor da transformação industrial da PIA 2019. O IBGE encadeia os pesos; a
contribuição com pesos fixos aproxima a variação da indústria geral, e a diferença fica no resíduo.

## PIB trimestral, para as comparações

As comparações com o PIB usam a `coletar_pib` da `pib_tools.py`, da aula 06.

| Fonte | O que traz | Códigos |
|---|---|---|
| Tabela 1620, variável 583 | Índice de volume trimestral do PIB, sem ajuste sazonal | Classificação 11255: formação bruta de capital fixo 93406; indústria de transformação 90693; indústrias extrativas 90692; indústria total 90691 |

- Os trimestres vêm no formato AAAATT (ex.: 202602). A média trimestral da PIM-PF usa o
  mesmo formato e só considera trimestres completos.
- A comparação usa a variação contra o mesmo trimestre do ano anterior nas duas séries.

## Fonte complementar: o IPP (caderno prático)

| Fonte | O que traz | Endereço | Observações |
|---|---|---|---|
| IPP, tabela 6903, variável 10008 | Índice de Preços ao Produtor da indústria geral, dezembro de 2018 = 100 | `.../agregados/6903/periodos/{inicio}-209912/variaveis/10008?localidades=N1[all]&classificacao=842[46608]` | Mensal, desde 200912; a classificação 842 abre extrativa (46609), transformação (46610) e as atividades |

## Regras que evitam erro

- A PIM-PF mede **quantidade produzida**. Ela não tem receita nem faturamento. Comparar a
  produção física com uma série em reais exige deflacionar a série em reais, ou multiplicar a
  física por um índice de preços (o IPP) para chegar a um valor nominal aproximado.
- A margem usa o índice **com ajuste sazonal** (12607); interanual, acumulada no ano e em 12
  meses usam o índice **sem ajuste** (12606).
- Extrativa e transformação somam a indústria geral com os pesos 14,56 e 85,44; as 24
  atividades somam a transformação.
- Duráveis e semi e não duráveis somam os bens de consumo. As quatro categorias usadas na
  leitura (capital, intermediários, duráveis, semi e não duráveis) mais os não especificados
  somam a indústria geral.
- A indústria é menos de um quinto do PIB: a PIM-PF diz muito sobre a indústria e pouco sobre
  a atividade agregada.
- A difusão conta as 24 atividades da transformação com variação interanual positiva e divide
  pelo número de atividades com dado no mês.
- O último mês é o último que a API devolve, nunca uma data fixa no código.
