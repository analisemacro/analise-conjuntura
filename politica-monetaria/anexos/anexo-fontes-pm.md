# Anexo: fontes da análise de política monetária

# Parte 1: Selic meta e Selic efetiva

Pergunta: a Selic efetiva acompanha a meta definida pelo Copom? Dados consultados em 26/11/2026.
Tools em `pm_tools.py` (`selic`, `reunioes_copom`, `maior_diferenca`, `anualizar`); gráfico em
`grafico_selic.py`.

## A. Séries e rota

Nome, unidade e periodicidade conferidos no webservice do SGS
(`www3.bcb.gov.br/wssgs/services/FachadaWSSGS?method=getUltimoValorXML&codigoSerie={código}`).

| Código | Nome no SGS | Unidade | Periodicidade | Último dado | Uso |
|---|---|---|---|---|---|
| 432 | Taxa de juros - Meta Selic definida pelo Copom | % a.a. | diária | 13,75 (datado de 9/12/2026) | meta |
| 11 | Taxa de juros - Selic | % a.d. (ao dia útil) | diária (dias úteis) | 0,050788 em 25/11/2026 | efetiva |
| 1178 | Taxa de juros - Selic anualizada base 252 | % a.a. | diária (dias úteis) | 13,65 em 25/11/2026 | conferência |

API de dados: `https://api.bcb.gov.br/dados/serie/bcdata.sgs.{código}/dados?formato=json&dataInicial=DD/MM/AAAA&dataFinal=DD/MM/AAAA`,
em janelas de até dez anos (2000–2009, 2010–2019, 2020–2026) e até cinco tentativas por consulta.

**Atenção à série 432:** ela traz a meta em vigor também nos dias futuros, até a véspera da
próxima reunião (o último dado em 26/11/2026 é de 9/12/2026). A tool corta a série na data da
consulta e usa a meta só nos dias com Selic efetiva.

**Reuniões do Copom:** `https://www.bcb.gov.br/api/servico/sitebcb/copom/atas?quantidade=400`
(JSON, campo `conteudo`). Cada registro tem `nroReuniao`, `dataReferencia` (último dia da
reunião), `dataPublicacao` (da ata) e `titulo`. A rota devolveu 262 reuniões, da 21ª
(28/01/1998) à 282ª (3 e 4/11/2026); 240 delas são de 2000 em diante e entram no gráfico.

## B. Cálculos

- **Anualização da efetiva:** `[(1 + d/100)^252 − 1] × 100`, com d em % ao dia útil (série 11).
- **Conferência com a 1178:** nos 6.755 dias úteis de 3/1/2000 a 25/11/2026, a diferença entre
  a nossa anualização e a série 1178 é de no máximo 0,0002 p.p. (0,00016 em agosto de 2003), só
  arredondamento da série 11 a seis casas e da 1178 a duas.
- **Diferença:** efetiva anualizada − meta, em p.p., em cada dia útil.

## C. Resultados

Diferença efetiva − meta desde 2006 (2/1/2006 a 25/11/2026, 5.246 dias úteis):

| Medida | Valor (p.p.) | Data |
|---|---:|---|
| Maior diferença negativa | −0,15 | 25/4/2008 (meta 11,75; efetiva 11,60) |
| Maior diferença positiva | 0,04 | 31/12/2012 (meta 7,25; efetiva 7,29) |
| Mediana | −0,10 | |
| Média | −0,09 | |
| Último dia | −0,10 | 25/11/2026 (meta 13,75; efetiva 13,65) |

Desde 2014, a diferença ficou em −0,10 p.p. em todos os dias úteis, exceto seis dias de 2014 e
2015 (−0,09 e −0,08). Antes de 2006 ela foi bem maior: chegou a −2,60 p.p. em 4/6/2002.

### Resposta

Sim. Desde 2006 a Selic efetiva nunca se afastou da meta mais que 0,15 p.p., e desde 2014 fica
0,10 p.p. abaixo dela de forma praticamente fixa. Esse desvio constante é operacional: o Banco
Central conduz as operações compromissadas para que a taxa média do overnight fique logo abaixo
da meta. As mudanças da efetiva acompanham, no dia seguinte, cada decisão do Copom.

---

# Parte 2: juro real ex-ante, ex-post e tendência

Pergunta: no último mês, a política monetária está contracionista ou expansionista, e quanto?
Dados consultados em 26/11/2026. Tools em `pm_tools.py` (`juro_real_exante_diario`, `juro_real`,
`fisher`); gráfico em `grafico_juro_real.py`.

## A. Séries

**Focus, API de Expectativas no Olinda** (`https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/`).
O servidor não aceita o `$` dos parâmetros codificado: a URL é montada à mão, com o filtro
codificado, `$top=50000` e paginação por `$skip`, um ano por consulta.

| Recurso | Filtro | Campos usados |
|---|---|---|
| ExpectativasMercadoSelic | `baseCalculo eq 0`, ano da pesquisa | Data, Reuniao ("Rn/AAAA"), Mediana (% a.a.) |
| ExpectativasMercadoInflacao12Meses | `Indicador eq 'IPCA' and Suavizada eq 'S' and baseCalculo eq 0` | Data, Mediana (%) |

Última pesquisa disponível: 19/11/2026. Data de cada reunião "Rn/AAAA": a n-ésima reunião do ano
na API das atas do Copom (Parte 1); reunião ainda sem ata é futura.

**SGS:**

| Código | Série | Unidade | Periodicidade | Uso |
|---|---|---|---|---|
| 4390 | Taxa de juros - Selic acumulada no mês | % a.m. | mensal | ex-post |
| 13522 | IPCA - em 12 meses | % | mensal | ex-post |

A série 7806 (swap DI de 360 dias) parou em 2019 e não foi usada.

## B. Fórmulas

- **Selic esperada (dia d):** média simples das medianas das oito próximas reuniões ainda não
  realizadas em d. Em 19/11/2026: R8/2026 a R7/2027, média de 13,5625%.
- **Equação de Fisher:** `r = [(1 + i/100) / (1 + π/100) − 1] × 100`.
- **Ex-ante diário:** Fisher(Selic esperada, IPCA esperado em 12 meses, suavizado).
- **Ex-ante mensal:** média dos dias de pesquisa do mês (14 a 23 dias por mês).
- **Ex-post:** Selic de 12 meses = `[∏(1 + s_m/100) − 1] × 100` com os 12 meses da série 4390;
  ex-post = Fisher(Selic de 12 meses, IPCA de 12 meses).
- **Meses completos:** jan/2006 a out/2026 (249 meses); novembro de 2026 fica de fora.
- **Filtro HP** sobre o ex-ante mensal, **λ = 14.400** (`statsmodels.tsa.filters.hp_filter.hpfilter`).
  Hiato = ex-ante − tendência HP: positivo indica política contracionista; negativo, expansionista.

## C. Resultados

| Medida, out/2026 | % a.a. |
|---|---:|
| Selic esperada (média do mês) | 12,84 |
| IPCA esperado em 12 meses (média do mês) | 4,54 |
| Juro real ex-ante | 7,94 |
| Selic em 12 meses | 14,23 |
| IPCA em 12 meses | 4,63 |
| Juro real ex-post | 9,18 |
| Tendência HP | 9,27 |
| Hiato (ex-ante − HP) | −1,33 |

Histórico do ex-ante, jan/2006 a out/2026: mediana 6,01%; máximo 10,69% (jan/2006); mínimo
−1,51% (dez/2020). O valor de out/2026 é maior que o de 83,5% dos meses. A tendência HP média do
período é 5,40%.

**Ponta do filtro HP.** Na ponta, a tendência depende dos últimos dados e é revisada quando
chegam meses novos:

| Mês | HP com dados só até o mês | HP com a amostra cheia |
|---|---:|---:|
| dez/2023 | 8,22 | 7,23 |
| dez/2024 | 7,60 | 8,12 |
| jun/2025 | 8,75 | 8,53 |

### Resposta

Pelo método pedido, o ex-ante de out/2026 (7,94%) está 1,33 p.p. abaixo da tendência HP (9,27%),
o que leria como política expansionista. Essa leitura é frágil. O HP é uma média móvel do próprio
juro real: depois de quase dois anos de juro real acima de 8%, a tendência subiu junto, e na ponta
ela é revisada em até 1 p.p. Comparado com o histórico, o juro real ex-ante de 7,94% é alto: está
2,54 p.p. acima da tendência HP média do período (5,40%) e acima de 83,5% dos meses desde 2006. A
leitura mais segura é que a política segue contracionista, mas menos que em 2025 (o ex-ante caiu de
9,43% em jun/2025 para 7,94%), porque o mercado espera cortes da Selic.

---

# Parte 3: o comunicado do Copom

Pergunta: o que o Copom decidiu e o que ele sinalizou para as próximas reuniões? Dados consultados
em 26/11/2026. Tools em `pm_tools.py` (`comunicado`, `normalizar`, `conferir_citacoes`); tabela em
`comunicado_copom.py`. Texto baixado salvo em `dados/comunicado-282.html` e `.txt`; resultado da
conferência em `dados/citacoes-282.json`.

## A. Rotas

| Uso | Rota | Campo |
|---|---|---|
| Número da última reunião | `https://www.bcb.gov.br/api/servico/sitebcb/copom/comunicados?quantidade=1` | `conteudo[0].nro_reuniao` (282, de 4/11/2026) |
| Texto do comunicado | `https://www.bcb.gov.br/api/servico/sitebcb/copom/comunicados_detalhes?nro_reuniao=282` | `conteudo[0].textoComunicado` (HTML) |

## B. Regra da citação

1. Cada linha da tabela tem um tópico (decisão, cenário externo, atividade, inflação, expectativas
   e projeção, riscos, sinalização), uma afirmação em uma frase e um trecho entre aspas.
2. O trecho é copiado do comunicado, sem cortes no meio; ele pode ser parte de uma frase, mas
   letras, acentos e pontuação são os do original.
3. A afirmação só resume o trecho: nada que o comunicado não diga.
4. Conferência por código: o HTML e o trecho são normalizados do mesmo jeito (tags retiradas sem
   inserir quebra, entidades desfeitas, caractere de largura zero removido, espaços juntados) e
   o trecho tem de aparecer dentro do texto. Se algum faltar, o script para.

Resultado: 17 de 17 trechos encontrados. Na primeira versão havia um 18º, a linha do IPCA da
Tabela 1 ("IPCA 5,6 4,7 3,5"). A conferência o rejeitou, porque células de tabela não formam texto
contínuo, e ele saiu. Também revimos três afirmações: "unânime" virou "os sete membros listados
votaram pela decisão" (o comunicado não usa a palavra); o acompanhamento da política fiscal saiu
de "Riscos" e foi para "Sinalização", porque o comunicado não o chama de risco, e sim de reforço à
cautela.

## C. Tabela

| Tópico | Afirmação | Trecho do comunicado |
|---|---|---|
| Decisão | O Copom manteve a Selic em 13,75% ao ano. | “O Copom decidiu manter a taxa Selic em 13,75% a.a.” |
| Decisão | O Comitê considera a decisão compatível com a convergência da inflação para o redor da meta no horizonte relevante. | “entende que essa decisão é compatível com a estratégia de convergência da inflação para o redor da meta ao longo do horizonte relevante” |
| Decisão | Os sete membros listados votaram pela decisão. | “Votaram por essa decisão os seguintes membros do Comitê: Gabriel Muricca Galípolo (presidente), Ailton de Aquino Santos, Gilneu Francisco Astolfi Vivan, Izabela Moreira Correa, Nilton José Schneider David, Paulo Picchetti, e Rodrigo Alves Teixeira.” |
| Cenário externo | O ambiente externo piorou, com conflitos no Oriente Médio pressionando o petróleo e política monetária mais restritiva nas economias avançadas. | “O ambiente externo tornou-se mais adverso em função do prolongamento dos conflitos armados no Oriente Médio, com impactos altistas sobre o preço do petróleo e derivados, e da política monetária mais restritiva nas economias avançadas.” |
| Cenário externo | Esse cenário exige cautela dos países emergentes. | “Tal cenário exige cautela por parte de países emergentes em ambiente marcado por elevação da volatilidade de preços de ativos e commodities.” |
| Atividade | A atividade econômica moderou de forma mais acentuada, sobretudo nos setores mais cíclicos. | “o conjunto dos indicadores divulgados desde a última reunião aponta para uma moderação mais acentuada da atividade econômica, principalmente em setores mais cíclicos” |
| Atividade | O mercado de trabalho segue resiliente, com sinais de desaquecimento na margem. | “O mercado de trabalho permanece resiliente, porém apresentando sinais de desaquecimento na margem.” |
| Inflação | A inflação cheia e a média dos núcleos aceleraram e estão acima do teto da meta. | “a inflação cheia e a média das medidas subjacentes aceleraram, situando-se acima do limite superior do intervalo de tolerância da meta” |
| Expectativas e projeção | As expectativas do Focus para 2026 e 2027 se afastaram mais da meta, para 5,2% e 4,8%. | “As expectativas de inflação para 2026 e 2027 apuradas pela pesquisa Focus distanciaram-se adicionalmente em relação à meta desde a última reunião, situando-se em 5,2% e 4,8%, respectivamente.” |
| Expectativas e projeção | A projeção do Copom para o 2º trimestre de 2028 subiu para 3,5%, com os choques de oferta. | “A projeção de inflação do Copom para o segundo trimestre de 2028, atual horizonte relevante de política monetária, elevou-se para 3,5% no cenário de referência (Tabela 1), com a incorporação dos choques de oferta materializados desde a última reunião.” |
| Riscos | Os riscos para a inflação estão acima do usual, com assimetria para cima. | “Os riscos para a inflação, tanto de alta quanto de baixa, permanecem mais elevados que o usual, com assimetria altista.” |
| Riscos | O primeiro risco de alta é a desancoragem prolongada das expectativas. | “(i) uma desancoragem das expectativas de inflação por período mais prolongado” |
| Riscos | Outro risco de alta é a inflação de serviços mais resiliente, com hiato do produto positivo. | “(ii) uma maior resiliência na inflação de serviços do que a projetada em função de um hiato do produto positivo” |
| Riscos | O primeiro risco de baixa é uma desaceleração doméstica mais forte que a projetada. | “(i) uma eventual desaceleração da atividade econômica doméstica mais acentuada do que a projetada” |
| Sinalização | O Comitê acompanha os efeitos da política fiscal doméstica sobre a política monetária e os ativos, o que reforça a cautela. | “O Comitê segue acompanhando como os desenvolvimentos da política fiscal doméstica impactam a política monetária e os ativos financeiros, reforçando a postura de cautela em cenário de maior incerteza.” |
| Sinalização | O Comitê descreve a Selic como substancialmente contracionista e o cenário como desafiador, pedindo serenidade e cautela. | “O contexto atual, caracterizado por taxa Selic substancialmente contracionista, aumento significativo das incertezas em torno do cenário base, expectativas de inflação mais elevadas, e desaceleração da atividade econômica doméstica mais acentuada, apresenta um cenário desafiador para a política monetária, demandando serenidade e cautela na sua condução.” |
| Sinalização | O Comitê vai acompanhar o cenário para manter a restrição adequada até a convergência da inflação à meta. | “O Comitê seguirá acompanhando a evolução do cenário, para manter a restrição adequada de forma a assegurar a convergência da inflação à meta.” |

Conferência: 17 de 17 trechos encontrados literalmente no texto baixado (tags HTML e espaços normalizados).

### Resposta

O Copom manteve a Selic em 13,75% a.a. na 282ª reunião (3 e 4/11/2026). O comunicado descreve a
Selic como "substancialmente contracionista" e diz que o Comitê seguirá acompanhando o cenário
"para manter a restrição adequada". O texto não indica a direção nem o ritmo das próximas
decisões.

---

# Parte 4: o que mudou entre os dois últimos comunicados

Pergunta: o Copom mudou a sinalização entre as duas últimas reuniões? Dados consultados em
27/11/2026. Tools em `pm_tools.py` (`paragrafos`, `comparar_comunicados`); tabela em
`comparar_comunicados.py`. Textos salvos em `dados/comunicado-281.html` e `dados/comunicado-282.html`.

## A. Rota

`https://www.bcb.gov.br/api/servico/sitebcb/copom/comunicados_detalhes?nro_reuniao={N}`, campo
`textoComunicado`, para N = 282 (4/11/2026, última, da rota `comunicados?quantidade=1`) e
N = 281 (16/9/2026).

## B. Método de pareamento

1. **Parágrafos:** o HTML é dividido em `</p>`, `<br>`, `</tr>` e `</h*>` e cada pedaço é
   normalizado como na Parte 3. A Tabela 1 (do título "Tabela 1" até a nota "No cenário de
   referência") fica fora, porque suas células não formam texto. Resultado: 10 parágrafos no comunicado 281 e 9 no 282.
2. **Semelhança:** razão do `difflib.SequenceMatcher` sobre a lista de palavras dos dois
   parágrafos (2 × palavras em comum na maior sequência casada ÷ total de palavras), de 0 a 1.
3. **Pareamento:** cada parágrafo novo é ligado ao parágrafo anterior de maior semelhança. Abaixo
   de **0,4**, o parágrafo novo conta como "entrou". Parágrafo anterior que nenhum novo escolheu
   conta como "saiu".
4. **Trechos que mudaram:** diferença palavra a palavra dentro de cada par (`get_opcodes`).
   Mudanças separadas por até 8 palavras iguais formam um só trecho, mostrado com 4 palavras
   inalteradas de cada lado.
5. **Conferência:** cada trecho anterior é procurado no comunicado 281 e cada trecho novo no 282
   (`conferir_citacoes`). Resultado: 13 de 13 e 12 de 12 encontrados.

Pares obtidos (novo ← anterior, semelhança): 1←1 (0,72), 2←2 (0,74), 3←3 (0,59), 4←4 (0,99),
5←5 (1,00, igual), 6←7 (0,94), 7←8 (0,55), 8←9 (1,00, igual), 9←10 (0,97). O parágrafo 6 do
comunicado 281 (ciclo de calibração) não foi escolhido: saiu. Nenhum parágrafo entrou.

## C. Tabela

| Tema | Redação anterior (281ª) | Redação nova (282ª) |
|---|---|---|
| Cenário externo | “O ambiente externo permanece incerto em função da indefinição acerca dos conflitos armados no Oriente Médio e da incerteza sobre a política monetária em algumas economias avançadas. Tal cenário” | “O ambiente externo tornou-se mais adverso em função do prolongamento dos conflitos armados no Oriente Médio, com impactos altistas sobre o preço do petróleo e derivados, e da política monetária mais restritiva nas economias avançadas. Tal cenário” |
| Atividade e inflação corrente | “desde a última reunião mostra uma moderação gradual da atividade econômica, principalmente em setores mais cíclicos, embora ainda em patamar resiliente, e mercado de trabalho aquecido. Nas divulgações mais recentes,” | “desde a última reunião aponta para uma moderação mais acentuada da atividade econômica, principalmente em setores mais cíclicos. O mercado de trabalho permanece resiliente, porém apresentando sinais de desaquecimento na margem. Nas divulgações mais recentes,” |
| Atividade e inflação corrente | “média das medidas subjacentes desaceleraram, situando-se abaixo do limite superior do intervalo de tolerância, porém ainda acima da meta.” | “média das medidas subjacentes aceleraram, situando-se acima do limite superior do intervalo de tolerância da meta.” |
| Expectativas e projeção | “apuradas pela pesquisa Focus permanecem em valores acima da meta, situando-se em 4,9% e 4,3%, respectivamente. A projeção de” | “apuradas pela pesquisa Focus distanciaram-se adicionalmente em relação à meta desde a última reunião, situando-se em 5,2% e 4,8%, respectivamente. A projeção de” |
| Expectativas e projeção | “do Copom para o primeiro trimestre de 2028, atual” | “do Copom para o segundo trimestre de 2028, atual” |
| Expectativas e projeção | “relevante de política monetária, situa-se em 3,2% no cenário de referência (Tabela 1).” | “relevante de política monetária, elevou-se para 3,5% no cenário de referência (Tabela 1), com a incorporação dos choques de oferta materializados desde a última reunião. O Copom relembra que essa projeção utiliza a trajetória da Selic extraída da Focus.” |
| Riscos | “um hiato do produto mais positivo; (iii) uma conjunção” | “um hiato do produto positivo; (iii) uma conjunção” |
| Riscos | “do petróleo, e de um cenário de maior” | “do petróleo, e de condições financeiras mais restritivas, em um cenário de maior” |
| Decisão | “O Copom decidiu reduzir a taxa básica de juros para 13,75% a.a., e entende” | “O Copom decidiu manter a taxa Selic em 13,75% a.a., e entende” |
| Avaliação do cenário e sinalização | “O cenário atual, caracterizado por significativo aumento da incerteza, desancoragem das expectativas e riscos elevados em torno do cenário base, demanda serenidade e cautela na condução da política monetária. O Comitê seguirá acompanhando a evolução do cenário de forma a manter a restrição adequada para assegurar a convergência da” | “O contexto atual, caracterizado por taxa Selic substancialmente contracionista, aumento significativo das incertezas em torno do cenário base, expectativas de inflação mais elevadas, e desaceleração da atividade econômica doméstica mais acentuada, apresenta um cenário desafiador para a política monetária, demandando serenidade e cautela na sua condução. O Comitê seguirá acompanhando a evolução do cenário, para manter a restrição adequada de forma a assegurar a convergência da” |
| Premissas da projeção | “de câmbio parte de R$5,15/US$, evoluindo segundo a paridade” | “de câmbio parte de R$5,20/US$, evoluindo segundo a paridade” |
| Premissas da projeção | “hipótese de bandeira tarifária “amarela" em dezembro de 2026” | “hipótese de bandeira tarifária “verde" em dezembro de 2026” |
| Ciclo de calibração (parágrafo saiu) | “Em decorrência da dinâmica dos riscos associados à evolução dos preços, o Comitê reafirma que a magnitude total do ciclo de calibração será estabelecida à luz de novas informações visando assegurar a convergência da inflação à meta.” | (saiu) |

Parágrafos sem mudança: Política fiscal, Votação. A Tabela 1 (projeções) fica fora do pareamento: suas células não formam texto.
Conferência: 13 trechos anteriores e 12 novos encontrados literalmente nos comunicados de origem.

**Mudança de sinalização.** O Copom retirou o parágrafo que dizia que “Em decorrência da dinâmica dos riscos associados à evolução dos preços, o Comitê reafirma que a magnitude total do ciclo de calibração será estabelecida à luz de novas informações visando assegurar a convergência da inflação à meta.”, e passou de “O Copom decidiu reduzir a taxa básica de juros para 13,75% a.a.” para “O Copom decidiu manter a taxa Selic em 13,75% a.a.”

---

# Parte 5: tom das atas do Copom

Pergunta: o tom das atas mudou antes da última mudança da Selic? Dados consultados em 27/11/2026.
Tool `ata` em `pm_tools.py`; classificação e conferência em `tom_atas.py` (saída `tom_atas.json`);
gráfico em `grafico_tom_atas.py`. Parágrafos baixados em `dados/atas-275-282.txt` e `.json`.

## A. Rota

`https://www.bcb.gov.br/api/servico/sitebcb/copom/atas_detalhes?nro_reuniao={N}`, campo
`textoAta` (HTML). Cada parágrafo está em `<p class="paragrafo">N. texto</p>`, dentro das seções
`<h3>` A (conjuntura), B (cenários e riscos), C (condução da política) e D (decisão). Atas
usadas: 275 (10/12/2025) a 282 (4/11/2026), oito reuniões, 157 parágrafos; sem os 8 da votação,
149 classificados. A Selic decidida é lida no parágrafo "O Copom decidiu ... X% a.a." de cada ata.

## B. Critério (classificação feita pelo agente, Claude)

| Rótulo | Quando |
|---|---|
| +1 preocupado | inflação ou expectativas subindo, riscos com assimetria altista ou pedido de mais restrição |
| −1 tranquilo | inflação ou expectativas caindo, atividade desacelerando ou sinal de corte |
| 0 neutro | nenhum desses sinais |
| 0 misto | sinais dos dois lados no mesmo parágrafo; as citações dos dois lados ficam registradas |

Regras adicionais, decididas pelo agente:

- O parágrafo da votação fica fora, como pedido. Os parágrafos da decisão ("O Copom decidiu...")
  contam como neutros: relatam a decisão, não o tom.
- Frases que se repetem de ata em ata recebem o mesmo rótulo sempre que aparecem. Por exemplo,
  "exige-se uma restrição monetária maior e por mais tempo do que outrora seria apropriado" conta
  como pedido de mais restrição (+1), e "com assimetria altista" como risco altista (+1).
- Ameaça condicional de alta ("não hesitará em retomar o ciclo de alta") conta como preocupação.
  "Mantenha caráter restritivo" não é pedido de *mais* restrição.
- Atividade acelerando, mercado de trabalho apertado e política fiscal não estão no critério e,
  sozinhos, não mudam o rótulo.
- **Saldo** de cada ata: soma dos rótulos (preocupados − tranquilos).

**Conferência:** cada citação é procurada, depois de normalizada, no próprio parágrafo. O script
para se alguma faltar, se um +1 não tiver citação de preocupação ou um −1 não tiver citação de
tranquilidade. Resultado: todas as citações foram encontradas.

## C. Resultados

| Ata | Data | Decisão | Selic (% a.a.) | Preocupados | Tranquilos | Mistos | Saldo |
|---|---|---|---:|---:|---:|---:|---:|
| 275 | 10/12/2025 | manter | 15,00 | 1 | 6 | 3 | −5 |
| 276 | 28/1/2026 | manter | 15,00 | 0 | 9 | 1 | −9 |
| 277 | 18/3/2026 | reduzir | 14,75 | 1 | 5 | 0 | −4 |
| 278 | 29/4/2026 | reduzir | 14,50 | 4 | 3 | 0 | +1 |
| 279 | 17/6/2026 | reduzir | 14,25 | 7 | 2 | 0 | +5 |
| 280 | 5/8/2026 | reduzir | 14,00 | 3 | 4 | 2 | −1 |
| 281 | 16/9/2026 | reduzir | 13,75 | 3 | 4 | 3 | −1 |
| 282 | 4/11/2026 | manter | 13,75 | 5 | 2 | 5 | +3 |

### Resposta

A última mudança da Selic foi o corte para 13,75% na 281ª reunião. Antes dela, o tom não
endureceu: o saldo caiu de +5 (279ª) para −1 (280ª) e ficou em −1 na 281ª, com inflação ao
consumidor desacelerando e atividade e emprego perdendo ritmo. Ele mudou depois, na 282ª, que
interrompeu os cortes: o saldo foi a +3, com "aceleração da inflação ao consumidor" e
expectativas que "elevaram-se". No início do ciclo, o padrão foi o mesmo: a ata mais tranquila
(276ª, −9) foi a que sinalizou o primeiro corte, feito na 277ª. Em 278ª e 279ª, o Copom seguiu
cortando com o tom já preocupado, por choques de oferta, que a ata 279 diz não querer
combater integralmente. A classificação é do agente, com o critério acima; outro leitor poderia
rotular de outro jeito alguns parágrafos mistos.

---

# Parte 6: índice de tom por dicionário (determinístico)

Pergunta: como medir o tom das atas sem depender do julgamento de quem lê? Dados consultados em
27/11/2026. Tools em `minutes_tools.py` (`lista_minutes`, `baixar_pdf`, `paragrafos_minutes`);
dicionário e índice em `dicionario_tom.py` (saída `tom_dicionario.json`); gráfico em
`grafico_tom_dicionario.py`. PDFs em `dados/minutes/`.

## A. Idioma e rota

Os dicionários de referência para bancos centrais (Apel e Grimaldi; Apel, Blix Grimaldi e Hull;
Loughran e McDonald) foram escritos em inglês. Traduzi-los para o português das atas abriria uma
nova fonte de arbítrio. Por isso o dicionário é aplicado às atas **em inglês** que o BCB publica:

- Lista: `https://www.bcb.gov.br/api/servico/sitebcb/copomminutes/ultimas?quantidade=2000&filtro=`
  (campo `conteudo`: `Titulo`, `DataReferencia`, `Url` do PDF). 242 atas, da 42ª (2000) à 282ª.
- Texto: o PDF de cada ata, extraído com o pymupdf (o mesmo arquivo dá sempre o mesmo texto).
  Cabeçalhos e rodapés de página saem; os parágrafos são cortados em "N. " no início de linha.
- A numeração dos parágrafos em inglês é a mesma da versão em português nas oito atas (19, 19,
  18, 18, 25, 19, 20 e 19), o que permite comparar com a classificação manual (Parte 5).

## B. Dicionário (versão v3, fixa no código)

As listas são nossas, no espírito de Apel, Blix Grimaldi e Hull: não são as listas do artigo.

| Grupo | Sinal | Termos |
|---|---:|---|
| preços | +1 | inflation, inflationary, price(s), cost(s), wage(s), expectations, ipca |
| atividade | +1 | activity, growth, demand, economy, gdp, consumption, credit, employment, labor |
| desemprego | −1 | unemployment |
| riscos | +1 | risk(s), asymmetry |
| juros | +1 | rate(s), selic, restriction (só com ações: hike, raise, increase, tight, cut, reduce, lower, ease) |

Modificadores, por radical: **hawkish** increas, rise, rising, rose, risen, higher, high, elevat,
accelerat, upward, upside, pressur, persist, strong, robust, resilien, tight, heat, overheat,
de-anchor, deanchor, unanchor, deteriorat, above, hike, rais; **dovish** decreas, declin, fall,
fell, lower, low, decelerat, downward, downside, moderat, eas, slow, weak, reduc, cool, benign,
disinflat, below, soft, contain, cut, flexibiliz.

Regras:

1. Frases separadas por ". ", "; " e ": ". O modificador conta para o termo mais próximo a até 4
   palavras, na mesma frase; cada modificador conta uma vez.
2. Sinal do par = sinal do grupo × sinal do modificador. "not", "no", "nor" ou "without" até 3
   palavras antes do modificador invertem o sinal.
3. Expressões excluídas: interest rate path, exchange rate, upside and (to the) downside,
   unemployment rate remains at historically low, middle east, cost(s) of disinflation, earmarked
   credit.
4. Frases fora do cálculo: enumerações de riscos hipotéticos ("among/regarding the upside/downside
   risks", itens "(i)" a "(v)", com ou sem "and"); notas de rodapé do PDF; frases conceituais fixas
   (cost of disinflation, neutral interest rate, risk premium). A frase "with an upward
   asymmetry" continua: é avaliação do Comitê, não hipótese.
5. Fora da conta, como na leitura manual: o parágrafo da votação e o da decisão ("Copom decided").
6. Parágrafo: H pares hawkish, D dovish, rótulo = sinal de H − D. Ata: índice = (H − D)/(H + D),
   de −1 a +1, e saldo = soma dos rótulos.
7. **Só texto novo:** a mesma conta, só com as frases que não aparecem, idênticas, na ata anterior
   (para a 275ª, a 274ª).

Histórico das versões: v1 (listas iniciais); v2 corrigiu "east" casando com o radical "eas", "cost
of disinflation" contado como preço, crédito direcionado e retirou as enumerações de riscos; v3
pegou itens "and (iv)", notas de rodapé, frases conceituais e o parágrafo da decisão. As correções
foram feitas por motivo próprio, não para aproximar o índice da leitura manual.

**Reprodutibilidade:** três execuções seguidas deram a mesma saída (mesmo hash MD5).

## C. Resultados

| Ata | Texto inteiro: H | D | Índice | Só texto novo: H | D | Índice | Manual (P−T)/(P+T) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 275 | 19 | 9 | 0,36 | 16 | 9 | 0,28 | −0,71 |
| 276 | 12 | 8 | 0,20 | 6 | 6 | 0,00 | −1,00 |
| 277 | 9 | 7 | 0,12 | 6 | 6 | 0,00 | −0,67 |
| 278 | 10 | 9 | 0,05 | 5 | 4 | 0,11 | 0,14 |
| 279 | 14 | 7 | 0,33 | 8 | 3 | 0,45 | 0,56 |
| 280 | 13 | 9 | 0,18 | 10 | 9 | 0,05 | −0,14 |
| 281 | 13 | 9 | 0,18 | 5 | 7 | −0,17 | −0,14 |
| 282 | 18 | 10 | 0,29 | 12 | 7 | 0,26 | 0,43 |

Comparação por parágrafo (149 parágrafos, rótulos −1, 0, +1): concordância de 72% e kappa de
Cohen de 0,51.

| | dicionário −1 | dicionário 0 | dicionário +1 |
|---|---:|---:|---:|
| manual −1 | 17 | 9 | 9 |
| manual 0 | 6 | 71 | 13 |
| manual +1 | 0 | 5 | 19 |

### Leitura

O índice do texto inteiro é positivo em todas as atas: frases de nível ("inflation remained above
the target", "deanchored expectations") contam como preocupação em toda reunião. O índice só com o
texto novo tira esse nível fixo e acompanha a leitura manual de abril em diante: pico em junho
(0,45), tom tranquilo em setembro, antes do último corte (−0,17), e volta da preocupação na pausa
de novembro (0,26). A divergência que sobra está em dez/2025 a mar/2026: a leitura manual exigia
direção ("subindo", "caindo") e o dicionário conta também o nível. As 9 vezes em que a leitura
manual disse −1 e o dicionário +1 estão todas nessas atas: 4 na 275ª, 3 na 276ª e 2 na 277ª.
