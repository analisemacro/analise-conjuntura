# Agente: Economia internacional

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

PIB do G20, preços ao consumidor, inflação e mercado de trabalho dos EUA, juros dos bancos centrais e câmbio. O payroll e o desemprego dos EUA ficam aqui, não em mercado-de-trabalho.

## Fontes

OCDE (SDMX), BLS, BEA (DBnomics), BIS (SDMX), Yahoo Finance (DXY) e Banco Central, SGS.

## Tools do bloco

- `cambio_tools.py`: Câmbio: efetivo nominal do dólar e do real (BIS), DXY (Yahoo Finance, rota não oficial) e dólar em
  - `estado_sgs`: O mês mais recente da SGS 1 está completo? É incompleto se é o mês corrente.
  - `cambio`: Câmbio efetivo do dólar e do real, DXY (média mensal, base 2020 = 100) e dólar (média mensal).
  - `variacao_12m`: Variação em 12 meses de cada série no `mes` (padrão: o mais recente com as quatro séries).
- `eua_tools.py`: Tools da inflação dos Estados Unidos: CPI (BLS) e PCE (BEA, no DBnomics), cheios e núcleos.
  - `inflacao_eua`: Índice e variação em 12 meses das quatro séries, desde janeiro de `inicio`.
  - `meses_sem_calculo`: Meses em que falta dado para a variação em 12 meses, fora o primeiro ano.
  - `ultimos_eua`: Por série: último mês do índice, último mês com variação em 12 meses, valor e distância da meta.
- `internacional_tools.py`: Tools de economia internacional: PIB trimestral do G20 (OCDE, API SDMX).
  - `chave`: Chave da consulta, na ordem das 13 dimensões do dataflow (a 14ª é o tempo).
  - `coletar_pib`: Variação do PIB real por país e trimestre, com ajuste sazonal, em %.
  - `ultimos_trimestres`: Último trimestre com dado de cada país, em cada variação.
  - `trimestre_equivalente`: O trimestre mais recente com as duas variações para todos os países.
  - `comparar_paises`: As duas variações de cada país no trimestre equivalente e a distância do Brasil, em p.p.
- `juros_tools.py`: Taxas básicas dos bancos centrais (BIS, WS_CBPOL) e diferencial da Selic sobre a taxa do Fed.
  - `cobertura`: Primeira e última data com taxa de cada banco central: [{pais, nome, de, ate, dias, fonte}].
  - `taxas_mensais`: Taxa de cada banco central no último dia de cada mês com dado.
  - `diferencial`: Selic menos a taxa do Fed no último dia do mês, em p.p.: [{mes, selic, fed, diferencial, fonte}].
- `ocde_precos.py`: Tools da API SDMX da OCDE: busca de dataflows, dimensões, coleta genérica e índices de preços ao
  - `buscar_dataflows`: Dataflows cujo nome em inglês ou código contém `termo`.
  - `dimensoes`: Dimensões de um dataflow, na ordem da chave: [{posicao, dimensao, fonte}].
  - `coletar_ocde`: Consulta qualquer dataflow. chave: dimensões separadas por ".", códigos por "+", vazio = todos,
  - `precos`: Índices de preços ao consumidor mensais, sem ajuste sazonal, dos países de PAISES.
  - `precos_ultimo`: Último mês de cada país e índice, todas as combinações (mes None onde a OCDE não publica).
- `trabalho_eua.py`: Mercado de trabalho dos Estados Unidos: emprego não agrícola (payroll) e taxa de desemprego (BLS).
  - `mercado_trabalho`: Emprego, variação mensal, média de 3 meses e taxa de desemprego, desde janeiro de `inicio`.
  - `meses_sem_dado`: Meses sem valor publicado no intervalo, por série: [{serie, codigo, mes, nota, fonte}].

## Gráficos e tabelas

- `grafico_cambio.py`: Gráficos: câmbio efetivo do dólar e do real com o DXY (base 2020 = 100) e dólar em reais, médias
- `grafico_inflacao_eua.py`: Gráfico: CPI e PCE dos Estados Unidos, cheios e núcleos, em 12 meses, contra a meta de 2% do Fed.
- `grafico_juros.py`: Gráficos: taxa básica de cada banco central (BIS) e diferencial da Selic sobre a taxa do Fed, no
- `grafico_pib_g20.py`: Gráficos: variação interanual do PIB (linhas, desde 2015) e variações interanual e trimestral de
- `grafico_trabalho_eua.py`: Gráficos do mercado de trabalho dos EUA: payroll (barras) com a média de 3 meses e taxa de

## Relatórios

- `relatorio_internacional.py`: grava em `saida/internacional/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-fontes-internacional.md`

## Saídas

Tudo o que os scripts geram vai para `saida/internacional/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- Nenhum outro bloco.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
