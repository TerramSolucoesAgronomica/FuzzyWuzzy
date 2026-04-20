"""
comparador.py
-------------
Logica de comparacao fuzzy de nomes usando FuzzyWuzzy.

Responsabilidades:
    - Calcular os 4 scores de similaridade
    - Encontrar o melhor match de um nome na lista de referencia
    - Orquestrar a comparacao de todos os nomes com log de progresso
"""

from typing import Callable
from fuzzywuzzy import fuzz


# ──────────────────────────────────────────────────────────────────
# Tipos
# ──────────────────────────────────────────────────────────────────

Scores = dict          # {"ratio": int, "partial_ratio": int, ...}
ResultadoLinha = dict  # {"nome_original": str, "melhor_match": str, ...scores}


# ──────────────────────────────────────────────────────────────────
# Calculo de scores
# ──────────────────────────────────────────────────────────────────

def calcular_scores(nome_a: str, nome_b: str) -> Scores:
    """
    Calcula os 4 algoritmos de similaridade do FuzzyWuzzy entre dois nomes.

    Returns:
        dict com chaves: ratio, partial_ratio, token_sort_ratio, token_set_ratio
    """
    return {
        "ratio":          fuzz.ratio(nome_a, nome_b),
        "partial_ratio":  fuzz.partial_ratio(nome_a, nome_b),
        "token_sort_ratio": fuzz.token_sort_ratio(nome_a, nome_b),
        "token_set_ratio":  fuzz.token_set_ratio(nome_a, nome_b),
    }


def encontrar_melhor_match(
    nome: str,
    lista_referencia: list[str],
) -> ResultadoLinha:
    """
    Compara um nome contra todos os nomes da lista de referencia e
    retorna o nome com maior score maximo entre os 4 algoritmos,
    junto com todos os scores individuais.

    Args:
        nome: nome a ser comparado
        lista_referencia: lista de nomes da fonte da verdade

    Returns:
        dict com: nome_original, melhor_match, ratio,
                  partial_ratio, token_sort_ratio, token_set_ratio
    """
    melhor_score = -1
    melhor_match = ""
    melhor_scores: Scores = {}

    for referencia in lista_referencia:
        scores = calcular_scores(nome, referencia)
        score_max = max(scores.values())
        if score_max > melhor_score:
            melhor_score = score_max
            melhor_match = referencia
            melhor_scores = scores

    return {
        "nome_original":    nome,
        "melhor_match":     melhor_match,
        "ratio":            melhor_scores.get("ratio", 0),
        "partial_ratio":    melhor_scores.get("partial_ratio", 0),
        "token_sort_ratio": melhor_scores.get("token_sort_ratio", 0),
        "token_set_ratio":  melhor_scores.get("token_set_ratio", 0),
    }


# ──────────────────────────────────────────────────────────────────
# Comparacao em lote
# ──────────────────────────────────────────────────────────────────

def comparar_todos(
    nomes_comparacao: list[str],
    nomes_referencia: list[str],
    callback_progresso: Callable[[int, int], None] | None = None,
) -> list[ResultadoLinha]:
    """
    Compara todos os nomes da lista de comparacao contra a lista de
    referencia, retornando uma lista de resultados.

    Args:
        nomes_comparacao: nomes a serem comparados (ValoresComparados)
        nomes_referencia: nomes da fonte da verdade (FonteVerdade)
        callback_progresso: funcao opcional chamada a cada 100 itens
                            com (atual, total) como argumentos

    Returns:
        Lista de dicts com nome_original, melhor_match e os 4 scores
    """
    resultados: list[ResultadoLinha] = []
    total = len(nomes_comparacao)

    for i, nome in enumerate(nomes_comparacao, start=1):
        resultado = encontrar_melhor_match(nome, nomes_referencia)
        resultados.append(resultado)

        if callback_progresso and (i % 100 == 0 or i == total):
            callback_progresso(i, total)

    return resultados
