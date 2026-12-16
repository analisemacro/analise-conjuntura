# Anexo A · As fontes fiscais: SICONFI, Relatório de Gestão Fiscal

Primeira etapa da análise das contas públicas: a despesa com pessoal dos estados contra os
limites da Lei de Responsabilidade Fiscal (LRF, Lei Complementar 101/2000). Rota e campos
conferidos na API em novembro de 2026.

## A rota /rgf do SICONFI

```
https://apidatalake.tesouro.gov.br/ords/siconfi/tt/rgf?an_exercicio={ano}&in_periodicidade=Q&nr_periodo={quadrimestre}&co_tipo_demonstrativo=RGF&no_anexo=RGF-Anexo%2001&co_esfera=E&co_poder=E&id_ente={codigo_ibge}
```

| Parâmetro | Valor | O que é |
|---|---|---|
| an_exercicio | AAAA | ano do exercício |
| in_periodicidade | Q | quadrimestral (estados publicam o RGF por quadrimestre) |
| nr_periodo | 1, 2 ou 3 | 1 = jan-abr, 2 = mai-ago, 3 = set-dez |
| co_tipo_demonstrativo | RGF | Relatório de Gestão Fiscal |
| no_anexo | RGF-Anexo 01 | Demonstrativo da Despesa com Pessoal |
| co_esfera | E | estados e Distrito Federal |
| co_poder | E | Poder Executivo |
| id_ente | 2 dígitos | código IBGE da UF (11 = RO … 53 = DF) |

- A API traz **um ente por chamada**. A resposta é um JSON com a lista `items`; cada item
  tem `cod_conta` (a linha), `coluna`, `valor`, `conta` (o rótulo da linha), `uf` e
  `instituicao`. `hasMore` indica se há outra página.
- Um quadrimestre só entra na análise se **os 27 entes** publicaram: o último quadrimestre
  comum é procurado do mais recente para trás, nunca fixado no código.
- A API às vezes demora ou recusa a conexão: a coleta tenta de novo até cinco vezes.

## As linhas e as colunas usadas

| Linha (`cod_conta`) | Rótulo no RGF | Colunas usadas |
|---|---|---|
| DespesaComPessoalTotal | Despesa total com pessoal - DTP (VI) = (IIIa + IIIb) | `Valor`, `% sobre a RCL Ajustada` |
| ReceitaCorrenteLiquidaAjustada | Receita corrente líquida ajustada para cálculo dos limites da despesa com pessoal (V) | `Valor` |
| LimiteMaximoDespesaComPessoalTotal | Limite máximo (VII) | `% sobre a RCL Ajustada` |
| LimitePrudencialDespesaComPessoalTotal | Limite prudencial (VIII) = 0,95 × VII | `% sobre a RCL Ajustada` |
| LimiteDeAlertaDespesaComPessoalTotal | Limite de alerta (IX) = 0,90 × VII | `% sobre a RCL Ajustada` |

- **Percentual publicado:** coluna `% sobre a RCL Ajustada` da linha DespesaComPessoalTotal.
- **Percentual recalculado:** `Valor` de DespesaComPessoalTotal / `Valor` de
  ReceitaCorrenteLiquidaAjustada × 100. A conferência compara os dois.
- As colunas `<MR-11>` a `<MR>` são os 12 meses do período, e `TOTAL (ÚLTIMOS 12 MESES) (a)`
  e `INSCRITAS EM RESTOS A PAGAR NÃO PROCESSADOS (b)` compõem a despesa; não são usadas aqui.

## Os limites da LRF para o Poder Executivo estadual

| Limite | % da RCL ajustada | Base legal |
|---|---|---|
| Máximo | 49% | art. 20, inciso II, alínea "c", da LRF (o art. 19, II, fixa 60% para o estado como um todo) |
| Prudencial | 95% do máximo: 46,55% | parágrafo único do art. 22 da LRF. Acima dele, o Poder fica proibido de conceder aumentos, criar cargos e contratar horas extras, entre outras vedações |
| Alerta | 90% do máximo: 44,1% | inciso II do § 1º do art. 59 da LRF. O Tribunal de Contas alerta o Poder |

Acima do limite máximo, o art. 23 da LRF exige eliminar o excesso nos dois quadrimestres
seguintes, pelo menos um terço no primeiro.

## As faixas

| Faixa | Condição |
|---|---|
| Abaixo do alerta | DTP < limite de alerta |
| Entre alerta e prudencial | alerta ≤ DTP < prudencial |
| Entre prudencial e máximo | prudencial ≤ DTP < máximo |
| Acima do máximo | DTP ≥ máximo |

As faixas usam o percentual publicado e os limites publicados de cada estado.

## O que os dados mostraram (2º quadrimestre de 2026)

- **Os limites não são iguais em todos os estados.** Bahia, Goiás e Pará publicam limite máximo de
  48,6% (prudencial 46,17% e alerta 43,74%) para o Executivo, e os demais 49%. Cada estado é
  comparado com os próprios limites.
- **O Amapá publicou os limites como fração** (0,49, 0,47 e 0,44) na coluna de percentual. A
  tool multiplica por 100 quando os três limites vêm abaixo de 1 e marca o registro com
  `limites_em_fracao`.
- O percentual recalculado com a coluna `Valor` bateu com o publicado nos 27 entes, inclusive
  em São Paulo (42,28%) e no Rio Grande do Norte (55,17%).

---

# Etapa 2 · Resultado primário do Governo Central: receita e despesa em % do PIB

## A planilha do RTN

| Item | Valor |
|---|---|
| Conjunto (CKAN do Tesouro Transparente) | "Resultado do Tesouro Nacional - Série Histórica", id `resultado-do-tesouro-nacional` |
| Como achar o arquivo | `https://www.tesourotransparente.gov.br/ckan/api/3/action/package_show?id=resultado-do-tesouro-nacional`; o recurso de formato XLSX com "Mensal" no nome. O endereço muda a cada divulgação e nunca é fixado no código |
| Arquivo usado (nov/2026) | `seriehistoricajul26.xlsx` |
| Aba | `1.1`: Resultado Primário do Governo Central - Brasil - Mensal - Resumida |
| Unidade | R$ milhões, valores correntes |
| Formato | um mês por coluna; a linha "Discriminação" tem as datas, de jan/1997 em diante |
| Último mês | jul/2026 |

## As linhas

| Nome na tool | Rótulo na aba 1.1 (início) |
|---|---|
| receita_liquida | `3. RECEITA LÍQUIDA (1-2)`: receita total menos transferências por repartição de receita |
| despesa_total | `4. DESPESA TOTAL` |

A linha é achada pelo início do rótulo, e não pela posição, porque o Tesouro pode inserir
linhas na aba.

## O denominador

| Item | Valor |
|---|---|
| Série | SGS 4382: PIB acumulado nos últimos 12 meses, valores correntes, R$ milhões |
| Endereço | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.4382/dados?formato=json` |
| Fórmula | `soma de t-11 a t da linha / PIB 12 meses de t × 100`, o mesmo mês no numerador e no denominador |

Receita e despesa estão em R$ correntes, como o PIB: a razão dispensa deflator. A primeira
observação é dez/1997, o primeiro mês com 12 meses somados.

## O que os dados mostraram

- Em 12 meses até jul/2026: receita líquida de 18,7% do PIB, despesa total de 19,2% e resultado
  de −0,6% do PIB (receita − despesa, que difere do primário oficial pelo fundo soberano e
  pela discrepância estatística, ausentes desta conta).
- De dezembro a dezembro, o resultado piorou em 14 anos (contando jul/2026 contra dez/2025).
  **A despesa subiu nos 14.** A receita caiu em 9 deles, e só em 2014 a queda da receita
  (−1,0 p.p.) pesou mais que a alta da despesa (+0,8 p.p.).
- Em 2010, receita e despesa sobem juntas pela capitalização da Petrobras (cessão onerosa),
  que entra dos dois lados e quase não muda o resultado.

---

# Etapa 3 · Déficit nominal do setor público: primário e juros

## Os códigos (catálogo de dados abertos do Banco Central, conferido em nov/2026)

| Nome na tool | Código SGS | Nome no catálogo | Unidade |
|---|---|---|---|
| primario | 5793 | NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em 12 meses - Resultado primário - Total - Setor público consolidado | % do PIB |
| juros | 5760 | NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em 12 meses - Juros nominais - Total - Setor público consolidado | % do PIB |
| nominal | 5727 | NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em 12 meses - Resultado nominal - Total - Setor público consolidado | % do PIB |

- Catálogo: `https://dadosabertos.bcb.gov.br/api/3/action/package_search?q=...`; o nome do
  conjunto começa pelo código da série (ex.: `5793-nfsp-sem-desvalorizacao-cambial...`).
- Endereço, sempre com as duas datas:
  `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial=01/01/2002&dataFinal=30/09/2026`
- As três séries começam em nov/2002 (o primeiro mês com 12 meses acumulados); último mês
  em nov/2026: set/2026.
- Setor público consolidado = Governo Central + governos regionais + empresas estatais
  (exceto Petrobras e Eletrobras); "sem desvalorização cambial" tira dos juros o efeito do
  câmbio sobre a dívida indexada.

## A inversão do sinal

Na NFSP (necessidades de financiamento), **positivo é déficit**. A tool `nfsp_pib`:

| Série | Na NFSP | Na tool |
|---|---|---|
| primário (5793) | positivo = déficit primário | **sinal invertido**: positivo = superávit |
| nominal (5727) | positivo = déficit nominal | **sinal invertido**: positivo = superávit |
| juros (5760) | positivo = despesa de juros | mantido: positivo = despesa |

Com o sinal invertido, vale a identidade **nominal = primário − juros**. A tool calcula
`diferenca = nominal − (primário − juros)` em cada mês: de nov/2002 a set/2026, a maior
diferença é de 0,01 p.p., arredondamento do Banco Central.

## O que os dados mostraram

- Set/2026, em 12 meses: déficit nominal de 9,52% do PIB = déficit primário de 0,52% + juros de
  8,99%. Os juros respondem por 94% do déficit nominal.
- De 2003 a 2013, o primário era superavitário (de 1,7% a 4,1% do PIB) e cobria parte dos
  juros: o déficit nominal ficava menor que os juros.
- Só em 2020 o primário passou dos juros como fonte do déficit: déficit primário de 9,24% do
  PIB contra juros de 4,11%, num déficit nominal de 13,34%.

---

# Etapa 4 · Primário por grupo do setor público

## Os códigos (catálogo de dados abertos do Banco Central, conferido em nov/2026)

Todos se chamam "NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em 12 meses -
Resultado primário - Total - {grupo}" e estão em % do PIB; só a última parte muda.

| Grupo na análise | Código SGS | Última parte do nome no catálogo |
|---|---|---|
| Governo Central | 5783 | Governo Federal e Banco Central |
| Estados e municípios | 5786 | Governos estaduais e municipais |
| Empresas estatais | 5789 | Empresas estatais |
| Setor público consolidado | 5793 | Setor público consolidado |

- O catálogo não tem série com o nome "Governo Central": o grupo equivalente é "Governo
  Federal e Banco Central".
- Há aberturas mais finas que **não** entram na soma, para não contar duas vezes: 5784
  (Governo Federal), 5785 (Banco Central), 5787 (governos estaduais), 5788 (governos
  municipais), 5790, 5791 e 5792 (estatais federais, estaduais e municipais).
- Endereço, sempre com `dataInicial` e `dataFinal`; séries de nov/2002 a set/2026.

## O sinal e a soma

- Na NFSP, positivo é déficit. A tool `primario_grupos` **inverte o sinal das quatro séries**:
  superávit fica positivo.
- Conferência: `diferenca = Governo Central + estados e municípios + estatais − consolidado`.
  **A maior diferença, em valor absoluto, é de 0,01 p.p.** (dez/2002, entre outros); a
  diferença é diferente de zero em 102 dos 287 meses, sempre de 0,01 p.p., arredondamento do
  Banco Central.

## O que os dados mostraram

- O primário do setor público segue o do Governo Central. Set/2026, em 12 meses: consolidado de
  −0,52% do PIB = Governo Central −0,39% + estados e municípios −0,06% + estatais −0,07%.
- Estados e municípios ficaram quase sempre no superávit: de nov/2002 a dez/2025, o primário
  deles variou de −0,13% a 1,37% do PIB. Em set/2026, está em −0,06%.
- As estatais ficam perto de zero: de −0,10% a 0,41% do PIB no mesmo período.
- Em 2020, o Governo Central chegou a −9,8% do PIB, enquanto estados e municípios
  continuavam no positivo.

---

# Etapa 5 · Dívida pública e o primário que estabiliza a dívida

## As séries

| Nome na tool | Código SGS | Nome | Grupo do governo | Unidade |
|---|---|---|---|---|
| dbgg | 13762 | Dívida bruta do governo geral (% PIB) - Metodologia utilizada a partir de 2008 | **governo geral**: Governo Federal, INSS, estados e municípios; sem Banco Central e sem estatais | % do PIB |
| dlsp | 4513 | Dívida Líquida do Setor Público (% PIB) - Total - Setor público consolidado | **setor público consolidado**: governo geral, Banco Central e estatais (exceto Petrobras e Eletrobras), descontados os ativos | % do PIB |
| dlsp em R$ | 4478 | Dívida Líquida do Setor Público - Saldos em R$ milhões - Total - Setor público consolidado | setor público consolidado | R$ milhões |
| juros | 5760 | NFSP sem desvalorização cambial (% PIB) - Fluxo acumulado em 12 meses - Juros nominais - Total - Setor público consolidado | setor público consolidado | % do PIB |
| primário efetivo | 5793 | idem, Resultado primário | setor público consolidado | % do PIB (sinal invertido) |
| PIB de 12 meses | 4382 | PIB acumulado dos últimos 12 meses, valores correntes | – | R$ milhões |
| IPCA | 433 | IPCA, variação mensal | – | % no mês |

- 13762, 4513, 4478, 5760 e 5793: nome conferido no catálogo de dados abertos do Banco Central.
  433 e 4382 não foram achados pela busca do catálogo (o nome do conjunto não começa pelo
  código); a 4382 foi conferida pelos números: 4478 / 4382 = 70,0% em set/2026, igual à 4513.
- Todas as chamadas usam `dataInicial` e `dataFinal`. As dívidas vêm desde dez/2006 (início
  da 13762); o primário que estabiliza, desde jan/2003.
- Não há série de juros de 12 meses em R$ achada no catálogo: os juros em R$ saem de
  5760 / 100 × 4382, do mesmo mês.

## O primário que estabiliza a dívida líquida

s* = (r − g) / (1 + g) × d, com tudo em fração e o resultado em % do PIB.

| Termo | Cálculo |
|---|---|
| d | dívida líquida do setor público, % do PIB (4513), no mês t |
| juros de 12 meses, R$ | 5760[t] / 100 × 4382[t] |
| i, juro nominal implícito | juros de 12 meses em R$ / dívida líquida em R$ de 12 meses antes (4478[t−12]) |
| IPCA de 12 meses | produto de (1 + 433/100) de t−11 a t, menos 1 |
| **r**, juro real | (1 + i) / (1 + IPCA 12m) − 1 |
| **g**, crescimento real | taxa acumulada em quatro trimestres do PIB (soma de 4 trimestres / 4 anteriores − 1, SIDRA 1620, `taxas_pib` da pib_tools), do trimestre que contém o mês t; depois do último trimestre divulgado (2026T2), vale o último |
| efetivo | −5793[t]: primário do setor público consolidado em 12 meses, superávit positivo |
| folga | efetivo − s*: positiva quando o primário basta para a dívida líquida cair |

- O juro implícito sobre a dívida **líquida** é alto porque os ativos que a reduzem (reservas,
  créditos) rendem menos que o passivo: r em set/2026 é de 9,9% real ao ano.

## O que os dados mostraram (set/2026)

- Dívida bruta do governo geral: 83,0% do PIB, ante 77,8% em set/2025 (+5,1 p.p.). Mínimo de
  51,3% em dez/2011; máximo de 87,7% em out/2020.
- Dívida líquida do setor público: 70,0% do PIB, ante 64,6% em set/2025 (+5,4 p.p.). Mínimo de
  30,0% em jan/2014; máximo de 70,0% em set/2026, o último mês.
- Primário que estabiliza a dívida líquida: 5,5% do PIB (d = 70,0%, r = 9,9%, g = 1,9%); o
  efetivo foi de −0,5%. A distância é de 6,0 p.p. do PIB.
- De 2003 a 2013, o efetivo ficou acima do estabilizador em 101 dos 132 meses (as exceções se
  concentram em 2006 e 2009). De 2014 a set/2026, ficou abaixo em todos os meses, com exceção
  de 16 meses em 2021 e 2022.
