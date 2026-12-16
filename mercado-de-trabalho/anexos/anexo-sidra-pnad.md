# Anexo A · As fontes da PNAD Contínua: tabelas, variáveis, classificações e regras

Fonte: catálogo do IBGE (`https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/metadados`),
conferido em novembro de 2026. Use só estes códigos. Se precisar de outro, consulte o
endereço de metadados da tabela em vez de supor.

## Endereço da API

```
https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]&classificacao={classificacao}[{categoria}]
```

- As tabelas desta aula são mensais, de **trimestre móvel**. O período é o último mês do
  trimestre: "202609" é o trimestre de julho a setembro de 2026.
- `inicio` e `fim` no formato AAAAMM. Para trazer até o último divulgado, use `fim` = 209912.
- Todas começam em 201203 (janeiro a março de 2012), exceto a informalidade, que começa em
  201512.
- O parâmetro `classificacao` só entra nas tabelas que têm classificação (6318, 6438, 6320 e 6389).
- `N1[all]` = Brasil. Estados e regiões estão nas tabelas trimestrais, fora desta aula.
- Valores ausentes chegam como "...", "..", "-" ou "X" e devem ser descartados.
- A API às vezes demora: a coleta tenta de novo até três vezes antes de desistir.

## Os indicadores

| Nome | Tabela | Variável | Classificação e categoria | Unidade |
|---|---|---|---|---|
| populacao | 6022 | 606 | | mil pessoas |
| pia (14 anos ou mais) | 6318 | 1641 | 629, 32385 | mil pessoas |
| forca_trabalho | 6318 | 1641 | 629, 32386 | mil pessoas |
| ocupados | 6318 | 1641 | 629, 32387 | mil pessoas |
| desocupados | 6318 | 1641 | 629, 32446 | mil pessoas |
| fora_forca | 6318 | 1641 | 629, 32447 | mil pessoas |
| forca_potencial | 6438 | 1641 | 604, 31752 | mil pessoas |
| desalentados | 6438 | 1641 | 604, 46254 | mil pessoas |
| subocupados | 6438 | 1641 | 604, 31751 | mil pessoas |
| com_carteira | 6320 | 4090 | 11913, 31722 | mil pessoas |
| sem_carteira | 6320 | 4090 | 11913, 31723 | mil pessoas |
| conta_propria | 6320 | 4090 | 11913, 96171 | mil pessoas |
| desocupacao | 6381 | 4099 | | % |
| participacao | 5944 | 4096 | | % |
| nivel_ocupacao | 6379 | 4097 | | % |
| informalidade | 8513 | 12466 | | % |
| subocupacao | 6785 | 9819 | | % |
| desalento | 6807 | 9869 | | % |
| desocupacao_subocupacao | 6439 | 4114 | | % |
| desocupacao_potencial | 6440 | 4116 | | % |
| subutilizacao | 6441 | 4118 | | % |
| rendimento_habitual | 6390 | 5933 | | R$, real |
| rendimento_habitual_nominal | 6390 | 5929 | | R$, nominal |
| rendimento_efetivo | 6387 | 5935 | | R$, real |
| massa_habitual | 6392 | 6293 | | R$ milhões, real |
| massa_habitual_nominal | 6392 | 6288 | | R$ milhões, nominal |
| rendimento_com_carteira | 6389 | 5932 | 11913, 31722 | R$, real |
| rendimento_sem_carteira | 6389 | 5932 | 11913, 31723 | R$, real |
| rendimento_conta_propria | 6389 | 5932 | 11913, 96171 | R$, real |

As tabelas também trazem coeficientes de variação e variações já calculadas. As tools usam
só os valores dos indicadores acima.

## As definições

- **Ocupado:** trabalhou pelo menos uma hora na semana de referência, ou estava
  temporariamente afastado.
- **Desocupado:** não trabalhou, procurou trabalho nos 30 dias anteriores e estava disponível.
- **Força de trabalho:** ocupados mais desocupados. **Fora da força:** os demais de 14 anos ou mais.
- **Força de trabalho potencial:** fora da força, mas procurou e não estava disponível, ou
  estava disponível e não procurou. Inclui os **desalentados**.
- **Subocupado por insuficiência de horas:** ocupado com menos de 40 horas semanais, que
  gostaria de trabalhar mais e estava disponível.
- Taxa de desocupação = desocupados / força de trabalho. Taxa de participação = força de
  trabalho / 14 anos ou mais. Nível da ocupação = ocupados / 14 anos ou mais.

## Regras que evitam erro

- **Trimestre móvel e as duas comparações:** o IBGE divulga um número por mês, e cada número é a
  média dos três últimos meses (o período 202609 é julho a setembro de 2026). Duas divulgações
  seguidas têm dois meses em comum, e a diferença entre elas vem de um mês só. Por isso, cada
  trimestre móvel se compara de duas formas, as mesmas que o IBGE publica no SIDRA:
  - **contra o trimestre de três meses antes**: julho a setembro de 2026 contra abril a junho de
    2026 (período 202606), sem nenhum mês em comum. É a variação na margem da PNAD Contínua;
  - **contra o mesmo trimestre do ano anterior**: julho a setembro de 2026 contra julho a
    setembro de 2025 (período 202509). É a variação interanual, livre da sazonalidade.
  Nunca compare com o trimestre móvel do mês anterior (202608, junho a agosto). Diferenças entre
  taxas em pontos percentuais; entre níveis e rendimentos, em %.
- Diferenças entre taxas são em **pontos percentuais**; variações de níveis e de rendimentos
  são em **%**.
- Os rendimentos reais estão a preços do último mês divulgado, deflacionados pelo IPCA. A
  cada divulgação, a série inteira muda de nível: compare taxas de variação, não níveis de
  divulgações diferentes.
- Rendimento **habitual** é o que a pessoa costuma receber; **efetivo** é o que recebeu no
  mês, com décimo terceiro e bônus. O efetivo se refere ao mês anterior ao da entrevista e
  tem picos nos trimestres móveis de novembro a março.
- O IBGE não publica a desocupação com ajuste sazonal. O ajuste é feito pelo X-13ARIMA-SEATS,
  do US Census Bureau, chamado direto do Python: o executável `x13as` fica no caminho da
  variável de ambiente `X13PATH`. A especificação limita o tamanho das linhas, e por isso os
  dados entram em linhas de até dez valores. O ajuste é identificado como cálculo nosso.
- Uma queda da taxa de desocupação pode vir de gente saindo da força de trabalho. Leia a
  taxa junto com a participação e o nível da ocupação.
- O último trimestre é o último que a API devolve, nunca uma data fixa no código.
