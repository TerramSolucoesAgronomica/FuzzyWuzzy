"""
aba_nomes_finais.py
-------------------
Cria a aba "NomesFinais" da planilha de resultado.

Contem a lista final de nomes dos clientes, gerada estaticamente
no momento da execucao do script, usando o limiar configurado.

Logica de escolha do nome final por linha:
    score >= limiar  ->  usa melhor_match (nome da Fonte da Verdade)
    score < limiar   ->  usa nome_original (mantido como esta)

Apos escolha: deduplicacao + ordenacao alfabetica.

Observacao: para refletir uma alteracao de limiar feita na aba
Configuracoes, execute o script novamente.
"""

from openpyxl import Workbook

from src.config import NOME_ABA_NOMES_FINAIS
from src.excel.estilos import Cores, Fontes, Alinhamentos, fill, borda_fina


def criar_aba_nomes_finais(
    wb: Workbook,
    dados: list[dict],
    limiar: int,
) -> None:
    """
    Insere a aba NomesFinais com a lista unica e ordenada de nomes finais.

    Args:
        wb:      Workbook ja existente
        dados:   lista de dicts retornada por comparador.comparar_todos()
        limiar:  score minimo para considerar um match valido (ex: 85)

    Example:
        criar_aba_nomes_finais(wb, dados, limiar=85)
    """
    nomes = _calcular_nomes_finais(dados, limiar)

    ws = wb.create_sheet(NOME_ABA_NOMES_FINAIS)
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"
    ws.column_dimensions["A"].width = 40

    _escrever_cabecalho(ws, limiar, len(nomes))
    _escrever_nomes(ws, nomes)


def _calcular_nomes_finais(dados: list[dict], limiar: int) -> list[str]:
    """
    Para cada linha escolhe o nome final e retorna a lista unica ordenada.

    score >= limiar  ->  melhor_match (Fonte da Verdade)
    score < limiar   ->  nome_original (mantido sem alteracao)
    """
    nomes: set[str] = set()
    for linha in dados:
        score_max = max(
            linha["ratio"],
            linha["partial_ratio"],
            linha["token_sort_ratio"],
            linha["token_set_ratio"],
        )
        nome = linha["melhor_match"] if score_max >= limiar else linha["nome_original"]
        nomes.add(nome)
    return sorted(nomes)


def _escrever_cabecalho(ws, limiar: int, total: int) -> None:
    ws.row_dimensions[1].height = 40
    titulo = f"NOMES FINAIS DOS CLIENTES  ({total} únicos | limiar={limiar})"
    c = ws.cell(row=1, column=1, value=titulo)
    c.font      = Fontes.CABECALHO_DADOS
    c.fill      = fill(Cores.CAB_MANTIDO)
    c.alignment = Alinhamentos.CENTRO
    c.border    = borda_fina()


def _escrever_nomes(ws, nomes: list[str]) -> None:
    for idx, nome in enumerate(nomes, start=2):
        ws.row_dimensions[idx].height = 18
        cor = Cores.LINHA_PAR if idx % 2 == 0 else Cores.LINHA_IMPAR
        c = ws.cell(row=idx, column=1, value=nome)
        c.font      = Fontes.NORMAL
        c.fill      = fill(cor)
        c.alignment = Alinhamentos.ESQUERDA
        c.border    = borda_fina()
