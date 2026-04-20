# FuzzyWuzzy — Padronização de Nomes de Clientes

Sistema de comparação e deduplicação de nomes de clientes utilizando os 4 algoritmos de similaridade da biblioteca **FuzzyWuzzy**. O sistema identifica nomes duplicados escritos de formas diferentes (ex: `ADAM NEITZK` e `ADAM NEITZKE`) e gera uma planilha Excel interativa com os resultados.

---

## Funcionalidades

- Comparação de nomes usando **4 algoritmos FuzzyWuzzy** simultaneamente
- **Score final dinâmico**: o usuário pode ativar/desativar cada algoritmo diretamente na planilha
- **Limiar configurável**: defina o percentual mínimo de similaridade para considerar nomes duplicados
- Planilha de resultado com **fórmulas Excel automáticas** — não precisa re-rodar o Python para testar diferentes configurações
- Nome do arquivo de resultado com **timestamp**, evitando sobrescrita
- Arquitetura modular com alta coesão e baixo acoplamento

---

## Os 4 Algoritmos

| Algoritmo | Descrição | Melhor para |
|---|---|---|
| `ratio` | Comparação caractere a caractere, na ordem exata | Erros de digitação (`NEITZK` vs `NEITZKE`) |
| `partial_ratio` | Busca o nome menor como substring do maior | Abreviações de nomes longos |
| `token_sort_ratio` | Ordena as palavras antes de comparar | Nomes embaralhados (`SILVA JOAO` vs `JOAO SILVA`) |
| `token_set_ratio` | Verifica se os tokens do menor estão no maior | Razão social (`LTDA`, `S.A.`) |

> **Score final** = `MAX` dos algoritmos ativos, calculado por fórmulas Excel que referenciam a aba de configurações.

---

## Estrutura do Projeto

```
NomesPadronizados/
├── main.py                       # Ponto de entrada — execute este arquivo
├── .gitignore
├── README.md
│
├── valores/                      # ⚠️ NÃO versionado (dados sensíveis)
│   ├── FonteVerdade.xlsx         # Planilha com os nomes padronizados (fonte da verdade)
│   └── ValoresComparados.xlsx    # Planilha com os nomes sem padronização
│
├── resultado/                    # ⚠️ NÃO versionado (gerado automaticamente)
│   └── resultado_comparacao_YYYYMMDD_HHMM.xlsx
│
└── src/
    ├── config.py                 # Caminhos, constantes e gerador de timestamp
    ├── comparador.py             # Lógica de comparação FuzzyWuzzy
    └── excel/
        ├── estilos.py            # Cores, fontes e bordas
        ├── aba_configuracoes.py  # Aba de configurações dinâmica
        ├── aba_comparacao.py     # Aba de dados e fórmulas
        └── writer.py             # Orquestrador de escrita Excel
```

---

## Planilhas Necessárias

Crie a pasta `valores/` na raiz do projeto e adicione:

| Arquivo | Coluna obrigatória | Descrição |
|---|---|---|
| `FonteVerdade.xlsx` | `Nome` | Nomes padronizados — fonte da verdade |
| `ValoresComparados.xlsx` | `nome_original` | Nomes sem padronização a comparar |

---

## Instalação

**Pré-requisitos:** Python 3.10+

```bash
pip install fuzzywuzzy python-Levenshtein openpyxl pandas
```

> `python-Levenshtein` é opcional mas acelera significativamente o FuzzyWuzzy.

---

## Como Usar

```bash
python main.py
```

O script irá:
1. Carregar os nomes de `valores/FonteVerdade.xlsx` e `valores/ValoresComparados.xlsx`
2. Comparar cada nome com todos os nomes da fonte da verdade (pode levar alguns minutos)
3. Gerar o arquivo `resultado/resultado_comparacao_YYYYMMDD_HHMM.xlsx`

---

## Resultado Gerado

A planilha de resultado tem **2 abas**:

### Aba: Configurações
Aberta automaticamente ao abrir o arquivo. Permite ajustar sem re-rodar o Python:

- **Limiar (%)**: percentual mínimo de similaridade para marcar como duplicata (padrão: 85%)
- **Algoritmos**: ative/desative cada um dos 4 algoritmos via dropdown `SIM/NAO`

### Aba: Comparação
9 colunas com os resultados:

| Coluna | Tipo | Conteúdo |
|---|---|---|
| Nome Comparado | Dado | Nome da planilha ValoresComparados |
| Fonte Verdade | Dado | Melhor match encontrado na FonteVerdade |
| ratio | Dado | Score do algoritmo 1 |
| partial_ratio | Dado | Score do algoritmo 2 |
| token_sort_ratio | Dado | Score do algoritmo 3 |
| token_set_ratio | Dado | Score do algoritmo 4 |
| **Score Final** | **Fórmula** | MAX dos algoritmos ativos |
| **Nome Mantido** | **Fórmula** | Nome da FonteVerdade (se duplicata) |
| **Nome Duplicado Removido** | **Fórmula** | Nome do ValoresComparados (se duplicata) |

> As colunas em **negrito** atualizam automaticamente ao alterar as configurações da aba Configurações.

---

## Observações

- **Nomes repetidos em "Nome Mantido"** são normais: vários nomes do ValoresComparados podem mapear para o mesmo nome da FonteVerdade.
- **Quanto maior o limiar**, mais conservador o sistema (menos duplicatas identificadas).
- Para ajustar sem re-processar, basta abrir a planilha de resultado e alterar os valores na aba Configurações.

---

## Tecnologias

- [Python 3.10+](https://www.python.org/)
- [FuzzyWuzzy](https://github.com/seatgeek/fuzzywuzzy) — comparação fuzzy de strings
- [python-Levenshtein](https://github.com/maxbachmann/Levenshtein) — acelerador do FuzzyWuzzy
- [openpyxl](https://openpyxl.readthedocs.io/) — geração e formatação de planilhas Excel
- [pandas](https://pandas.pydata.org/) — leitura das planilhas de entrada
