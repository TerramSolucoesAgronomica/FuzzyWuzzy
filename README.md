# FuzzyWuzzy — Padronização de Nomes de Clientes

Sistema de comparação e deduplicação de nomes de clientes utilizando os 4 algoritmos de similaridade da biblioteca **FuzzyWuzzy**. O sistema identifica nomes duplicados escritos de formas diferentes (ex: `ADAM NEITZK` e `ADAM NEITZKE`) e gera uma planilha Excel interativa com os resultados.

---

## Os 4 Algoritmos de Similaridade

### 1. `ratio` — Razão de Edição (Levenshtein)

**Fórmula:**
```
ratio = (2 × M) / (|A| + |B|) × 100

Onde:
  M   = número de caracteres em comum na sequência (matches)
  |A| = comprimento da string A
  |B| = comprimento da string B
```

**Exemplo passo a passo:**
```
A: ADAM NEITZK     (11 caracteres)
B: ADAM NEITZKE    (12 caracteres)

Algoritmo de Levenshtein compara char a char:
  A D A M   N E I T Z K _
  A D A M   N E I T Z K E

Matchs encontrados na sequência:  M = 11 (todos da string A coincidem)
Total de caracteres:              |A| + |B| = 11 + 12 = 23

Cálculo:
  ratio = (2 × 11) / 23 × 100
        = 22 / 23 × 100
        = 0,9565 × 100
        = 95,65 → arredondado para 96
```

**Por que 96 e não 100?** Porque a string B tem 1 caractere a mais ("E"), então o denominador é ligeiramente maior que o numerador.

**Melhor cenário:** erros de digitação, letras trocadas, letras a mais ou faltando no meio ou fim.  
**Falso positivo / limitação:** strings de comprimentos similares e com muitas letras em comum podem ter score alto mesmo sendo nomes diferentes. Ex: `GUILHERME` vs `GUILHERMI` = 94, mas são nomes distintos.

---

### 2. `partial_ratio` — Melhor Substring

**Fórmula:**
```
partial_ratio = MAX(ratio(A, substring_B[i : i + |A|]))  para todo i

Onde:
  |A|              = comprimento da string menor
  substring_B[i:]  = janela deslizante de tamanho |A| dentro de B
```

**Exemplo passo a passo:**
```
A (menor): JOAO SILVA          (10 caracteres)
B (maior): JOAO SILVA SANTOS   (17 caracteres)

Janelas de 10 caracteres testadas dentro de B:
  i=0:  "JOAO SILVA"    → ratio("JOAO SILVA", "JOAO SILVA") = (2×10)/(10+10)×100 = 100
  i=1:  "OAO SILVA S"   → ratio = bem menor
  i=2:  "AO SILVA SA"   → ratio = bem menor
  ...   (continua até i=7)
  i=7:  "A SANTOS"      → ratio = muito baixo

Resultado: partial_ratio = MAX de todas as janelas = 100
```

**Por que 100?** Porque a string menor ("JOAO SILVA") é encontrada exatamente como uma janela dentro da string maior.

**Melhor cenário:** um nome está contido dentro de outro (ex: `TERRAM` vs `TERRAM SOLUÇÕES LTDA`).  
**Falso positivo / limitação:** ⚠️ Nomes curtos são perigosos. `SA` vs `TERRAM SA` = 100 porque "SA" é encontrado no final. Use com cuidado para nomes com menos de 5 caracteres.

---

### 3. `token_sort_ratio` — Ordena e Compara

**Fórmula:**
```
token_sort_ratio = ratio(sort(tokens(A)), sort(tokens(B)))

Passos:
  1. Dividir cada string em tokens (palavras separadas por espaço)
  2. Ordenar os tokens de cada string em ordem alfabética
  3. Reconstruir as strings com os tokens ordenados
  4. Aplicar ratio normal entre as strings reconstruídas
```

**Exemplo passo a passo:**
```
A original: "SILVA JOAO ANTONIO"
B original: "JOAO ANTONIO SILVA"

Passo 1 - Tokens:
  A: ["SILVA", "JOAO", "ANTONIO"]
  B: ["JOAO", "ANTONIO", "SILVA"]

Passo 2 - Ordenação alfabética:
  A ordenada: ["ANTONIO", "JOAO", "SILVA"]
  B ordenada: ["ANTONIO", "JOAO", "SILVA"]

Passo 3 - Reconstrução:
  A: "ANTONIO JOAO SILVA"   (18 caracteres)
  B: "ANTONIO JOAO SILVA"   (18 caracteres)

Passo 4 - ratio:
  M = 18, |A| = 18, |B| = 18
  ratio = (2 × 18) / (18 + 18) × 100 = 36/36 × 100 = 100
```

**Por que 100?** Após ordenar, as strings ficam idênticas, portanto ratio = 100.

**Melhor cenário:** nomes com as mesmas palavras em ordens diferentes — muito comum quando nome e sobrenome estão invertidos.  
**Falso positivo / limitação:** não distingue nomes parecidos com palavras diferentes. `JOAO SILVA LIMA` e `LIMA JOAO SOUSA` terão um score moderado (não 100), mas pode confundir nomes com poucas palavras.

---

### 4. `token_set_ratio` — Interseção de Conjuntos

**Fórmula:**
```
token_set_ratio = MAX(ratio(t0, t0+t1), ratio(t0, t0+t2), ratio(t0+t1, t0+t2))

Onde:
  t0 = tokens em comum entre A e B (interseção), ordenados
  t1 = tokens exclusivos de A, ordenados
  t2 = tokens exclusivos de B, ordenados
  t0+t1 = concat de interseção + exclusivos de A
  t0+t2 = concat de interseção + exclusivos de B
```

**Exemplo passo a passo:**
```
A: "TERRAM SOLUÇÕES AGRONOMICAS LTDA"
B: "TERRAM LTDA"

Tokens de A: {TERRAM, SOLUÇÕES, AGRONOMICAS, LTDA}
Tokens de B: {TERRAM, LTDA}

Cálculo das partes:
  t0 (interseção, ordenada) = "LTDA TERRAM"
  t1 (exclusivos de A)       = "AGRONOMICAS SOLUÇÕES"
  t2 (exclusivos de B)       = ""  (B não tem exclusivos)

Três strings para comparar:
  X1 = t0          = "LTDA TERRAM"
  X2 = t0 + " " t1 = "LTDA TERRAM AGRONOMICAS SOLUÇÕES"
  X3 = t0 + " " t2 = "LTDA TERRAM"

Cálculos de ratio:
  ratio(X1, X2) = ratio("LTDA TERRAM", "LTDA TERRAM AGRONOMICAS SOLUÇÕES")
                = (2×11)/(11+35)×100 = 22/46×100 = 47,8 → 48

  ratio(X1, X3) = ratio("LTDA TERRAM", "LTDA TERRAM")
                = (2×11)/(11+11)×100 = 22/22×100 = 100

  ratio(X2, X3) = mesmo de X1 com X2 = 48

token_set_ratio = MAX(48, 100, 48) = 100
```

**Por que 100?** Porque todos os tokens de B estão presentes em A. A interseção é igual a B completo, então uma das combinações produz strings idênticas.

**Melhor cenário:** razão social com/sem complementos (`LTDA`, `S.A.`, `ME`, `EPP`) ou quando um nome é subconjunto exato do outro.  
**Falso positivo / limitação:** ⚠️ Retorna 100 sempre que todos os tokens de uma string estão presentes na outra. `JOAO` vs `JOAO MARIA ANTONELLA SILVA` = 100, mesmo sendo claramente diferentes.


---

## Como Funciona a Comparação

O sistema realiza uma **comparação N × M**: cada nome da planilha `NomeComparado.xlsx` é testado contra **todos** os nomes da `FonteVerdade.xlsx`. Para cada par, os 4 algoritmos são calculados simultaneamente.

```
NomeComparado.xlsx:   1.776 nomes
FonteVerdade.xlsx:    1.455 nomes

Pares testados:      1.776 × 1.455 = 2.584.080 combinações
Scores calculados:   2.584.080 × 4 algoritmos = 10.336.320 cálculos
```

Todo esse processamento acontece **em memória, na execução do Python** — nenhum dado intermediário é persistido em disco.

**O que aparece na planilha de resultado?**  
Para cada nome do `NomeComparado.xlsx`, apenas **1 linha** é registrada: a do nome da `FonteVerdade.xlsx` que obteve o **maior score máximo** (entre os 4 algoritmos) dentre todas as 1.455 comparações. As 1.454 comparações perdedoras são descartadas, mantendo a planilha enxuta.

---

## Estrutura do Projeto

```
NomesPadronizados/
├── main.py                         # Ponto de entrada — execute este arquivo
├── .gitignore
├── README.md
│
├── valores/                        # Planilhas de entrada (versionadas)
│   ├── FonteVerdade.xlsx           # Nomes padronizados (fonte da verdade)
│   └── NomeComparado.xlsx          # Nomes a padronizar
│
├── resultado/                      # Gerado automaticamente (xlsx não versionados)
│   └── resultado_comparacao_YYYYMMDD_HHMM.xlsx
│
└── src/
    ├── config.py                   # Caminhos, constantes e gerador de timestamp
    ├── comparador.py               # Lógica de comparação FuzzyWuzzy
    └── excel/
        ├── estilos.py              # Cores, fontes e bordas
        ├── aba_configuracoes.py    # Aba de configurações dinâmica
        ├── aba_comparacao.py       # Aba de dados e fórmulas
        ├── aba_nomes_finais.py     # Aba com lista final de nomes únicos
        ├── aba_nao_encontrados.py  # Aba com nomes sem match confiável
        └── writer.py               # Orquestrador de escrita Excel
```

---

## Planilhas Necessárias

Crie a pasta `valores/` na raiz do projeto e adicione:

| Arquivo | Coluna obrigatória | Descrição |
|---|---|---|
| `FonteVerdade.xlsx` | `Nome` | Nomes padronizados — fonte da verdade |
| `NomeComparado.xlsx` | `Nome` | Nomes sem padronização a comparar |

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
1. Carregar os nomes de `valores/FonteVerdade.xlsx` e `valores/NomeComparado.xlsx`
2. Comparar cada nome com todos os nomes da fonte da verdade (pode levar alguns minutos)
3. Gerar o arquivo `resultado/resultado_comparacao_YYYYMMDD_HHMM.xlsx`

---

## Resultado Gerado

A planilha de resultado tem **4 abas**:

### Aba: Configurações
Aberta automaticamente ao abrir o arquivo. Permite ajustar sem re-rodar o Python:

- **Limiar (%)**: percentual mínimo de similaridade para marcar como duplicata (padrão: 85%)
- **Algoritmos**: ative/desative cada um dos 4 algoritmos via dropdown `SIM/NAO`

### Aba: Comparação
Uma linha por nome do `NomeComparado.xlsx`, com 9 colunas:

| Coluna | Tipo | Conteúdo |
|---|---|---|
| Nome Comparado | Dado | Nome da planilha NomeComparado |
| Fonte Verdade | Dado | Melhor match encontrado na FonteVerdade |
| ratio | Dado | Score do algoritmo 1 |
| partial_ratio | Dado | Score do algoritmo 2 |
| token_sort_ratio | Dado | Score do algoritmo 3 |
| token_set_ratio | Dado | Score do algoritmo 4 |
| **Score Final** | **Fórmula** | MAX dos algoritmos ativos |
| **Nome Mantido** | **Fórmula** | Nome da FonteVerdade (se score ≥ limiar) |
| **Nome Duplicado Removido** | **Fórmula** | Nome do NomeComparado (se duplicata confirmada) |

> As colunas em **negrito** atualizam automaticamente ao alterar as configurações da aba Configurações.

### Aba: NomesFinais
Lista única e ordenada (A→Z) com os **nomes finais dos clientes**, após deduplicação:
- Score ≥ limiar → usa o nome da Fonte da Verdade (padronizado)
- Score < limiar → mantém o nome original

> Gerada estaticamente no momento da execução. Para refletir um novo limiar, altere `LIMIAR_SIMILARIDADE_PADRAO` em `src/config.py` e re-execute.

### Aba: NaoEncontrados
Nomes do `NomeComparado.xlsx` que **não obtiveram match confiável** (score máximo < limiar). Exibe os 4 scores e o score máximo para facilitar triagem manual.

> Gerada estaticamente. Mesma observação da aba NomesFinais.

---

## Observações

- **Nomes repetidos em "Nome Mantido"** são normais: vários nomes do NomeComparado podem mapear para o mesmo nome da FonteVerdade.
- **Quanto maior o limiar**, mais conservador o sistema (menos duplicatas identificadas).
- **⚠️ Atualização Dinâmica vs Estática:** 
  - Se você alterar as configurações diretamente na planilha (aba Configurações), **APENAS** as colunas da aba `Comparação` (Score Final, Nome Mantido e Nome Removido) serão atualizadas em tempo real, pois usam fórmulas do Excel.
  - Para as abas `NomesFinais` e `NaoEncontrados` refletirem um novo limiar ou novos algoritmos, você precisará alterar os valores padrão (`LIMIAR_SIMILARIDADE_PADRAO`) diretamente dentro de `src/config.py` e executar o script `=python main.py=` novamente.

---

## Tecnologias

- [Python 3.10+](https://www.python.org/)
- [FuzzyWuzzy](https://github.com/seatgeek/fuzzywuzzy) — comparação fuzzy de strings
- [python-Levenshtein](https://github.com/maxbachmann/Levenshtein) — acelerador do FuzzyWuzzy
- [openpyxl](https://openpyxl.readthedocs.io/) — geração e formatação de planilhas Excel
- [pandas](https://pandas.pydata.org/) — leitura das planilhas de entrada
