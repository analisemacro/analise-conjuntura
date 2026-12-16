"""Calendário de divulgações do IBGE (API v3 de calendário): grava divulgacoes.csv, ao lado deste
arquivo, com as próximas datas do IPCA, da PIM-PF, da PMC, da PMS, da PNAD Contínua e das Contas Nacionais."""

from datetime import date
from pathlib import Path

import pandas as pd
import requests

URL = "https://servicodados.ibge.gov.br/api/v3/calendario/"

# Nome do produto na API (antes do "#") -> nome exibido
INDICADORES = {
    "Índice Nacional de Preços ao Consumidor Amplo": "Índice Nacional de Preços ao Consumidor Amplo",
    "PIM-PF Brasil": "PIM-PF Brasil",
    "Pesquisa Mensal de Comércio": "Pesquisa Mensal de Comércio",
    "Pesquisa Mensal de Serviços": "Pesquisa Mensal de Serviços",
    "Divulgação mensal": "PNAD Contínua mensal",
    "Sistema de Contas Nacionais Trimestrais": "Sistema de Contas Nacionais Trimestrais",
}


def buscar_divulgacoes(inicio, fim):
    params = {"de": inicio.strftime("%m-%d-%Y"), "ate": fim.strftime("%m-%d-%Y"), "qtd": 500}
    itens, pagina = [], 1
    while True:
        resp = requests.get(URL, params={**params, "page": pagina}, timeout=60)
        resp.raise_for_status()
        dados = resp.json()
        itens += dados["items"]
        if not dados.get("nextPage"):
            return itens
        pagina += 1


def main():
    linhas = []
    for item in buscar_divulgacoes(date.today(), date(2026, 12, 31)):
        produto = item["nome_produto"].split("#")[0]
        # "Divulgação mensal" só vale para a PNAD Contínua
        if produto == "Divulgação mensal" and "pnadc" not in item["nome_produto"]:
            continue
        if produto not in INDICADORES:
            continue
        data_hora = pd.to_datetime(item["data_divulgacao"], format="%d/%m/%Y %H:%M:%S")
        linhas.append({
            "data": data_hora.strftime("%Y-%m-%d"),
            # A API devolve 12:00 como padrão; o IBGE divulga às 9h
            "hora": "09:00",
            "indicador": INDICADORES[produto],
            "fonte": "IBGE - " + item["titulo"],
        })
    df = pd.DataFrame(linhas).sort_values(["data", "hora"]).reset_index(drop=True)
    df.to_csv(Path(__file__).with_name("divulgacoes.csv"), index=False, encoding="utf-8-sig")
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
