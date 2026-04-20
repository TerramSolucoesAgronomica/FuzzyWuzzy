"""
estilos.py
----------
Constantes visuais e funcoes helper de estilizacao para o Excel.
Centraliza todas as cores, fontes e bordas em um unico lugar.
"""

from openpyxl.styles import PatternFill, Font, Alignment, Border, Side


# ──────────────────────────────────────────────────────────────────
# Paleta de cores (hex sem #)
# ──────────────────────────────────────────────────────────────────

class Cores:
    # Cabecalhos principais
    TITULO_ESCURO    = "1F3864"
    SECAO_CONFIG     = "2E4057"

    # Fundos de dados
    LINHA_PAR        = "F0F4F8"
    LINHA_IMPAR      = "FFFFFF"
    CAMPO_CONFIG     = "E8EEF4"
    NOTA_CONFIG      = "FAFAFA"
    DESTAQUE_INFO    = "E3ECF5"
    LEGENDA_PAR      = "F0F4F8"

    # Fundos das colunas formula
    FORMULA_FUNDO    = "EAF3FB"
    MANTIDO_FUNDO    = "EBF5EB"
    REMOVIDO_FUNDO   = "FDECEA"

    # Estado dos algoritmos
    ATIVO            = "C6EFCE"
    INATIVO          = "FFCCCC"
    LIMIAR_FUNDO     = "DDEEFF"

    # Bordas
    BORDA            = "B0BEC5"

    # Cabecalhos das colunas de dados (Aba Comparacao)
    CAB_ORIGINAL     = "37474F"
    CAB_RATIO        = "1565C0"
    CAB_PARTIAL      = "6A1B9A"
    CAB_TOKEN_SORT   = "00695C"
    CAB_TOKEN_SET    = "BF360C"
    CAB_FINAL        = "1F3864"
    CAB_MANTIDO      = "1B5E20"
    CAB_REMOVIDO     = "B71C1C"

    # Texto
    BRANCO           = "FFFFFF"
    CINZA_MEDIO      = "555555"
    CINZA_CLARO      = "777777"
    AZUL_FORMULA     = "1565C0"
    VERDE_ATIVO      = "155724"
    VERMELHO_INATIVO = "C0392B"
    AZUL_TITULO      = "1F3864"


# ──────────────────────────────────────────────────────────────────
# Fontes
# ──────────────────────────────────────────────────────────────────

class Fontes:
    TITULO_GRANDE = Font(
        name="Calibri", bold=True, size=14, color=Cores.BRANCO
    )
    SECAO = Font(
        name="Calibri", bold=True, size=11, color=Cores.BRANCO
    )
    CABECALHO_DADOS = Font(
        name="Calibri", bold=True, size=10, color=Cores.BRANCO
    )
    NORMAL = Font(name="Calibri", size=10)
    BOLD   = Font(name="Calibri", bold=True, size=10)
    NOTA   = Font(
        name="Calibri", size=9, italic=True, color=Cores.CINZA_CLARO
    )
    SUBTITULO = Font(
        name="Calibri", size=10, color=Cores.CINZA_MEDIO
    )
    FORMULA = Font(
        name="Calibri", size=10, italic=True, color=Cores.AZUL_FORMULA
    )


# ──────────────────────────────────────────────────────────────────
# Alinhamentos
# ──────────────────────────────────────────────────────────────────

class Alinhamentos:
    CENTRO = Alignment(
        horizontal="center", vertical="center", wrap_text=True
    )
    ESQUERDA = Alignment(
        horizontal="left", vertical="center", wrap_text=True
    )


# ──────────────────────────────────────────────────────────────────
# Funcoes helper
# ──────────────────────────────────────────────────────────────────

def fill(cor_hex: str) -> PatternFill:
    """Cria um PatternFill solido com a cor hex fornecida."""
    return PatternFill("solid", fgColor=cor_hex)


def borda_fina() -> Border:
    """Cria uma borda fina em todos os lados."""
    lado = Side(style="thin", color=Cores.BORDA)
    return Border(left=lado, right=lado, top=lado, bottom=lado)


def fonte_algoritmo_ativo(ativo: bool) -> Font:
    """Retorna fonte colorida para indicar estado ativo/inativo."""
    cor = Cores.VERDE_ATIVO if ativo else Cores.VERMELHO_INATIVO
    return Font(name="Calibri", bold=True, size=11, color=cor)
