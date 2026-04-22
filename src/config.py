"""
config.py
---------
Centraliza todos os caminhos de arquivo, nomes de colunas e
constantes de negocio do sistema de comparacao de nomes.
"""

import os
from datetime import datetime

# ──────────────────────────────────────────────────────────────────
# Caminhos de arquivo
# ──────────────────────────────────────────────────────────────────

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ARQUIVO_FONTE_VERDADE = os.path.join(
    BASE_DIR, "valores", "FonteVerdade.xlsx"
)

ARQUIVO_VALORES_COMPARADOS = os.path.join(
    BASE_DIR, "valores", "NomeComparado.xlsx"
)

PASTA_RESULTADO = os.path.join(BASE_DIR, "resultado")

# ──────────────────────────────────────────────────────────────────
# Nomes das colunas nas planilhas de entrada
# ──────────────────────────────────────────────────────────────────

COLUNA_FONTE_VERDADE       = "Nome"
COLUNA_VALORES_COMPARADOS  = "Nome"

# ──────────────────────────────────────────────────────────────────
# Parametros de negocio
# ──────────────────────────────────────────────────────────────────

LIMIAR_SIMILARIDADE_PADRAO = 85   # valor inicial na aba Configuracoes

# ──────────────────────────────────────────────────────────────────
# Nomes das abas do Excel de saida
# ──────────────────────────────────────────────────────────────────

NOME_ABA_CONFIGURACOES   = "Configuracoes"
NOME_ABA_COMPARACAO      = "Comparacao"
NOME_ABA_NOMES_FINAIS    = "NomesFinais"
NOME_ABA_NAO_ENCONTRADOS = "NaoEncontrados"

# Celulas fixas da aba Configuracoes (referenciadas pelas formulas)
CEL_LIMIAR = f"'{NOME_ABA_CONFIGURACOES}'!$B$4"
CEL_RATIO = f"'{NOME_ABA_CONFIGURACOES}'!$B$8"
CEL_PARTIAL = f"'{NOME_ABA_CONFIGURACOES}'!$B$9"
CEL_TOKEN_SORT = f"'{NOME_ABA_CONFIGURACOES}'!$B$10"
CEL_TOKEN_SET = f"'{NOME_ABA_CONFIGURACOES}'!$B$11"


# ──────────────────────────────────────────────────────────────────
# Funcoes utilitarias
# ──────────────────────────────────────────────────────────────────

def gerar_caminho_resultado() -> str:
    """Gera o caminho completo do arquivo de resultado com timestamp."""
    ts = datetime.now().strftime("%Y%m%d_%H%M")
    nome = f"resultado_comparacao_{ts}.xlsx"
    return os.path.join(PASTA_RESULTADO, nome)
