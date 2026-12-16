# Anexo: fontes da análise do setor externo

# Parte 1: transações correntes

Pergunta: qual é o saldo em transações correntes em 12 meses, e qual componente explica a mudança
no último ano? Dados consultados em 2/12/2026. Tools em `externo_tools.py` (`coletar_bp`,
`acumulado_12m`, `saldo_pib`, `comparar_ano`); gráficos e tabela em `grafico_transacoes.py`.

## A. Séries

Nome, unidade e periodicidade conferidos no webservice do SGS
(`www3.bcb.gov.br/wssgs/services/FachadaWSSGS?method=getUltimoValorXML&codigoSerie={código}`).
Metodologia BPM6, segundo o pedido. Todas mensais, último dado out/2026.

| Código | Nome no SGS | Unidade | Out/2026 |
|---|---|---|---:|
| 22701 | Transações correntes - mensal - saldo | US$ (milhões) | −3.965,7 |
| 22707 | Balança comercial - Balanço de Pagamentos - mensal - saldo | US$ (milhões) | 8.487,8 |
| 22719 | Serviços - mensal - líquido | US$ (milhões) | −5.080,2 |
| 22800 | Renda primária - mensal - líquido | US$ (milhões) | −7.918,7 |
| 22838 | Renda secundária - mensal - líquido | US$ (milhões) | 545,4 |
| 23079 | Transações Correntes acumulado em 12 meses em relação ao PIB - mensal | % | −2,34 |

API: `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados`, com `dataInicial` e
`dataFinal`, em janelas de até dez anos (1995–2004, 2005–2014, 2015–2024, 2025–2026) e até cinco
tentativas por consulta.

A série 23079 traz 0,0 de jan a nov/1995, meses sem 12 meses de dados; o gráfico começa em dez/1995.

## B. Cálculos e conferência

- **12 meses:** soma dos 12 meses até o mês, em US$ bilhões, de dez/1995 a out/2026 (371 meses).
- **Conferência:** a soma dos quatro componentes reproduz o saldo, com diferença máxima de US$ 0,2
  milhão no mês e de US$ 0,6 milhão em 12 meses, compatível com o arredondamento das séries.
- **Mudança:** 12 meses até out/2026 menos 12 meses até out/2025.

## C. Resultados (12 meses, US$ bilhões)

| Conta | out/2025 (US$ bi) | out/2026 (US$ bi) | Mudança (US$ bi) |
|---|---:|---:|---:|
| Transações correntes | −75,2 | −60,6 | 14,6 |
| Balança comercial | 56,3 | 76,3 | 19,9 |
| Renda primária | −82,3 | −85,9 | −3,6 |
| Serviços | −54,1 | −57,1 | −3,0 |
| Renda secundária | 4,9 | 6,1 | 1,3 |

Em % do PIB (23079): −3,39 em out/2025 e −2,34 em out/2026.

### Resposta

O déficit em transações correntes foi de US$ 60,6 bilhões (2,34% do PIB) em 12 meses até out/2026,
ante US$ 75,2 bilhões (3,39%) um ano antes. A balança comercial é o componente que mais mudou:
melhorou US$ 19,9 bilhões, mais que a queda do déficit (US$ 14,6 bilhões), porque a renda
primária (−3,6) e os serviços (−3,0) pioraram. A renda secundária melhorou 1,3.

---

# Parte 2: produtos que concentram o comércio

Pergunta: quais produtos concentram as exportações e as importações do Brasil nos últimos 12 meses?
Dados consultados em 2/12/2026. Tools em `externo_tools.py` (`ultimo_mes_comtrade`,
`comercio_capitulos`, `conferir_comtrade`); gráficos e tabelas em `grafico_produtos.py`.

## A. Rota e parâmetros

A fonte original é o Comex Stat (MDIC), cuja API recusa o acesso automático (informação do pedido,
não testada aqui). Usamos o UN Comtrade, que publica o comércio informado pelo Brasil:

`https://comtradeapi.un.org/public/v1/preview/C/M/HS` (prévia pública, sem chave)

| Parâmetro | Valor | Significado |
|---|---|---|
| reporterCode | 76 | Brasil |
| partnerCode | 0 | mundo |
| flowCode | X ou M | exportações ou importações |
| cmdCode | AG2 | capítulos do SH (2 dígitos); TOTAL na conferência |
| period | AAAAMM | um mês por consulta |

- Valor: coluna `primaryValue`, em US$. Nas exportações é FOB e nas importações é CIF (igual a
  `fobvalue` e `cifvalue`, conferido no TOTAL dos 12 meses). Por isso exportações menos importações
  desta tabela não é o saldo comercial da Parte 1.
- Cada código vem em uma só linha por mês (a tool para se houver repetição), sem desdobramento.
- Descrições em inglês: `https://comtradeapi.un.org/files/v1/app/reference/HS.json`; os nomes
  curtos em português são nossos.

## B. Período e conferência

- **Período:** out/2025 a set/2026. Set/2026 é o mês mais recente com dado nos dois fluxos; out e
  nov/2026 voltaram vazios em 2/12/2026.
- **Meses:** 12 de 12 nos dois fluxos, com 96 capítulos em cada consulta.
- **Soma:** a soma dos capítulos é igual ao TOTAL publicado em todos os 24 casos.
- **Participação:** valor do capítulo em 12 meses ÷ soma de todos os capítulos em 12 meses.

## C. Resultados

**Exportações**, out/2025 a set/2026: total de US$ 375,4 bilhões (FOB).

| Capítulo | Nome curto | Descrição (Comtrade) | US$ bilhões | Participação (%) |
|---|---|---|---:|---:|
| 27 | Combustíveis minerais | Mineral fuels, mineral oils and products of their distillation; bituminous substances; mineral waxes | 68,6 | 18,3 |
| 12 | Soja e outras oleaginosas | Oil seeds and oleaginous fruits; miscellaneous grains, seeds and fruit, industrial or medicinal plants; straw and fodder | 50,1 | 13,4 |
| 26 | Minérios | Ores, slag and ash | 37,6 | 10,0 |
| 02 | Carnes | Meat and edible meat offal | 33,3 | 8,9 |
| 84 | Máquinas e equipamentos mecânicos | Machinery and mechanical appliances, boilers, nuclear reactors; parts thereof | 15,1 | 4,0 |
| 09 | Café, chá e especiarias | Coffee, tea, mate and spices | 14,5 | 3,9 |
| 87 | Veículos e autopeças | Vehicles; other than railway or tramway rolling stock, and parts and accessories thereof | 13,5 | 3,6 |
| 72 | Ferro e aço | Iron and steel | 13,1 | 3,5 |
| 17 | Açúcares | Sugars and sugar confectionery | 11,5 | 3,1 |
| 47 | Celulose | Pulp of wood or other fibrous cellulosic material; recovered (waste and scrap) paper or paperboard | 10,7 | 2,8 |
| | Dez maiores | | 268,0 | 71,4 |

**Importações**, out/2025 a set/2026: total de US$ 305,6 bilhões (CIF).

| Capítulo | Nome curto | Descrição (Comtrade) | US$ bilhões | Participação (%) |
|---|---|---|---:|---:|
| 84 | Máquinas e equipamentos mecânicos | Machinery and mechanical appliances, boilers, nuclear reactors; parts thereof | 45,0 | 14,7 |
| 27 | Combustíveis minerais | Mineral fuels, mineral oils and products of their distillation; bituminous substances; mineral waxes | 36,5 | 11,9 |
| 85 | Máquinas e equipamentos elétricos | Electrical machinery and equipment and parts thereof; sound recorders and reproducers; television image and sound recorders and reproducers, parts and accessories of such articles | 34,3 | 11,2 |
| 87 | Veículos e autopeças | Vehicles; other than railway or tramway rolling stock, and parts and accessories thereof | 29,8 | 9,8 |
| 31 | Fertilizantes | Fertilizers | 16,4 | 5,4 |
| 30 | Farmacêuticos | Pharmaceutical products | 16,4 | 5,4 |
| 29 | Químicos orgânicos | Organic chemicals | 15,5 | 5,1 |
| 39 | Plásticos | Plastics and articles thereof | 12,6 | 4,1 |
| 90 | Instrumentos ópticos e médicos | Optical, photographic, cinematographic, measuring, checking, medical or surgical instruments and apparatus; parts and accessories | 10,3 | 3,4 |
| 38 | Químicos diversos | Chemical products n.e.c. | 8,5 | 2,8 |
| | Dez maiores | | 225,3 | 73,7 |

**Conferência dos meses** (US$ bilhões; a soma dos capítulos é igual ao TOTAL em todos)

| Mês | Exportações | Importações | Capítulos (X / M) |
|---|---:|---:|---:|
| out/2025 | 31,5 | 26,0 | 96 / 96 |
| nov/2025 | 28,3 | 23,4 | 96 / 96 |
| dez/2025 | 31,0 | 22,5 | 96 / 96 |
| jan/2026 | 24,6 | 21,8 | 96 / 96 |
| fev/2026 | 26,3 | 23,1 | 96 / 96 |
| mar/2026 | 31,8 | 26,4 | 96 / 96 |
| abr/2026 | 34,3 | 24,8 | 96 / 96 |
| mai/2026 | 31,5 | 25,4 | 96 / 96 |
| jun/2026 | 35,5 | 27,8 | 96 / 96 |
| jul/2026 | 33,6 | 28,7 | 96 / 96 |
| ago/2026 | 32,7 | 27,4 | 96 / 96 |
| set/2026 | 34,4 | 28,3 | 96 / 96 |

Maior diferença entre a soma dos capítulos e o TOTAL: US$ 0,00.

### Resposta

Nas exportações (US$ 375,4 bilhões, FOB), quatro capítulos primários somam metade do total:
combustíveis minerais (18,3%), soja e outras oleaginosas (13,4%), minérios (10,0%) e carnes (8,9%).
Nas importações (US$ 305,6 bilhões, CIF), lideram máquinas e equipamentos mecânicos (14,7%),
combustíveis minerais (11,9%), máquinas e equipamentos elétricos (11,2%) e veículos e autopeças
(9,8%). Os dez maiores capítulos somam 71,4% das exportações e 73,7% das importações.

---

# Parte 3: financiamento do déficit e poupança do país

Pergunta: quem financia o déficit em transações correntes, e o que ele diz sobre a poupança do
país? Dados consultados em 2/12/2026. Tools em `externo_tools.py` (`financiamento_12m`,
`poupanca_investimento`); gráficos e tabela em `grafico_financiamento.py`.

## A. Séries

SGS, mensais, US$ (milhões), último dado out/2026; nome e unidade conferidos como na Parte 1.

| Código | Nome no SGS | Papel |
|---|---|---|
| 22701 | Transações correntes - mensal - saldo | TC |
| 22851 | Conta capital - mensal - saldo | KC |
| 23060 | Erros e omissões - BP - mensal | EO |
| 22863 | Conta financeira - mensal - líquido | CF (ativos − passivos) |
| 22885 | Investimentos diretos no país - IDP - mensal - líquido | entrada |
| 22924 | Investimentos em carteira - passivos - mensal - líquido | entrada |
| 22971 | Outros investimentos - mensal - passivos | entrada |
| 22865 | Investimentos diretos no exterior - IDE - mensal - líquido | saída |
| 23043 | Ativos de reserva - mensal | saída |
| 22966 | Derivativos - mensal - líquido | saída |
| 22905 | Investimentos em carteira - mensal - líquido | saída: 22905 + 22924 (ativos) |
| 22969 | Outros investimentos - mensal - líquido | saída: 22969 + 22971 (ativos) |

IBGE, SIDRA, tabela 2072 (contas econômicas trimestrais, R$ milhões correntes),
`https://apisidra.ibge.gov.br/values/t/2072/n1/all/v/all/p/all`: variáveis 933 (PIB), 940 (poupança
bruta), 941 (formação bruta de capital), 6596 (cessão de ativos não financeiros não produzidos), 942
(transferências de capital) e 943 (capacidade/necessidade de financiamento). Até 2026T3.

## B. Fórmulas e conferências

- **12 meses:** soma de 12 meses, em US$ bilhões (dez/1995 a out/2026, 371 meses).
- **Identidade:** TC + KC − CF + EO = 0. Maior resíduo: US$ 0,7 milhão (nov/2018).
- **Financiamento líquido** = entradas (IDP, carteira e outros, passivos) − saídas (IDE, carteira e
  outros, ativos, reservas e derivativos) = −CF. Maior resíduo: US$ 0,9 milhão (set/2003).
- **Sinal das saídas:** positivo é aumento de ativos no exterior. Os derivativos somam −2,2 (entrada
  líquida), por isso a barra deles é positiva no gráfico.
- **Poupança e investimento:** soma de quatro trimestres ÷ PIB de quatro trimestres (2000T4 a
  2026T3, 104 pontos). Conferência: 940 − 941 + 6596 + 942 = 943, resíduo máximo de R$ 3 milhões.

## C. Resultados

| Conta (12 meses, US$ bilhões) | out/2025 | out/2026 |
|---|---:|---:|
| Transações correntes (TC) | −75,2 | −60,6 |
| Conta capital (KC) | −0,2 | −0,1 |
| Erros e omissões (EO) | −1,9 | −4,6 |
| Conta financeira (CF) | −77,3 | −65,3 |
| Entrada: Investimento direto no país | 88,2 | 87,5 |
| Entrada: Carteira (passivos) | 9,8 | 22,2 |
| Entrada: Outros invest. (passivos) | 8,8 | 56,6 |
| Total das entradas | 106,8 | 166,3 |
| Saída: Investimento direto no exterior | 32,8 | 41,7 |
| Saída: Carteira (ativos) | 28,7 | 22,4 |
| Saída: Outros invest. (ativos) | −7,5 | 26,1 |
| Saída: Reservas | −23,1 | 13,0 |
| Saída: Derivativos | −1,4 | −2,2 |
| Total das saídas | 29,5 | 101,0 |
| Financiamento líquido | 77,3 | 65,3 |

Poupança bruta: 14,65% do PIB em 2026T3 (14,49% em 2025T3). Formação bruta de capital: 16,76%
(17,76%). Diferença: −2,10 pontos (−3,27). A poupança só superou o investimento de 2004T2 a 2007T2.

### Resposta

O investimento direto no país (US$ 87,5 bilhões) sozinho supera o déficit de US$ 60,6 bilhões.
Descontado o investimento direto no exterior (US$ 41,7 bilhões), o líquido é de US$ 45,8 bilhões
e não cobre o déficit: o resto vem de carteira e outros investimentos. As entradas somaram
US$ 166,3 bilhões e as saídas US$ 101,0 bilhões, inclusive US$ 13,0 bilhões de reservas.
Em um ano, outros investimentos (passivos) subiram de US$ 8,8 para US$ 56,6 bilhões.

O déficit é a contrapartida da poupança menor que o investimento: 14,65% contra 16,76% do PIB.
A diferença diminuiu de 3,27 para 2,10 pontos, sobretudo porque o investimento caiu 1,00 ponto
(a poupança subiu 0,16). Os números não coincidem exatamente com o saldo em % do PIB da Parte 1
(−2,34 em out/2026): as contas nacionais vão até o terceiro trimestre, em reais, e o balanço de
pagamentos até outubro, em dólares.

---

# Parte 4: investimento direto e cobertura do déficit

Pergunta: o investimento direto cobre o déficit em transações correntes, e quanto dele é dinheiro
novo? Dados consultados em 2/12/2026. Tools em `externo_tools.py` (`pib_dolares`,
`investimento_direto`); gráficos e tabela em `grafico_idp.py`.

## A. Séries

Mensais, último dado out/2026; nome e unidade conferidos no webservice do SGS, como na Parte 1.

| Código | Nome no SGS | Unidade |
|---|---|---|
| 22885 | Investimentos diretos no país - IDP - mensal - líquido | US$ (milhões) |
| 22891 | IDP - Participação no capital, exceto reinvestimento de lucros - passivos - mensal - líquido | US$ (milhões) |
| 22892 | IDP - Participação no capital - Reinvestimento de lucros no Brasil - ingressos - mensal - líquido | US$ (milhões) |
| 22893 | IDP - Operações intercompanhia - passivos - mensal - líquido | US$ (milhões) |
| 22865 | Investimentos diretos no exterior - IDE - mensal - líquido | US$ (milhões) |
| 24419 | Transações Correntes acumulado em 12 meses - mensal | US$ (milhões) |
| 23079 | Transações Correntes acumulado em 12 meses em relação ao PIB - mensal | % |

## B. Fórmulas, conferências e cuidados

- **12 meses:** soma de 12 meses de 22885, 22891, 22892, 22893 e 22865 (dez/1995 a out/2026, 371
  janelas). 22891 + 22892 + 22893 = 22885, resíduo máximo de US$ 0,5 milhão em 12 meses.
- **Lucros reinvestidos (22892):** sem dado de jan/1999 a dez/2009. Nesses meses as outras duas partes
  já somam o IDP; contam como zero. O IDP desse período não inclui a parcela, o que é uma quebra: não
  comparar o nível de antes de 2010 com o de depois. Janela completa só a partir de dez/2010.
- **PIB em US$:** 24419 ÷ 23079. A 23079 tem duas casas, e perto de zero o quociente é impreciso.
  Só usamos meses com |23079| ≥ 0,5 (erro de até 1%); os outros 15 (entre mai/2003 e dez/2007) são
  interpolados entre os vizinhos válidos.
- **Déficit:** −24419 e −23079 (positivo é déficit).
- **Cobertura:** IDP ÷ déficit, em %; sem valor quando há superávit. Também calculamos com IDP − IDE
  e com capital + intercompanhia.
- **Dinheiro novo:** participação no capital (exceto lucros) + empréstimos intercompanhia. Os lucros
  reinvestidos não entram como recurso externo no mês: são lucro gerado no país e não remetido; o
  balanço de pagamentos os registra também como despesa de renda primária. A definição é nossa.

## C. Resultados

| Medida (12 meses) | out/2025 | out/2026 |
|---|---:|---:|
| IDP (US$ bi) | 88,2 | 87,5 |
| Participação no capital (US$ bi) | 51,5 | 43,0 |
| Lucros reinvestidos (US$ bi) | 31,5 | 30,8 |
| Empréstimos intercompanhia (US$ bi) | 5,3 | 13,7 |
| Capital + intercompanhia (US$ bi) | 56,8 | 56,7 |
| Investimento direto no exterior (US$ bi) | 32,8 | 41,7 |
| IDP − investimento no exterior (US$ bi) | 55,4 | 45,8 |
| Déficit em transações correntes (US$ bi) | 75,2 | 60,6 |
| PIB (US$ bi) | 2.217 | 2.590 |
| IDP (% do PIB) | 3,98 | 3,38 |
| IDP − investimento no exterior (% do PIB) | 2,50 | 1,77 |
| Déficit (% do PIB) | 3,39 | 2,34 |
| Cobertura: IDP ÷ déficit (%) | 117,4 | 144,3 |
| Cobertura líquida do investimento no exterior (%) | 73,7 | 75,5 |
| Cobertura por capital + intercompanhia (%) | 75,5 | 93,5 |

### Resposta

Sim, na conta bruta. Em 12 meses até out/2026 o IDP somou US$ 87,5 bilhões (3,38% do PIB), 144% do
déficit de US$ 60,6 bilhões (2,34%). Descontado o investimento direto no exterior (US$ 41,7 bilhões),
sobram 1,77% do PIB, que cobrem 75,5% do déficit. O dinheiro novo (capital mais intercompanhia) foi
de US$ 56,7 bilhões, 64,8% do IDP, e cobre 93,5% do déficit; os lucros reinvestidos foram 35,2%.
Em um ano a cobertura subiu de 117% para 144%, porque o déficit caiu (de US$ 75,2 para US$ 60,6
bilhões), e não o IDP subiu (de US$ 88,2 para US$ 87,5 bilhões).

---

# Parte 5: reservas e câmbio

Pergunta: as reservas protegem o país de uma parada do financiamento externo, e como o câmbio se
moveu? Dados consultados em 2/12/2026. Tool `reservas_cambio` em `externo_tools.py`; gráficos e
tabela em `grafico_reservas.py`.

## A. Séries

Nome, unidade e periodicidade conferidos no webservice do SGS, como na Parte 1.

| Código | Nome no SGS | Unidade | Periodicidade |
|---|---|---|---|
| 13982 | Reservas internacionais - Conceito liquidez - Total - Diária | US$ (milhões) | diária (dias úteis) |
| 22709 | Importação de bens - Balanço de Pagamentos - mensal | US$ (milhões) | mensal |
| 1 | Taxa de câmbio - Livre - Dólar americano (venda) - diário | u.m.c./US$ (R$ por US$) | diária (dias úteis) |

## B. Regras

- Só meses completos (anteriores ao corrente): reservas e dólar até nov/2026 (227 meses desde
  jan/2008); importação até out/2026 (226 meses da razão).
- Reservas: valor do último dia do mês com dado (30/11/2026 no último mês).
- Dólar: média simples dos dias úteis do mês (18 a 23 por mês).
- Meses de importação = reservas do mês ÷ média mensal da 22709 nos 12 meses até o mês. A importação
  é coletada desde jan/2007 para a razão já existir em jan/2008. Só bens: serviços ficam fora.

## C. Resultados

| Medida | Último mês | Um ano antes | Máximo desde 2008 | Mínimo desde 2008 |
|---|---:|---:|---:|---:|
| Reservas (US$ bi) | 365,8 (nov/2026) | 370,8 (nov/2025) | 399,1 (jun/2019) | 187,5 (jan/2008) |
| Importação média mensal (US$ bi) | 25,5 (out/2026) | 24,0 (out/2025) | | |
| Reservas em meses de importação | 14,5 (out/2026) | 15,3 (out/2025) | 32,3 (nov/2016) | 13,8 (out/2022) |
| Dólar médio (R$) | 5,66 (nov/2026) | 5,34 (nov/2025) | 6,10 (dez/2024) | 1,56 (jul/2011) |

O dólar subiu 10,4% de out/2026 (média de R$ 5,13) para nov/2026 (R$ 5,66). No mês, foi de R$ 5,49
(3/11) a R$ 5,97 (23/11) e fechou em R$ 5,55 (30/11).

### Resposta

As reservas (US$ 365,8 bilhões em nov/2026) pagam 14,5 meses de importação de bens (out/2026), muito
acima dos três meses da regra usual (referência de mercado, não conferida aqui), mas a folga encolheu:
eram 32,3 meses em nov/2016 e 15,3 em out/2025. As reservas pouco mudaram (US$ 370,8 bilhões um ano
antes); a queda da razão vem da importação maior (de US$ 24,0 para US$ 25,5 bilhões por mês). O indicador
olha só a importação de bens: não mede a dívida externa de curto prazo nem o dinheiro de carteira que
pode sair, então não basta para dizer que o país resiste a uma parada do financiamento. O dólar médio subiu de R$ 5,34 para R$ 5,66
em um ano; a alta veio toda em novembro (em out/2026 a média ainda era de R$ 5,13).
