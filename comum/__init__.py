"""Ferramentas comuns a todos os blocos: requisições, coleta do SGS e do IBGE, datas, taxas, X-13,
gráficos, relatório e caminhos de saída.

O cálculo de cada indicador fica no seu bloco; aqui só o que se repete entre blocos. Para importar de um
script de bloco:

    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from comum import sgs, ibge, taxas, datas
"""
