# Agente: Setor externo

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

Transações correntes, comércio por produto, financiamento e poupança, IDP, reservas e câmbio.

## Fontes

Banco Central, SGS (balanço de pagamentos, BPM6); UN Comtrade.

## Tools do bloco

- `externo_tools.py`: Tools do setor externo: transações correntes e componentes (balanço de pagamentos, BPM6).
  - `coletar_bp`: Transações correntes e os quatro componentes, por mês, em US$ milhões.
  - `acumulado_12m`: Transações correntes e componentes acumulados em 12 meses, em US$ bilhões, com a soma dos
  - `saldo_pib`: Saldo em transações correntes em 12 meses, % do PIB (23079): [{mes, saldo_pib, fonte}].
  - `comparar_ano`: Saldo e componentes em 12 meses no último mês (ou `mes`) e no mesmo mês do ano anterior,
  - `ultimo_mes_comtrade`: Mês mais recente com dado nos dois fluxos (AAAAMM), procurando a partir do mês corrente.
  - `conferir_comtrade`: Para cada mês e fluxo: número de capítulos, soma dos capítulos, TOTAL publicado e
  - `comercio_capitulos`: Valor de cada capítulo do SH somado nos `meses` meses até `fim`, em US$, com a participação
  - `financiamento_12m`: Balanço de pagamentos em 12 meses, em US$ bilhões: déficit, entradas, saídas e financiamento.
  - `poupanca_investimento`: Poupança bruta e formação bruta de capital, soma de quatro trimestres em % do PIB de quatro
  - `pib_dolares`: PIB de 12 meses em US$ bilhões: 24419 ÷ 23079 (transações correntes em US$ e em % do PIB).
  - `investimento_direto`: IDP, suas partes, IDP menos investimento direto no exterior e déficit, em 12 meses.
  - `reservas_cambio`: Reservas (último dia útil do mês), dólar (média dos dias úteis) e reservas em meses de

## Gráficos e tabelas

- `grafico_financiamento.py`: Gráficos: quem financia o déficit em transações correntes (barras das entradas, das saídas e do
- `grafico_idp.py`: Gráficos: IDP, IDP menos investimento direto no exterior e déficit em transações correntes (% do
- `grafico_produtos.py`: Gráficos: os dez maiores capítulos do SH nas exportações e nas importações do Brasil em 12 meses,
- `grafico_reservas.py`: Gráficos: reservas internacionais, reservas em meses de importação e dólar médio mensal desde
- `grafico_transacoes.py`: Gráficos: transações correntes em 12 meses.

## Relatórios

- `relatorio_externo.py`: grava em `saida/setor-externo/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-fontes-externo.md`

## Saídas

Tudo o que os scripts geram vai para `saida/setor-externo/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- Nenhum outro bloco.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
