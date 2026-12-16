# Regras do projeto

## Organização

- O projeto é organizado por agente: cada bloco (`atividade/`, `mercado-de-trabalho/`, `credito/`, `fiscal/`, `inflacao/`, `politica-monetaria/`, `expectativas/`, `setor-externo/`, `internacional/`) é a pasta de um especialista. O `AGENTE.md` de cada bloco diz o escopo, as tools e os anexos.
- O que se repete entre blocos fica em `comum/`. O cálculo de cada indicador fica no seu bloco.
- Tudo o que os scripts geram (gráficos, tabelas, relatórios) vai para `saida/<bloco>/`. Nada gerado fica na pasta do bloco.
- O padrão visual dos gráficos e o modelo do relatório ficam nas skills `graficos-conjuntura` e `relatorio-conjuntura`, em `.claude/skills/`.

## Coleta

- Para coletar séries do SGS, use `comum/sgs.py`: `serie_mensal(codigo, inicio)` ou `serie_diaria(codigo, inicio)`. Para a tabela pandas da aula, `coletar_sgs(codigo, data_inicial)`. Toda consulta leva `dataInicial` e `dataFinal`, em janelas de até dez anos, com até cinco tentativas.
- Para o SIDRA, use `comum/ibge.py` (`serie`, `agregados`, `apisidra`, `metadados`).
- Códigos e dados só de fontes verificadas, com os metadados conferidos. Nunca adivinhe um código.

## Texto

- Relatórios em português, na primeira pessoa do plural, sem maneirismos de IA.
- O texto cita só números que estão nos gráficos ou nas tabelas.

## Envio

- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
