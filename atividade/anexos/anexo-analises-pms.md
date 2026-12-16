# Anexo B · As análises da PMS e como construir cada uma

As tabelas, os códigos e os pesos estão no Anexo A (`anexo-sidra-pms.md`). Em todas as
fórmulas, `t` é o último mês divulgado, `X` é o índice de volume e as taxas estão em %.

## As análises desta aula

| Análise | Como se constrói | Tabela e variável |
|---|---|---|
| Trajetória e médias móveis | o índice de volume com ajuste e a média dos últimos 3 e dos últimos 6 meses desse índice, mês a mês | tabela 5906, variável 7168, tipo 56726 |
| Margem | `X[t] / X[t-1] − 1`, no índice com ajuste | tabela 5906, variável 7168 |
| Interanual | `X[t] / X[t-12] − 1`, no índice sem ajuste | tabela 5906, variável 7167 |
| Acumulada no ano | soma dos meses do ano até `t` dividida pela soma dos mesmos meses do ano anterior, menos 1 | tabela 5906, variável 7167 |
| Acumulada em 12 meses | soma de `t-11` a `t` dividida pela soma de `t-23` a `t-12`, menos 1 | tabela 5906, variável 7167 |
| Taxas por atividade | margem, interanual e 12 meses de cada uma das cinco atividades, com o peso ao lado | 8688 |
| Contribuições em série | mês a mês, contribuição = peso da atividade (base 2022) × variação interanual da atividade; resíduo = variação do total − soma das contribuições | 8688 e os pesos do Anexo A |
| Número-índice | índice com ajuste de cada atividade dividido pelo valor de dezembro de 2019 × 100 | tabela 8688, variável 7168 |
| Acumulado em 12 meses por atividade | mês a mês, a acumulada em 12 meses de cada atividade e do total | tabelas 8688 e 5906, variável 7167 |

## Análises para acrescentar ao relatório

| Análise | Como se constrói | Tabela e variável |
|---|---|---|
| Difusão | em cada mês, a parcela dos 19 segmentos com variação interanual positiva, em % | tabela 8688, variável 7167, códigos das subdivisões |

## Outras análises com as mesmas fontes (caderno prático)

Cada linha pode virar uma tool com o mesmo formato das funções da aula.

| Análise | Como se constrói | Fonte e códigos |
|---|---|---|
| Inflação dos serviços | a variação interanual da receita nominal menos a do volume aproxima a inflação dos serviços da PMS; comparar com o IPCA de serviços | 5906, tipos 56725 e 56726 |
| As 19 subdivisões | as mesmas taxas e contribuições nas folhas da classificação, com os pesos das subdivisões | 8688, códigos do Anexo A |
| Transporte de cargas e de passageiros | as taxas dos dois segmentos; cargas acompanha a indústria e o comércio, passageiros acompanha a renda | 8695 ou os códigos 56696 e 56697 na 8688 |
| Atividades turísticas | as quatro taxas do índice de turismo, que reúne alojamento, alimentação, transporte de passageiros e agências | 8694 |
| Serviços da PMS contra o PIB de serviços | acumulado em 12 meses do volume contra a variação interanual dos serviços no PIB; a diferença de cobertura explica os desvios | 5906 e tabela 1620 do PIB, código 90696 |
| Carrego dos serviços | média do ano com os meses que faltam no último nível, dividida pela média do ano anterior, menos 1 | tabela 5906, variável 7168 |

Regras para essas análises:

- Diferenças entre nominal e volume usam as duas séries da mesma tabela e do mesmo mês.
- Comparações com o PIB usam o acumulado em 12 meses, que é trimestralizável, e nunca a margem.
- A soma das subdivisões fecha na atividade, e a soma das atividades fecha no total, sempre
  com os pesos.
