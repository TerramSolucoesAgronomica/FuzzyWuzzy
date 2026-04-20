"""
writer.py
---------
Orquestrador de escrita do arquivo Excel de resultado.

Responsabilidade unica: receber os dados processados e produzir
o arquivo .xlsx final com todas as abas formatadas.
"""

import os
from openpyxl import Workbook

from src.excel.aba_configuracoes import criar_aba_configuracoes
from src.excel.aba_comparacao import criar_aba_comparacao


def salvar_resultado(dados: list[dict], caminho: str) -> None:
    """
    Cria o workbook Excel com as abas Configuracoes e Comparacao
    e salva no caminho especificado.

    Args:
        dados: lista de dicts retornada por comparador.comparar_todos()
        caminho: caminho completo do arquivo a salvar (com timestamp)
    """
    os.makedirs(os.path.dirname(caminho), exist_ok=True)

    wb = Workbook()
    wb.remove(wb.active)   # remove a aba em branco criada por padrao

    criar_aba_configuracoes(wb)
    criar_aba_comparacao(wb, dados)

    wb.active = wb[list(wb.sheetnames)[0]]  # abre na aba Configuracoes
    wb.save(caminho)
