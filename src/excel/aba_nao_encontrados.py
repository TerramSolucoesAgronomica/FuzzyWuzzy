"""
aba_nao_encontrados.py
-----------------------
Cria a aba "NaoEncontrados" da planilha de resultado.

Contem os nomes da tabela ValoresComparados que nao obtiveram
um match confiavel na FonteVerdade (score maximo < limiar).

Colunas exibidas:
    - Nome Comparado  (nome_original)
    - Melhor Tentativa (melhor_match encontrado, mesmo que insuficiente)
    - ratio | partial_ratio | token_sort_ratio | token_set_ratio
    - Score Maximo (para facilitar triagem manual)

Observacao: para refletir uma alteracao de limiar feita na aba
Configuracoes, execute o script novamente.
"""

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from src.config import NOME_ABA_NAO_ENCONTRADOS
from src.excel.estilos import Cores, Fontes, Alinhamentos, fill, borda_fina


_COLUNAS = [
    # (titulo, largura, cor_cabecalho)
    ("Nome Comparado",   32, Cores.CAB_ORIGINAL),
    ("Melhor Tentativa", 32, Cores.CAB_ORIGINAL),
    ("ratio",            12, Cores.CAB_RATIO),
    ("partial_ratio",    14, Cores.CAB_PARTIAL),
    ("token_sort_ratio", 16, Cores.CAB_TOKEN_SORT),
    ("token_set_ratio",  16, Cores.CAB_TOKEN_SET),
    ("Score Máximo",     14, Cores.CAB_REMOVIDO),
]


def criar_aba_nao_encontrados(
    wb: Workbook,
    dados: list[dict],
    limiar: int,
) -> None:
    """
    Insere a aba NaoEncontrados com os nomes sem match confiavel.

    Args:
        wb:      Workbook ja existente
        dados:   lista de dicts retornada por comparador.comparar_todos()
        limiar:  score minimo para considerar um match valido (ex: 85)

    Example:
        criar_aba_nao_encontrados(wb, dados, limiar=85)
    """
    nao_encontrados = _filtrar_nao_encontrados(dados, limiar)

    ws = wb.create_sheet(NOME_ABA_NAO_ENCONTRADOS)
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"

    _configurar_colunas(ws)
    _escrever_cabecalho(ws, limiar, len(nao_encontrados))
    _escrever_linhas(ws, nao_encontrados)


def _filtrar_nao_encontrados(dados: list[dict], limiar: int) -> list[dict]:
    """Retorna linhas onde o score maximo ficou abaixo do limiar."""
    resultado = []
    for linha in dados:
        score_max = max(
            linha["ratio"],
            linha["partial_ratio"],
            linha["token_sort_ratio"],
            linha["token_set_ratio"],
        )
        if score_max < limiar:
            resultado.append({**linha, "_score_max": score_max})
    return resultado


def _configurar_colunas(ws) -> None:
    for idx, (_, largura, _) in enumerate(_COLUNAS, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = largura


def _escrever_cabecalho(ws, limiar: int, total: int) -> None:
    ws.row_dimensions[1].height = 40
    for col_idx, (titulo, _, cor) in enumerate(_COLUNAS, start=1):
        texto = (
            f"NOMES NÃO ENCONTRADOS  ({total} registros | limiar={limiar})"
            if col_idx == 1 else titulo
        )
        c = ws.cell(row=1, column=col_idx, value=texto)
        c.font      = Fontes.CABECALHO_DADOS
        c.fill      = fill(Cores.CAB_REMOVIDO if col_idx == 1 else cor)
        c.alignment = Alinhamentos.CENTRO
        c.border    = borda_fina()


def _escrever_linhas(ws, linhas: list[dict]) -> None:
    for row_idx, linha in enumerate(linhas, start=2):
        ws.row_dimensions[row_idx].height = 18
        cor = Cores.LINHA_PAR if row_idx % 2 == 0 else Cores.LINHA_IMPAR
        valores = [
            (linha["nome_original"],    Alinhamentos.ESQUERDA),
            (linha["melhor_match"],     Alinhamentos.ESQUERDA),
            (linha["ratio"],            Alinhamentos.CENTRO),
            (linha["partial_ratio"],    Alinhamentos.CENTRO),
            (linha["token_sort_ratio"], Alinhamentos.CENTRO),
            (linha["token_set_ratio"],  Alinhamentos.CENTRO),
            (linha["_score_max"],       Alinhamentos.CENTRO),
        ]
        for col_idx, (val, alin) in enumerate(valores, start=1):
            c = ws.cell(row=row_idx, column=col_idx, value=val)
            c.font      = Fontes.NORMAL
            c.fill      = fill(cor)
            c.alignment = alin
            c.border    = borda_fina()
