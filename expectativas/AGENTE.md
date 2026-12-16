# Agente: Expectativas de mercado

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

Focus: o que mudou em quatro semanas, revisões semanais, Selic por reunião, ancoragem e dispersão.

## Fontes

Banco Central, Olinda (Focus) e SGS (meta de inflação).

## Tools do bloco

- `expectativas_tools.py`: Tools de expectativas de mercado: estatísticas anuais do Focus no Olinda.
  - `ultima_data`: Última data de cálculo publicada com baseCalculo = 0.
  - `data_anterior`: Data de cálculo `semanas` semanas antes de `dia`; se não houver cálculo nesse dia, a última
  - `expectativas`: Estatísticas dos quatro indicadores na data de cálculo `dia`, para os anos pedidos.
  - `comparar_quatro_semanas`: Mediana de IPCA, PIB Total, Câmbio e Selic para o ano corrente e o seguinte na última data
  - `serie_diaria`: Mediana diária (baseCalculo 0) de um indicador para os anos de referência pedidos, desde
  - `serie_semanal`: Mediana semanal: para cada semana (segunda a domingo) e ano de referência, a última data de
  - `sequencia_revisoes`: Quantas semanas seguidas, até a última, a mediana do `ano` subiu ou caiu.
  - `sem_revisao_contraria`: Complemento de sequencia_revisoes: semanas seguidas, até a última, sem revisão no sentido
  - `selic_por_reuniao`: Mediana da Selic esperada para cada reunião ainda não realizada na data de cálculo `dia`.
  - `metas_por_ano`: Meta de inflação de cada ano: SGS 13521 (um valor por ano, datado de janeiro) até onde a
  - `meta_do_ano`: 
  - `ipca_longo_prazo`: IPCA esperado (mediana do Focus, baseCalculo 0) para o ano da data de cálculo + `horizonte`,
  - `ipca_longo_prazo_mensal`: Média mensal de ipca_longo_prazo: expectativa, meta e distância (média dos dias de cálculo
  - `dispersao_mensal`: Média mensal de mediana, desvio-padrão, mínimo, máximo e respondentes do Focus
  - `comparar_indicadores`: Como comparar_quatro_semanas, para qualquer dicionário {indicador: unidade} do recurso

## Gráficos e tabelas

- `grafico_ancoragem.py`: Gráfico: IPCA esperado para o ano corrente + 3 (média mensal da mediana do Focus) contra a meta
- `grafico_dispersao.py`: Gráfico: IPCA esperado para o ano seguinte (média mensal da mediana do Focus) com a faixa de
- `grafico_outros.py`: Gráfico: diferença da mediana do Focus em quatro semanas para as classificações do IPCA, o
- `grafico_revisoes.py`: Painel: mediana semanal do Focus desde jan/2024 para IPCA, PIB, câmbio e Selic, uma linha por
- `grafico_selic_reunioes.py`: Gráfico e tabela: mediana da Selic esperada por reunião do Copom na última data de cálculo e
- `tabela_expectativas.py`: Tabela: medianas do Focus para IPCA, PIB, câmbio e Selic no ano corrente e no seguinte, na

## Relatórios

- `relatorio_expectativas.py`: grava em `saida/expectativas/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-fontes-expectativas.md`

## Saídas

Tudo o que os scripts geram vai para `saida/expectativas/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- politica-monetaria (pm_tools) para as datas das reuniões do Copom.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
