"""
Exemplos selecionados diretamente das listas da pasta docs/
(Lista_limites_atualizada.docx e introducao_Limites.docx - Prof. Fernando Tosini).
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DocExample:
    id_ref: str
    categoria: str
    expr: str
    var: str
    point: str
    gabarito: str


DOC_EXAMPLES: list[DocExample] = [
    DocExample(
        id_ref="Lista Limites - Seção 1 #1",
        categoria="Substituição direta / Racional",
        expr="(x + 5) / (x^2 + 1)",
        var="x",
        point="1",
        gabarito="3",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 1 #2",
        categoria="Limite inexistente (laterais +∞ e -∞)",
        expr="(x^2 + x + 2) / (x - 2)",
        var="x",
        point="2",
        gabarito="Não existe",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 2 #9",
        categoria="Indeterminação 0/0 (polinomial)",
        expr="(x^2 - 3x + 2) / (4x^2 - 7x + 3)",
        var="x",
        point="1",
        gabarito="-1",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 2 #10",
        categoria="Fração composta",
        expr="(1/(x + 2) - 1/2) / x",
        var="x",
        point="0",
        gabarito="-1/4",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 4 #89",
        categoria="Grau elevado (x^2030)",
        expr="(x^2030 + 2020x - 2021) / (x^2020 - 1)",
        var="x",
        point="1",
        gabarito="405/202",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 4 #100",
        categoria="Parâmetros simbólicos (a, n)",
        expr="(x^n - a^n) / (x - a)",
        var="x",
        point="a",
        gabarito="a^(n - 1)*n",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 5 #101",
        categoria="Irracional (conjugado)",
        expr="(1 - sqrt(1 + x)) / x",
        var="x",
        point="0",
        gabarito="-1/2",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 6 #14",
        categoria="Limite no infinito (±∞ racional)",
        expr="(2x + 1)(3x + 1)(4x + 1) / (5x^3 - x^2 + x - 2)",
        var="x",
        point="+-oo",
        gabarito="24/5",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 7 #5",
        categoria="Limite no infinito (±∞ com raiz quadrada)",
        expr="(sqrt(9x^2 + x - 1) - x - 1) / (x + 3)",
        var="x",
        point="+-oo",
        gabarito="-∞: -4 | +∞: 2",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 8 #9",
        categoria="Limite no infinito (raiz cúbica)",
        expr="cbrt(x^3 + x^2 + 1) - x",
        var="x",
        point="oo",
        gabarito="1/3",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 8 #12",
        categoria="Diferença de radicais no infinito",
        expr="sqrt(16x^2 + 7x + 1) - sqrt(x^2 + 5x + 2) - sqrt(9x^2 + 4x + 3)",
        var="x",
        point="oo",
        gabarito="-55/24",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 9 #28",
        categoria="Trigonométrico",
        expr="(x * tg^2(4x) + sen^3(x)) / (5x^3)",
        var="x",
        point="0",
        gabarito="17/5",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 10 #13",
        categoria="Trigonométrico (cossenos)",
        expr="(1 - cos(2x))(1 - cos(5x)) / x^4",
        var="x",
        point="0",
        gabarito="25",
    ),
    DocExample(
        id_ref="Lista Limites - Seção 19 #10",
        categoria="Exponencial",
        expr="(7*e^(3x) - 3*e^x - 4) / (e^(3x) + 8*e^(2x) - 9)",
        var="x",
        point="0",
        gabarito="18/19",
    ),
    DocExample(
        id_ref="Introdução Limites - Exercício #3",
        categoria="Função definida por partes",
        expr="{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }",
        var="x",
        point="1",
        gabarito="3",
    ),
]
