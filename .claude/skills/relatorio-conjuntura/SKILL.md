---
name: relatorio-conjuntura
description: Monta o relatório de conjuntura de qualquer indicador do curso (PIB, IPCA, produção industrial, emprego) em HTML (sumário lateral) e PDF A4 (typst) a partir do mesmo modelo Quarto, relatorio.qmd. Recebe o indicador, o período (tirado das tools) e a lista de análises; cada análise vira uma seção com gráfico da skill graficos-conjuntura, parágrafo de leitura e tabela. Inclui resumo em três pontos, nota metodológica e fontes montadas a partir das tools, logo da Análise Macro e checagem automática de que todo número do texto aparece num gráfico ou tabela. Use quando o pedido for "gerar o relatório do PIB/IPCA/...", "relatório de conjuntura do último trimestre/mês", "montar o relatório em HTML e PDF". NÃO se aplica a um gráfico isolado (graficos-conjuntura), a material de aula (material-am) nem a post de blog (postagem-blog).
---

# Relatório de conjuntura

Um relatório por indicador e período, renderizado em **HTML e PDF a partir do mesmo
`relatorio.qmd`**. O modelo não tem texto fixo: lê `dados.json` e `_relatorio.yml`, que o
`montar.py` escreve a partir das tools.

## Arquivos

| Arquivo | Papel |
|---|---|
| `relatorio.qmd` | Modelo Quarto: resumo, uma seção por análise, nota metodológica e fontes. HTML com sumário lateral; typst A4 |
| `montar.py` | `analise(...)` monta cada seção; `gerar(...)` confere os números, escreve os dados e renderiza |
| `assets/relatorio.css`, `assets/relatorio.typ` | Paleta da skill graficos-conjuntura no HTML e no PDF |
| `assets/logo.html`, `assets/logo-am-cor.png` | Logo no topo (HTML) e no cabeçalho de cada página (PDF) |

Requer Quarto com typst e o kernel `python3` do Jupyter.

## Estrutura do relatório

1. **Título** com o indicador e o período, tirado do último período dos registros:
   "PIB do 2º trimestre de 2026", "IPCA de setembro de 2026". Subtítulo, autor e data.
2. **Resumo** em exatamente três pontos com as principais taxas, mais uma tabela que
   sustenta esses números.
3. **Uma seção por análise**: gráfico (skill graficos-conjuntura), parágrafo de leitura,
   tabela.
4. **Nota metodológica**: uma entrada por tool, tirada da docstring dela.
5. **Fontes**: uma linha por tabela ou série, tirada do campo `fonte` dos registros.

## Como usar

```python
import sys
sys.path.insert(0, ".claude/skills/relatorio-conjuntura")
from montar import analise, gerar, tabela_grupo, tabela_serie
from estilo import fmt                  # o mesmo formatador dos gráficos

contrib = contribuicoes_pib("demanda", "202301")
c = {r["componente"]: r for r in contrib if r["trimestre"] == "202602"}

secao = analise(
    "Demanda: contribuições para o crescimento",     # título da seção
    contribuicoes_pib, contrib,                      # a tool e a saída dela
    f"A exportação contribuiu com {fmt(c['exportacao']['contribuicao'])} p.p. ...",
    "relatorio",                                     # pasta de saída
    tabela=tabela_grupo(contrib, ["peso", "variacao", "contribuicao"], legenda="..."),
    indicador="PIB", inicio="202301",                # repassados a estilo.grafico
    titulo_grafico="Exportação e governo sustentam o PIB pela demanda",
)

gerar("relatorio", "PIB", taxas, resumo=[...três pontos...], analises=[secao, ...],
      tabela_resumo=tabela_serie(taxas, ["margem", "interanual"], n=4, legenda="..."))
```

O exemplo completo, com cinco seções, está em `analise-pib/relatorio_pib.py`.

- `tabela_serie(registros, campos, n, indicador=, descricao=, unidade=)`: últimos n
  períodos nas linhas; `inteiros=("campo",)` para contagens sem casa decimal.
- `tabela_grupo(registros, campos, indicador=, descricao=, unidade=, nomes=, cabecalho=)`:
  setores ou atividades do último período nas linhas; `cabecalho` troca o título da
  primeira coluna ("Categoria", "Seção").
- `tabela_livre(colunas, linhas, titulo, fonte, sinal=, totais=, neutras=)`: tabela montada
  à mão (ex.: volume contra receita nominal), com `titulo_tabela(...)` para o título;
  `neutras` lista as linhas que não são taxas (uma correlação, os pesos) e ficam sem cor.
- `analise(..., outros_graficos=[{"registros": ..., "tool": ..., **opções}])`: mais de um
  gráfico na mesma seção; a tool extra entra na nota metodológica.

## Tabelas

O `relatorio.qmd` desenha cada tabela duas vezes, em HTML e em typst, a partir do mesmo
dicionário; cada versão só aparece no seu formato. O padrão:

- **Título** com o indicador, o mês ou trimestre de referência e a unidade:
  "PMS, agosto de 2026: taxas do volume por atividade, em %". Passe `indicador`,
  `descricao` (dizendo se é volume ou receita nominal) e `unidade`.
- **Números** com uma casa e vírgula, alinhados à direita; um zero arredondado sai "0,0".
- **Taxas** (margem, interanual, acumuladas, variação, contribuição) em verde quando
  positivas e em vermelho quando negativas. Verde `#15803d` e vermelho `#b91c1c` só
  existem nas tabelas; os gráficos seguem a paleta da graficos-conjuntura.
- **Peso** na coluna ao lado do nome, sempre que os registros trazem `peso`.
- **Total** (`pib`, `total`, `geral`) na última linha, em negrito, separado por um traço; o resíduo
  vem logo antes.
- **Fonte** abaixo de cada tabela, tirada do campo `fonte` dos registros.
- No PDF, a tabela não quebra entre páginas.

## Regras do texto

- **Números só pelo formatador.** Escreva os números com `fmt(...)` sobre os registros,
  nunca digitados. Assim o texto, o gráfico e a tabela mostram o mesmo valor arredondado.
- **Todo número do texto está num gráfico ou numa tabela do relatório.** `gerar` confere
  cada decimal do resumo e das leituras e para com erro se algum não tiver lastro. Se
  faltar, ponha o número na tabela da seção ou tire-o do texto.
- **Primeira pessoa do plural, sem adjetivos de opinião.** Nada de "forte", "robusto",
  "decepcionante", "expressivo", "surpreendente". Descrevemos a variação, a comparação
  e o componente: "o PIB variou 0,5%", "a importação retirou 0,9 p.p.".
- **Vírgula decimal e uma casa**, como nos gráficos.
- O título de cada gráfico é a leitura do dado (regra da graficos-conjuntura); o título da
  seção é neutro ("Taxa de investimento").

## Padrão visual

- As mesmas cores da graficos-conjuntura: navy `#1c2d4f` no texto e nos títulos, ciano
  `#18a0d7` em marcadores e links, cinza `#64748b` em textos secundários, `#dbe6f0` em
  linhas e grade, fundo branco.
- HTML: sumário lateral à esquerda, logo acima do título, arquivo único (`embed-resources`).
- PDF: A4, typst, logo e linha no cabeçalho de cada página, rodapé "Elaboração: Análise
  Macro" com o número da página.

## Antes de entregar

1. `gerar` rodou sem erro de "números sem lastro".
2. Abra o HTML e o PDF e confira o título, o logo, os gráficos e as tabelas.
3. Releia as leituras procurando adjetivos de opinião.
4. **Mostre os dois arquivos ao usuário antes de qualquer envio ou publicação.**
