# Guia Completo de Uso — Todos os Casos Únicos

Você também pode consultar este guia direto dentro do programa digitando **`guia`** no modo interativo ou rodando `./run.sh --guia`.

---

## As 3 Regras de Ouro (Evite 99% dos Erros de Digitação)

1. **Frações com soma/subtração precisam de parênteses `(...)` ou colchetes `[...]`**:
   - Correto: `(x^2 - 4) / (x - 2)` $\longrightarrow \dfrac{x^2 - 4}{x - 2}$
   - Cuidado: `x^2 - 4 / x - 2` sem parênteses significa $x^2 - \dfrac{4}{x} - 2$ (pela prioridade da divisão!).
2. **Expoentes compostos precisam de parênteses `^(...)`**:
   - Correto: `e^(6x)`, `2^(x + 1)`, `x^(-2/3)` $\longrightarrow e^{6x},\; 2^{x+1},\; x^{-2/3}$
   - Cuidado: `e^6x` sem parênteses significa $(e^6) \cdot x$.
3. **Multiplicação implícita já é aceita automaticamente**:
   - Você pode escrever tanto `3x^2`, `2sen(x)`, `(x - 2)(x + 3)` quanto `3*x^2`, `2*sen(x)`, `(x - 2)*(x + 3)`.

---

## 1. Casos Únicos de Funções (Como Digitar Cada Tipo)

### A) Polinômios, Frações e Potências
| No papel | Como digitar na calculadora | Ponto sugerido | Limite |
| :--- | :--- | :---: | :---: |
| $3x + 4$ | `3x + 4` | `4` | `16` |
| $\dfrac{x^2 - 3x + 2}{4x^2 - 7x + 3}$ | `(x^2 - 3x + 2) / (4x^2 - 7x + 3)` | `1` | `-1` |
| $\dfrac{(x - 2)(x + 3)}{4 - x^2}$ | `(x - 2)(x + 3) / (4 - x^2)` | `2` | `-5/4` |
| $\dfrac{[(x + 3)^2 - 16]}{x^2 - 1}$ | `[(x + 3)^2 - 16] / (x^2 - 1)` | `1` | `4` |
| $\dfrac{\frac{1}{x + 2} - \frac{1}{2}}{x}$ *(fração composta)* | `(1/(x + 2) - 1/2) / x` | `0` | `-1/4` |
| $\dfrac{x - 3}{\frac{1}{x^2} - \frac{1}{9}}$ | `(x - 3) / (1/x^2 - 1/9)` | `3` | `-27/2` |
| $x^{-2/3} + 6$ *(expoente negativo/fração)* | `x^(-2/3) + 6` | `8` | `25/4` |
| $\left(\dfrac{1}{2}\right)^{x - 2} + 1$ | `(1/2)^(x - 2) + 1` | `2` | `2` |
| $\dfrac{x^{2030} + 2020x - 2021}{x^{2020} - 1}$ *(grau alto)* | `(x^2030 + 2020x - 2021) / (x^2020 - 1)` | `1` | `405/202` |

---

### B) Raízes (Quadrada, Cúbica, Índice $n$ e Aninhadas)
| No papel | Como digitar na calculadora | Ponto sugerido | Limite |
| :--- | :--- | :---: | :---: |
| $\dfrac{1 - \sqrt{1 + x}}{x}$ *(raiz quadrada)* | `(1 - sqrt(1 + x)) / x` *(ou `raiz(1 + x)`)* | `0` | `-1/2` |
| $\dfrac{x}{\sqrt[3]{8x^3 + 2}}$ *(raiz cúbica real)* | `x / cbrt(8x^3 + 2)` *(ou `raiz3(8x^3 + 2)`)* | `-oo` | `1/2` |
| $\dfrac{\sqrt[4]{x^4 - 3}}{x}$ *(raiz de índice $n$)* | `raiz(x^4 - 3, 4) / x` *(ou `root(x^4 - 3, 4) / x`)* | `oo` | `1` |
| $\dfrac{\sqrt{x + \sqrt{x + \sqrt{x}}}}{\sqrt{x + 1}}$ *(aninhadas)* | `sqrt(x + sqrt(x + sqrt(x))) / sqrt(x + 1)` | `oo` | `1` |
| $\sqrt{4x^2 + x + 2} - \sqrt[3]{8x^3 + x + 1}$ | `sqrt(4x^2 + x + 2) - cbrt(8x^3 + x + 1)` | `oo` | `1/4` |

---

### C) Trigonométricas, Potências Trigonométricas e Inversas
*(Aceita tanto nomes em **português** `sen`, `cos`, `tg`, `cotg`, `sec`, `cossec`, `arcsen`, `arccos`, `arctg` quanto em **inglês** `sin`, `cos`, `tan`, `cot`, `sec`, `csc`, `asin`, `acos`, `atan`.)*

| No papel | Como digitar na calculadora | Ponto sugerido | Limite |
| :--- | :--- | :---: | :---: |
| $\dfrac{\sin(3x)}{-2x}$ | `sen(3x) / (-2x)` | `0` | `-3/2` |
| $\dfrac{x \tan^2(4x) + \sin^3(x)}{5x^3}$ *(potências)* | `(x * tg^2(4x) + sen^3(x)) / (5x^3)` | `0` | `17/5` |
| $\dfrac{\sin^4\left(\frac{1}{4}x\right)}{x^2}$ | `sen^4(1/4 x) / x^2` | `0` | `0` |
| $\dfrac{1 - \cos x \cos 2x \cos 3x}{x^2}$ | `(1 - cos(x) * cos(2x) * cos(3x)) / x^2` | `0` | `7` |
| $\dfrac{\sin(\sin(\sin x))}{x}$ *(composta)* | `sen(sen(sen(x))) / x` | `0` | `1` |
| $\dfrac{2x - \pi}{\cos x}$ *(usando $\pi$)* | `(2x - pi) / cos(x)` | `pi/2` | `-2` |
| $\dfrac{\arcsin(x)}{x}$ *(inversa)* | `arcsen(x) / x` | `0` | `1` |

---

### D) Exponenciais ($e^x$) e Logaritmos ($\ln$, $\log_b$)
| No papel | Como digitar na calculadora | Ponto sugerido | Limite |
| :--- | :--- | :---: | :---: |
| $\dfrac{e^{6x} - 1}{x}$ | `(e^(6x) - 1) / x` | `0` | `6` |
| $\dfrac{7e^{3x} - 3e^x - 4}{e^{3x} + 8e^{2x} - 9}$ | `(7e^(3x) - 3e^x - 4) / (e^(3x) + 8e^(2x) - 9)` | `0` | `18/19` |
| $e^x + \ln(x)$ *(tendendo a $e$)* | `e^x + ln(x)` | `e` | `1 + e^e` |
| $\log_2(x - 2) + 1$ *(base específica)* | `log_2(x - 2) + 1` *(ou `log(x - 2, 2) + 1`)* | `4` | `2` |
| $\|\log_{1/2}(x)\| - 1$ *(base fracionária)* | `\|log_{1/2}(x)\| - 1` | `2` | `0` |
| $\log_{10}(x)$ *(base 10)* | `log10(x)` *(ou `log_10(x)`)* | `100` | `2` |

---

### E) Módulo, Maior Inteiro (Piso) e Funções Definidas por Partes
| No papel | Como digitar na calculadora | Ponto sugerido | Limite |
| :--- | :--- | :---: | :---: |
| $\dfrac{\|x\|}{x}$ *(módulo lateral direita)* | `\|x\| / x` *(ou `abs(x) / x`)* | `0+` | `1` |
| $\dfrac{\|x\|}{x}$ *(módulo bilateral)* | `\|x\| / x` | `0` | `Não existe` |
| $\|x + 1\| + \|x - 1\|$ *(dois módulos)* | `\|x + 1\| + \|x - 1\|` | `0` | `2` |
| $[[x]]\cdot x + 1$ *(maior inteiro / piso)* | `[[x]] * x + 1` *(ou `floor(x) * x + 1`)* | `2-` | `3` |
| $\begin{cases} 4 - x^2, & \text{se } x < 1 \\ 2, & \text{se } x = 1 \\ 2 + x^2, & \text{se } x > 1 \end{cases}$ | `{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }` | `1` | `3` |
| $\begin{cases} \ln(x - 1), & \text{se } x < -2 \\ \|-x^2 + 1\|, & \text{se } -2 \le x < 2 \\ -1, & \text{se } x \ge 2 \end{cases}$ | `{ ln(x - 1), se x < -2; \|-x^2 + 1\|, se -2 <= x < 2; -1, se x >= 2 }` | `2-` | `3` |
| $\begin{cases} \frac{x - 2}{x^2 - 2x}, & \text{se } x \ne 0 \\ 2, & \text{se } x = 0 \end{cases}$ | `{ (x - 2)/(x^2 - 2x), se x != 0; 2, se x = 0 }` | `0` | `Não existe` |

---

### F) Parâmetros Simbólicos ($a, b, m, n, r$) e Outras Variáveis ($t, p, h$)
| No papel | Como digitar na calculadora | Variável | Ponto | Limite |
| :--- | :--- | :---: | :---: | :---: |
| $\lim_{x \to a} \dfrac{x^n - a^n}{x - a}$ | `(x^n - a^n) / (x - a)` | `x` | `a` | `a^(n - 1)*n` |
| $\lim_{x \to 0} \dfrac{\sqrt{a} - \sqrt{a - x}}{x}$ | `(sqrt(a) - sqrt(a - x)) / x` | `x` | `0` | `1/(2*sqrt(a))` |
| $\lim_{x \to 0} \dfrac{\sin(ax)}{\sin(bx)}$ | `sen(a*x) / sen(b*x)` | `x` | `0` | `a/b` |
| $\lim_{t \to 8} \dfrac{t^2 - 64}{t - 8}$ | `(t^2 - 64) / (t - 8)` | `t` *(auto)* | `8` | `16` |
| $\lim_{h \to 0} \dfrac{(x + h)^2 - x^2}{h}$ | `((x + h)^2 - x^2) / h` | `h` | `0` | `2*x` |

---

## 2. Todos os Casos de Pontos de Tendência

| O que está na questão | Como digitar no campo "tendendo a" |
| :--- | :--- |
| $x \to 0$, $x \to 1$, $x \to -2$ | `0`, `1`, `-2` |
| $x \to \frac{1}{2}$, $x \to -\frac{3}{2}$ | `1/2`, `-3/2` |
| $x \to \pi$, $x \to \frac{\pi}{4}$, $x \to -\frac{\pi}{6}$ | `pi`, `pi/4`, `-pi/6` |
| $x \to e$, $x \to a$ | `e`, `a` |
| $x \to 2^+$ *(lateral pela direita)* | `2+` |
| $x \to 2^-$ *(lateral pela esquerda)* | `2-` |
| $x \to -1^+$, $x \to -1^-$ | `-1+`, `-1-` |
| $x \to \left(\frac{\pi}{2}\right)^-$ | `(pi/2)-` |
| $x \to +\infty$ *(ou $x \to \infty$)* | `oo` *(ou `+oo`, `inf`, `infinito`)* |
| $x \to -\infty$ | `-oo` *(ou `-inf`, `-infinito`)* |
| $x \to \pm\infty$ *(calcula $+\infty$ e $-\infty$ juntos)* | `+-oo` *(ou `+-inf`, `±oo`)* |
