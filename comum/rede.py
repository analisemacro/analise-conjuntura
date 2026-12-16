"""Requisição HTTP com tentativas: a versão única de _baixar e _get dos blocos.

Reúne o que as versões antigas faziam separadamente: até cinco tentativas com espera crescente,
resposta em gzip sem aviso (IBGE), corpo vazio tratado como falha (SGS) e erro com a URL no fim.
"""

from __future__ import annotations

import gzip
import json
import time

import requests

TENTATIVAS = 5
TIMEOUT = 120
CABECALHO = {"User-Agent": "Mozilla/5.0"}


class NaoEncontrado(RuntimeError):
    """Status 404: a consulta não tem resposta, e tentar de novo não muda isso."""


def baixar(url: str, params: dict | None = None, *, metodo: str = "GET", tentativas: int = TENTATIVAS,
           timeout: int = TIMEOUT, espera: float = 3, headers: dict | None = None,
           **kwargs) -> bytes:
    """Conteúdo da resposta em bytes, já descompactado se vier em gzip.

    Tenta de novo em erro de conexão, status de erro ou corpo vazio, esperando espera × tentativa
    segundos. Depois da última tentativa, levanta RuntimeError com a URL e o último erro. Um 404
    levanta NaoEncontrado na hora, sem novas tentativas.
    """
    erro = None
    for k in range(tentativas):
        try:
            r = requests.request(metodo, url, params=params, timeout=timeout,
                                 headers={**CABECALHO, **(headers or {})}, **kwargs)
            if r.status_code == 404:
                raise NaoEncontrado(f"404: {r.url}")
            r.raise_for_status()
            conteudo = r.content
            if conteudo[:2] == b"\x1f\x8b":
                conteudo = gzip.decompress(conteudo)
            if not conteudo.strip():
                raise ValueError("resposta vazia")
            return conteudo
        except (requests.RequestException, ValueError, OSError) as e:
            erro = e
            if k < tentativas - 1:
                time.sleep(espera * (k + 1))
    raise RuntimeError(f"falhou {tentativas} vezes: {url} ({erro})")


def json_(url: str, params: dict | None = None, **kwargs):
    """Resposta decodificada como JSON (mesmos argumentos de baixar)."""
    return json.loads(baixar(url, params, **kwargs))


def texto(url: str, params: dict | None = None, encoding: str = "utf-8-sig", **kwargs) -> str:
    """Resposta decodificada como texto (mesmos argumentos de baixar)."""
    return baixar(url, params, **kwargs).decode(encoding)
