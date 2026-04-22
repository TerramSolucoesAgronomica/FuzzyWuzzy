"""
writer.py
---------
Orquestrador de escrita do arquivo Excel de resultado.

Responsabilidade unica: receber os dados processados e produzir
o arquivo .xlsx final com todas as abas formatadas.

Abas geradas (nesta ordem):
    1. Configuracoes  — parametros editaveis (limiar, algoritmos ativos)
    2. Comparacao     — todos os nomes com scores e formulas dinamicas
    3. NomesFinais    — lista unica de nomes finais (estatico, limiar do script)
    4. NaoEncontrados — nomes sem match confiavel (estatico, limiar do script)
"""

import os
from openpyxl import Workbook

from src.config import LIMIAR_SIMILARIDADE_PADRAO
from src.excel.aba_configuracoes import criar_aba_configuracoes
from src.excel.aba_comparacao import criar_aba_comparacao
from src.excel.aba_nomes_finais import criar_aba_nomes_finais
from src.excel.aba_nao_encontrados import criar_aba_nao_encontrados


def salvar_resultado(dados: list[dict], caminho: str) -> None:
    """
    Cria o workbook Excel com as 4 abas e salva no caminho especificado.

    Args:
        dados:   lista de dicts retornada por comparador.comparar_todos()
        caminho: caminho completo do arquivo a salvar (com timestamp)
    """
    os.makedirs(os.path.dirname(caminho), exist_ok=True)

    wb = Workbook()
    wb.remove(wb.active)   # remove a aba em branco criada por padrao

    criar_aba_configuracoes(wb)
    criar_aba_comparacao(wb, dados)
    criar_aba_nomes_finais(wb, dados, LIMIAR_SIMILARIDADE_PADRAO)
    criar_aba_nao_encontrados(wb, dados, LIMIAR_SIMILARIDADE_PADRAO)

    wb.active = wb[list(wb.sheetnames)[0]]  # abre na aba Configuracoes
    wb.save(caminho)
