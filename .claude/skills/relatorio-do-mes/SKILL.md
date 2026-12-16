---
name: relatorio-do-mes
description: Gera o relatório de conjuntura do mês (inflação e mercado de trabalho) em saida/conjuntura/, em HTML e PDF, sem perguntas.
allowed-tools: Agent, Read, Write(saida/conjuntura/**), Bash(python conjuntura/*), Bash(python inflacao/*), Bash(python mercado-de-trabalho/*), Bash(quarto render *), PowerShell(python conjuntura/*)
---

Gere o relatório de conjuntura do mês. Este comando roda sem ninguém do outro lado, inclusive no GitHub: não faça perguntas e não peça aprovação. Rode tudo da raiz do projeto. Não envie e-mail nem publique nada.

1. **Especialistas.** Na mesma mensagem, chame os agentes `inflacao` e `mercado-de-trabalho` com a ferramenta Agent, os dois de uma vez. Peça a cada um o relatório do último mês publicado, conforme o AGENTE.md do bloco. Espere os dois terminarem. Se um falhar, pare e informe o erro de cada um, sem juntar relatório incompleto.

2. **Seções.** Rode `python conjuntura/juntar.py --secoes` e leia o resumo e as leituras de cada seção.

3. **Abertura.** Escreva `saida/conjuntura/abertura.md`: dois ou três parágrafos que relacionam a inflação com o mercado de trabalho (por exemplo, inflação de serviços e desocupação, rendimento real e IPCA, ritmo do emprego formal). Regras:
   - só números que aparecem na saída do passo 2, escritos do mesmo jeito (vírgula decimal, ponto de milhar);
   - diga a que mês ou trimestre cada número se refere, porque os períodos das seções são diferentes;
   - português, primeira pessoa do plural, sem maneirismos de IA, sem título e sem listas;
   - relação é leitura conjunta, não causalidade provada.

4. **Relatório.** Rode `python conjuntura/juntar.py`. O script confere cada número da abertura contra as seções e para se algum não estiver nelas. Nesse caso, corrija a abertura e rode de novo (até três vezes).

5. **Verificação.** Chame o agente `verificador` com a ferramenta Agent e espere. Ele lê o relatório e as seções sem editar nada e devolve o conteúdo de `apontamentos.md`. Grave esse conteúdo, sem alterar, em `saida/conjuntura/apontamentos.md`. Não corrija o relatório você mesmo.

6. **Correção.** Se a tabela tiver apontamentos, chame o agente `corretor` e espere. Ele corrige na origem (abertura e modelos de texto dos `relatorio_*.py`), regenera as seções e o relatório de conjuntura e devolve o que mudou. Grave a resposta em `saida/conjuntura/correcoes.md`.

7. **Nova verificação.** Chame o `verificador` de novo e peça que confirme, para cada linha de `apontamentos.md`, se o problema foi corrigido no relatório regenerado, e que aponte problemas novos. Grave a resposta em `saida/conjuntura/verificacao-final.md`. Se restarem apontamentos, repita os passos 6 e 7 uma vez; depois disso, pare e informe.

8. **Relatório final.** É o HTML e o PDF de `saida/conjuntura/` aprovados no passo 7. Não envie e-mail nem publique: o envio é outro passo e exige que os arquivos sejam mostrados antes.

9. **Resposta.** Termine com uma tabela: seção, mês dos dados e arquivo de origem; depois os caminhos do HTML, do PDF e do `apontamentos.md` em `saida/conjuntura/`, com o número de apontamentos por tipo, quantos foram corrigidos e se o verificador aprovou o relatório final.
