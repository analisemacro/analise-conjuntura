# Anexo: fontes da análise internacional

# Parte 1: o Brasil cresce mais ou menos que as principais economias?

Data da consulta: 2/12/2026. Tools em `internacional_tools.py` (`coletar_pib`,
`ultimos_trimestres`, `trimestre_equivalente`, `comparar_paises`); gráficos e tabelas em
`grafico_pib_g20.py`.

## A. Dataflow e dimensões

- **Dataflow:** `OECD.SDD.NAD,DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_G20,1.1` (estrutura DSD_NAMAIN1).
- **Estrutura consultada em:** `https://sdmx.oecd.org/public/rest/dataflow/OECD.SDD.NAD/DSD_NAMAIN1@DF_QNA_EXPENDITURE_GROWTH_G20/1.1?references=datastructure&detail=full`
- **Dados:** `https://sdmx.oecd.org/public/rest/data/{dataflow}/{chave}?startPeriod=2015-Q1&dimensionAtObservation=AllDimensions`
  com `Accept: application/vnd.sdmx.data+csv; version=1.0.0`.
- **Chave:** `Q.Y.USA+EA+CHN+JPN+IND+MEX+BRA+G20.S1.S1.B1GQ._Z._Z._Z.PC.L.GY+G1.T0102`

| Posição | Dimensão | Código usado |
|---:|---|---|
| 1 | FREQ | Q |
| 2 | ADJUSTMENT | Y (único código no dataflow) |
| 3 | REF_AREA | USA, EA, CHN, JPN, IND, MEX, BRA, G20 |
| 4 | SECTOR | S1 |
| 5 | COUNTERPART_SECTOR | S1 |
| 6 | TRANSACTION | B1GQ (PIB) |
| 7 | INSTR_ASSET | _Z |
| 8 | ACTIVITY | _Z |
| 9 | EXPENDITURE | _Z |
| 10 | UNIT_MEASURE | PC |
| 11 | PRICE_BASE | L |
| 12 | TRANSFORMATION | GY (mesmo trimestre do ano anterior) e G1 (trimestre anterior) |
| 13 | TABLE_IDENTIFIER | T0102 |
| 14 | TIME_PERIOD | 2015-Q1 em diante |

Os significados de GY, G1 e B1GQ vêm do pedido; os demais códigos são os que aparecem no dataflow.
São 374 observações-trimestre, sem repetição.

## B. Regra do trimestre equivalente e conferência

- **Trimestre equivalente:** o mais recente com as duas variações para os oito. Hoje é 2026T2, porque
  Brasil e G20 ainda não têm 2026T3 na OCDE, embora os outros seis tenham.
- **Conferência:** compor quatro variações trimestrais (G1) reproduz a interanual (GY) com diferença
  menor que 0,00002 ponto, exceto China (até 0,35 ponto, em 2023T2) e G20 (até 0,02). Nesses dois a
  comparação trimestral é menos precisa.
- **Diferença com o IBGE:** aqui a interanual sai de série com ajuste (ADJUSTMENT = Y); a taxa
  interanual que o IBGE divulga é sobre a série sem ajuste e pode diferir.
- No gráfico de linhas, o eixo vai de −12 a 14; valores de 2020 a 2022 de China, área do euro, Índia
  e México saem da escala.

## C. Resultados

| País | Último trimestre (interanual) | Último trimestre (trimestral) |
|---|---|---|
| Estados Unidos | 2026T3 | 2026T3 |
| Área do euro | 2026T3 | 2026T3 |
| China | 2026T3 | 2026T3 |
| Japão | 2026T3 | 2026T3 |
| Índia | 2026T3 | 2026T3 |
| México | 2026T3 | 2026T3 |
| Brasil | 2026T2 | 2026T2 |
| G20 | 2026T2 | 2026T2 |

| País (2026T2) | Interanual (%) | Trimestral (%) | Brasil − país, interanual (p.p.) | Brasil − país, trimestral (p.p.) |
|---|---:|---:|---:|---:|
| Índia | 8,14 | 1,89 | −6,22 | −1,41 |
| China | 4,30 | 0,90 | −2,38 | −0,42 |
| G20 | 3,10 | 0,70 | −1,18 | −0,22 |
| Estados Unidos | 2,19 | 0,55 | −0,27 | −0,07 |
| México | 2,10 | 1,61 | −0,18 | −1,13 |
| Brasil | 1,92 | 0,48 | — | — |
| Área do euro | 1,20 | 0,64 | 0,72 | −0,17 |
| Japão | 0,80 | 0,43 | 1,12 | 0,05 |

### Resposta

Menos, no conjunto. Em 2026T2, o PIB do Brasil cresceu 1,92% sobre o mesmo trimestre do ano anterior,
1,18 ponto a menos que o G20 (3,10%), e fica abaixo de Índia, China, Estados Unidos e México; supera a
área do euro (1,20%) e o Japão (0,80%). Sobre o trimestre anterior, cresceu 0,48%, mais que só o
Japão (0,43%).

---

# Parte 2: como usar a API da OCDE e índices de preços

Data da consulta: 2/12/2026. Tools em `ocde_precos.py` (`buscar_dataflows`, `dimensoes`,
`coletar_ocde`, `precos`, `precos_ultimo`); tabela em `tabelas/precos-ocde.md`.

## A. Guia da API

Fonte: "OECD Data API documentation", atualizada em 17/9/2026
(`https://gitlab.algobank.oecd.org/public-documentation/dotstat-migration/-/raw/main/OECD_Data_API_documentation.pdf`).
A página HTML equivalente em oecd.org recusou o acesso automático (403).

1. **Achar o dataflow:** `https://sdmx.oecd.org/public/rest/dataflow/all/all/latest?detail=full`
   (1.554 na data da consulta). Na tool: `buscar_dataflows("consumer price")`.
2. **Ver as dimensões e a ordem:** `.../dataflow/{agência}/{dataflow}/{versão}?references=datastructure&detail=full`.
   Na tool: `dimensoes(referencia)`.
3. **Buscar os dados:** `.../data/{agência},{dataflow},{versão}/{chave}`. Na tool: `coletar_ocde`.
   - Chave: dimensões separadas por `.`, códigos por `+`, vazio = todos, `all` = sem filtro. O tempo
     não entra na chave.
   - `startPeriod` e `endPeriod` (`2015`, `2015-01`, `2015-Q1`), `lastNObservations` e
     `dimensionAtObservation=AllDimensions` (uma linha por observação).
   - Formato CSV: cabeçalho `Accept: application/vnd.sdmx.data+csv`; com `labels=both` vêm os nomes.
   - Versão vazia usa a mais recente, que pode mudar a estrutura; aqui a versão é fixa.
4. **Limite de consultas:** a documentação não informa. A tool espera 1,5 s entre consultas e tenta até
   cinco vezes. Não vimos erro de limite.

## B. Dataflows e dimensões usados

Dimensões dos três, na ordem: REF_AREA, FREQ, METHODOLOGY, MEASURE, UNIT_MEASURE, EXPENDITURE,
ADJUSTMENT, TRANSFORMATION (e TIME_PERIOD).

| Dataflow | Nome na OCDE | Uso |
|---|---|---|
| OECD.SDD.TPS,DSD_G20_PRICES@DF_G20_PRICES,1.0 | G20 - Consumer price indices, all items | índice cheio |
| OECD.SDD.TPS,DSD_PRICES@DF_PRICES_ALL,1.0 | Consumer price indices (CPIs, HICPs), COICOP 1999 | grupos |
| OECD.SDD.TPS,DSD_PRICES_COICOP2018@DF_PRICES_C2018_ALL,1.0 | Consumer price indices (CPIs,HICPs), COICOP 2018 | grupos |

Chave: `USA+EA+CHN+JPN+IND+MEX+BRA+G20.M..CPI..{índices}.N.` desde 2015-01. Índices: `_T` (cheio),
`_TXCP01_NRG` (sem alimentos e energia), `CP01` (alimentos e bebidas não alcoólicas), `CP045_0722`
(energia). Metodologia: HICP na área do euro e N (CPI nacional) nos demais. Transformações: `GY`
(interanual), `G1` (mensal) e `_Z` (índice, 2015 = 100).

## C. Cuidados e conferências

- **Núcleo da área do euro:** código `_TXNRG_01_02`, que pelo código tira energia e as divisões 01 e 02.
  Não é idêntico ao dos outros (`_TXCP01_NRG`).
- **Séries paradas:** alimentos da Índia (mai/2019) e do Brasil (jul/2019). Não usar como dado atual.
- **Não publicados:** núcleo e energia de China, Índia e Brasil; todos os grupos do G20.
- **Meses diferentes:** Estados Unidos até set/2026 no cheio e ago/2026 nos grupos; G20 até set/2026; os
  demais até out/2026. Comparar no mesmo mês.
- **Brasil:** o cheio da OCDE bate com o IPCA em 12 meses do SGS (13522) em 142 meses, diferença máxima
  de 0,005 ponto (arredondamento).
- **Índice contra interanual:** recalculada pelo índice, a interanual bate até 0,0001 ponto em Estados
  Unidos, Índia, México e Brasil e até 0,05 na área do euro. Diverge até 0,94 na China (0,82 nos
  alimentos do Japão; 3,1 nos alimentos da China) e 0,21 no G20. Usar a interanual publicada.

## D. Últimos dados

| País | Índice | Último mês | Interanual (%) | No mês (%) | COICOP |
|---|---|---|---:|---:|---|
| Estados Unidos | Índice cheio | 09/2026 | 3,74 | 0,59 | — |
| Estados Unidos | Sem alimentos e energia | 08/2026 | 2,45 | 0,27 | 1999 |
| Estados Unidos | Alimentos e bebidas não alcoólicas | 08/2026 | 2,19 | −0,04 | 1999 |
| Estados Unidos | Energia | 08/2026 | 16,28 | 1,29 | 1999 |
| Área do euro | Índice cheio | 10/2026 | 4,00 | 0,50 | — |
| Área do euro | Sem alimentos e energia | 10/2026 | 2,60 | 0,30 | 2018 |
| Área do euro | Alimentos e bebidas não alcoólicas | 10/2026 | 1,20 | 0,40 | 2018 |
| Área do euro | Energia | 10/2026 | 21,00 | 1,50 | 2018 |
| China | Índice cheio | 10/2026 | 0,70 | 0,00 | — |
| China | Sem alimentos e energia | não publicado | — | — | — |
| China | Alimentos e bebidas não alcoólicas | 10/2026 | −2,90 | −1,00 | 1999 |
| China | Energia | não publicado | — | — | — |
| Japão | Índice cheio | 10/2026 | 2,30 | 0,80 | — |
| Japão | Sem alimentos e energia | 10/2026 | 2,20 | 0,60 | 2018 |
| Japão | Alimentos e bebidas não alcoólicas | 10/2026 | 2,90 | 0,70 | 2018 |
| Japão | Energia | 10/2026 | 2,20 | 3,20 | 2018 |
| Índia | Índice cheio | 10/2026 | 6,09 | 0,77 | — |
| Índia | Sem alimentos e energia | não publicado | — | — | — |
| Índia | Alimentos e bebidas não alcoólicas | 05/2019 (série parada) | 1,91 | 1,24 | 1999 |
| Índia | Energia | não publicado | — | — | — |
| México | Índice cheio | 10/2026 | 3,75 | 0,65 | — |
| México | Sem alimentos e energia | 10/2026 | 3,97 | 0,34 | 2018 |
| México | Alimentos e bebidas não alcoólicas | 10/2026 | 3,55 | 0,67 | 2018 |
| México | Energia | 10/2026 | 2,36 | 3,46 | 2018 |
| Brasil | Índice cheio | 10/2026 | 4,63 | 0,14 | — |
| Brasil | Sem alimentos e energia | não publicado | — | — | — |
| Brasil | Alimentos e bebidas não alcoólicas | 07/2019 (série parada) | 4,12 | 0,01 | 1999 |
| Brasil | Energia | não publicado | — | — | — |
| G20 | Índice cheio | 09/2026 | 4,32 | 0,51 | — |
| G20 | Sem alimentos e energia | não publicado | — | — | — |
| G20 | Alimentos e bebidas não alcoólicas | não publicado | — | — | — |
| G20 | Energia | não publicado | — | — | — |

---

# Parte 3: a inflação dos EUA está perto da meta do Fed?

Data da consulta: 2/12/2026. Tools em `eua_tools.py` (`inflacao_eua`, `meses_sem_calculo`,
`ultimos_eua`); gráfico e tabela em `grafico_inflacao_eua.py`.

## A. Códigos e rotas

| Código | Série | Fonte | Rota |
|---|---|---|---|
| CUUR0000SA0 | CPI cheio | BLS, API v1 | POST `https://api.bls.gov/publicAPI/v1/timeseries/data/` |
| CUUR0000SA0L1E | Núcleo do CPI | BLS, API v1 | idem |
| DPCERG-M | PCE cheio (linha 1) | BEA, tabela 2.8.4, no DBnomics | `https://api.db.nomics.world/v22/series/BEA/NIPA-T20804/DPCERG-M?observations=1` |
| DPCCRG-M | PCE sem alimentos e energia (linha 25) | BEA, tabela 2.8.4, no DBnomics | `.../NIPA-T20804/DPCCRG-M?observations=1` |

- BLS: sem chave, corpo JSON com `seriesid`, `startyear` e `endyear`, até dez anos por consulta
  (2018 a 2026).
- **Ajuste sazonal:** o pedido inicial usava as séries com ajuste (CUSR0000SA0 e CUSR0000SA0L1E). Foram
  trocadas pelas sem ajuste (CUUR0000SA0 e CUUR0000SA0L1E), porque a variação em 12 meses compara o
  mesmo mês e dispensa o ajuste. O CPI assim calculado bate com a interanual da OCDE (Parte 2) em 92
  meses, diferença menor que 0,000001 ponto.
- **PCE:** nas tabelas do BEA no DBnomics só achamos sem ajuste as da seção 8; não achamos versão mensal sem
  ajuste do índice de preços do PCE. A tabela 2.8.4 foi mantida.
- DBnomics: indexado em 26/11/2026; a tabela traz "LastRevised: November 25, 2026".
- Meta: 2%, do pedido.

## B. Fórmula

Variação em 12 meses = (índice do mês ÷ índice do mesmo mês do ano anterior − 1) × 100. Índices desde
jan/2018, portanto a variação começa em jan/2019. Nenhum mês é interpolado.

## C. Meses sem cálculo

O BLS publica out/2025 com valor "-" e a nota "Data unavailable due to the 2025 lapse in
appropriations". Por isso o CPI e o núcleo do CPI não têm variação em **out/2025** (falta o índice do
mês) nem em **out/2026** (falta a base), embora o índice de out/2026 exista. O PCE tem todos os meses.

## D. Resultados

| Série | Código | Último índice | Último mês em 12 meses | Variação (%) | Distância da meta (p.p.) |
|---|---|---|---|---:|---:|
| CPI | CUUR0000SA0 | out/2026 | set/2026 | 3,74 | 1,74 |
| Núcleo do CPI | CUUR0000SA0L1E | out/2026 | set/2026 | 2,56 | 0,56 |
| PCE | DPCERG-M | out/2026 | out/2026 | 3,84 | 1,84 |
| Núcleo do PCE | DPCCRG-M | out/2026 | out/2026 | 3,26 | 1,26 |

| Série | Mês sem cálculo | Motivo |
|---|---|---|
| CPI | out/2025 | o índice do mês não foi publicado |
| CPI | out/2026 | falta o índice de um ano antes |
| Núcleo do CPI | out/2025 | o índice do mês não foi publicado |
| Núcleo do CPI | out/2026 | falta o índice de um ano antes |

| Série | set/2025 | set/2026 | Máximo desde 2019 |
|---|---:|---:|---:|
| CPI | 3,01 | 3,74 | 9,06 (jun/2022) |
| Núcleo do CPI | 3,02 | 2,56 | 6,63 (set/2022) |
| PCE | 2,78 | 3,67 | 7,22 (jun/2022) |
| Núcleo do PCE | 2,82 | 3,14 | 5,64 (set/2022) |

### Resposta

Não. O PCE em 12 meses foi de 3,84% em out/2026, 1,84 ponto acima de 2%, e o núcleo, de 3,26%. No CPI,
o último cálculo possível é set/2026: 3,74% no cheio e 2,56% no núcleo. A série mais próxima da meta é o
núcleo do CPI, a 0,56 ponto. Entre set/2025 e set/2026, o PCE subiu de 2,78% para 3,67% e o CPI de 3,01%
para 3,74%; o núcleo do CPI caiu de 3,02% para 2,56% e o do PCE subiu de 2,82% para 3,14%.

---

# Parte 4: o mercado de trabalho dos EUA

Pergunta: o mercado de trabalho dos EUA está aquecendo ou esfriando? Data da consulta: 2/12/2026.
Tools em `trabalho_eua.py` (`mercado_trabalho`, `meses_sem_dado`); gráficos e tabela em
`grafico_trabalho_eua.py`.

## A. Códigos e fórmulas

| Código | Série | Unidade | Fonte |
|---|---|---|---|
| CES0000000001 | Emprego não agrícola | milhares | BLS, API v1 |
| LNS14000000 | Taxa de desemprego | % | BLS, API v1 |

- Rota: POST `https://api.bls.gov/publicAPI/v1/timeseries/data/`, sem chave, de 2022 a 2026. Nome, unidade
  e ajuste sazonal: informação do pedido; a resposta da API v1 não os traz.
- Variação mensal = emprego do mês − emprego do mês anterior. Começa em fev/2022.
- Média de 3 meses = média das três variações até o mês. Começa em abr/2022.
- Diferente da Parte 3, aqui o ajuste sazonal é necessário: a comparação é de um mês com o anterior.

## B. Meses sem dado

Só **out/2025**, na taxa de desemprego (LNS14000000): o BLS traz "-" e a nota "Data unavailable due to
the 2025 lapse in appropriations." O emprego tem todos os meses de jan/2022 a out/2026. Nada foi
interpolado.

Outras notas do BLS: emprego de set e out/2026 preliminar; desemprego de jan/2026 com novos controles
de população, o que limita a comparação com os meses anteriores.

## C. Resultados (últimos 13 meses)

| Mês | Emprego (mil) | Variação (mil) | Média de 3 meses (mil) | Desemprego (%) |
|---|---:|---:|---:|---:|
| out/2025 | 158.408 | −140 | −44,7 | sem dado |
| nov/2025 | 158.449 | 41 | −7,7 | 4,5 |
| dez/2025 | 158.432 | −17 | −38,7 | 4,4 |
| jan/2026 | 158.592 | 160 | 61,3 | 4,3 |
| fev/2026 | 158.436 | −156 | −4,3 | 4,4 |
| mar/2026 | 158.650 | 214 | 72,7 | 4,3 |
| abr/2026 | 158.798 | 148 | 68,7 | 4,3 |
| mai/2026 | 158.861 | 63 | 141,7 | 4,3 |
| jun/2026 | 158.892 | 31 | 80,7 | 4,2 |
| jul/2026 | 158.882 | −10 | 28,0 | 4,1 |
| ago/2026 | 159.068 | 186 | 69,0 | 4,1 |
| set/2026 (preliminar) | 159.128 | 60 | 78,7 | 4,2 |
| out/2026 (preliminar) | 159.293 | 165 | 137,0 | 4,1 |

| Série | Código | Mês sem dado | Nota do BLS |
|---|---|---|---|
| Taxa de desemprego | LNS14000000 | out/2025 | Data unavailable due to the 2025 lapse in appropriations. |

### Resposta

Aquecendo, a partir de um ponto fraco. A média de 3 meses do payroll foi de −44,7 mil em out/2025 para
137,0 mil em out/2026, e o desemprego caiu do máximo de 4,5% (nov/2025) para 4,1%. As variações
mensais oscilam muito (de −10 mil em jul/2026 a 186 mil em ago/2026), e os dois últimos meses do emprego
são preliminares.

---

# Parte 5: a Selic e os juros do mundo

Data da consulta: 2/12/2026. Tools em `juros_tools.py` (`cobertura`, `taxas_mensais`, `diferencial`);
gráficos e tabela em `grafico_juros.py`.

## A. Dataflow

- **BIS, WS_CBPOL** (Central bank policy rates), chave `D.US+XM+JP+GB+CN+MX+BR`:
  `https://stats.bis.org/api/v1/data/WS_CBPOL/{chave}?startPeriod=2015-01-01&format=csv`
- Observações vazias ou NaN ficam de fora. O Fed é o ponto médio do intervalo da meta (o campo
  COMPILATION do BIS diz "mid-point of the Federal Reserve target rate").
- **Conferência:** a Selic do BIS é igual à série 432 do SGS em todos os 4.346 dias em que as duas existem.

## B. Regra do último dia do mês

- A taxa do mês é a do **último dia com dado** no mês, de cada país.
- **Só meses completos:** o mês entra se o país já tem dado em mês posterior, ou se o último dia com dado é
  um dos três últimos do calendário. Nov/2026 fica de fora: o BIS ia até 24/11 (Reino Unido 23/11, China
  19/11). Nos dados parciais de novembro, o Reino Unido já aparece em 4,00% e o México em 6,25%.
- **China, mar/2025:** o último dia com dado é 19/3/2025, por falha na série.
- **Japão:** começa em 21/9/2016; o BIS informa que não houve taxa básica de 4/4/2013 a 20/9/2016.
- Diferencial = Selic − taxa do Fed, em p.p.

## C. Resultados

| Banco central | out/2025 (%) | out/2026 (%) | Dia usado | Selic − taxa (p.p.) | Último dia no BIS |
|---|---:|---:|---|---:|---|
| Brasil (Selic) | 15,000 | 13,750 | 31/10/2026 | 0,000 | 24/11/2026 |
| México | 7,500 | 6,500 | 31/10/2026 | 7,250 | 24/11/2026 |
| Estados Unidos (Fed) | 3,875 | 3,875 | 31/10/2026 | 9,875 | 24/11/2026 |
| Reino Unido | 4,000 | 3,750 | 30/10/2026 | 10,000 | 23/11/2026 |
| China | 3,000 | 3,000 | 31/10/2026 | 10,750 | 19/11/2026 |
| Área do euro | 2,000 | 2,500 | 31/10/2026 | 11,250 | 24/11/2026 |
| Japão | 0,500 | 1,250 | 30/10/2026 | 12,500 | 24/11/2026 |

| Diferencial Selic − Fed | p.p. |
|---|---:|
| out/2026 | 9,875 |
| out/2025 | 11,125 |
| Média de jan/2015 a out/2026 | 8,09 |
| Máximo (jul/2015) | 14,125 |
| Mínimo (ago/2020) | 1,875 |

### Resposta

Sim. Em out/2026 a Selic (13,750%) é a mais alta das sete taxas e fica 9,875 p.p. acima da taxa do Fed
(3,875%), acima da média de 8,09 desde 2015. O diferencial caiu de 11,125 p.p. em out/2025, porque a Selic
recuou de 15,00% para 13,75% e o Fed terminou no mesmo nível.

## D. Juros de mercado de 5 e 10 anos: rotas testadas em 2/12/2026 (nada coletado ainda)

| País | Rota | 5 anos | 10 anos |
|---|---|---|---|
| EUA | Fed, H.15 em CSV (`federalreserve.gov/datadownload/Output.aspx?rel=H15...`); também DBnomics `FED/H15`, `RIFLGFCY10_N.B` | sim | sim |
| Área do euro | BCE, `data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_5Y+SR_10Y` (AAA; `G_N_C` = todos) | sim | sim |
| Japão | MOF, `jgbcme_all.csv` (histórico) e `jgbcme.csv` (mês corrente) | sim | sim |
| Reino Unido | Banco da Inglaterra, IADB: IUDSNPY (5) e IUDMNPY (10), taxa ao par | sim | sim |
| China | ChinaBond, POST `yield.chinabond.com.cn/cbweb-mn/yc/searchYc`, um dia por consulta | sim | sim |
| México | OCDE, DF_FINMARK, IRLT (mensal); Banxico SIE exige token | com token | sim |
| Brasil | Tesouro Direto (CSV do Tesouro Transparente): interpolar os prefixados por vencimento | sim | sim |

Não usar para o Brasil o IRLT da OCDE (9,29% em nov/2026): está longe dos prefixados do Tesouro (13,5% a
14,4%). Falharam: Tesouro dos EUA (404), FRED sem chave (conexão encerrada), ChinaMoney (conexão encerrada).

---

# Parte 6: o real e o dólar no mundo

Pergunta: o real mudou por um movimento do dólar no mundo ou por um movimento próprio? Data da consulta:
2/12/2026. Tools em `cambio_tools.py` (`cambio`, `variacao_12m`, `estado_sgs`); gráficos e tabela em
`grafico_cambio.py`.

## A. Códigos

| Série | Código | Rota | Último dado |
|---|---|---|---|
| Câmbio efetivo nominal amplo, dólar e real | BIS, WS_EER, `M.N.B.US+BR` (64 economias) | `https://stats.bis.org/api/v1/data/WS_EER/M.N.B.US+BR?startPeriod=2015-01&format=csv` | out/2026 |
| DXY | Yahoo Finance, `DX-Y.NYB`, fechamento diário | `https://query1.finance.yahoo.com/v8/finance/chart/DX-Y.NYB` | 2/12/2026 |
| Dólar comercial, venda | SGS 1, diário | `https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados`, com dataInicial e dataFinal, em janelas de até dez anos | 2/12/2026 |

A rota do Yahoo é não oficial e pode mudar sem aviso; o DXY é da ICE.

## B. Leitura do índice e cálculos

- **Leitura:** o câmbio efetivo é a moeda contra uma cesta de parceiros. **Alta é valorização** da moeda,
  queda é desvalorização. O dólar em reais anda ao contrário do efetivo do real. Conferência: a correlação
  das variações mensais entre os dois, de 2015 a out/2026, é de −0,96.
- **Base:** BIS em 2020 = 100 (a média de 2020 dá 100,00). DXY: média mensal dos fechamentos ÷ média das
  doze médias mensais de 2020 × 100. Dias sem fechamento ficam de fora.
- **DXY e efetivo do dólar** medem cestas diferentes; a correlação das variações mensais é de 0,84.
- **Dólar em reais:** média simples dos dias úteis do mês.
- **Meses:** só completos (anteriores ao corrente). A SGS 1 vai até 2/12/2026, então **dez/2026 está
  incompleto** (2 dias) e fica de fora. O BIS para em out/2026: nov/2026 só tem DXY e dólar.

## C. Resultados

| Série | out/2025 | out/2026 | Variação em 12 meses (%) |
|---|---:|---:|---:|
| Câmbio efetivo do dólar | 103,61 | 103,71 | 0,10 |
| Câmbio efetivo do real | 109,52 | 114,85 | 4,87 |
| DXY | 103,10 | 106,48 | 3,27 |
| Dólar em reais | 5,3855 | 5,1294 | −4,76 |

| Série | nov/2025 | nov/2026 | Variação em 12 meses (%) |
|---|---:|---:|---:|
| Câmbio efetivo do dólar | 104,07 | sem dado | sem dado |
| Câmbio efetivo do real | 110,68 | sem dado | sem dado |
| DXY | 104,08 | 107,53 | 3,32 |
| Dólar em reais | 5,3409 | 5,6645 | 6,06 |

| De out/2026 a nov/2026 | Variação (%) |
|---|---:|
| DXY | 0,99 |
| Dólar em reais | 10,43 |

SGS 1: último mês dez/2026, incompleto (2 dias, até 02/12/2026).

### Resposta

Próprio, nos dois recortes. Em 12 meses até out/2026, o dólar efetivo ficou estável (0,10%) e o DXY subiu
3,27%, mas o real se valorizou: o efetivo subiu 4,87% e o dólar caiu 4,76% em reais. Em nov/2026, o
movimento se inverteu: o dólar subiu 10,43% em reais, enquanto o DXY subiu 0,99%. A maior parte da alta de
novembro não é explicada pelo DXY; o BIS ainda não publicou o câmbio efetivo de novembro, que confirmaria.
As séries mostram o que andou junto, não a causa.
