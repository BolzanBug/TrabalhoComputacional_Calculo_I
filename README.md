# Calculadora Simbólica de Limites (Cálculo I)

Programa de terminal em Python para cálculo simbólico exato de limites (Cálculo I — Prof. Fernando Tosini).

Utiliza bibliotecas científicas e de terminal consolidadas:
- **[SymPy](https://www.sympy.org/)**: motor algébrico simbólico (`sympy.limit`), parser matemático e formatação 2D Unicode estilo escrita no papel (`sympy.pretty`).
- **[Rich](https://github.com/Textualize/rich)**: exibição limpa no terminal.
- **[Pytest](https://docs.pytest.org/)**: suíte automatizada de testes validada com os exercícios da pasta `docs/`.

> **Comportamento visual**: somente a **função de entrada** é renderizada em 2D como se escreve no papel (frações, expoentes, raízes e chaves por partes); a **saída** apresenta estritamente o valor do limite.

---

## Como rodar em outro computador (com WSL / Linux)

No terminal do WSL (Ubuntu/Debian) do outro computador, basta clonar o repositório e executar `./run.sh`:

```bash
git clone https://github.com/BolzanBug/TrabalhoComputacional_Calculo_I.git
cd TrabalhoComputacional_Calculo_I
./run.sh
```

> Na primeira execução, o `./run.sh` chama automaticamente o `./setup.sh`, que verifica o Python 3, instala `python3-venv` caso não exista no WSL, cria o ambiente virtual `.venv`, instala as dependências do `requirements.txt` e valida os testes.

Caso queira apenas preparar o ambiente manualmente sem abrir o modo interativo:

```bash
./setup.sh
```

---

## Como usar

### 1. Modo Interativo (recomendado)

```bash
./run.sh
```

Comandos disponíveis dentro do modo interativo:
- Digite qualquer função (ex.: `(x^2 - 3x + 2)/(4x^2 - 7x + 3)`), escolha a variável (`Enter` para `x`) e o ponto de tendência (ex.: `1`).
- `guia` *(ou `ajuda`)* — exibe uma tabela completa com **todos os casos únicos** de funções e pontos.
- `exemplos` — lista 15 exemplos reais extraídos das listas em `docs/`.
- `ex 1` (até `ex 15`) ou `ex todos` — executa exemplos prontos da pasta `docs/`.
- `sair` — encerra o programa.

> 📖 **Guia detalhado com todos os casos únicos e regras de ouro**: consulte o arquivo **[GUIA_DE_USO.md](GUIA_DE_USO.md)** ou rode `./run.sh --guia`.

### 2. Cálculo Direto via Linha de Comando

```bash
# Limite racional (indeterminação 0/0)
./run.sh "(x^2 - 3x + 2)/(4x^2 - 7x + 3)" 1

# Limite trigonométrico (aceita sen/tg em português ou sin/tan)
./run.sh "sen(3x)/(-2x)" 0

# Limite no infinito negativo com raiz cúbica real
./run.sh "x / cbrt(8x^3 + 2)" -oo

# Limite em ±∞
./run.sh "(sqrt(9x^2 + x - 1) - x - 1)/(x + 3)" +-oo

# Rodar todos os exemplos selecionados de docs/
./run.sh --exemplos
```

---

## Guia Rápido de Sintaxe

| Tipo | Como digitar |
| :--- | :--- |
| **Frações e potências** | `(x^2 - 4) / (x - 2)` (multiplicação implícita como `3x^2` e `(x-2)(x+3)` é aceita) |
| **Raízes** | `sqrt(x + 1)` (quadrada), `cbrt(8x^3 + 2)` (cúbica), `raiz(x, 4)` (n-ésima) |
| **Trigonométricas** | `sen(x)` / `sin(x)`, `cos(x)`, `tg(x)` / `tan(x)`, `cotg(x)`, `sen^2(2x)` |
| **Exponencial e Log** | `e^(6x)`, `ln(x)`, `log(x, 2)` |
| **Módulo** | `\|x - 1\|` ou `abs(x - 1)` |
| **Função por partes** | `{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }` |
| **Pontos de tendência** | `0`, `1`, `-2`, `1/2`, `pi/4`, `e`, `a` |
| **Limites laterais** | `2+` (pela direita), `2-` (pela esquerda), `0+`, `-1-` |
| **Limites no infinito** | `oo` (ou `inf`), `-oo` (ou `-inf`), `+-oo` (`±∞`) |

---

## Rodando a suíte de testes e saída completa (`docs/`)

Para executar os 445 testes automatizados cobrindo todas as 335 questões da lista, validação numérica independente (`mpmath`) e casos especiais:

```bash
.venv/bin/pytest -v
```

O arquivo **[saida_lista_limites.txt](saida_lista_limites.txt)** já contém todos os **335 limites** de `docs/Lista_limites_atualizada.docx` desenhados em 2D com seus resultados calculados pelo programa (gerado via `.venv/bin/python scripts/gerar_saida_lista.py`).
