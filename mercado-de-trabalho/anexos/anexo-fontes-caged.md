# Anexo A · As fontes do Novo CAGED: séries, códigos e regras

O Novo CAGED não está no SIDRA. As séries agregadas vêm de duas APIs: o **Ipeadata**
(admissões, desligamentos e saldo) e o **SGS do Banco Central** (estoque de empregos
formais). Os microdados ficam fora das tools e estão no Anexo C
(`anexo-microdados-caged.md`). Códigos conferidos nas duas APIs em novembro de 2026. Use só estes códigos. Se
precisar de outro, consulte a fonte em vez de supor.

## Ipeadata: admissões, desligamentos e saldo

```
http://www.ipeadata.gov.br/api/odata4/ValoresSerie(SERCODIGO='{codigo}')
```

- A resposta é um JSON com a lista `value`. Cada registro tem `SERCODIGO`, `VALDATA`,
  `VALVALOR`, `NIVNOME` (nível territorial) e `TERCODIGO` (código do território).
- `VALDATA` vem no formato `2026-08-01T00:00:00-03:00`. O mês AAAAMM sai dos sete primeiros
  caracteres: `VALDATA[:4] + VALDATA[5:7]`.
- A API **não aplica filtros** (`$filter` não funciona). A série inteira vem de uma vez,
  com todos os níveis territoriais juntos (cerca de 450 mil registros nas séries de
  admissões e desligamentos), e o filtro de nível e de período é feito depois de baixar.
  Guarde a série baixada para não repetir o download na mesma sessão.
- As séries começam em 202001.

| Nome | Código | Níveis disponíveis (`NIVNOME`) | Unidade |
|---|---|---|---|
| admissoes | `ADMISNC` | Brasil, Regiões, Estados, Área metropolitana, Municípios | vínculos |
| desligamentos | `DESLIGNC` | Brasil, Regiões, Estados, Área metropolitana, Municípios | vínculos |
| saldo_sem_ajuste | `CAGED12_SALDON12` | só Brasil, com `NIVNOME` e `TERCODIGO` vazios | vínculos |
| saldo_com_ajuste | `CAGED12_SALDONAJU12` | só Brasil, com `NIVNOME` e `TERCODIGO` vazios | vínculos |

- Nas séries de saldo, `NIVNOME` vem vazio: trate o vazio como "Brasil".
- O saldo por estado não existe pronto: calcule admissões menos desligamentos com
  `NIVNOME` = "Estados". `TERCODIGO` é o código do IBGE do estado (35 = SP); o primeiro
  dígito é a região (1 Norte, 2 Nordeste, 3 Sudeste, 4 Sul, 5 Centro-Oeste).

## SGS do Banco Central: estoque de empregos formais

```
https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial=01/01/2020
```

- A resposta é uma lista de registros `{"data": "01/08/2026", "valor": "48238272.00"}`.
  A data vem como dd/mm/aaaa e o valor como texto: converta o mês para AAAAMM
  (`data[6:] + data[3:5]`) e o valor para número.
- O estoque é o número de vínculos com carteira no fim do mês.

| Nome | Código | O que traz |
|---|---|---|
| total | 28763 | estoque total do Brasil |
| total_sa | 28784 | estoque total com ajuste sazonal |
| agropecuaria | 28764 | agropecuária |
| extrativa | 28765 | indústrias extrativas |
| transformacao | 28766 | indústrias de transformação |
| eletricidade_agua | 28767 | eletricidade, gás, água, esgoto e resíduos |
| construcao | 28770 | construção |
| comercio | 28771 | comércio |
| servicos | 28772 | serviços |

Os cinco grandes grupamentos somam estes códigos: **agropecuária** (28764), **indústria**
(28765 + 28766 + 28767), **construção** (28770), **comércio** (28771) e **serviços** (28772).

## As definições

- **Admissão:** entrada de um empregado com carteira em um vínculo, no mês.
- **Desligamento:** saída de um empregado com carteira do vínculo, no mês, por demissão,
  pedido do trabalhador, fim de contrato, aposentadoria ou morte.
- **Saldo** = admissões − desligamentos. É a variação líquida do emprego formal no mês.
- **Saldo em 12 meses:** a soma dos saldos do mês e dos 11 anteriores.
- **Estoque:** o número de vínculos com carteira ativos no fim do mês. A variação do
  estoque em 12 meses é `estoque[t] / estoque[t-12] − 1`, em %.
- **No prazo e fora do prazo:** a série sem ajuste (`CAGED12_SALDON12`) guarda o saldo como
  foi declarado no prazo. A série com ajuste (`CAGED12_SALDONAJU12`) incorpora as
  declarações entregues depois e as exclusões, atribuídas ao mês a que se referem.

## Regras que evitam erro

- **O mês de referência é o último mês presente nas duas fontes.** O Ipeadata e o SGS
  podem ter o último mês diferente. Toda análise termina no mês mais recente que as duas
  têm, e o texto diz qual é. Nunca fixe a data no código.
- **Cada medida vem de uma fonte.** Admissões, desligamentos, saldo e estados vêm do
  Ipeadata; estoque e setores vêm do SGS. A variação do estoque do SGS em um mês fica perto
  do saldo do Ipeadata, mas não é igual, porque o estoque já incorpora declarações
  posteriores. Não misture as duas fontes no mesmo cálculo.
- **O saldo tem sazonalidade forte.** Todo dezembro o saldo é negativo, com o fim dos
  contratos temporários do fim de ano. Para comparar meses, use o saldo em 12 meses ou o
  saldo com ajuste sazonal, nunca o saldo de um mês contra o do mês anterior.
- **O ajuste sazonal do saldo é nosso.** O Ministério do Trabalho não publica o saldo
  dessazonalizado. O ajuste é feito pelo X-13ARIMA-SEATS, do US Census Bureau, chamado
  direto do Python: o executável `x13as` fica no caminho da variável de ambiente
  `X13PATH`. A especificação limita o tamanho das linhas, e os dados entram em linhas de até
  dez valores. Como o saldo tem valores negativos, a opção `transform{function=auto}`
  roda sem logaritmo. O ajuste é identificado como cálculo nosso.
- **A série começa em 202001.** O Novo CAGED não se compara com o CAGED anterior a 2020.
- **O CAGED e a PNAD Contínua medem coisas diferentes.** O CAGED conta vínculos com
  carteira declarados pelos empregadores; a PNAD conta pessoas, pela entrevista. A
  comparação usa a mesma medida e a mesma janela: a variação em 12 meses da média de três
  meses do estoque do CAGED contra a variação em 12 meses dos empregados do setor privado
  com carteira da PNAD (indicador `com_carteira`, aula 10). O saldo do CAGED nunca se
  compara com a variação da ocupação total da PNAD.
- As duas APIs às vezes demoram: a coleta tenta de novo até três vezes antes de desistir.
