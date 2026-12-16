# Agente: Contas públicas

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

Resultado do Tesouro (RTN), NFSP, primário por grupo, dívida e despesa com pessoal dos estados.

## Fontes

Tesouro Nacional (RTN no CKAN do Tesouro Transparente, SICONFI); Banco Central, SGS.

## Tools do bloco

- `fiscal_tools.py`: Tools para analisar as contas públicas pelo SICONFI (Tesouro Nacional).
  - `coletar_rgf`: Baixa um anexo do Relatório de Gestão Fiscal de um estado (rota /rgf do SICONFI).
  - `ultimo_quadrimestre_comum`: O último quadrimestre em que os 27 entes publicaram o anexo 1 do Executivo.
  - `pessoal_estados`: A despesa total com pessoal do Executivo dos 27 entes contra os limites da LRF.
  - `url_rtn`: O endereço do .xlsx mensal do RTN, pelo package_show do CKAN do Tesouro Transparente.
  - `coletar_rtn`: Lê linhas de uma aba do RTN (Resultado do Tesouro Nacional, série histórica mensal).
  - `pib_12m`: PIB acumulado em 12 meses, valores correntes, R$ milhões (SGS 4382): {mes: valor}.
  - `receita_despesa_pib`: Receita líquida e despesa total do Governo Central em 12 meses, em % do PIB.
  - `nfsp_pib`: Primário, juros nominais e resultado nominal do setor público consolidado, em % do PIB.
  - `primario_grupos`: O resultado primário de cada grupo do setor público, em 12 meses e % do PIB.
  - `divida_pib`: A dívida bruta do governo geral e a dívida líquida do setor público, em % do PIB.
  - `primario_estabilizador`: O primário que estabiliza a dívida líquida, s* = (r − g) / (1 + g) × d, mês a mês.

## Gráficos e tabelas

- `grafico_divida.py`: Gráficos: as duas dívidas em % do PIB e o primário efetivo contra o que estabiliza a dívida.
- `grafico_nfsp.py`: Gráfico: primário e nominal do setor público consolidado, com os juros como a área entre eles.
- `grafico_pessoal.py`: Gráfico: despesa com pessoal do Executivo dos 27 entes contra os limites da LRF.
- `grafico_primario_grupos.py`: Gráfico: resultado primário de cada grupo do setor público e o consolidado (tracejado).
- `grafico_rtn.py`: Gráfico: receita líquida e despesa total do Governo Central em 12 meses, em % do PIB.

## Relatórios

- `relatorio_fiscal.py`: grava em `saida/fiscal/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-fontes-fiscais.md`

## Saídas

Tudo o que os scripts geram vai para `saida/fiscal/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- atividade (pib_tools.coletar_pib) no primário que estabiliza a dívida.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
