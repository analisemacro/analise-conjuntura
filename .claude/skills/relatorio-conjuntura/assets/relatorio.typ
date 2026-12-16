// Paleta da skill graficos-conjuntura
#let navy = rgb("#1c2d4f")
#let ciano = rgb("#18a0d7")
#let cinza = rgb("#64748b")
#let grade = rgb("#dbe6f0")
// Só nas tabelas: sinal das taxas
#let verde = rgb("#15803d")
#let vermelho = rgb("#b91c1c")

#set text(fill: navy)
#set page(
  header: context [
    #image("assets/logo-am-cor.png", height: 0.75cm)
    #v(-0.2cm)
    #line(length: 100%, stroke: 0.6pt + grade)
  ],
  header-ascent: 25%,
  footer: context {
    set text(size: 8pt, fill: cinza)
    grid(columns: (1fr, auto), [Elaboração: Análise Macro], counter(page).display())
  },
)
#show heading: set text(fill: navy)
#show heading.where(level: 2): it => block(above: 1.4em, below: 0.8em)[
  #it
  #v(-0.5em)
  #line(length: 100%, stroke: 1pt + grade)
]
#show link: set text(fill: ciano)
#show list: set list(marker: text(fill: ciano)[•])
#show table.cell: set text(size: 9pt)
#show figure.caption: set text(size: 9pt, fill: cinza)
