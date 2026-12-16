# Anexo B · As análises da PNAD Contínua e como construir cada uma

As tabelas, os códigos e as regras estão no Anexo A (`anexo-sidra-pnad.md`). Em todas as
fórmulas, `t` é o último trimestre móvel divulgado.

## As análises desta aula

| Análise | Como se constrói | Indicadores |
|---|---|---|
| Estrutura do mercado de trabalho | os níveis do trimestre `t`, em mil pessoas, organizados em árvore: população, 14 anos ou mais, força de trabalho e fora dela, ocupados e desocupados, força potencial e desalentados | populacao, pia, forca_trabalho, ocupados, desocupados, fora_forca, forca_potencial, desalentados, subocupados |
| Painel do mercado de trabalho | os níveis e as taxas por trimestre móvel desde 2012, um painel por indicador, com o período de coleta por telefone (202003 a 202106) sombreado | pia, forca_trabalho, ocupados, desocupados, fora_forca, desocupacao, participacao, nivel_ocupacao |
| Desocupação com ajuste sazonal | a série original e a ajustada pelo X-13, chamado direto do Python, com as opções automáticas: transform auto, aictest de dias úteis e Páscoa, outlier, automdl e seats; a série ajustada é a tabela s11 | desocupacao |
| Medidas de subutilização | as taxas por trimestre móvel desde 2012, um painel por medida | desocupacao, subocupacao, desalento, desocupacao_subocupacao, desocupacao_potencial, subutilizacao, informalidade |
| Rendimento | rendimento médio real habitual e efetivo, massa real habitual e a variação de cada um contra `t-12`: `X[t] / X[t-12] − 1` | rendimento_habitual, rendimento_efetivo, massa_habitual |
| Rendimento por posição | o rendimento médio real habitual com carteira, sem carteira e por conta própria | rendimento_com_carteira, rendimento_sem_carteira, rendimento_conta_propria |
| Emprego por posição | os ocupados com carteira, sem carteira e por conta própria, em mil pessoas, e a variação de cada grupo contra `t-12` | com_carteira, sem_carteira, conta_propria |
| Comparação entre janelas | o valor em `t`, em `t-3` e em `t-12`, com a diferença: `X[t] − X[t-k]` em p.p. para taxas e `X[t] / X[t-k] − 1` em % para níveis | qualquer indicador |

## As análises do relatório

| Análise | Como se constrói | Indicadores |
|---|---|---|
| O trimestre em números | para cada indicador, o valor em `t` e as diferenças contra `t-3` e `t-12`, com a comparação entre janelas; taxas em p.p., níveis e rendimentos em % | ocupados, desocupados, forca_trabalho, desocupacao, participacao, nivel_ocupacao, informalidade, subutilizacao, rendimento_habitual, massa_habitual |
| Ajuste sazonal da ocupação e da massa | a série original e a ajustada pelo X-13 de cada uma, com as mesmas opções da desocupação; se o X-13 não encontra sazonalidade significativa, a ajustada sai igual à original | ocupados, massa_habitual |
