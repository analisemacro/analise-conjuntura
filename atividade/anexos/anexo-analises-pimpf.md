# Anexo B · As análises da PIM-PF e como construir cada uma

As tabelas, os códigos e os pesos estão no Anexo A (`anexo-sidra-pimpf.md`). Em todas as
fórmulas, `t` é o último mês divulgado, `X` é o índice de produção física e as taxas estão em %.

## As análises desta aula

| Análise | Como se constrói | Tabela e variável |
|---|---|---|
| Trajetória | O índice com ajuste da indústria geral, da extrativa e da transformação | tabela 8888, variável 12607 |
| Margem | `X[t] / X[t-1] − 1`, no índice com ajuste | tabela 8888, variável 12607 |
| Interanual | `X[t] / X[t-12] − 1`, no índice sem ajuste | tabela 8888, variável 12606 |
| Acumulada no ano | soma dos meses do ano até `t` dividida pela soma dos mesmos meses do ano anterior, menos 1 | tabela 8888, variável 12606 |
| Acumulada em 12 meses | soma de `t-11` a `t` dividida pela soma de `t-23` a `t-12`, menos 1 | tabela 8888, variável 12606 |
| Taxas por categoria | margem, interanual e 12 meses de bens de capital, intermediários, duráveis e semi e não duráveis, com o peso | 8887 |
| Taxas por atividade | interanual e 12 meses das 24 atividades, com o peso | 8888 |
| Extrativa e transformação | o índice com ajuste das duas seções com dezembro de 2019 = 100, e a contribuição mês a mês: peso / 100 × interanual da seção; resíduo = indústria geral − soma | 8888 e os pesos do Anexo A |
| Difusão | em cada mês, a parcela das 24 atividades com variação interanual positiva, em %, ao lado da interanual da indústria geral | tabela 8888, variável 12606 |
| Acumulado em 12 meses por categoria | mês a mês, a acumulada em 12 meses das quatro categorias e da indústria geral | tabela 8887, variável 12606 |
| Média trimestral | a média do índice sem ajuste nos três meses de cada trimestre completo, e a variação contra o mesmo trimestre do ano anterior | tabela 8888, variável 12606 |
| Bens de capital e investimento | a interanual trimestral de bens de capital contra a interanual da FBCF no PIB, com a correlação | 8887 e tabela 1620, código 93406 |
| PIM-PF e PIB industrial | a interanual trimestral da transformação na PIM-PF contra a da indústria de transformação no PIB, com a correlação | 8888 e tabela 1620, código 90693 |

## Outras análises com as mesmas fontes (caderno prático)

Cada linha pode virar uma tool com o mesmo formato das funções da aula.

| Análise | Como se constrói | Fonte e códigos |
|---|---|---|
| Física, preço e nominal | nominal aproximado = índice físico sem ajuste × IPP / 100; as três séries rebaseadas para a média de 2022 = 100; a diferença entre nominal e física é o preço | 8888 (12606) e 6903 (10008) |
| Insumos da construção civil | as quatro taxas do índice de insumos típicos da construção, que antecipa a atividade da construção no PIB | 8886 |
| Indicadores especiais | as taxas dos agrupamentos especiais (como bens de consumo duráveis exceto automóveis) | 8889 |
| Grupos e classes | as taxas de produtos selecionados, como abate de carnes, refino de açúcar ou fabricação de fertilizantes | 8885 |
| Capital contra consumo | a diferença entre as interanuais de bens de capital e de bens de consumo; positiva quando o investimento lidera | 8887, 129278 e 129300 |
| Carrego da indústria | média do ano com os meses que faltam no último nível, dividida pela média do ano anterior, menos 1 | tabela 8888, variável 12607 |

Regras para essas análises:

- Toda comparação da PIM-PF com uma série em reais passa pelo IPP ou por outro deflator;
  sem isso, o que parece crescimento pode ser preço.
- Comparações com o PIB usam médias trimestrais do índice sem ajuste, e nunca a margem.
- A soma das categorias e a soma das atividades fecham na indústria geral só com os pesos.
