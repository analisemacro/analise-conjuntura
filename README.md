# Análise de conjuntura

Material do curso de análise de conjuntura da Análise Macro, organizado por agente: cada bloco de assuntos é a pasta de um especialista, com as tools, os gráficos, o relatório e os anexos de fontes. O que se repete entre os blocos fica em `comum/`, e tudo o que os scripts geram vai para `saida/`.

## Estrutura

```
analise-conjuntura/
├── README.md            este mapa
├── CLAUDE.md            regras do projeto
├── .claude/skills/      graficos-conjuntura (padrão visual) e relatorio-conjuntura (Quarto)
├── comum/               coleta do SGS e do IBGE, taxas, datas, X-13, gráficos e relatório
├── atividade/           PIB, PIM-PF, PMC e PMS
├── mercado-de-trabalho/ PNAD Contínua e Novo CAGED
├── credito/             Crédito do sistema financeiro
├── fiscal/              Contas públicas
├── inflacao/            Índices de preços, meta, núcleos e difusão
├── politica-monetaria/  Selic, juro real, comunicados e atas do Copom
├── expectativas/        Focus
├── setor-externo/       Balanço de pagamentos, comércio, IDP e reservas
├── internacional/       G20, EUA, bancos centrais e câmbio
└── saida/<bloco>/       graficos/, tabelas/ e relatorio/ (gerados; podem ser apagados e refeitos)
                         blocos com mais de um relatório usam relatorio/<nome>/ (ex.: atividade/relatorio/pib/)
```

Cada bloco tem a mesma forma:

- `AGENTE.md`: escopo, fontes, tools, relatórios e dependências do especialista (esqueleto por enquanto);
- `*_tools.py`: coleta e cálculo dos indicadores do bloco;
- `grafico_*.py` e `tabela_*.py`: gráficos e tabelas no padrão da skill graficos-conjuntura;
- `relatorio_*.py`: monta o relatório com a skill relatorio-conjuntura;
- `anexos/`: códigos, tabelas e fórmulas de cada fonte;
- `dados/`: só onde há arquivo baixado que vale guardar (atas e comunicados do Copom).

## Blocos

| Bloco | Assunto | Pastas antigas | Relatórios |
|---|---|---|---|
| [atividade](atividade/AGENTE.md) | PIB, PIM-PF, PMC e PMS | analise-pib, analise-pimpf, analise-pmc, analise-pms | `relatorio_pib.py`, `relatorio_pimpf.py`, `relatorio_pmc.py`, `relatorio_pms.py` |
| [mercado-de-trabalho](mercado-de-trabalho/AGENTE.md) | PNAD Contínua e Novo CAGED | analise-pnadc, analise-caged | `relatorio_caged.py`, `relatorio_pnad.py` |
| [credito](credito/AGENTE.md) | Crédito do sistema financeiro | analise-credito | `relatorio_credito.py` |
| [fiscal](fiscal/AGENTE.md) | Contas públicas | analise-dados-fiscais | `relatorio_fiscal.py` |
| [inflacao](inflacao/AGENTE.md) | Índices de preços, meta, núcleos e difusão | analise-inflacao | `relatorio_inflacao.py` |
| [politica-monetaria](politica-monetaria/AGENTE.md) | Selic, juro real, comunicados e atas do Copom | analise-politica-monetaria | `relatorio_pm.py` |
| [expectativas](expectativas/AGENTE.md) | Focus | analise-expectativas | `relatorio_expectativas.py` |
| [setor-externo](setor-externo/AGENTE.md) | Balanço de pagamentos, comércio, IDP e reservas | analise-setor-externo | `relatorio_externo.py` |
| [internacional](internacional/AGENTE.md) | G20, EUA, bancos centrais e câmbio | analise-internacional | `relatorio_internacional.py` |

## Tools de cada bloco

As funções abaixo são as públicas; a descrição de cada uma está no `AGENTE.md` do bloco.

### atividade

- `pib_tools.py`: Tools para coletar e analisar o PIB trimestral (Contas Nacionais Trimestrais, IBGE).
  `coletar_pib`, `taxas_pib`, `taxas_componentes`, `contribuicoes_pib`, `taxa_investimento`, `carrego_pib`
- `pimpf_tools.py`: Tools para coletar e analisar a Pesquisa Industrial Mensal - Produção Física (PIM-PF, IBGE).
  `coletar_pimpf`, `taxas_pimpf`, `taxas_categorias`, `taxas_atividades`, `contribuicoes_pimpf`, `indice_pimpf`, `acumulado_12m`, `difusao_pimpf`, `pimpf_trimestral`, `bk_e_fbcf`, `pimpf_e_pib`
- `pmc_tools.py`: Tools para coletar e analisar a Pesquisa Mensal de Comércio (PMC, IBGE).
  `coletar_pmc`, `taxas_pmc`, `taxas_atividades`, `contribuicoes_pmc`, `indice_pmc`, `margem_bruta_e_ajustada`, `medias_moveis`
- `pms_tools.py`: Tools para coletar e analisar a Pesquisa Mensal de Serviços (PMS, IBGE).
  `coletar_pms`, `taxas_pms`, `taxas_atividades`, `contribuicoes_pms`, `indice_pms`, `acumulado_12m_atividades`, `medias_moveis`, `difusao_pms`

### mercado-de-trabalho

- `caged_tools.py`: Tools para coletar e analisar o Novo CAGED (dados agregados).
  `mes_referencia`, `coletar_ipea`, `coletar_sgs`, `fluxos_caged`, `revisoes_caged`, `estoque_caged`, `setores_caged`, `estados_caged`, `dessazonalizar`, `caged_e_pnad`
- `pnad_tools.py`: Tools para coletar e analisar a PNAD Contínua mensal (trimestre móvel, IBGE).
  `coletar_pnad`, `estrutura_pnad`, `taxas_pnad`, `subutilizacao_pnad`, `renda_pnad`, `renda_por_posicao`, `emprego_por_posicao`, `comparar_janelas`, `dessazonalizar`

### credito

- `credito_tools.py`: Tools para coletar e analisar o mercado de crédito do Brasil (SGS do Banco Central).
  `mes_referencia`, `coletar_sgs`, `coletar_ipca`, `estoque_e_fluxo`, `concessoes_credito`, `concessoes_segmentos`, `saldo_credito`, `bancos_publicos_privados`, `juros_spread_selic`, `juros_pf_pj`, `inadimplencia_credito`, `modalidades_pf`, `familias_credito`

### fiscal

- `fiscal_tools.py`: Tools para analisar as contas públicas pelo SICONFI (Tesouro Nacional).
  `coletar_rgf`, `ultimo_quadrimestre_comum`, `pessoal_estados`, `url_rtn`, `coletar_rtn`, `pib_12m`, `receita_despesa_pib`, `nfsp_pib`, `primario_grupos`, `divida_pib`, `primario_estabilizador`
- Gráficos e tabelas: `grafico_divida.py`, `grafico_nfsp.py`, `grafico_pessoal.py`, `grafico_primario_grupos.py`, `grafico_rtn.py`

### inflacao

- `inflacao_tools.py`: Tools de inflação: os seis principais índices de preços do Brasil em 12 meses.
  `compor_12m`, `coletar_sidra`, `coletar_sgs`, `indices_12m`, `ultimo_mes`, `conferir_ipca`, `conferir_igpm`, `ultimo_mes_7060`, `ipca_estrutura`, `pesos_grupos`, `conferir_pesos`, `maiores_subitens`, `contribuicoes_grupos`, `tolerancia`, `ipca_meta`, `segmentos_12m`, `difusao`, `recalcular_difusao`, `nucleos_12m`, `painel_inflacao`
- Gráficos e tabelas: `grafico_difusao.py`, `grafico_grupos.py`, `grafico_indices.py`, `grafico_meta.py`, `grafico_nucleos.py`, `grafico_segmentos.py`

### politica-monetaria

- `comparar_comunicados.py`: Tabela das mudanças entre os comunicados das duas últimas reuniões do Copom.
  `tema`
- `comunicado_copom.py`: Tabela do comunicado do Copom: tópico, afirmação em uma frase e o trecho literal que a sustenta.
- `dicionario_tom.py`: Índice de tom das atas do Copom por dicionário, nas atas em inglês (determinístico).
  `pares`, `frases`, `tom_ata`, `kappa`
- `minutes_tools.py`: Atas do Copom em inglês (Copom minutes): lista, download do PDF e parágrafos numerados.
  `lista_minutes`, `baixar_pdf`, `paragrafos_minutes`
- `pm_tools.py`: Tools de política monetária: Selic meta, Selic efetiva e reuniões do Copom.
  `anualizar`, `selic`, `reunioes_copom`, `maior_diferenca`, `fisher`, `juro_real_exante_diario`, `juro_real`, `normalizar`, `comunicado`, `conferir_citacoes`, `paragrafos`, `comparar_comunicados`, `ata`
- `tom_atas.py`: Tom das atas do Copom: rótulo de cada parágrafo (menos o da votação), citação literal que o justifica, conferência por código e saldo de cada ata.
  `selic_decidida`
- Gráficos e tabelas: `grafico_juro_real.py`, `grafico_selic.py`, `grafico_tom_atas.py`, `grafico_tom_dicionario.py`

### expectativas

- `expectativas_tools.py`: Tools de expectativas de mercado: estatísticas anuais do Focus no Olinda.
  `ultima_data`, `data_anterior`, `expectativas`, `comparar_quatro_semanas`, `serie_diaria`, `serie_semanal`, `sequencia_revisoes`, `sem_revisao_contraria`, `selic_por_reuniao`, `metas_por_ano`, `meta_do_ano`, `ipca_longo_prazo`, `ipca_longo_prazo_mensal`, `dispersao_mensal`, `comparar_indicadores`
- Gráficos e tabelas: `grafico_ancoragem.py`, `grafico_dispersao.py`, `grafico_outros.py`, `grafico_revisoes.py`, `grafico_selic_reunioes.py`, `tabela_expectativas.py`

### setor-externo

- `externo_tools.py`: Tools do setor externo: transações correntes e componentes (balanço de pagamentos, BPM6).
  `coletar_bp`, `acumulado_12m`, `saldo_pib`, `comparar_ano`, `ultimo_mes_comtrade`, `conferir_comtrade`, `comercio_capitulos`, `financiamento_12m`, `poupanca_investimento`, `pib_dolares`, `investimento_direto`, `reservas_cambio`
- Gráficos e tabelas: `grafico_financiamento.py`, `grafico_idp.py`, `grafico_produtos.py`, `grafico_reservas.py`, `grafico_transacoes.py`

### internacional

- `cambio_tools.py`: Câmbio: efetivo nominal do dólar e do real (BIS), DXY (Yahoo Finance, rota não oficial) e dólar em reais (SGS 1).
  `estado_sgs`, `cambio`, `variacao_12m`
- `eua_tools.py`: Tools da inflação dos Estados Unidos: CPI (BLS) e PCE (BEA, no DBnomics), cheios e núcleos.
  `inflacao_eua`, `meses_sem_calculo`, `ultimos_eua`
- `internacional_tools.py`: Tools de economia internacional: PIB trimestral do G20 (OCDE, API SDMX).
  `chave`, `coletar_pib`, `ultimos_trimestres`, `trimestre_equivalente`, `comparar_paises`
- `juros_tools.py`: Taxas básicas dos bancos centrais (BIS, WS_CBPOL) e diferencial da Selic sobre a taxa do Fed.
  `cobertura`, `taxas_mensais`, `diferencial`
- `ocde_precos.py`: Tools da API SDMX da OCDE: busca de dataflows, dimensões, coleta genérica e índices de preços ao consumidor dos países da análise internacional.
  `buscar_dataflows`, `dimensoes`, `coletar_ocde`, `precos`, `precos_ultimo`
- `trabalho_eua.py`: Mercado de trabalho dos Estados Unidos: emprego não agrícola (payroll) e taxa de desemprego (BLS).
  `mercado_trabalho`, `meses_sem_dado`
- Gráficos e tabelas: `grafico_cambio.py`, `grafico_inflacao_eua.py`, `grafico_juros.py`, `grafico_pib_g20.py`, `grafico_trabalho_eua.py`

## comum/

Uma versão única do que antes estava copiado entre as pastas. O cálculo de cada indicador fica no bloco.

| Módulo | O que faz | Funções |
|---|---|---|
| `calendario_divulgacoes.py` | Calendário de divulgações do IBGE (API v3 de calendário): grava divulgacoes.csv, ao lado deste arquivo, com as próximas datas do IPCA, da PIM-PF, da PMC, da PMS, da PNAD Contínua e das Contas Nacionais. | `buscar_divulgacoes`, `main` |
| `caminhos.py` | Caminhos do projeto: raiz, skills e pasta de saída de cada bloco. | `saida` |
| `datas.py` | Datas e períodos: deslocar meses e trimestres e escrever datas em português. | `deslocar_mes`, `deslocar_trimestre`, `deslocar`, `mes_corrente`, `mes_curto`, `mes_extenso`, `trimestre_curto`, `data_br`, `data_extenso`, `iso`, `ddmmaaaa` |
| `graficos.py` | Padrão dos gráficos: dá acesso ao estilo da skill graficos-conjuntura e reúne os complementos que estavam copiados entre os grafico_*.py (rótulos na ponta sem sobreposição e cifrão escapado). | `cifrao`, `espalhar`, `rotular_pontas` |
| `ibge.py` | Coleta do IBGE: SIDRA pela API v3 (servicodados) e pela apisidra. | `metadados`, `agregados`, `valor`, `serie`, `apisidra` |
| `rede.py` | Requisição HTTP com tentativas: a versão única de _baixar e _get dos blocos. | `baixar`, `json_`, `texto` |
| `relatorio.py` | Montagem de relatórios: dá acesso à skill relatorio-conjuntura e reúne os auxiliares repetidos nos relatorio_*.py (rodar um script de gráfico e incluir um PNG pronto). | `rodar`, `pronto` |
| `sgs.py` | Coleta do SGS do Banco Central: a versão única de _sgs, _sgs_diaria e coletar_sgs dos blocos. | `serie_diaria`, `serie_mensal`, `metadados`, `coletar_sgs` |
| `taxas.py` | Taxas de variação de uso geral: a aritmética que se repetia nas tools de atividade, mercado de trabalho e crédito. | `taxa`, `soma`, `margem`, `interanual`, `acumulada`, `acumulada_ano`, `acumulada_12m`, `media_movel`, `compor` |
| `x13.py` | Ajuste sazonal pelo X-13ARIMA-SEATS (US Census Bureau), chamado direto do Python. | `executavel`, `ler_tabela`, `ajustar`, `tem_sazonalidade` |

Para usar num script de bloco:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # raiz do projeto
from comum import sgs, ibge, taxas, datas

selic = sgs.serie_mensal(4189, "201001")          # {AAAAMM: valor}
ipca = ibge.serie(1737, 63, "202001", "202612")   # {AAAAMM: valor}
```

## Como rodar um relatório

```bash
cd inflacao
python relatorio_inflacao.py      # grava em saida/inflacao/relatorio/
```

O X-13 (PNAD, CAGED e crédito) procura o executável em `X13PATH`.

## Dependências entre blocos

- `fiscal` usa `atividade/pib_tools.py` (PIB nominal no primário que estabiliza a dívida).
- `expectativas` usa `politica-monetaria/pm_tools.py` (datas das reuniões do Copom).

## Próximas etapas

- Instruções de cada especialista nos `AGENTE.md`.
- Orquestração dos agentes.
- Envio do relatório por e-mail, a partir de `saida/`.
