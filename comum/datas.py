"""Datas e períodos: deslocar meses e trimestres e escrever datas em português.

Convenções do projeto: mês AAAAMM ("202610"), trimestre AAAATT ("202602" = 2º trimestre), data
AAAA-MM-DD. Substitui _deslocar, _mes_antes, _deslocar_trimestre, br, ext, per e tri dos blocos.
"""

from __future__ import annotations

from datetime import date

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_EXTENSO = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
                 "setembro", "outubro", "novembro", "dezembro"]


def deslocar_mes(mes: str, k: int) -> str:
    """Mês AAAAMM k meses para trás (k negativo avança)."""
    i = int(mes[:4]) * 12 + int(mes[4:]) - 1 - k
    return f"{i // 12}{i % 12 + 1:02d}"


def deslocar_trimestre(trimestre: str, k: int) -> str:
    """Trimestre AAAATT k trimestres para trás (k negativo avança)."""
    i = int(trimestre[:4]) * 4 + int(trimestre[4:]) - 1 - k
    return f"{i // 4}{i % 4 + 1:02d}"


def deslocar(periodo: str, k: int, frequencia: str = "M") -> str:
    """deslocar_mes ("M") ou deslocar_trimestre ("T")."""
    return deslocar_mes(periodo, k) if frequencia == "M" else deslocar_trimestre(periodo, k)


def mes_corrente() -> str:
    return date.today().strftime("%Y%m")


def mes_curto(mes: str) -> str:
    """"202610" → "out/2026"."""
    return f"{MESES[int(mes[4:]) - 1]}/{mes[:4]}"


def mes_extenso(mes: str) -> str:
    """"202610" → "outubro de 2026"."""
    return f"{MESES_EXTENSO[int(mes[4:]) - 1]} de {mes[:4]}"


def trimestre_curto(trimestre: str) -> str:
    """"202602" → "2026T2"."""
    return f"{trimestre[:4]}T{int(trimestre[4:])}"


def data_br(d: str) -> str:
    """"2026-12-02" → "2/12/2026"."""
    a, m, dia = d.split("-")
    return f"{int(dia)}/{int(m)}/{a}"


def data_extenso(d: str | date) -> str:
    """"2026-12-02" → "2 de dezembro de 2026"."""
    d = date.fromisoformat(d) if isinstance(d, str) else d
    return f"{d.day} de {MESES_EXTENSO[d.month - 1]} de {d.year}"


def iso(d: str) -> str:
    """"DD/MM/AAAA" (SGS) → "AAAA-MM-DD"."""
    dia, m, a = d.split("/")
    return f"{a}-{m}-{dia}"


def ddmmaaaa(d: str) -> str:
    """"AAAA-MM-DD" → "DD/MM/AAAA" (parâmetros do SGS)."""
    return "/".join(d.split("-")[::-1])
