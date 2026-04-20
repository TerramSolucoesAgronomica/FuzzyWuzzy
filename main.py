"""
main.py
-------
Ponto de entrada do sistema de comparacao fuzzy de nomes.

Fluxo:
    1. Carrega nomes da FonteVerdade e da ValoresComparados
    2. Compara todos os nomes usando FuzzyWuzzy
    3. Salva planilha Excel com scores e configuracoes dinamicas
"""

import pandas as pd

from src import config
from src.comparador import comparar_todos
from src.excel.writer import salvar_resultado


def _log(msg: str) -> None:
    print(msg, flush=True)


def _carregar_nomes(caminho: str, coluna: str) -> list[str]:
    """Le um arquivo Excel e retorna a coluna especificada como lista de strings."""
    df = pd.read_excel(caminho, dtype=str)
    return (
        df[coluna]
        .dropna()
        .str.strip()
        .str.upper()
        .tolist()
    )


def _callback_progresso(atual: int, total: int) -> None:
    _log(f"  Progresso: {atual}/{total}")


def main() -> None:
    _log("Carregando planilhas...")

    nomes_verdade = _carregar_nomes(
        config.ARQUIVO_FONTE_VERDADE,
        config.COLUNA_FONTE_VERDADE,
    )
    nomes_comparacao = _carregar_nomes(
        config.ARQUIVO_VALORES_COMPARADOS,
        config.COLUNA_VALORES_COMPARADOS,
    )

    _log(f"  Fonte da verdade : {len(nomes_verdade)} nomes")
    _log(f"  A comparar       : {len(nomes_comparacao)} nomes")
    _log("\nComparando nomes... (pode demorar alguns minutos)")

    dados = comparar_todos(
        nomes_comparacao,
        nomes_verdade,
        callback_progresso=_callback_progresso,
    )

    caminho = config.gerar_caminho_resultado()
    _log("\nGerando planilha Excel...")
    salvar_resultado(dados, caminho)

    import os
    nome_arquivo = os.path.basename(caminho)
    _log("\nConcluido!")
    _log(f"  Total comparado  : {len(dados)}")
    _log(f"  Arquivo gerado   : {nome_arquivo}")
    _log(f"  Caminho completo : {caminho}")


if __name__ == "__main__":
    main()
