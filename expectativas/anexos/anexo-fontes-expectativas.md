# Anexo: fontes da análise de expectativas

# Parte 1: o que o mercado espera e o que mudou em quatro semanas

Pergunta: o que o mercado espera para a inflação, o PIB, o câmbio e a Selic, e o que mudou nas
últimas quatro semanas? Dados consultados em 1/12/2026. Tools em `expectativas_tools.py`
(`ultima_data`, `data_anterior`, `expectativas`, `comparar_quatro_semanas`); tabela em
`tabela_expectativas.py`, gravada em `tabelas/expectativas-2026-11-27.md`.

## A. Rota

API de Expectativas do Focus, no Olinda:

`https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoAnuais`

Consulta usada: `?$format=json&$top=5000&$filter=Data eq 'AAAA-MM-DD' and baseCalculo eq 0 and
(Indicador eq 'IPCA' or Indicador eq 'PIB Total' or Indicador eq 'Câmbio' or Indicador eq 'Selic')`.
O servidor não aceita o `$` dos parâmetros codificado (`%24`): a URL é montada à mão, só com o
filtro codificado. Até cinco tentativas por consulta.

Campos (documentação do serviço, `.../Expectativas/versao/v1/documentacao`):

| Campo | Significado |
|---|---|
| Indicador | IPCA, PIB Total, Câmbio, Selic e outros 22 indicadores |
| IndicadorDetalhe | detalhe do indicador (vazio para os quatro usados aqui) |
| Data | data de cálculo das estatísticas |
| DataReferencia | ano de referência ("2026"); a documentação descreve o campo como "mês para qual a estatística é esperada", mas no recurso anual ele traz o ano |
| Mediana, Media, DesvioPadrao, Minimo, Maximo | estatísticas das projeções |
| numeroRespondentes | número de instituições que forneceram expectativas |
| baseCalculo | base de cálculo (abaixo) |

**baseCalculo**, segundo a documentação do serviço: "Base de cálculo para as estatísticas baseada
no prazo de validade das expectativas informadas pelas instituições informantes":

- **0**: uso das expectativas mais recentes informadas pelas instituições participantes a partir
  do 30º dia anterior à data de cálculo das estatísticas;
- **1**: uso das expectativas mais recentes informadas pelas instituições participantes a partir
  do 4º dia útil anterior à data de cálculo das estatísticas.

Usamos baseCalculo 0, a base do boletim Focus. Com ela, cada instituição entra com a última
projeção informada nos 30 dias anteriores; com baseCalculo 1, só entram as projeções dos últimos
quatro dias úteis (menos respondentes, reação mais rápida).

**Unidades:** a API não informa a unidade. Usamos a convenção do Relatório Focus: IPCA e PIB Total
em variação % no ano; Câmbio em R$/US$ no fim do ano; Selic em % a.a. no fim do ano.

## B. Datas e regra

- Última data de cálculo com baseCalculo 0: **27/11/2026** (a mais recente da API em 1/12/2026).
- Quatro semanas antes: **30/10/2026** (27/11/2026 − 28 dias; se não houvesse cálculo nesse dia,
  usaríamos a última data anterior).
- Anos: o corrente (2026, o da última data de cálculo) e o seguinte (2027).
- Diferença = mediana em 27/11/2026 − mediana em 30/10/2026, calculada sem arredondar.

## C. Tabela

| Indicador | Unidade | Ano | Data de cálculo | Mediana | Data de cálculo | Mediana | Diferença | Respondentes (30/10/2026) | Respondentes (27/11/2026) |
|---|---|---|---|---:|---|---:|---:|---:|---:|
| IPCA | variação % no ano | 2026 | 30/10/2026 | 5,22 | 27/11/2026 | 5,17 | −0,05 | 144 | 147 |
| IPCA | variação % no ano | 2027 | 30/10/2026 | 4,76 | 27/11/2026 | 5,19 | +0,42 | 144 | 146 |
| PIB Total | variação % no ano | 2026 | 30/10/2026 | 1,76 | 27/11/2026 | 1,70 | −0,07 | 117 | 116 |
| PIB Total | variação % no ano | 2027 | 30/10/2026 | 1,20 | 27/11/2026 | 0,90 | −0,30 | 116 | 115 |
| Câmbio | R$/US$, fim do ano | 2026 | 30/10/2026 | 5,34 | 27/11/2026 | 5,60 | +0,26 | 120 | 120 |
| Câmbio | R$/US$, fim do ano | 2027 | 30/10/2026 | 5,40 | 27/11/2026 | 5,50 | +0,10 | 119 | 119 |
| Selic | % a.a., fim do ano | 2026 | 30/10/2026 | 13,50 | 27/11/2026 | 13,75 | +0,25 | 143 | 144 |
| Selic | % a.a., fim do ano | 2027 | 30/10/2026 | 12,50 | 27/11/2026 | 13,00 | +0,50 | 143 | 143 |

Diferença = mediana em 27/11/2026 − mediana em 30/10/2026 (p.p. para IPCA, PIB e Selic; R$/US$ para o câmbio). Medianas com duas casas; a diferença é calculada com as medianas sem arredondar (por isso o PIB de 2026 dá −0,07, e não −0,06).

### Resposta

Toda expectativa abaixo é a mediana do Focus com baseCalculo 0, com a data de cálculo e o ano de
referência.

- **Inflação:** o IPCA esperado para 2027 subiu de 4,76% (cálculo de 30/10/2026) para 5,19%
  (cálculo de 27/11/2026), alta de 0,42 p.p. Para 2026, ficou em 5,17% (27/11/2026), ante 5,22%
  (30/10/2026).
- **PIB:** o crescimento esperado para 2027 caiu de 1,20% (30/10/2026) para 0,90% (27/11/2026);
  para 2026, de 1,76% (30/10/2026) para 1,70% (27/11/2026).
- **Câmbio:** o esperado para o fim de 2026 passou de R$5,34/US$ (30/10/2026) para R$5,60/US$
  (27/11/2026); para o fim de 2027, de R$5,40/US$ (30/10/2026) para R$5,50/US$ (27/11/2026).
- **Selic:** a esperada para o fim de 2026 subiu de 13,50% (30/10/2026) para 13,75%
  (27/11/2026), o que significa que o mercado deixou de esperar um corte na reunião de dezembro;
  para o fim de 2027, de 12,50% (30/10/2026) para 13,00% (27/11/2026).

Em quatro semanas, o mercado passou a esperar mais inflação em 2027, menos crescimento, câmbio
mais depreciado e juros mais altos por mais tempo. O número de respondentes quase não mudou: entre
115 e 147 por indicador e ano, com variação de no máximo 3 instituições entre as duas datas.

---

# Parte 2: as revisões vêm na mesma direção?

Pergunta: o mercado vem revisando as expectativas na mesma direção, ou a mudança foi isolada?
Dados consultados em 1/12/2026. Tools em `expectativas_tools.py` (`serie_diaria`, `serie_semanal`,
`sequencia_revisoes`, `sem_revisao_contraria`); painel e tabela em `grafico_revisoes.py`
(`graficos/revisoes-semanais-2026-11-27.png`, `tabelas/revisoes-2026-11-27.md`).

## A. Série semanal

- Rota da Parte 1, com `Indicador eq '<indicador>' and baseCalculo eq 0 and Data ge '2024-01-01'
  and (DataReferencia eq '2025' or ... '2026' or ... '2027')`.
- Anos de referência fixos, a partir da última data de cálculo (27/11/2026): 2025 (anterior),
  2026 (corrente) e 2027 (seguinte). Cada ano é uma série própria.
- Semana: segunda a domingo. Para cada semana e ano, fica a última data de cálculo disponível na
  semana (em geral a sexta-feira; em 19/11/2026, quinta-feira, porque 20/11 não teve cálculo).
- A série de 2025 termina quando o Focus deixa de coletar o ano: IPCA em 8/1/2026, PIB em
  2/3/2026, câmbio em 30/12/2025 e Selic em 10/12/2025.

## B. Contagem das semanas seguidas (ano seguinte, 2027)

- **Estrita** (o pedido): semanas seguidas, até a última, em que a mediana subiu (ou caiu) em
  relação à semana anterior. Uma semana sem mudança interrompe a sequência.
- **Sem revisão contrária** (complemento): semanas seguidas, até a última, sem nenhuma revisão no
  sentido oposto ao da última mudança; semanas sem mudança não interrompem. Foi acrescentada porque,
  pela regra estrita, câmbio e Selic dão 0 semanas: a mediana de 2027 não mudou de 19/11/2026 para
  27/11/2026, embora não caia desde outubro.
- Mudança menor que 0,00005 conta como "sem mudança".

## C. Resultado

| Indicador | Ano | Semanas seguidas na mesma direção (estrito) | Direção | Semanas sem revisão contrária | Altas | Quedas | Sem mudança | De (data de cálculo) | Valor | Até (data de cálculo) | Valor |
|---|---|---:|---|---:|---:|---:|---:|---|---:|---|---:|
| IPCA | 2027 | 7 | subiu | 7 | 7 | 0 | 0 | 9/10/2026 | 4,30 | 27/11/2026 | 5,19 |
| PIB Total | 2027 | 7 | caiu | 21 | 0 | 18 | 3 | 3/7/2026 | 1,69 | 27/11/2026 | 0,90 |
| Câmbio | 2027 | 0 | estável | 5 | 3 | 0 | 2 | 23/10/2026 | 5,15 | 27/11/2026 | 5,50 |
| Selic | 2027 | 0 | estável | 5 | 3 | 0 | 2 | 23/10/2026 | 11,75 | 27/11/2026 | 13,00 |

### Uma frase por indicador (mediana do Focus, baseCalculo 0)

- **IPCA:** a mediana para 2027 subiu em cada uma das 7 últimas semanas, de 4,30% (cálculo de
  9/10/2026) para 5,19% (cálculo de 27/11/2026).
- **PIB:** a mediana para 2027 caiu nas 7 últimas semanas e não teve revisão para cima em 21
  semanas (18 quedas e 3 semanas estáveis), de 1,69% (3/7/2026) para 0,90% (27/11/2026).
- **Câmbio:** a mediana para o fim de 2027 ficou estável na última semana (R$5,50/US$ em
  19/11/2026 e em 27/11/2026), mas não cai há 5 semanas, com 3 altas, desde R$5,15/US$
  (23/10/2026).
- **Selic:** a mediana para o fim de 2027 ficou estável na última semana (13,00% em 19/11/2026 e
  em 27/11/2026), mas não cai há 5 semanas, com 3 altas, desde 11,75% (23/10/2026).

### Resposta

A mudança não foi isolada. Para 2027, o mercado vem revisando na mesma direção há semanas: mais
inflação (7 altas seguidas), menos crescimento (21 semanas sem revisão para cima) e câmbio e Selic
mais altos (5 semanas sem queda). A virada do IPCA, do câmbio e da Selic começou em outubro de
2026; a do PIB vem desde julho.

---

# Parte 3: quando o mercado espera o próximo corte da Selic

Pergunta: quando o mercado espera o próximo corte da Selic, e isso mudou nas últimas quatro
semanas? Dados consultados em 1/12/2026. Tool `selic_por_reuniao` em `expectativas_tools.py`;
gráfico e tabela em `grafico_selic_reunioes.py` (`graficos/selic-por-reuniao-2026-11-27.png`,
`tabelas/selic-por-reuniao-2026-11-27.md`).

## A. Rota e regras

- `https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativasMercadoSelic`,
  com `Data eq 'AAAA-MM-DD' and baseCalculo eq 0`. Campos: Reuniao ("R8/2026" = 8ª reunião de
  2026), Mediana (% a.a.), numeroRespondentes.
- Datas de cálculo: 27/11/2026 (última) e 30/10/2026 (quatro semanas antes), como na Parte 1.
- **Reunião futura:** a n-ésima reunião do ano é localizada nas atas do Copom
  (`analise-politica-monetaria`, rota `copom/atas`); conta como futura se foi depois da data de
  cálculo ou se ainda não tem ata. A R7/2026 é a 282ª reunião (3 e 4/11/2026): futura em
  30/10/2026 e já realizada em 27/11/2026.
- Ordem: por ano e número.
- **Selic atual:** a meta vigente na data de cálculo, série 432 do SGS (13,75% nas duas datas).
- **Primeira reunião abaixo:** a primeira, na ordem, com mediana menor que a Selic vigente.
- **Mediana fora da grade de 0,25:** com número par de respondentes, a mediana é a média das duas
  respostas centrais. 13,625% (R5/2027, 140 respondentes) só sai de uma resposta em 13,50% e outra
  em 13,75%: o mercado está dividido entre corte e manutenção nessa reunião.

## B. Tabela

Selic meta vigente: 13,75% em 30/10/2026 e 13,75% em 27/11/2026. * = primeira mediana abaixo da Selic vigente.

| Reunião | Mediana em 30/10/2026 (% a.a.) | Mediana em 27/11/2026 (% a.a.) | Diferença (p.p.) | Respondentes em 27/11/2026 |
|---|---:|---:|---:|---:|
| R7/2026 | 13,500 * | realizada em 4/11/2026: 13,750 (manutenção) | — | — |
| R8/2026 | 13,500 | 13,750 | 0,250 | 144 |
| R1/2027 | 13,500 | 13,750 | 0,250 | 140 |
| R2/2027 | 13,500 | 13,750 | 0,250 | 140 |
| R3/2027 | 13,500 | 13,750 | 0,250 | 140 |
| R4/2027 | 13,250 | 13,750 | 0,500 | 140 |
| R5/2027 | 13,000 | 13,625 * | 0,625 | 140 |
| R6/2027 | 12,750 | 13,500 | 0,750 | 139 |
| R7/2027 | 12,500 | 13,250 | 0,750 | 139 |
| R8/2027 | 12,500 | 13,000 | 0,500 | 143 |
| R1/2028 | 12,250 | 12,750 | 0,500 | 127 |
| R2/2028 | 12,000 | 12,500 | 0,500 | 127 |
| R3/2028 | 12,000 | 12,250 | 0,250 | 127 |
| R4/2028 | 11,750 | 12,000 | 0,250 | 127 |
| R5/2028 | 11,500 | 12,000 | 0,500 | 126 |
| R6/2028 | 11,250 | 11,750 | 0,500 | 125 |
| R7/2028 | — | 11,500 | — | 97 |

### Resposta

Em 30/10/2026, a mediana do Focus já ficava abaixo da Selic de 13,75% na reunião seguinte, a
R7/2026 (13,50%): o mercado esperava um corte em 4/11/2026, que não aconteceu (o Copom manteve a
taxa). Em 27/11/2026, a mediana fica em 13,75% até a R4/2027 e só fica abaixo na R5/2027
(13,625%, com o mercado dividido entre 13,50% e 13,75%); o primeiro corte inteiro na mediana
aparece na R6/2027 (13,50%). Em quatro semanas, o primeiro corte esperado foi adiado em seis
reuniões, e toda a trajetória subiu: de 0,25 a 0,75 p.p. por reunião, com a Selic esperada para a
R6/2028 passando de 11,25% para 11,75%.

---

# Parte 4: as expectativas de longo prazo estão ancoradas?

Pergunta: as expectativas de inflação de longo prazo estão ancoradas na meta? Dados consultados em
1/12/2026. Tools em `expectativas_tools.py` (`metas_por_ano`, `meta_do_ano`, `ipca_longo_prazo`,
`ipca_longo_prazo_mensal`); gráfico em `grafico_ancoragem.py`
(`graficos/ancoragem-ipca-t3-202611.png`).

## A. Regra do horizonte

- Em cada data de cálculo, o ano de referência é **o ano da data de cálculo + 3**: em 2010, o IPCA
  esperado para 2013; em 2026, para 2029. O horizonte muda de ano em janeiro.
- Expectativa: mediana do IPCA em `ExpectativasMercadoAnuais`, `Indicador eq 'IPCA'`,
  `baseCalculo eq 0` (Parte 1), uma consulta por ano de cálculo
  (`DataReferencia eq 'ano+3' and Data ge 'ano-01-01' and Data le 'ano-12-31'`).
- Média mensal: média simples das datas de cálculo do mês (18 a 23 por mês), de jan/2010 a
  nov/2026, 203 meses. Novembro de 2026 vai até 27/11/2026, a última data disponível.
- Distância = expectativa − meta do ano de referência, em pontos percentuais. "Chegou a 1 ponto" =
  distância maior ou igual a 1 (tolerância de 1e-9).

## B. Fonte da meta

- **Série 13521 do SGS** ("Meta para a inflação", %, anual, um valor por ano datado de janeiro), de
  2000 a 2026: 4,5% de 2005 a 2018; 4,25% em 2019; 4,0% em 2020; 3,75% em 2021; 3,5% em 2022;
  3,25% em 2023; 3,0% de 2024 a 2026.
- **De 2025 em diante, meta contínua de 3%:** a série 13521 ainda não traz os anos de 2027 a 2029,
  usados como ano de referência em 2024, 2025 e 2026; para eles usamos 3%.
- **Ressalva:** comparamos cada expectativa com a meta que acabou valendo para o ano. Até 2017 o
  CMN fixava a meta com dois anos de antecedência, não três; numa data de 2010, por exemplo, a meta
  de 2013 ainda não estava definida.

## C. Resultados

Períodos com distância de 1 ponto (média mensal):

| Período | Ano de referência | IPCA esperado (%) | Meta (%) | Distância (p.p.) |
|---|---|---:|---:|---:|
| nov/2013 | 2016 | 5,50 | 4,50 | 1,00 |
| jun/2014 a dez/2014 | 2017 | 5,50 | 4,50 | 1,00 |
| abr/2023 a mai/2023 | 2026 | 4,00 | 3,00 | 1,00 |

A distância nunca passou de 1 ponto: o máximo da série é 1,00, alcançado nesses três períodos.

**Último dado:** em nov/2026, o IPCA esperado para 2029 ficou em média em 3,9992%, 0,9992 ponto
acima da meta: o mês não chega a 1 ponto só porque a mediana de 3 a 5/11/2026 foi de 3,995%. Na
série diária, a mediana está em 4,00%, exatamente 1 ponto acima da meta, desde a data de cálculo de
6/11/2026, e assim estava em 27/11/2026. Ela saltou de 3,50% (cálculo de 29/10/2026) para 3,98%
(cálculo de 30/10/2026).

Meses com a expectativa na meta (distância menor que 0,005): jan/2010 a out/2011, jan/2012,
jul a ago/2015, jul a dez/2017, ago a dez/2019, ago a dez/2020, ago/2021 e jan a nov/2022. Desde
dez/2022, a expectativa ficou acima da meta em todos os meses: 0,10 ponto em dez/2022 e, desde
2023, ao menos 0,32 ponto (jan/2023).

### Resposta

Não estão ancoradas. Até 2022, o IPCA esperado para três anos à frente voltava à meta de tempos
em tempos (por último, de jan a nov/2022). Desde dez/2022, ficou acima da meta em todos os meses, e
desde 2023 a pelo menos 0,32 ponto. Em nov/2026, a expectativa para 2029 voltou a ficar a 1 ponto da meta na
série diária (4,00% desde a data de cálculo de 6/11/2026), como em 2014 e em 2023, os episódios de
maior distância da série.

---

# Parte 5: o mercado concorda sobre a inflação do ano que vem?

Pergunta: o mercado concorda sobre a inflação do ano que vem, ou a incerteza aumentou? Dados
consultados em 1/12/2026. Tool `dispersao_mensal` em `expectativas_tools.py`; gráfico em
`grafico_dispersao.py` (`graficos/dispersao-ipca-t1-202611.png`).

## A. Regras

- Ano seguinte = ano da data de cálculo + 1 (em 2015, o IPCA de 2016; em 2026, o de 2027). O ano
  de referência muda em janeiro, e por isso as séries saltam todo janeiro (em jan/2016 e
  jan/2022, por exemplo): não é revisão de opinião, é outro ano.
- Campos de `ExpectativasMercadoAnuais` com `Indicador eq 'IPCA'` e `baseCalculo eq 0`:
  Mediana, DesvioPadrao, Minimo, Maximo e numeroRespondentes, todos em média simples das datas
  de cálculo de cada mês, de jan/2015 a nov/2026 (143 meses). Novembro de 2026 vai até 27/11/2026
  (18 datas de cálculo).
- O desvio-padrão, o mínimo e o máximo são calculados pelo Banco Central sobre as projeções das
  instituições na data de cálculo; nós só tiramos a média do mês.

## B. Resultados

| Medida | Mês | Ano de referência | Desvio-padrão (p.p.) |
|---|---|---|---:|
| Último mês | nov/2026 | 2027 | 0,61 |
| Mês anterior | out/2026 | 2027 | 0,45 |
| Média de jan/2015 a nov/2026 | — | — | 0,38 |
| Maior dispersão | fev/2016 | 2017 | 0,86 |
| Menor dispersão | mar/2019 | 2020 | 0,14 |
| Último mês com desvio maior ou igual ao atual | fev/2025 | 2026 | 0,63 |

Nov/2026 é o 11º mês de maior dispersão em 143. Em nov/2026, a mediana média foi de 5,01%, o
mínimo de 3,39% e o máximo de 6,43%, com 145 respondentes em média.

### Resposta

A incerteza aumentou. Em nov/2026, o desvio-padrão das projeções para o IPCA de 2027 foi de 0,61
ponto, ante 0,38 ponto na média de jan/2015 a nov/2026 e 0,45 ponto em out/2026, o maior desde
fev/2025 (0,63). Fica longe do recorde de fev/2016 (0,86), mas bem acima do mínimo de mar/2019
(0,14): o mercado subiu a mediana e, ao mesmo tempo, ficou menos de acordo sobre ela.

---

# Parte 6: classificações do IPCA, IGP-M e desocupação

Pergunta: o que o mercado espera para os indicadores que não estão entre os quatro principais?
Dados consultados em 1/12/2026. Tool `comparar_indicadores` em `expectativas_tools.py` (com o
dicionário `OUTROS`); gráfico em `grafico_outros.py` (`graficos/outros-indicadores-2026-11-27.png`).
Entram na seção 6 do relatório (`relatorio_expectativas.py`).

## A. Rota e regras

- Mesma rota e mesmas datas da Parte 1 (`ExpectativasMercadoAnuais`, baseCalculo 0, cálculos de
  30/10/2026 e 27/11/2026, anos 2026 e 2027).
- Indicadores, com o nome exato da API (todos sem IndicadorDetalhe): IPCA Livres, IPCA
  Administrados, IPCA Alimentação no domicílio, IPCA Bens industrializados, IPCA Serviços, IGP-M e
  Taxa de desocupação.
- Unidades: variação % no ano para as classificações do IPCA e o IGP-M (convenção do Focus; a API
  não informa). Para a taxa de desocupação, a documentação do serviço lista o indicador mas não
  define o conceito (média do ano ou último trimestre): a tabela traz só "%".
- Menos respondentes que os indicadores principais: de 64 (IGP-M de 2027) a 99 (IPCA
  Administrados de 2026) em 27/11/2026.

## B. Resultados (mediana, % ; diferença em p.p.)

| Indicador | Ano | 30/10/2026 | 27/11/2026 | Diferença | Respondentes (27/11/2026) |
|---|---|---:|---:|---:|---:|
| IPCA Livres | 2026 | 5,34 | 5,44 | 0,10 | 95 |
| IPCA Livres | 2027 | 4,88 | 5,20 | 0,32 | 94 |
| IPCA Administrados | 2026 | 4,80 | 4,38 | −0,42 | 99 |
| IPCA Administrados | 2027 | 4,44 | 4,99 | 0,55 | 98 |
| IPCA Alimentação no domicílio | 2026 | 7,46 | 8,65 | 1,19 | 92 |
| IPCA Alimentação no domicílio | 2027 | 6,24 | 6,86 | 0,62 | 92 |
| IPCA Bens industrializados | 2026 | 3,44 | 3,27 | −0,17 | 91 |
| IPCA Bens industrializados | 2027 | 2,93 | 3,16 | 0,23 | 90 |
| IPCA Serviços | 2026 | 5,62 | 5,50 | −0,12 | 91 |
| IPCA Serviços | 2027 | 5,50 | 5,80 | 0,30 | 90 |
| IGP-M | 2026 | 6,05 | 6,80 | 0,74 | 65 |
| IGP-M | 2027 | 4,21 | 4,69 | 0,48 | 64 |
| Taxa de desocupação | 2026 | 5,20 | 5,20 | 0,00 | 74 |
| Taxa de desocupação | 2027 | 5,80 | 5,70 | −0,10 | 71 |

### Resposta

Entre os cálculos de 30/10/2026 e 27/11/2026, a mediana de todas as classificações do IPCA para
2027 subiu, puxada pela alimentação no domicílio (de 6,24% para 6,86%) e pelos administrados (de
4,44% para 4,99%). Para 2026, a alimentação no domicílio subiu 1,19 p.p., para 8,65%, enquanto
administrados, bens industrializados e serviços foram revisados para baixo. O IGP-M subiu nos dois
anos. A desocupação esperada para 2027 caiu de 5,80% para 5,70%; a de 2026 ficou em 5,20%.
