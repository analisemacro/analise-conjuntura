"""Taxas de variação de uso geral: a aritmética que se repetia nas tools de atividade, mercado de
trabalho e crédito. O cálculo próprio de cada indicador (contribuições, difusão, cobertura...) fica no
bloco.

Séries no formato {período: valor}, com períodos AAAAMM (frequencia "M") ou AAAATT ("T"). Toda função
devolve None se faltar algum termo, sem interpolar.
"""

from __future__ import annotations

from comum.datas import deslocar

POR_ANO = {"M": 12, "T": 4}


def taxa(atual: float | None, base: float | None, casas: int | None = 2) -> float | None:
    """Variação percentual atual/base − 1; None se faltar termo ou a base for zero."""
    if atual is None or base is None or base == 0:
        return None
    t = (atual / base - 1) * 100
    return round(t, casas) if casas is not None else t


def soma(serie: dict, fim: str, n: int, frequencia: str = "M") -> float | None:
    """Soma dos n períodos que terminam em fim."""
    v = [serie.get(deslocar(fim, k, frequencia)) for k in range(n)]
    return None if None in v else sum(v)


def margem(serie: dict, t: str, frequencia: str = "M", casas: int | None = 2) -> float | None:
    """Variação sobre o período anterior."""
    return taxa(serie.get(t), serie.get(deslocar(t, 1, frequencia)), casas)


def interanual(serie: dict, t: str, frequencia: str = "M", casas: int | None = 2) -> float | None:
    """Variação sobre o mesmo período do ano anterior."""
    return taxa(serie.get(t), serie.get(deslocar(t, POR_ANO[frequencia], frequencia)), casas)


def acumulada(serie: dict, t: str, n: int, frequencia: str = "M", casas: int | None = 2) -> float | None:
    """Soma dos n períodos até t contra a soma dos mesmos n períodos um ano antes."""
    a = POR_ANO[frequencia]
    return taxa(soma(serie, t, n, frequencia), soma(serie, deslocar(t, a, frequencia), n, frequencia), casas)


def acumulada_ano(serie: dict, t: str, frequencia: str = "M", casas: int | None = 2) -> float | None:
    """Acumulada no ano até t (de janeiro, ou do 1º trimestre, a t)."""
    return acumulada(serie, t, int(t[4:]), frequencia, casas)


def acumulada_12m(serie: dict, t: str, frequencia: str = "M", casas: int | None = 2) -> float | None:
    """Acumulada em 12 meses (4 trimestres): os últimos 12 meses contra os 12 anteriores."""
    return acumulada(serie, t, POR_ANO[frequencia], frequencia, casas)


def media_movel(serie: dict, t: str, n: int, frequencia: str = "M") -> float | None:
    """Média dos n períodos até t."""
    s = soma(serie, t, n, frequencia)
    return None if s is None else s / n


def compor(variacoes: dict, t: str, n: int = 12, frequencia: str = "M") -> float | None:
    """Variação composta de n períodos a partir de variações % por período: [∏(1 + v/100) − 1] × 100."""
    v = [variacoes.get(deslocar(t, k, frequencia)) for k in range(n)]
    if None in v:
        return None
    f = 1.0
    for x in v:
        f *= 1 + x / 100
    return (f - 1) * 100
