# Agente: Política monetária

Esqueleto. As instruções do especialista (papel, perguntas que responde, critérios de leitura) entram aqui quando montarmos os agentes.

## Escopo

Selic meta e efetiva, juro real, comunicado do Copom e tom das atas.

## Fontes

Banco Central: SGS, API do site (atas e comunicados), Olinda (Focus) e atas em inglês (PDF).

## Tools do bloco

- `comparar_comunicados.py`: Tabela das mudanças entre os comunicados das duas últimas reuniões do Copom.
  - `tema`: 
- `comunicado_copom.py`: Tabela do comunicado do Copom: tópico, afirmação em uma frase e o trecho literal que a sustenta.
- `dicionario_tom.py`: Índice de tom das atas do Copom por dicionário, nas atas em inglês (determinístico).
  - `pares`: Pares termo–modificador encontrados no texto, com o sinal de cada um.
  - `frases`: Frases do parágrafo (mesmo corte usado em pares), em minúsculas e sem espaços extras.
  - `tom_ata`: Tom de uma ata em inglês: pares por parágrafo, rótulo, saldo e índice.
  - `kappa`: Kappa de Cohen entre duas listas de rótulos (−1, 0, +1).
- `minutes_tools.py`: Atas do Copom em inglês (Copom minutes): lista, download do PDF e parágrafos numerados.
  - `lista_minutes`: Atas em inglês: [{reuniao, data, titulo, url_pdf, fonte}], da mais recente para a mais
  - `baixar_pdf`: Baixa o PDF da ata em inglês para dados/minutes/minutes-N.pdf (se ainda não existir).
  - `paragrafos_minutes`: Parágrafos numerados da ata em inglês.
- `pm_tools.py`: Tools de política monetária: Selic meta, Selic efetiva e reuniões do Copom.
  - `anualizar`: % ao dia útil -> % ao ano: [(1 + d/100)^252 - 1] × 100.
  - `selic`: Selic meta (432) e efetiva (11 anualizada por 252 dias úteis) em cada dia útil.
  - `reunioes_copom`: Reuniões do Copom pela API do site do BCB (atas), com a data de referência (o último dia
  - `maior_diferenca`: Os dias com a maior diferença, em módulo, entre a Selic efetiva anualizada e a meta, mais
  - `fisher`: Juro real pela equação de Fisher: [(1 + i)/(1 + π) − 1] × 100, taxas em %.
  - `juro_real_exante_diario`: Juro real ex-ante em cada dia de pesquisa do Focus.
  - `juro_real`: Juro real ex-ante (média mensal dos dias de pesquisa), ex-post e tendência HP, só com
  - `normalizar`: Tira as tags HTML sem inserir quebra (uma palavra em <em> continua inteira), desfaz as
  - `comunicado`: Comunicado do Copom pela API do site do BCB.
  - `conferir_citacoes`: Confere se cada trecho citado existe, literalmente, no texto do comunicado.
  - `paragrafos`: Parágrafos de texto do comunicado: divide o HTML em </p>, <br>, </tr> e </h*>, normaliza e
  - `comparar_comunicados`: Compara o comunicado de duas reuniões parágrafo a parágrafo.
  - `ata`: Parágrafos numerados da ata (campo textoAta da rota copom/atas_detalhes).
- `tom_atas.py`: Tom das atas do Copom: rótulo de cada parágrafo (menos o da votação), citação literal que o
  - `selic_decidida`: Selic e verbo da decisão, lidos no parágrafo 'O Copom decidiu ...'.

## Gráficos e tabelas

- `grafico_juro_real.py`: Gráfico: juro real ex-ante, ex-post e tendência pelo filtro HP (λ = 14.400), mensal desde 2006.
- `grafico_selic.py`: Gráfico: Selic meta e Selic efetiva (anualizada por 252 dias úteis) desde 2000, com um traço
- `grafico_tom_atas.py`: Gráfico: saldo de tom de cada ata do Copom (barras) e a Selic decidida em cada reunião (linha,
- `grafico_tom_dicionario.py`: Gráfico: índice de tom por dicionário (texto inteiro e só texto novo) nas atas em inglês,

## Relatórios

- `relatorio_pm.py`: grava em `saida/politica-monetaria/relatorio/` (HTML e PDF).

## Anexos

- `anexos/anexo-fontes-pm.md`

## Saídas

Tudo o que os scripts geram vai para `saida/politica-monetaria/`: `graficos/`, `tabelas/` e `relatorio/`. Nada gerado fica nesta pasta.

## Dependências

- `comum/` para a coleta (SGS, IBGE, requisições), as taxas, as datas, o X-13 e o padrão dos gráficos.
- Nenhum outro bloco. dados/ guarda as atas e os comunicados baixados; tom_atas.json e tom_dicionario.json guardam a classificação do tom.

## Regras

- Códigos e dados só de fontes verificadas, com os metadados conferidos.
- O texto cita só números que estão nos gráficos ou nas tabelas.
- Nada é enviado nem publicado sem que os arquivos sejam mostrados antes.
