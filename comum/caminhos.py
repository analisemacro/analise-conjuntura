"""Caminhos do projeto: raiz, skills e pasta de saída de cada bloco.

Tudo o que é gerado (gráficos, tabelas, relatórios) vai para saida/<bloco>/<tipo>/; o bloco guarda só
código e anexos.
"""

from __future__ import annotations

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / ".claude" / "skills"
SAIDA = RAIZ / "saida"
BLOCOS = ("atividade", "mercado-de-trabalho", "credito", "fiscal", "inflacao", "politica-monetaria",
          "expectativas", "setor-externo", "internacional")


def saida(bloco: str, tipo: str = "") -> Path:
    """Pasta saida/<bloco>/<tipo> (graficos, tabelas, relatorio), criada se não existir."""
    if bloco not in BLOCOS:
        raise ValueError(f"bloco desconhecido: {bloco}")
    p = SAIDA / bloco / tipo if tipo else SAIDA / bloco
    p.mkdir(parents=True, exist_ok=True)
    return p
