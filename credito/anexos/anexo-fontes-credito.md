# Anexo A · As fontes do crédito: séries, códigos e regras

Todas as séries de crédito vêm do **SGS do Banco Central** (Sistema Gerenciador de Séries
Temporais). O IPCA, usado para deflacionar as concessões, vem do **SIDRA do IBGE**. Códigos
conferidos no catálogo de dados abertos do Banco Central em novembro de 2026. Use só estes
códigos. Se precisar de outro, consulte o catálogo em vez de supor, e registre aqui o nome,
o código e a unidade.

## SGS do Banco Central

```
https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json
```

- A resposta é uma lista de registros `{"data": "01/09/2026", "valor": "747130"}`. A data
  vem como dd/mm/aaaa e o valor como texto: converta o mês para AAAAMM
  (`data[6:] + data[3:5]`) e o valor para número.
- Sem `dataInicial`, a API devolve a série inteira. As séries mensais deste anexo cabem numa
  chamada.
- A API às vezes responde com erro 502 ou 503, ou com corpo vazio: a coleta tenta de novo
  até cinco vezes antes de desistir, e guarda cada série baixada para não repetir o
  download na mesma sessão.

### Concessões: fluxo do mês

| Nome | Código | Unidade | Início |
|---|---|---|---|
| concessoes_total | 20631 | R$ milhões | 201103 |
| concessoes_pj | 20632 | R$ milhões | 201103 |
| concessoes_pf | 20633 | R$ milhões | 201103 |
| concessoes_livres | 20634 | R$ milhões | 201103 |
| concessoes_direcionadas | 20685 | R$ milhões | 201103 |

### Saldo: estoque no fim do mês

| Nome | Código | Unidade | Início |
|---|---|---|---|
| saldo_total | 20539 | R$ milhões | usar desde 200801 |
| saldo_pj | 20540 | R$ milhões | 200703 |
| saldo_pf | 20541 | R$ milhões | 200703 |
| saldo_pib | 20622 | % do PIB | usar desde 200801 |
| saldo_bancos_publicos | 2007 | R$ milhões | usar desde 200801 |
| saldo_bancos_privados | 2043 | R$ milhões | usar desde 200801 |

### Juros, spread e Selic

| Nome | Código | Unidade | Início |
|---|---|---|---|
| juros_total | 20714 | % ao ano | 201103 |
| juros_pj | 20715 | % ao ano | 201103 |
| juros_pf | 20716 | % ao ano | 201103 |
| spread_total | 20783 | pontos percentuais | 201103 |
| selic | 4189 | % ao ano | Selic acumulada no mês, anualizada |

### Inadimplência

| Nome | Código | Unidade | Início |
|---|---|---|---|
| inadimplencia_total | 21082 | % do saldo | 201103 |
| inadimplencia_pj | 21083 | % do saldo | 201103 |
| inadimplencia_pf | 21084 | % do saldo | 201103 |

### Modalidades de pessoas físicas, recursos livres

| Nome | Código | Unidade | Início |
|---|---|---|---|
| juros_rotativo | 22022 | % ao ano | 201103 |
| juros_consignado | 20747 | % ao ano | usar desde 201103 |
| juros_veiculos | 20749 | % ao ano | usar desde 201103 |
| inadimplencia_rotativo | 21127 | % do saldo | 201103 |
| inadimplencia_consignado | 21119 | % do saldo | 201103 |
| inadimplencia_veiculos | 21121 | % do saldo | 201103 |

### Famílias

| Nome | Código | Unidade | Início |
|---|---|---|---|
| endividamento | 29037 | % da renda acumulada em 12 meses | 200501 |
| endividamento_sem_habitacional | 29038 | % da renda acumulada em 12 meses | 200501 |
| comprometimento_renda | 29034 | % da renda, com ajuste sazonal | 200503 |

## SIDRA do IBGE: IPCA para deflacionar

```
https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/all
```

- Tabela 1737, variável 2266: o número-índice do IPCA (dezembro de 1993 = 100).
- A primeira linha da resposta é o cabeçalho e é descartada. O mês vem em `D3C` (AAAAMM) e
  o valor em `V`.

## As definições

- **Saldo:** o valor emprestado que os tomadores devem no fim do mês. É um estoque, medido numa
  data.
- **Concessões:** o valor dos empréstimos novos contratados no mês. É um fluxo, medido num
  período.
- **Recursos livres:** taxa e prazo negociados entre o banco e o cliente.
  **Recursos direcionados:** destino e condições definidos por lei ou pelo Conselho
  Monetário Nacional, como o financiamento imobiliário, o crédito rural e o BNDES.
- **Taxa média de juros:** a taxa das operações contratadas no mês, em % ao ano.
- **Spread:** a taxa de juros menos o custo de captação do banco, em pontos percentuais.
- **Inadimplência:** a parcela do saldo com atraso acima de 90 dias, em %.
- **Endividamento das famílias:** a dívida das famílias com o sistema financeiro em % da
  renda acumulada em 12 meses. **Comprometimento da renda:** o pagamento de juros e
  amortizações em % da renda das famílias, com ajuste sazonal.

## Regras que evitam erro

- **O saldo nunca se soma no tempo.** O saldo em 12 meses é a variação entre duas datas:
  `saldo[t] / saldo[t-12] − 1`, em %. Somar 12 saldos conta o mesmo empréstimo 12 vezes.
- **As concessões em 12 meses são a soma dos 12 meses**, de `t-11` a `t`. A variação das
  concessões compara essa soma com a dos 12 meses anteriores, ou usa a série com ajuste
  sazonal. Nunca compare a concessão de um mês com a do mês anterior sem ajuste sazonal:
  o número de dias úteis e o calendário de pagamentos mudam o volume de cada mês.
- **A unidade vem do anexo.** Taxas em % ao ano e em % ao mês têm códigos diferentes para a
  mesma modalidade; os códigos deste anexo são todos ao ano. Spread é em pontos
  percentuais.
- **O mês de referência é o último mês com dado em todas as séries usadas.** As séries de
  famílias terminam um mês antes das demais, e a Selic do SGS traz o mês corrente,
  ainda incompleto. Cada análise termina no último mês comum às suas séries, e o texto
  diz qual é. Nunca fixe a data no código.
- **Concessões em reais de hoje.** Para comparar no tempo, as concessões são deflacionadas
  pelo IPCA: `real[m] = nominal[m] × IPCA[t] / IPCA[m]`, a preços do mês de referência.
- **O ajuste sazonal das concessões é nosso.** O Banco Central não publica as concessões
  dessazonalizadas. O ajuste é feito pelo X-13ARIMA-SEATS, do US Census Bureau, chamado
  direto do Python: o executável `x13as` fica no caminho da variável de ambiente
  `X13PATH`. Os dados entram em linhas de até dez valores, e a especificação usa as mesmas
  opções da aula 10. O ajuste é identificado como cálculo nosso.
- **A inadimplência é um indicador atrasado.** Ela sobe meses depois de o crédito ficar
  mais caro e a renda apertar, porque mede atrasos acima de 90 dias.
