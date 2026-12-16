# Anexo A · As fontes da PMC: tabelas, variáveis, códigos e pesos

Fonte: catálogo do IBGE (`https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/metadados`)
e os arquivos de pesos no FTP do IBGE, conferidos em novembro de 2026. Use só estes
códigos. Se precisar de outro, consulte o endereço de metadados da tabela em vez de supor.

## Endereço da API

```
https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]&classificacao=11046[{tipo}]|85[{atividades}]
```

- `inicio` e `fim` no formato AAAAMM (ex.: 201901 = janeiro de 2019). Para trazer até o último
  divulgado, use `fim` = 209912.
- `11046[{tipo}]` escolhe entre volume e receita nominal (códigos abaixo). Esse parâmetro é
  obrigatório em todas as tabelas da PMC.
- `85[{atividades}]` só existe nas tabelas por atividade (8882 e 8883); códigos separados por
  vírgula, ou `all`.
- `N1[all]` = Brasil. As tabelas também trazem as unidades da federação (N3), fora desta aula.
- Valores ausentes chegam como "...", "-" ou "X" e devem ser descartados.
- A série do varejo restrito começa em 200001; a do ampliado, em 200301; o atacado alimentar,
  em 202201.

## Tabelas e variáveis (base 2022 = 100)

| Tabela | Conteúdo | Classificações | Início |
|---|---|---|---|
| 8880 | Varejo restrito, índice-síntese | 11046 (tipo de índice) | 200001 |
| 8881 | Varejo ampliado, índice-síntese | 11046 | 200301 |
| 8882 | Varejo restrito por atividade | 11046 e 85 (atividades) | 200001 |
| 8883 | Varejo ampliado por atividade | 11046 e 85 | 200001 |

As quatro tabelas têm as mesmas seis variáveis:

| Variável | Conteúdo | Unidade |
|---|---|---|
| 7169 | Número-índice, sem ajuste sazonal | 2022 = 100 |
| 7170 | Número-índice com ajuste sazonal | 2022 = 100 |
| 11708 | Variação mês / mês anterior, com ajuste sazonal (publicada) | % |
| 11709 | Variação mês / mesmo mês do ano anterior (publicada) | % |
| 11710 | Variação acumulada no ano (publicada) | % |
| 11711 | Variação acumulada em 12 meses (publicada) | % |

## Classificação 11046 (tipo de índice)

| Código | Nome | Tabelas |
|---|---|---|
| 56734 | Índice de volume de vendas no comércio varejista | 8880 e 8882 |
| 56733 | Índice de receita nominal de vendas no comércio varejista | 8880 e 8882 |
| 56736 | Índice de volume de vendas no comércio varejista ampliado | 8881 e 8883 |
| 56735 | Índice de receita nominal de vendas no comércio varejista ampliado | 8881 e 8883 |

## Classificação 85 (atividades) e pesos de volume na base 2022

| Código | Nome curto | Atividade | Peso no restrito | Peso no ampliado |
|---|---|---|---|---|
| 90671 | combustiveis | Combustíveis e lubrificantes | 12,06% | 7,19% |
| 90672 | hiper_alimentos | Hiper, supermercados, produtos alimentícios, bebidas e fumo | 54,00% | 32,18% |
| 90673 | tecidos_vestuario | Tecidos, vestuário e calçados | 6,25% | 3,72% |
| 2759 | moveis_eletro | Móveis e eletrodomésticos | 6,93% | 4,13% |
| 103155 | farmacia_perfumaria | Artigos farmacêuticos, médicos, ortopédicos, de perfumaria e cosméticos | 9,33% | 5,56% |
| 103156 | livros_papelaria | Livros, jornais, revistas e papelaria | 0,33% | 0,20% |
| 103157 | informatica_escritorio | Equipamentos e materiais para escritório, informática e comunicação | 1,43% | 0,85% |
| 103158 | outros_pessoal_domestico | Outros artigos de uso pessoal e doméstico | 9,68% | 5,77% |
| 103159 | veiculos_pecas | Veículos, motocicletas, partes e peças | — | 16,82% |
| 2762 | material_construcao | Material de construção | — | 7,67% |
| 56741 | atacado_alimentos | Atacado especializado em produtos alimentícios, bebidas e fumo | — | 15,91% |

Subdivisões disponíveis nas tabelas por atividade, fora dos pesos acima: 103154 (hiper e
supermercados, parte de 90672), 31555 (móveis) e 31556 (eletrodomésticos), partes de 2759.

Os pesos vêm do arquivo "Participações das Atividades PMC, pesos de volume, base 2022"
(`ftp.ibge.gov.br/Comercio_e_Servicos/Pesquisa_Mensal_de_Comercio/Pesos/`). O IBGE usa esses
pesos como ponto de partida e os encadeia mês a mês; por isso a contribuição calculada com os
pesos fixos aproxima a composição publicada, e a diferença fica no resíduo.

## Regras que evitam erro

- O índice de **volume** (56734, 56736) mede quantidade; o de **receita nominal** (56733,
  56735) inclui a inflação. Crescimento real usa volume.
- A margem usa o índice **com ajuste sazonal** (7170); interanual, acumulada no ano e em 12
  meses usam o índice **sem ajuste** (7169).
- As variáveis 11708 a 11711 são taxas já calculadas pelo IBGE: servem para verificar, e
  nunca entram em outro cálculo como se fossem índice.
- O **atacado alimentar** (56741) não tem série com ajuste sazonal e começa em 2022: fica sem
  margem e fora dos índices rebaseados em 2019.
- O varejo **restrito** e o **ampliado** são dois índices diferentes. Toda taxa diz de qual
  recorte veio, e os dois nunca se comparam sem dizer qual é qual.
- O último mês é o último que a API devolve, nunca uma data fixa no código.
