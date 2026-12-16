# Agente: Atividade econômica

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

PIB trimestral (Contas Nacionais), produção industrial (PIM-PF), comércio (PMC) e serviços (PMS).

## Fontes

IBGE, SIDRA (tabelas listadas nos anexos anexo-sidra-*.md).

## Tools do bloco

- `pib_tools.py`: Tools para coletar e analisar o PIB trimestral (Contas Nacionais Trimestrais, IBGE).
  - `coletar_pib`: Busca uma série das Contas Nacionais Trimestrais na API do SIDRA.
  - `taxas_pib`: Calcula as quatro taxas de crescimento do PIB em cada trimestre.
  - `taxas_componentes`: Calcula margem, interanual e acumulada em 4 trimestres de cada componente.
  - `contribuicoes_pib`: Decompõe a variação interanual do PIB nas contribuições de cada componente.
  - `taxa_investimento`: Calcula a taxa de investimento: FBCF / PIB × 100, a preços correntes (1846).
  - `carrego_pib`: Calcula o carrego estatístico do PIB para um ano, na série com ajuste (1621).
- `pimpf_tools.py`: Tools para coletar e analisar a Pesquisa Industrial Mensal - Produção Física (PIM-PF, IBGE).
  - `coletar_pimpf`: Busca o número-índice de produção física da PIM-PF na API do SIDRA.
  - `taxas_pimpf`: Calcula as quatro taxas da produção física de um setor em cada mês.
  - `taxas_categorias`: Calcula margem, interanual e acumulada em 12 meses das quatro grandes categorias.
  - `taxas_atividades`: Calcula a variação interanual e a acumulada em 12 meses das 24 atividades.
  - `contribuicoes_pimpf`: Decompõe, mês a mês, a variação interanual da indústria geral num nível de abertura.
  - `indice_pimpf`: Rebaseia o índice de produção física com ajuste sazonal (12607) dos setores.
  - `acumulado_12m`: Calcula, mês a mês, a variação acumulada em 12 meses dos setores e da indústria geral.
  - `difusao_pimpf`: Calcula a difusão da produção física: a parcela das 24 atividades que cresceram.
  - `pimpf_trimestral`: Converte o índice mensal sem ajuste (12606) de um setor em médias trimestrais.
  - `bk_e_fbcf`: Compara a produção física de bens de capital com o investimento (FBCF) do PIB.
  - `pimpf_e_pib`: Compara a transformação na PIM-PF com a indústria de transformação no PIB.
- `pmc_tools.py`: Tools para coletar e analisar a Pesquisa Mensal de Comércio (PMC, IBGE).
  - `coletar_pmc`: Busca uma série da Pesquisa Mensal de Comércio na API do SIDRA.
  - `taxas_pmc`: Calcula as quatro taxas do volume de vendas do recorte e as põe ao lado das publicadas.
  - `taxas_atividades`: Calcula margem, interanual e acumulada em 12 meses de cada atividade do recorte.
  - `contribuicoes_pmc`: Decompõe a variação interanual do volume de vendas nas contribuições das atividades.
  - `indice_pmc`: Rebaseia o índice com ajuste sazonal do total e de cada atividade num mês-base.
  - `margem_bruta_e_ajustada`: Compara a margem calculada no índice sem ajuste e no índice com ajuste sazonal.
  - `medias_moveis`: Calcula médias móveis do número-índice de volume com ajuste sazonal (7170).
- `pms_tools.py`: Tools para coletar e analisar a Pesquisa Mensal de Serviços (PMS, IBGE).
  - `coletar_pms`: Busca o número-índice da Pesquisa Mensal de Serviços na API do SIDRA.
  - `taxas_pms`: Calcula as quatro taxas do total de serviços em cada mês.
  - `taxas_atividades`: Calcula margem, interanual e acumulada em 12 meses de cada uma das cinco atividades.
  - `contribuicoes_pms`: Decompõe, mês a mês, a variação interanual do volume de serviços nas cinco atividades.
  - `indice_pms`: Rebaseia o índice de volume com ajuste sazonal do total e de cada atividade.
  - `acumulado_12m_atividades`: Calcula, mês a mês, a variação acumulada em 12 meses de cada atividade e do total.
  - `medias_moveis`: Calcula médias móveis do número-índice de volume com ajuste sazonal (7168).
  - `difusao_pms`: Calcula a difusão do volume de serviços: a parcela dos 19 segmentos que cresceram.

## Relatórios

- `relatorio_pib.py`: grava em `saida/atividade/relatorio/pib/` (HTML e PDF).
- `relatorio_pimpf.py`: grava em `saida/atividade/relatorio/pimpf/` (HTML e PDF).
- `relatorio_pmc.py`: grava em `saida/atividade/relatorio/pmc/` (HTML e PDF).
- `relatorio_pms.py`: grava em `saida/atividade/relatorio/pms/` (HTML e PDF).

## Anexos

- `anexos/anexo-analises-pib.md`
- `anexos/anexo-analises-pimpf.md`
- `anexos/anexo-analises-pmc.md`
- `anexos/anexo-analises-pms.md`
- `anexos/anexo-sidra-pib.md`
- `anexos/anexo-sidra-pimpf.md`
- `anexos/anexo-sidra-pmc.md`
- `anexos/anexo-sidra-pms.md`

## Saídas

Tudo o que os scripts geram vai para `saida/atividade/`: `graficos/`, `tabelas/` e `relatorio/`, com uma subpasta por relatório. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- Nenhum outro bloco. pimpf_tools usa coletar_pib, de pib_tools, na mesma pasta.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
