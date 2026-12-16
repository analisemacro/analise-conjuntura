# Anexo A · As fontes da PMS: tabelas, variáveis, códigos e pesos

Fonte: catálogo do IBGE (`https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/metadados`)
e os arquivos de pesos no FTP do IBGE, conferidos em novembro de 2026. Use só estes
códigos. Se precisar de outro, consulte o endereço de metadados da tabela em vez de supor.

## Endereço da API

```
https://servicodados.ibge.gov.br/api/v3/agregados/{tabela}/periodos/{inicio}-{fim}/variaveis/{variavel}?localidades=N1[all]&classificacao=11046[{tipo}]|12355[{atividades}]
```

- `inicio` e `fim` no formato AAAAMM. Para trazer até o último divulgado, use `fim` = 209912.
- `11046[{tipo}]` escolhe entre volume e receita nominal e é obrigatório em todas as tabelas.
- `12355[{atividades}]` só existe na tabela por atividade (8688); códigos separados por vírgula.
- `N1[all]` = Brasil. As tabelas também trazem as unidades da federação (N3).
- Valores ausentes chegam como "...", "-" ou "X" e devem ser descartados.
- Todas as séries começam em 201101.

## Tabelas e variáveis (base 2022 = 100)

| Tabela | Conteúdo | Classificações |
|---|---|---|
| 5906 | Total de serviços, índice-síntese | 11046 |
| 8688 | As cinco atividades, o total e as subdivisões (29 séries) | 11046 e 12355 |
| 8693 | Só as cinco atividades e o total | 11046 e 12355 (devolvia erro 500 em novembro de 2026; use a 8688) |
| 8694 | Atividades turísticas | 11046 |
| 8695 | Transporte de passageiros e de cargas | 11046 e 12355 |

As tools usam duas variáveis, presentes em todas as tabelas:

| Variável | Conteúdo | Unidade |
|---|---|---|
| 7167 | Número-índice, sem ajuste sazonal | 2022 = 100 |
| 7168 | Número-índice com ajuste sazonal | 2022 = 100 |

Todas as taxas, médias móveis e contribuições são calculadas a partir desses dois índices.

## Classificação 11046 (tipo de índice)

| Código | Nome |
|---|---|
| 56726 | Índice de volume de serviços |
| 56725 | Índice de receita nominal de serviços |

## Classificação 12355 (atividades) e pesos de volume na base 2022

| Código | Nome curto | Atividade | Peso |
|---|---|---|---|
| 107071 | total | Total | 100% |
| 106869 | familias | 1. Serviços prestados às famílias | 8,24% |
| 106874 | informacao | 2. Serviços de informação e comunicação | 23,46% |
| 31399 | profissionais | 3. Serviços profissionais, administrativos e complementares | 21,67% |
| 106876 | transportes | 4. Transportes, serviços auxiliares aos transportes e correio | 36,40% |
| 31426 | outros | 5. Outros serviços | 10,23% |

Subdivisões (os pesos somam o da atividade):

| Código | Nome curto | Subdivisão | Peso |
|---|---|---|---|
| 106870 | alojamento_alimentacao | 1.1 Alojamento e alimentação | 7,04% |
| 56692 | alojamento | 1.1.1 Alojamento | 1,52% |
| 56693 | alimentacao | 1.1.2 Alimentação | 5,52% |
| 31396 | outros_familias | 1.2 Outros serviços prestados às famílias | 1,20% |
| 31397 | tic | 2.1 Serviços de TIC | 20,69% |
| 39321 | telecomunicacoes | 2.1.1 Telecomunicações | 10,78% |
| 39322 | tecnologia_informacao | 2.1.2 Tecnologia da informação | 9,91% |
| 31398 | audiovisual | 2.2 Audiovisual, edição e agências de notícias | 2,77% |
| 31400 | tecnico_profissionais | 3.1 Serviços técnico-profissionais | 8,38% |
| 31421 | administrativos | 3.2 Administrativos e complementares | 13,29% |
| 56694 | alugueis | 3.2.1 Aluguéis não imobiliários | 2,89% |
| 56695 | apoio_empresas | 3.2.2 Apoio às atividades empresariais | 10,41% |
| 31422 | transporte_terrestre | 4.1 Transporte terrestre | 20,80% |
| 56696 | rodoviario_cargas | 4.1.1 Rodoviário de cargas | 12,75% |
| 56697 | rodoviario_passageiros | 4.1.2 Rodoviário de passageiros | 4,83% |
| 56698 | outros_terrestre | 4.1.3 Outros segmentos do transporte terrestre | 3,23% |
| 31423 | aquaviario | 4.2 Transporte aquaviário | 1,87% |
| 31424 | aereo | 4.3 Transporte aéreo | 3,18% |
| 31425 | armazenagem_correio | 4.4 Armazenagem, auxiliares aos transportes e correio | 10,55% |
| 56699 | residuos | 5.1 Esgoto, resíduos e descontaminação | 1,40% |
| 56700 | auxiliares_financeiros | 5.2 Atividades auxiliares dos serviços financeiros | 7,21% |
| 56701 | imobiliarias | 5.3 Atividades imobiliárias | 0,87% |
| 56702 | outros_nao_especificados | 5.4 Outros serviços não especificados | 0,75% |

Os pesos vêm do arquivo "Participações das Atividades PMS, pesos de volume, base 2022"
(`ftp.ibge.gov.br/Comercio_e_Servicos/Pesquisa_Mensal_de_Servicos/Pesos/`). O IBGE encadeia os
pesos mês a mês; a contribuição com pesos fixos aproxima o total, e a diferença fica no resíduo.

## Regras que evitam erro

- O índice de **volume** (56726) mede quantidade; o de **receita nominal** (56725) inclui a
  inflação. Crescimento real usa volume.
- A margem usa o índice **com ajuste sazonal** (7168); interanual, acumulada no ano e em 12
  meses usam o índice **sem ajuste** (7167).
- O total é o **agregado ponderado** das cinco atividades pelos pesos.
- A PMS cobre serviços não financeiros prestados por empresas a outras empresas e às
  famílias. Fora dela: serviços financeiros (só as atividades auxiliares entram), administração
  pública, saúde e educação públicas, e o comércio, que está na PMC. O "serviços" do PIB é
  mais amplo que o da PMS.
- Médias móveis usam o índice **com ajuste sazonal** (7168).
- O último mês é o último que a API devolve, nunca uma data fixa no código.
