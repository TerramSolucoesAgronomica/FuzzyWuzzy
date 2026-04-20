"""
aba_comparacao.py
-----------------
Cria e formata a aba "Comparacao" da planilha de resultado.

Contem:
    - Cabecalho estilizado com 9 colunas
    - Dados estaticos: nome original, melhor match, 4 scores FuzzyWuzzy
    - Formulas Excel dinamicas: score final, nome mantido, nome removido
      (referenciam a aba Configuracoes automaticamente)
"""

from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from src.config import (
    NOME_ABA_COMPARACAO,
    CEL_LIMIAR,
    CEL_RATIO,
    CEL_PARTIAL,
    CEL_TOKEN_SORT,
    CEL_TOKEN_SET,
)
from src.excel.estilos import (
    Cores, Fontes, Alinhamentos,
    fill, borda_fina,
)


# ──────────────────────────────────────────────────────────────────
# Definicao das colunas
# ──────────────────────────────────────────────────────────────────

_COLUNAS = [
    # (titulo_cabecalho, largura, cor_cabecalho)
    ("Nome Comparado",                            32, Cores.CAB_ORIGINAL),
    ("Fonte Verdade",                             32, Cores.CAB_ORIGINAL),
    ("ratio\n(score)",                            14, Cores.CAB_RATIO),
    ("partial_ratio\n(score)",                    14, Cores.CAB_PARTIAL),
    ("token_sort_ratio\n(score)",                 16, Cores.CAB_TOKEN_SORT),
    ("token_set_ratio\n(score)",                  16, Cores.CAB_TOKEN_SET),
    ("Score Final\n(formula - veja Configs)",     16, Cores.CAB_FINAL),
    ("Nome Mantido\n(formula)",                   32, Cores.CAB_MANTIDO),
    ("Nome Duplicado Removido\n(formula)",        32, Cores.CAB_REMOVIDO),
]

# Indices de coluna (1-based) para facilitar referencia
_COL_NOME_ORIG   = 1
_COL_MATCH       = 2
_COL_RATIO       = 3
_COL_PARTIAL     = 4
_COL_TOKEN_SORT  = 5
_COL_TOKEN_SET   = 6
_COL_SCORE_FINAL = 7
_COL_MANTIDO     = 8
_COL_REMOVIDO    = 9


# ──────────────────────────────────────────────────────────────────
# Funcao publica
# ──────────────────────────────────────────────────────────────────

def criar_aba_comparacao(wb: Workbook, dados: list[dict]) -> None:
    """
    Insere e formata a aba de comparacao com dados e formulas.

    Args:
        wb: Workbook ja existente (com aba Configuracoes criada)
        dados: lista de dicts com chaves:
               nome_original, melhor_match,
               ratio, partial_ratio, token_sort_ratio, token_set_ratio
    """
    ws = wb.create_sheet(NOME_ABA_COMPARACAO, 1)
    ws.sheet_view.showGridLines = False
    ws.freeze_panes = "A2"

    _configurar_colunas(ws)
    _escrever_cabecalho(ws)
    _escrever_dados(ws, dados)


# ──────────────────────────────────────────────────────────────────
# Internos
# ──────────────────────────────────────────────────────────────────

def _configurar_colunas(ws) -> None:
    for col_idx, (_, largura, _) in enumerate(_COLUNAS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = largura


def _escrever_cabecalho(ws) -> None:
    ws.row_dimensions[1].height = 44

    for col_idx, (titulo, _, cor) in enumerate(_COLUNAS, start=1):
        c = ws.cell(row=1, column=col_idx, value=titulo)
        c.font      = Fontes.CABECALHO_DADOS
        c.fill      = fill(cor)
        c.alignment = Alinhamentos.CENTRO
        c.border    = borda_fina()


def _escrever_dados(ws, dados: list[dict]) -> None:
    for row_idx, linha in enumerate(dados, start=2):
        ws.row_dimensions[row_idx].height = 18
        cor_fundo = (
            Cores.LINHA_PAR if row_idx % 2 == 0 else Cores.LINHA_IMPAR
        )

        _escrever_dados_estaticos(ws, row_idx, linha, cor_fundo)
        _escrever_formulas(ws, row_idx)


def _escrever_dados_estaticos(ws, row_idx, linha, cor_fundo) -> None:
    """Escreve as 6 colunas de dados estaticos (A-F)."""
    valores = [
        (linha["nome_original"],    Alinhamentos.ESQUERDA),
        (linha["melhor_match"],     Alinhamentos.ESQUERDA),
        (linha["ratio"],            Alinhamentos.CENTRO),
        (linha["partial_ratio"],    Alinhamentos.CENTRO),
        (linha["token_sort_ratio"], Alinhamentos.CENTRO),
        (linha["token_set_ratio"],  Alinhamentos.CENTRO),
    ]
    for col_idx, (val, alin) in enumerate(valores, start=1):
        c = ws.cell(row=row_idx, column=col_idx, value=val)
        c.font      = Fontes.NORMAL
        c.fill      = fill(cor_fundo)
        c.alignment = alin
        c.border    = borda_fina()


def _escrever_formulas(ws, row_idx: int) -> None:
    """Escreve as 3 colunas de formulas (G-I) que referenciam Configuracoes."""
    r = row_idx
    c = get_column_letter

    # Col G — Score Final: MAX dos algoritmos ativos
    fg = ws.cell(row=r, column=_COL_SCORE_FINAL,
                 value=_formula_score_final(r))
    fg.font      = Fontes.FORMULA
    fg.fill      = fill(Cores.FORMULA_FUNDO)
    fg.alignment = Alinhamentos.CENTRO
    fg.border    = borda_fina()

    # Col H — Nome Mantido
    fh = ws.cell(row=r, column=_COL_MANTIDO,
                 value=_formula_nome_mantido(r))
    fh.font      = Fontes.FORMULA
    fh.fill      = fill(Cores.MANTIDO_FUNDO)
    fh.alignment = Alinhamentos.ESQUERDA
    fh.border    = borda_fina()

    # Col I — Nome Duplicado Removido
    fi = ws.cell(row=r, column=_COL_REMOVIDO,
                 value=_formula_nome_removido(r))
    fi.font      = Fontes.FORMULA
    fi.fill      = fill(Cores.REMOVIDO_FUNDO)
    fi.alignment = Alinhamentos.ESQUERDA
    fi.border    = borda_fina()


# ──────────────────────────────────────────────────────────────────
# Formulas Excel
# ──────────────────────────────────────────────────────────────────

def _formula_score_final(row: int) -> str:
    """
    MAX de cada score multiplicado por 1 (SIM) ou 0 (NAO).
    Funciona em qualquer versao do Excel sem Ctrl+Shift+Enter.
    """
    c = get_column_letter
    r = row
    cols = {
        "ratio":       c(_COL_RATIO),
        "partial":     c(_COL_PARTIAL),
        "token_sort":  c(_COL_TOKEN_SORT),
        "token_set":   c(_COL_TOKEN_SET),
    }
    return (
        f"=MAX("
        f"{cols['ratio']}{r}*({CEL_RATIO}=\"SIM\"),"
        f"{cols['partial']}{r}*({CEL_PARTIAL}=\"SIM\"),"
        f"{cols['token_sort']}{r}*({CEL_TOKEN_SORT}=\"SIM\"),"
        f"{cols['token_set']}{r}*({CEL_TOKEN_SET}=\"SIM\")"
        f")"
    )


def _formula_nome_mantido(row: int) -> str:
    """
    Se score >= limiar: usa o nome da Fonte Verdade (col B).
    Caso contrario: usa o Nome Comparado (col A).
    """
    g = f"{get_column_letter(_COL_SCORE_FINAL)}{row}"
    a = f"{get_column_letter(_COL_NOME_ORIG)}{row}"
    b = f"{get_column_letter(_COL_MATCH)}{row}"
    return (
        f"=IF({g}>={CEL_LIMIAR},{b},{a})"
    )


def _formula_nome_removido(row: int) -> str:
    """
    Se score >= limiar E nomes sao diferentes: marca o
    Nome Comparado (col A) como removido por duplicacao.
    Se nomes identicos (duplo exato): indica isso.
    Se score baixo: celula vazia.
    """
    g = f"{get_column_letter(_COL_SCORE_FINAL)}{row}"
    a = f"{get_column_letter(_COL_NOME_ORIG)}{row}"
    b = f"{get_column_letter(_COL_MATCH)}{row}"
    return (
        f"=IF({g}>={CEL_LIMIAR},"
        f'IF({a}={b},"duplo exato",{a}),'
        f'""'
        f")"
    )
