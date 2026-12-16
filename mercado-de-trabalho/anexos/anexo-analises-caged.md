# Anexo B · As análises do Novo CAGED e como construir cada uma

As fontes, os códigos e as regras estão no Anexo A (`anexo-fontes-caged.md`). Em todas as
fórmulas, `t` é o mês de referência: o último mês presente no Ipeadata e no SGS.

## As análises desta aula (dados agregados)

| Análise | Como se constrói | Fonte e séries |
|---|---|---|
| Admissões, desligamentos e saldo | por mês desde 202001, as admissões e os desligamentos do Brasil; `saldo[t] = admissoes[t] − desligamentos[t]`; e o saldo em 12 meses, a soma de `saldo[t-11]` a `saldo[t]` | Ipeadata: admissoes, desligamentos |
| Saldo com ajuste sazonal | o saldo mensal original e o ajustado pelo X-13, chamado direto do Python, com as opções automáticas: transform auto, aictest de dias úteis e Páscoa, outlier, automdl e seats; a série ajustada é a tabela s11 | Ipeadata: admissoes, desligamentos |
| Estoque de empregos formais | o estoque total por mês desde 202001 e a variação em 12 meses: `estoque[t] / estoque[t-12] − 1`, em % | SGS: total, total_sa |
| CAGED e PNAD Contínua | para cada trimestre móvel, a variação em 12 meses da média de três meses do estoque do CAGED e a variação em 12 meses dos empregados com carteira da PNAD Contínua, as duas em % | SGS: total; PNAD Contínua: com_carteira (aula 10) |
| Saldo por setor | para os cinco grandes grupamentos, o estoque, o saldo do mês (`estoque[t] − estoque[t-1]`), o saldo em 12 meses e a variação do estoque em 12 meses, em % | SGS: agropecuaria, extrativa, transformacao, eletricidade_agua, construcao, comercio, servicos |
| Saldo por estado | para cada estado, admissões menos desligamentos somados nos 12 meses até `t`, com a região de cada estado | Ipeadata: admissoes e desligamentos com `NIVNOME` = "Estados" |

## As análises do relatório

| Análise | Como se constrói | Fonte e séries |
|---|---|---|
| O mês em números | uma tabela com as admissões, os desligamentos e o saldo de `t`; o saldo em 12 meses; o saldo com ajuste sazonal; o estoque e a variação do estoque em 12 meses; e o saldo em 12 meses de cada grupamento | Ipeadata e SGS, como nas análises da aula |
| Revisão do saldo | por mês, o saldo sem ajuste, o saldo com ajuste e a revisão: `com_ajuste − sem_ajuste`; o último mês ainda não tem declarações fora do prazo, e as duas séries são iguais | Ipeadata: saldo_sem_ajuste, saldo_com_ajuste |
| Saldo em 12 meses por setor ao longo do tempo | o saldo em 12 meses de cada grupamento desde 202012, um painel ou uma linha por grupamento | SGS: as mesmas séries do saldo por setor |
