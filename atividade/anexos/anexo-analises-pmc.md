# Anexo B · As análises da PMC e como construir cada uma

As tabelas, os códigos e os pesos estão no Anexo A (`anexo-sidra-pmc.md`). Em todas as
fórmulas, `t` é o último mês divulgado, `X` é o índice de volume e as taxas estão em %.

## As análises desta aula

| Análise | Como se constrói | Tabela e variável |
|---|---|---|
| Trajetória | O índice com ajuste sazonal do restrito e do ampliado, sem transformação | 8880 e 8881, variável 7170 |
| Margem | `X[t] / X[t-1] − 1`, no índice com ajuste | 7170 |
| Interanual | `X[t] / X[t-12] − 1`, no índice sem ajuste | 7169 |
| Acumulada no ano | soma dos meses do ano até `t` dividida pela soma dos mesmos meses do ano anterior, menos 1 | 7169 |
| Acumulada em 12 meses | soma de `t-11` a `t` dividida pela soma de `t-23` a `t-12`, menos 1 | 7169 |
| Verificação das taxas | comparar as quatro taxas com as variáveis 11708, 11709, 11710 e 11711 | 8880 ou 8881 |
| Margem bruta e ajustada | a margem calculada no índice sem ajuste e no índice com ajuste, para o mesmo mês; em dezembro a diferença é o Natal | 7169 e 7170 |
| Taxas por atividade | margem, interanual e 12 meses para cada atividade, com o peso ao lado | 8882 ou 8883 |
| Contribuições | contribuição = peso da atividade (base 2022) × variação interanual da atividade; resíduo = variação do total − soma das contribuições | 8882 ou 8883 e os pesos do Anexo A |
| Número-índice | índice com ajuste de cada atividade dividido pelo valor de dezembro de 2019 × 100 | 7170 em 8882 ou 8883 |

## Outras análises com as mesmas fontes (caderno prático)

Cada linha pode virar uma tool com o mesmo formato das seis da aula.

| Análise | Como se constrói | Fonte e códigos |
|---|---|---|
| Restrito contra ampliado | a diferença entre as taxas dos dois recortes no mesmo mês; quando divergem, a diferença vem de veículos, material de construção e atacado | 8880 e 8881 |
| Receita nominal contra volume | a variação da receita nominal menos a do volume aproxima a inflação do varejo | 56733 e 56734 na 8880 |
| Média móvel de 3 meses | média dos últimos 3 meses do índice com ajuste dividida pela média dos 3 meses anteriores, menos 1; suaviza a margem | 7170 |
| Carrego do varejo | média do ano com os meses que faltam no último nível, dividida pela média do ano anterior, menos 1 | 7170 |
| Varejo contra o consumo das famílias | acumulado em 12 meses do varejo ampliado contra a variação interanual do consumo das famílias no PIB | 8881 e tabela 1620 do PIB, código 93404 |
| Varejo por unidade da federação | as mesmas taxas com `localidades=N3[all]` | 8880 e 8881 |

Regras para essas análises:

- Razões e diferenças entre recortes usam sempre o mesmo tipo de índice (volume com volume).
- Comparações com o PIB usam o acumulado em 12 meses do varejo, que é trimestralizável, e
  nunca a margem mensal.
