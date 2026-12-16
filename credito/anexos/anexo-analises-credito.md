# Anexo B · As análises do crédito e como construir cada uma

As fontes, os códigos e as regras estão no Anexo A (`anexo-fontes-credito.md`). Em todas as
fórmulas, `t` é o mês de referência: o último mês com dado em todas as séries da análise.
Todo gráfico de linha termina com uma bolinha e o último valor da série na ponta.

## As análises desta aula

| Análise | Como se constrói | Séries |
|---|---|---|
| Estoque e fluxo no mês | o saldo de `t` e o de `t-12`, a diferença em R$ e a variação em %; as concessões de `t` e a soma das concessões de `t-11` a `t`; nunca a soma de saldos | saldo_total, concessoes_total |
| Nominal e real | para um mês antigo, a concessão nominal e a real a preços de `t`, como exemplo da correção pelo IPCA | concessoes_total; IPCA |
| Concessões de crédito | por mês desde 201103, as concessões nominais, as reais a preços de `t` (`nominal[m] × IPCA[t] / IPCA[m]`) e as reais com ajuste sazonal pelo X-13; o valor de `t` em R$ bilhões | concessoes_total; IPCA |
| Concessões por tomador e por origem | as concessões reais com ajuste sazonal de PF e de PJ num painel, e de recursos livres e direcionados em outro | concessoes_pf, concessoes_pj, concessoes_livres, concessoes_direcionadas; IPCA |
| Saldo da carteira | o saldo em % do PIB desde 200801; e a variação nominal do saldo em 12 meses, `saldo[t] / saldo[t-12] − 1`, em %, do total, de PF e de PJ | saldo_pib, saldo_total, saldo_pf, saldo_pj |
| Bancos públicos e privados | a participação de cada grupo na soma dos dois saldos: `publicos / (publicos + privados)`, em %, desde 200801 | saldo_bancos_publicos, saldo_bancos_privados |
| Juros, spread e Selic | a taxa média de juros total, o spread e a Selic no mesmo gráfico, desde 201103, até o último mês comum às três | juros_total, spread_total, selic |
| Inadimplência | a inadimplência total, de PF e de PJ, desde 201103 | inadimplencia_total, inadimplencia_pf, inadimplencia_pj |
| Modalidades de PF | os juros do rotativo, do consignado e de veículos num painel e a inadimplência das três em outro, os dois em escala logarítmica, porque o rotativo passa de 400% ao ano | juros_rotativo, juros_consignado, juros_veiculos, inadimplencia_rotativo, inadimplencia_consignado, inadimplencia_veiculos |
| Endividamento das famílias | o endividamento, o endividamento sem crédito habitacional e o comprometimento da renda, desde 200501, até o último mês das séries de famílias | endividamento, endividamento_sem_habitacional, comprometimento_renda |

## As análises do relatório

| Análise | Como se constrói | Séries |
|---|---|---|
| O mês em números | uma tabela com, cada uma com unidade e mês: as concessões de `t` e em 12 meses (soma de `t-11` a `t`); o saldo e a variação do saldo em 12 meses; o saldo em % do PIB; os juros e o spread; a inadimplência; e o endividamento das famílias, no último mês delas | as séries das análises da aula |
| Concessões em 12 meses | a soma das concessões reais nos 12 meses até cada mês e a variação dessa soma contra os 12 meses anteriores, em % | concessoes_total; IPCA |
| Juros PF e PJ | a taxa média de juros de PF e de PJ desde 201103 | juros_pf, juros_pj |
