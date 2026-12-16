# Bloco: Conjuntura

Junta os relatórios dos especialistas num relatório de conjuntura do mês. Não coleta dados: lê o `dados.json` que cada especialista grava em `saida/<bloco>/relatorio/`.

## Como é chamado

Pelo comando `/relatorio-do-mes` (`.claude/skills/relatorio-do-mes/SKILL.md`), que roda os especialistas `inflacao` e `mercado-de-trabalho` ao mesmo tempo, escreve a abertura e chama `juntar.py`.

## Tools do bloco

- `juntar.py`: `--secoes` imprime o resumo e as leituras de cada seção; sem argumento, confere os números de `saida/conjuntura/abertura.md` contra as seções e renderiza o relatório.

## Entrega

`saida/conjuntura/relatorio-conjuntura-AAAAMM.{html,pdf}`, com AAAAMM o mês mais recente entre as seções: a abertura, a seção de inflação e a de mercado de trabalho (PNAD e CAGED), a nota metodológica e as fontes.

## Dependências

- Os relatórios de `inflacao/` e `mercado-de-trabalho/` já gerados.
- O modelo e os assets da skill `relatorio-conjuntura`.

## Regras

- A abertura cita só números que estão nas seções; `juntar.py` confere.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
