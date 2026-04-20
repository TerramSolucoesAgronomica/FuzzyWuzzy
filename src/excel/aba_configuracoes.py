"""
aba_configuracoes.py
--------------------
Cria e formata a aba "Configuracoes" da planilha de resultado.

Contem:
    - Campo editavel de limiar de similaridade
    - Dropdowns SIM/NAO para ativar/desativar cada algoritmo
    - Tabela de referencia de interpretacao de scores
"""

from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation

from src.config import (
    NOME_ABA_CONFIGURACOES,
    LIMIAR_SIMILARIDADE_PADRAO,
)
from src.excel.estilos import (
    Cores, Fontes, Alinhamentos,
    fill, borda_fina, fonte_algoritmo_ativo,
)


# ──────────────────────────────────────────────────────────────────
# Dados de configuracao dos algoritmos
# ──────────────────────────────────────────────────────────────────

_ALGORITMOS = [
    (
        "ratio",
        "SIM",
        "Compara caractere a caractere na ordem exata. "
        "Ideal para erros de digitacao ('NEITZK' vs 'NEITZKE').",
    ),
    (
        "partial_ratio",
        "SIM",
        "Procura o nome menor como substring do maior. "
        "Cuidado: pode gerar falsos positivos para nomes muito curtos.",
    ),
    (
        "token_sort_ratio",
        "SIM",
        "Ordena as palavras antes de comparar. "
        "Ideal para nomes embaralhados ('SILVA JOAO' vs 'JOAO SILVA').",
    ),
    (
        "token_set_ratio",
        "SIM",
        "Verifica se os tokens do menor estao no maior. "
        "Ideal para razao social (LTDA, S.A.). "
        "Cuidado: retorna 100 quando um nome esta contido no outro.",
    ),
]

_LEGENDA_SCORES = [
    ("95 - 100%", "Quase certamente o mesmo nome (erro de digitacao)"),
    ("85 - 94%",  "Muito provavelmente o mesmo nome (palavra extra)"),
    ("70 - 84%",  "Possivelmente o mesmo nome (revisar manualmente)"),
    ("< 70%",     "Provavelmente nomes diferentes"),
]


# ──────────────────────────────────────────────────────────────────
# Funcao publica
# ──────────────────────────────────────────────────────────────────

def criar_aba_configuracoes(wb: Workbook) -> None:
    """
    Insere e formata a aba de configuracoes no workbook.
    Deve ser chamada antes de criar_aba_comparacao.
    """
    ws = wb.create_sheet(NOME_ABA_CONFIGURACOES, 0)
    ws.sheet_view.showGridLines = False

    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 44

    _criar_titulo(ws)
    _criar_secao_limiar(ws)
    _criar_secao_algoritmos(ws)
    _criar_secao_legenda(ws)
    _adicionar_validacoes(ws)


# ──────────────────────────────────────────────────────────────────
# Secoes internas
# ──────────────────────────────────────────────────────────────────

def _criar_titulo(ws) -> None:
    ws.merge_cells("A1:C1")
    c = ws["A1"]
    c.value = "CONFIGURACOES DE COMPARACAO DE NOMES"
    c.font  = Fontes.TITULO_GRANDE
    c.fill  = fill(Cores.TITULO_ESCURO)
    c.alignment = Alinhamentos.CENTRO
    ws.row_dimensions[1].height = 32

    ws.merge_cells("A2:C2")
    c = ws["A2"]
    c.value = (
        "Altere os valores abaixo e salve a planilha. "
        "Os resultados na aba 'Comparacao' atualizam automaticamente."
    )
    c.font  = Fontes.SUBTITULO
    c.fill  = fill(Cores.DESTAQUE_INFO)
    c.alignment = Alinhamentos.CENTRO
    ws.row_dimensions[2].height = 20


def _criar_secao_limiar(ws) -> None:
    ws.merge_cells("A3:C3")
    c = ws["A3"]
    c.value = "  LIMIAR DE SIMILARIDADE"
    c.font  = Fontes.SECAO
    c.fill  = fill(Cores.SECAO_CONFIG)
    c.alignment = Alinhamentos.ESQUERDA
    ws.row_dimensions[3].height = 22

    _linha_config(
        ws, 4,
        "Limiar (%)",
        LIMIAR_SIMILARIDADE_PADRAO,
        "Nomes com score FINAL >= este valor serao marcados como "
        "duplicata. Sugestao: entre 80 e 95.",
        ativo=None,
    )
    ws.row_dimensions[5].height = 6  # espaco visual


def _criar_secao_algoritmos(ws) -> None:
    ws.merge_cells("A6:C6")
    c = ws["A6"]
    c.value = "  ALGORITMOS ATIVOS"
    c.font  = Fontes.SECAO
    c.fill  = fill(Cores.SECAO_CONFIG)
    c.alignment = Alinhamentos.ESQUERDA
    ws.row_dimensions[6].height = 22

    ws.merge_cells("A7:C7")
    c = ws["A7"]
    c.value = (
        "Selecione SIM ou NAO para cada algoritmo. "
        "O score final sera o MAIOR entre os algoritmos ATIVOS."
    )
    c.font  = Fontes.NOTA
    c.fill  = fill(Cores.CAMPO_CONFIG)
    c.alignment = Alinhamentos.CENTRO
    ws.row_dimensions[7].height = 18

    for idx, (nome, valor, desc) in enumerate(_ALGORITMOS):
        _linha_config(ws, 8 + idx, nome, valor, desc, ativo=True)


def _criar_secao_legenda(ws) -> None:
    ws.row_dimensions[12].height = 8  # espaco visual

    ws.merge_cells("A13:C13")
    c = ws["A13"]
    c.value = "  REFERENCIA: INTERPRETACAO DOS SCORES"
    c.font  = Fontes.SECAO
    c.fill  = fill(Cores.SECAO_CONFIG)
    c.alignment = Alinhamentos.ESQUERDA
    ws.row_dimensions[13].height = 22

    for idx, (faixa, desc) in enumerate(_LEGENDA_SCORES):
        linha = 14 + idx
        ws.row_dimensions[linha].height = 18
        cor_fundo = Cores.LINHA_PAR if idx % 2 == 0 else Cores.LINHA_IMPAR

        for col, val, fonte, alin in [
            ("A", faixa, Fontes.BOLD,   Alinhamentos.CENTRO),
            ("B", "",   Fontes.NORMAL,  Alinhamentos.CENTRO),
            ("C", desc,  Fontes.NORMAL, Alinhamentos.ESQUERDA),
        ]:
            cell = ws[f"{col}{linha}"]
            cell.value     = val
            cell.font      = fonte
            cell.alignment = alin
            cell.fill      = fill(cor_fundo)
            cell.border    = borda_fina()


def _linha_config(ws, linha, label, valor, descricao, ativo) -> None:
    ws.row_dimensions[linha].height = 22

    ca = ws[f"A{linha}"]
    ca.value     = label
    ca.font      = Fontes.BOLD
    ca.fill      = fill(Cores.CAMPO_CONFIG)
    ca.alignment = Alinhamentos.ESQUERDA
    ca.border    = borda_fina()

    cb = ws[f"B{linha}"]
    cb.value  = valor
    cb.alignment = Alinhamentos.CENTRO
    cb.border = borda_fina()

    if ativo is None:
        # Campo numerico (limiar)
        cb.font = Fontes.BOLD
        cb.fill = fill(Cores.LIMIAR_FUNDO)
    else:
        eh_ativo = (valor == "SIM")
        cb.font = fonte_algoritmo_ativo(eh_ativo)
        cb.fill = fill(Cores.ATIVO if eh_ativo else Cores.INATIVO)

    cc = ws[f"C{linha}"]
    cc.value     = descricao
    cc.font      = Fontes.NOTA
    cc.fill      = fill(Cores.NOTA_CONFIG)
    cc.alignment = Alinhamentos.ESQUERDA
    cc.border    = borda_fina()


def _adicionar_validacoes(ws) -> None:
    dv_sim_nao = DataValidation(
        type="list",
        formula1='"SIM,NAO"',
        allow_blank=False,
        showDropDown=False,
    )
    dv_sim_nao.sqref = "B8:B11"
    ws.add_data_validation(dv_sim_nao)

    dv_limiar = DataValidation(
        type="whole",
        operator="between",
        formula1="0",
        formula2="100",
        allow_blank=False,
    )
    dv_limiar.sqref = "B4"
    ws.add_data_validation(dv_limiar)
