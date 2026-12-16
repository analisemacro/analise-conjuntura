---
name: graficos-conjuntura
description: Padrão de todo gráfico de conjuntura do curso (PIB, IPCA, produção industrial, emprego e qualquer outro indicador). Use sempre que for desenhar um gráfico a partir da lista de registros devolvida por uma tool (pib_tools e similares) — níveis, taxas, variação na margem, contribuições ou comparação entre componentes. Gera PNG 1170×540 com fundo branco na paleta navy/ciano/âmbar da Análise Macro, com título-leitura, unidade no subtítulo, rodapé com a fonte da tool, último valor anotado e vírgula decimal. NÃO se aplica a figuras didáticas de aula sem dados de tool (use material-am) nem a carrossel/post (carrossel-design).
---

# Gráficos de conjuntura

Todo gráfico de conjuntura passa pela função `grafico` do módulo `estilo.py`, nesta
pasta. Ela recebe sempre dois argumentos, **a lista de registros devolvida por uma tool**
e **o nome do indicador**, e devolve o caminho do PNG.

```python
import sys
sys.path.insert(0, ".claude/skills/graficos-conjuntura")
from estilo import grafico

grafico(registros, "PIB", titulo="Exportações puxam a demanda")
```

## Quando usar

- Qualquer gráfico feito a partir de uma tool de coleta ou análise (`pib_tools.py` e as
  equivalentes de IPCA, produção industrial, emprego).
- Para refazer um gráfico que saiu fora do padrão.

Não desenhe gráfico de conjuntura com matplotlib direto: se faltar um tipo, acrescente-o ao
`estilo.py` respeitando as regras abaixo.

## O que a tool precisa entregar

- Um campo de período: `trimestre` (AAAATT) para séries trimestrais, `mes` (AAAAMM) ou
  `data` (DD/MM/AAAA do SGS, ou AAAA-MM-DD) para mensais.
- O campo `fonte` em cada registro, no formato `"IBGE, SIDRA, tabela N"` ou
  `"BCB, SGS, série N"`. Sem ele a função para com erro: a fonte nunca é escrita à mão.
- Campos numéricos com o valor (`valor`, `margem`, `interanual`, `contribuicao`...) e,
  quando há vários componentes, um campo `setor` ou `componente`.

## Padrão visual (fixo no módulo)

| Elemento | Regra |
|---|---|
| Cores | navy `#1c2d4f` na série principal e títulos; ciano `#18a0d7` na segunda série; âmbar `#f59e0b` só no último valor; cinza `#64748b` nos textos secundários; `#dbe6f0` na grade; branco `#ffffff` no fundo. Nenhuma outra cor. Nas empilhadas, os componentes além do terceiro usam hachura nessas mesmas cores |
| Formato | PNG 1170 × 540 px, fundo branco `#ffffff` (nunca transparente: some em fundos escuros), fonte sem serifa, sem bordas de cima e da direita |
| Título | à esquerda, com a **leitura** do gráfico ("Exportações puxam a demanda"), não a descrição |
| Subtítulo | o que é a medida e a unidade (%, p.p., índice, R$ milhões) |
| Rodapé | `Elaboração: Análise Macro · dados: {fonte}`, com a fonte vinda dos registros |
| Último valor | marcado em âmbar e anotado na ponta da série |
| Números | vírgula decimal, uma casa |
| Períodos | `2026T2` (trimestral) ou `set/2026` (mensal); o último período sempre aparece no eixo |

## Tipo de gráfico por análise

O tipo é deduzido dos campos; passe `tipo=` só para forçar.

| Análise | Tipo | Quando é escolhido |
|---|---|---|
| Níveis e séries no tempo (índice, taxa interanual, taxa de investimento) | `linha`, até duas séries (navy e ciano) | padrão |
| Variação na margem | `barras`, a última em âmbar | campo `margem` sem componentes |
| Contribuições | `barras` empilhadas (positivas para cima, negativas para baixo), total como losango, o último em âmbar | campo `contribuicao` |
| Comparar componentes | `paineis` lado a lado, um por setor/componente, mesmo eixo y | registros com `setor`/`componente` |

## Parâmetros opcionais

- `titulo`: a leitura. **Sempre escreva-a olhando o dado**; o título automático
  ("Exportação puxa o PIB em 2026T2") é só um recurso de reserva.
- `campo`: o campo a desenhar, ou uma lista de dois para a linha com duas séries.
- `inicio`: primeiro período mostrado (`"202301"`), para não comprimir dezenas de barras.
- `unidade`, `tipo`, `arquivo` (padrão `<indicador>-<tipo>.png`).

## Exemplo: contribuições da demanda para o PIB

```python
import sys
sys.path.insert(0, ".claude/skills/graficos-conjuntura")
from estilo import grafico
from pib_tools import contribuicoes_pib

registros = contribuicoes_pib("demanda", "202301")
# [{"trimestre": "202602", "componente": "exportacao", "peso": 18.16,
#   "variacao": 3.84, "contribuicao": 0.7, "fonte": "IBGE, SIDRA, tabelas 1620 e 1846"}, ...]

grafico(
    registros,
    "PIB",
    titulo="Exportações e governo sustentam o PIB pela demanda",
    arquivo="graficos/pib-contribuicoes-demanda.png",
)
```

Resultado: barras empilhadas com famílias, governo, FBCF, exportação, importação (negativa)
e resíduo; o PIB total como losango navy, o de 2026T2 em âmbar com "2,0" anotado; rodapé
"Elaboração: Análise Macro · dados: IBGE, SIDRA, tabelas 1620 e 1846".

Outros usos:

```python
grafico(taxas_pib(), "PIB", campo="margem", inicio="202201")             # barras
grafico(taxas_pib(), "PIB", campo=["interanual", "acumulada_4t"])       # linha, 2 séries
grafico(taxas_componentes("oferta"), "PIB", campo="interanual", inicio="202201")  # painéis
grafico(taxa_investimento("201001"), "PIB")                             # linha
```

## Checagem antes de entregar

Abra o PNG e confira: título é uma leitura, unidade no subtítulo, fonte no rodapé, último
período no eixo e anotado, vírgula decimal, nenhuma cor fora da paleta.
