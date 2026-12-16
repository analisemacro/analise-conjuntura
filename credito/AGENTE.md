# Agente: Crédito

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

Saldo, concessões, juros, spread, inadimplência e endividamento das famílias.

## Fontes

Banco Central, SGS; IBGE, SIDRA (IPCA para deflacionar).

## Tools do bloco

- `credito_tools.py`: Tools para coletar e analisar o mercado de crédito do Brasil (SGS do Banco Central).
  - `mes_referencia`: Último mês com dado em todas as séries pedidas (e no IPCA, se ipca=True).
  - `coletar_sgs`: Busca no SGS do Banco Central as séries de crédito do Anexo A, pelo nome.
  - `coletar_ipca`: Busca o número-índice do IPCA no SIDRA (tabela 1737, variável 2266, dez/1993 = 100).
  - `estoque_e_fluxo`: Saldo (estoque) e concessões (fluxo) do mês de referência.
  - `concessoes_credito`: Concessões nominais, reais e reais com ajuste sazonal, e a soma real de 12 meses.
  - `concessoes_segmentos`: Concessões reais com ajuste sazonal de PF, PJ, recursos livres e direcionados.
  - `saldo_credito`: O saldo em % do PIB e a variação nominal do saldo em 12 meses, total, PF e PJ.
  - `bancos_publicos_privados`: A participação dos bancos públicos e privados na soma dos dois saldos, em %.
  - `juros_spread_selic`: A taxa média de juros total, o spread e a Selic, até o último mês comum às três.
  - `juros_pf_pj`: A taxa média de juros das operações com pessoas físicas e jurídicas, em % ao ano.
  - `inadimplencia_credito`: A inadimplência total, de PF e de PJ: parcela do saldo com atraso acima de 90 dias.
  - `modalidades_pf`: Juros e inadimplência do rotativo do cartão, do consignado e de veículos (PF, livres).
  - `familias_credito`: O endividamento e o comprometimento da renda das famílias com o sistema financeiro.

## Relatórios

- `relatorio_credito.py`: grava em `saida/credito/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-analises-credito.md`
- `anexos/anexo-fontes-credito.md`

## Saídas

Tudo o que os scripts geram vai para `saida/credito/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- Nenhum outro bloco.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
