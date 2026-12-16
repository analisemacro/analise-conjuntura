"""Ajuste sazonal pelo X-13ARIMA-SEATS (US Census Bureau), chamado direto do Python. Versão única das
três cópias (PNAD, CAGED e crédito), com as opções da aula 10.

Especificação: transform auto, regression com aictest de dias úteis e Páscoa, outlier, automdl e seats,
dados em linhas de até dez valores; lê a tabela s11 (série com ajuste). O executável vem do argumento ou
da variável de ambiente X13PATH (arquivo ou pasta).
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path


def executavel(x13: str | None = None) -> Path:
    """Caminho do x13as: o dado ou o de X13PATH (arquivo ou pasta)."""
    caminho = x13 or os.environ.get("X13PATH")
    if not caminho:
        raise RuntimeError("informe x13 ou defina a variável de ambiente X13PATH")
    caminho = Path(caminho)
    if caminho.is_dir():
        for nome in ("x13as.exe", "x13as_ascii.exe", "x13as", "x13as_ascii"):
            if (caminho / nome).exists():
                return caminho / nome
        raise RuntimeError(f"nenhum executável x13as em {caminho}")
    if not caminho.exists():
        raise RuntimeError(f"executável do X-13 não encontrado: {caminho}")
    return caminho


def ler_tabela(arquivo: Path) -> dict[str, float]:
    """Tabela salva pelo X-13: {AAAAMM: valor}."""
    saida = {}
    for linha in Path(arquivo).read_text(encoding="latin-1").splitlines():
        p = linha.split()
        if len(p) == 2 and p[0].isdigit() and len(p[0]) == 6:
            saida[p[0]] = float(p[1])
    return saida


def ajustar(meses: list[str], valores: list[float], titulo: str, x13: str | None = None,
            formato: str = "{:g}") -> dict[str, float]:
    """Série com ajuste sazonal {AAAAMM: valor} de uma série mensal contínua (meses em sequência).

    formato: como cada valor entra na especificação ("{:g}" ou "{:.2f}", como nas versões antigas).
    """
    exe = executavel(x13)
    linhas = "\n".join("    " + " ".join(formato.format(v) for v in valores[i:i + 10])
                       for i in range(0, len(valores), 10))
    spec = ("series{\n"
            f'  title="{titulo}"\n'
            f"  start={meses[0][:4]}.{meses[0][4:]}\n"
            "  period=12\n"
            f"  data=(\n{linhas}\n  )\n"
            "}\n"
            "transform{ function=auto }\n"
            "regression{ aictest=(td easter) }\n"
            "outlier{ }\n"
            "automdl{ }\n"
            "seats{ save=(s11) }\n")
    with tempfile.TemporaryDirectory() as pasta:
        base = Path(pasta) / "serie"
        base.with_suffix(".spc").write_text(spec, encoding="ascii")
        proc = subprocess.run([str(exe), str(base)], cwd=pasta, capture_output=True, text=True,
                              timeout=300)
        s11 = base.with_suffix(".s11")
        if not s11.exists():
            err = base.with_suffix(".err")
            detalhe = err.read_text(encoding="latin-1") if err.exists() else proc.stdout
            raise RuntimeError(f"o X-13 não gerou a tabela s11:\n{detalhe[-2000:]}")
        return ler_tabela(s11)


def tem_sazonalidade(original: dict, ajustada: dict) -> bool:
    """False quando o X-13 devolve a ajustada igual à original (sem sazonalidade significativa)."""
    return any(abs(ajustada[m] - original[m]) > 1e-6 * max(1.0, abs(original[m]))
               for m in original if m in ajustada)
