#!/usr/bin/env python3
"""
Executa TODOS os 335 limites do arquivo docs/Lista_limites_atualizada.docx
utilizando o motor da calculadora (src.engine) e gera o arquivo de saída
com cada função desenhada em 2D (como na lista) seguida do resultado do limite.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.engine import calculate_limit  # noqa: E402

# Estrutura: (titulo_secao, [(rotulo, expressao, ponto), ...])
SECTIONS: List[Tuple[str, List[Tuple[str, str, str]]]] = [
    (
        "1) Calcule os limites, se existir.",
        [
            ("1.", "(x + 5) / (x^2 + 1)", "1"),
            ("2.", "(x^2 + x + 2) / (x - 2)", "2"),
            ("3.", "3x + 4", "4"),
            ("4.", "cos(x) / (sin(x) + 1)", "0"),
            ("5.", "sin(2x) + cos(23x)", "pi"),
            ("6.", "e^(x + 1) + 2", "0"),
            ("7.", "ln(x) + 4x", "4"),
            ("8.", "e^x + ln(x)", "e"),
        ],
    ),
    (
        "2) Calcule os limites, se existir.",
        [
            ("9.", "(x^2 - 3x + 2) / (4x^2 - 7x + 3)", "1"),
            ("10.", "(1/(x + 2) - 1/2) / x", "0"),
            ("11.", "(3x^2 - 1/3) / (x + 1/3)", "1/3"),
            ("12.", "(x - 2)(x + 3) / (4 - x^2)", "2"),
            ("13.", "(x^2 + 6x - 7) / (x^2 - 5x + 4)", "1"),
            ("14.", "(x^2 + 3x + 2) / (x^2 - 2x - 3)", "-1"),
            ("15.", "(x^2 - 4) / (x^2 - 2x)", "2"),
            ("16.", "((x + 2)^2 - 4) / x", "0"),
            ("17.", "((x + 3)^2 - 16) / (x^2 - 1)", "1"),
            ("18.", "(4x^2 - 9) / (2x + 3)", "1/2"),
            ("19.", "(1/x^2 - 1/4) / (x - 2)", "2"),
            ("20.", "(2x^2 - x) / (2x^2 - 3x + 1)", "1/2"),
            ("21.", "(x - a)^2 / (x^2 - a^2)", "a"),
            ("22.", "(x^2 - 4) / (x^2 - 3x + 2)", "2"),
            ("23.", "(x^2 - 7x + 10) / (x^2 - 25)", "2"),
            ("24.", "(x^2 - x - 2) / (x^2 - 1)", "1"),
            ("25.", "(x^2 - 1) / (2x^2 + 3x + 1)", "-1"),
            ("26.", "(x^2 - 9) / (x^2 - 2x - 3)", "3"),
            ("27.", "(2x^2 + x - 6) / (2x^2 - 7x + 6)", "5"),
            ("28.", "(x - 3) / (1/x^2 - 1/9)", "3"),
            ("29.", "((3x + 2)^2 - 4(x + 1)^2) / (6x)", "0"),
            ("30.", "(3(x - 1) + 4(x - 1)^2) / (2(x - 1) + 5(x - 1)^2)", "1"),
            ("31.", "(x^2 + 6x - 7) / (x^2 - 5x + 4)", "4"),
            ("32.", "(1 - x^2) / (x^2 + 2 - 3x)", "1"),
            ("33.", "(3x^3 - 5x^2 + x + 1) / (7x^3 - 2x^2 - 4x - 1)", "4"),
            ("34.", "(x^3 - 4x - 3) / (x^3 + x^2 - x - 1)", "-1"),
            ("35.", "((x + 1)^3 - 1) / x", "0"),
            ("36.", "(2x) / (8 - (x + 2)^3)", "0"),
            ("37.", "((x + 3)^2 - 1) / (2x + 4)", "2"),
            ("38.", "(x^2 + 2x) / ((x - 2)^2 + 8)", "0"),
            ("39.", "(x^3 - 4x) / (x^2 - 5x - 2)", "1"),
            ("40.", "(4 - 2x) / (x^2 - 8)", "2"),
            ("41.", "(x^2(x - 1) + x^2 + x - 2) / (1 - x^3)", "1"),
            ("42.", "(1 - x^2) / (x^3 - x^2 + x - 1)", "1"),
            ("43.", "(x^2 - 2x + 1) / (x^2 - x)", "1"),
            ("44.", "((x + 2)^3 - 8) / (2x)", "0"),
            ("45.", "(x^3 - a*x^2) / (x - a)", "a"),
            ("46.", "(x^3 - 3x^2 + 3x - 1) / (x^3 - x)", "1"),
            ("47.", "(x^2 - 5x - 12) / (x - 3)", "3"),
            ("48.", "(x^3 + 64) / (x + 4)", "4"),
            ("49.", "(x^2 - x^2 + 2x - 8) / (x - 2)", "2"),
            ("50.", "(x^3 - x^2 + x - 1) / (x - 1)", "1"),
            ("51.", "(x^3 + 3x - 4) / (x^3 - 1)", "1"),
            ("52.", "(25 - x^2) / (x^3 + 125)", "5"),
            ("53.", "(x(x + 1)^2 - x - 3) / (1 - x^2)", "1"),
            ("54.", "(x^2 - 4x + 3) / (x^3 - x^2 + 2x - 2)", "1"),
            ("55.", "(x^3 + 3x^2 + 2x) / (x^2 - x - 6)", "-2"),
            ("56.", "(8x^3 - 1) / (6x^2 - 5x + 1)", "1/2"),
            ("57.", "(x^2(x - 2) + x^2 + x - 1) / (1 - x)", "1"),
            ("58.", "(x(x + 1)^2 - 7x - 4) / (2 - x)", "2"),
            ("59.", "(x^3 + 3x - 4) / (x^2 - 1)", "1"),
            ("60.", "(-5x^2 + x + 4) / (2x^3 - 2)", "1"),
        ],
    ),
    (
        "3) Calcule os limites, se existir.",
        [
            ("61.", "(4x^4 - x^2 - 2x - 1) / (3x^4 - x^3 + x - 3)", "4"),
            ("62.", "(4x^4 - 5x^2 - 2x - 1) / (1 - x^2)", "-1"),
            ("63.", "(x^4 - 2x^2 + 1) / (x^2 - 8x + 7)", "1"),
            ("64.", "(x^4 - 10x - 51) / (x^4 - 10x^2 + x + 6)", "3"),
            ("65.", "(x^4 - x^3 - x^2 - 4x + 4) / (x^4 - 16)", "2"),
            ("66.", "(x^4 - 5x^2 + 6) / (x^4 + x^2 - 12)", "-3"),
            ("67.", "(3x^2 - 4x^2 + 1) / (x - 1)^2", "1"),
            ("68.", "(4x^6 + 3x^4 - x^3 - 6) / (x^3 + 4x^2 + 2x - 1)", "1"),
            ("69.", "(2x^5 + 3x^2 - 7x + 2) / (1 - x + 3x^2 - 3x^3)", "1"),
            ("70.", "(4x^5 + 3x^4 - x^2 - 6) / (x^3 + 4x^2 + 2x - 1)", "1"),
            ("71.", "(x^7 - 3x + 2) / (x^5 + x - 2)", "1"),
            ("72.", "(x^5 + x^7 - x - 1) / (1 - 3x + 5x^2 - 3x^3)", "1"),
        ],
    ),
    (
        "4) Calcule os limites, se existir.",
        [
            ("73.", "(x^2 - 1) / (x - 1)", "1"),
            ("74.", "(x^3 - 1) / (x^2 - 1)", "1"),
            ("75.", "(1 - x^4) / (x^5 - 1)", "1"),
            ("76.", "(x^7 - 1) / (x^5 - 1)", "1"),
            ("77.", "(x^2021 - 2021x - 2020) / (x + 1)", "1"),
            ("78.", "(x^8 - 3x + 2) / (x^6 + 5x - 6)", "1"),
            ("79.", "(x^7 + 1) / (x^5 + 1)", "1"),
            ("80.", "(x^2014 - 9x + 8) / (x^2017 - 9x + 10)", "1"),
            ("81.", "(x^2019 - 7x - 6) / (x^2019 + 5x + 6)", "1"),
            ("82.", "(x^50 - 7x + 6) / (x^20 + 3x - 4)", "1"),
            ("83.", "(x^3 + 1) / (x + 1)", "1"),
            ("84.", "(x^5 + 1) / (x^3 + 1)", "1"),
            ("85.", "(x^2020 - 2021x - 2022) / (x^3 + 1)", "-1"),
            ("86.", "(x^2021 - 168x + 167) / (x^168 - 1)", "-1"),
            ("87.", "(x^2022 - 2^2022) / (x - 2)", "2"),
            ("88.", "(x^2021 - 3^2021) / (x^3 - 27)", "3"),
            ("89.", "(x^2030 + 2020x - 2021) / (x^2020 - 1)", "1"),
            ("90.", "((x + 1)^n - (1 + n*x)) / ((x + 1)^n - (1 + m*x))", "0"),
            ("91.", "((1 - a*x)^n - 1) / x", "0"),
            ("92.", "(x^r - 1) / (x - 1)", "1"),
            ("93.", "(soma(x^k, k, 1, 2030) - 2020) / (x - 1)", "1"),
            ("94.", "(x^(n + 1) - n*x - n + 1) / (x - 1)", "1"),
            ("95.", "(x^r - 4x + 3) / (x^r - 6x + 5)", "1"),
            ("96.", "((x + a)^n - a^n) / ((x + b)^n - b^n)", "0"),
            ("97.", "(x^r - a^r - n*a^(n - 1)*(x - a)) / (x - a)^2", "a"),
            ("98.", "(soma(x^k, k, 1, r) - n) / (soma(x^k, k, 1, r) - m)", "1"),
            ("99.", "(x^r - 1) / (x^r - 1)", "1"),
            ("100.", "(x^n - a^n) / (x - a)", "a"),
        ],
    ),
    (
        "5) Calcule os limites, se existir.",
        [
            ("101.", "(1 - sqrt(1 + x)) / x", "0"),
            ("102.", "(x^2 - 5) / (x - sqrt(5))", "5"),
            ("103.", "(sqrt(6x + 4) - 4) / (x^2 - 4)", "2"),
            ("104.", "(sqrt(3x^2 + 1) - 2) / (x^4 - 1)", "1"),
            ("105.", "(x^3 - 8) / (sqrt(x + 2) - 2)", "2"),
            ("106.", "(sqrt(x^2 + x + 4) - 2) / (x^3 + 1)", "1"),
            ("107.", "(sqrt(x + 6) - 3) / (x^3 - 27)", "3"),
            ("108.", "(2*sqrt(2) - sqrt(x^2 + 2x)) / (x^3 - 8)", "2"),
            ("109.", "(sqrt(x^2 + 1) - 3) / (x^2 - 2x)", "2"),
            ("110.", "(sqrt(2x^2 - 2x + 1) - x) / (x - 1)^2", "1"),
            ("111.", "(x - sqrt(x)) / (1 - x)", "1"),
            ("112.", "(3 - sqrt(x^2 - x + 3)) / (x^3 - 27)", "3"),
            ("113.", "(5 - sqrt(x^2 + x + 25)) / (x^2 - 4x)", "0"),
            ("114.", "(x - sqrt(2x + 3)) / (x - 3)", "3"),
            ("115.", "(sqrt(2x) - 2) / (x^3 - 8)", "2"),
            ("116.", "(x - 1)^2 / (x - sqrt(2x - 1))", "1"),
            ("117.", "(sqrt(1 + x) - 1) / x", "0"),
            ("118.", "(sqrt(x^2 + x + 4) - 4) / (x^2 - 9)", "3"),
            ("119.", "(2*sqrt(x) - 6) / (x - 9)", "9"),
            ("120.", "(sqrt(a) - sqrt(a - x)) / x", "0"),
            ("121.", "x / (1 - sqrt(1 - x))", "0"),
            ("122.", "(x - sqrt(3x - 2)) / (4 - x^2)", "2"),
            ("123.", "(1 + 2*sqrt(x)) / (1 + x)", "1"),
            ("124.", "(x + 1) / sqrt(x^2 + 2x + 1)", "-1"),
            ("125.", "(2x^2 - 2) / (sqrt(x^2 + 1) - sqrt(2))", "1"),
            ("126.", "(x^2 - 1) / sqrt(x^2 - 2x + 1)", "1"),
            ("127.", "(x^2 - 2) / (2 - sqrt(2x^2))", "0"),
            ("128.", "(x^3 + 1) / (sqrt(2x^2 - 1) - 1)", "1"),
            ("129.", "(x^2 - 3) / (sqrt(x^2 - 1) - sqrt(2))", "2"),
            ("130.", "(x - 3) / (3 - sqrt(x^2 + x - 3))", "3"),
            ("131.", "(sqrt(x) - 1) / (x - 1)", "1"),
            ("132.", "(sqrt(x) - 1) / (x - 1)", "1"),
        ],
    ),
    (
        "6) Calcule os limites no infinito, se existir.",
        [
            ("1.", "(x^2 + x - 1) / (x + 4)", "oo"),
            ("2.", "(x^2 - 1) / (2x - 1)", "-oo"),
            ("3.", "(x^2 - x + 2) / (x + 6)", "+-oo"),
            ("4.", "(x - 1) / (x^2 + 4)", "+-oo"),
            ("5.", "(x^2 + x - 1) / (x^2 - x - 3)", "-oo"),
            ("6.", "(x^2 + 1) / x", "+-oo"),
            ("7.", "(x^2 - 5x + 7) / (x - 2)", "+-oo"),
            ("8.", "(x^2 + 2x + 3) / (x + 1)", "+-oo"),
            ("9.", "(2x^3 - 9x^2 + 4) / (x^3 + x - 12)", "+-oo"),
            ("10.", "(3x^2 - 18x + 25) / (x^2 - 6x + 8)", "+-oo"),
            ("11.", "(x^2 - 1) / (x + 2)^2", "+-oo"),
            ("12.", "(x + 1)^2 / (x^3 + 3x - 1)", "+-oo"),
            ("13.", "(2x^2 + 3x + 2) / (x - 2)^2", "+-oo"),
            ("14.", "(2x + 1)(3x + 1)(4x + 1) / (5x^3 - x^2 + x - 2)", "+-oo"),
            ("15.", "((2x + 1)^4 - (2x - 1)^4) / (4x^4 + 1)", "+-oo"),
            ("16.", "(2x - 1)(4 - x)^4 / ((3x - 1)^2 * (1 + 4x)^3)", "+-oo"),
            ("17.", "((2x + 1)^4 - (x - 1)^4) / ((2x + 1)^4 + (x - 1)^4)", "+-oo"),
            ("18.", "(3x + 2)^5 / ((1 - 2x)^2 * (x + 1)^3)", "+-oo"),
        ],
    ),
    (
        "7) Calcule os limites no infinito, se existir.",
        [
            ("1.", "sqrt(x^2 + 3x + 4) / (x + 1)", "oo"),
            ("2.", "sqrt(x^2 + 3x + 1) / (2*sqrt(x^2 - 4x - 1))", "oo"),
            ("3.", "(sqrt(9x^2 + 3) - 3x + 7) / (2x + 1)", "oo"),
            ("4.", "(x + 1) / sqrt(x^2 - 3x + 2)", "+-oo"),
            ("5.", "(sqrt(9x^2 + x - 1) - x - 1) / (x + 3)", "+-oo"),
            ("6.", "(sqrt(x^2 + 1) - 7x - 2) / sqrt(x^2 - 3x)", "+-oo"),
            ("7.", "(sqrt(9x^2 + 7x - 1) - sqrt(4x^2 + x + 6)) / sqrt(16x^2 - x + 4)", "oo"),
            ("8.", "sqrt(16x + 1) / (sqrt(9x + 1) - sqrt(4x + 1))", "oo"),
            ("9.", "sqrt(x + sqrt(x + sqrt(x))) / sqrt(x + 1)", "oo"),
            ("10.", "cbrt(x^4 - 3) / cbrt(8x^3 - 3)", "+-oo"),
            ("11.", "x / cbrt(8x^2 + 2)", "+-oo"),
            ("12.", "(sqrt(27x^2 - 3x + 1) - 9x) / (5x + 2)", "+-oo"),
            ("13.", "(sqrt(16x^4 - 3x - 1) - 3x + 1) / sqrt(4x^2 - x + 3)", "oo"),
        ],
    ),
    (
        "8) Calcule os limites no infinito, se existir.",
        [
            ("1.", "sqrt(x^2 + 1) - sqrt(x^2 - 1)", "oo"),
            ("2.", "sqrt(x^2 + a) - sqrt(x)", "oo"),
            ("3.", "sqrt(x^2 + 2x + 3) - (x + 1)", "oo"),
            ("4.", "sqrt(x^2 + x + 1) - x", "oo"),
            ("5.", "x * (sqrt(x^2 + 1) - x)", "oo"),
            ("6.", "sqrt(x^2 - 2x) - sqrt(x^2 - 2)", "oo"),
            ("7.", "x * (sqrt(x^2 + 1) - sqrt(x^2 - 2))", "oo"),
            ("8.", "sqrt(x^2 + x + 1) - sqrt(x^2 + 3x - 1)", "+-oo"),
            ("9.", "cbrt(x^3 + x^2 + 1) - x", "oo"),
            ("10.", "x - cbrt(27x^3 - 2x - 1)", "oo"),
            ("11.", "sqrt(4x^2 + x + 2) - cbrt(8x^3 + x + 1)", "oo"),
            ("12.", "sqrt(16x^2 + 7x + 1) - sqrt(x^2 + 5x + 2) - sqrt(9x^2 + 4x + 3)", "oo"),
            ("13.", "sqrt(x^2 + x) + sqrt(x^2 + 2x) + sqrt(x^2 + 3x) - sqrt(9x^2 + 4x)", "oo"),
        ],
    ),
    (
        "9) Calcule os limites trigonométricos, se existirem.",
        [
            ("1/", "sin(3x) / (-2x)", "0"),
            ("2/", "sin(-3x) / (4x)", "0"),
            ("3/", "(-3x) / sin(5x)", "0"),
            ("4/", "sin(3x) / (-x)", "0"),
            ("5/", "(5*sin(5x)) / x", "0"),
            ("6/", "sin(2020x) / sin(2021x)", "0"),
            ("7/", "(sin(3x) + sin(4x)) / (4x)", "0"),
            ("8/", "(sin(x) + 3x) / (x - sin(6x))", "0"),
            ("9/", "(sin(4x) - sin(6x)) / (sin(4x) + sin(6x))", "0"),
            ("10/", "x / (sin(2x) + sin(6x))", "0"),
            ("11/", "(x^2 + x) / (2x + sin(x))", "0"),
            ("12/", "(sin(x) + sin(2x) + sin(3x)) / x", "0"),
            ("13/", "(sin(x) + sin(3x) + sin(6x)) / (x + sin(x))", "0"),
            ("14/", "(sin(5x)*sin(3x)*sin(x)) / (45x^3)", "0"),
            ("15/", "x^2 / sin^2(2x)", "0"),
            ("16/", "x^3 / (sin(x)*sin(2x)*sin(3x))", "0"),
            ("17/", "(sin(x)*sin(2x)*sin(3x)*sin(4x)) / x^4", "0"),
            ("18/", "sin^3(3x) / (3x^2)", "0"),
            ("19/", "(x^2 + x*sin(x)) / sin^2(3x)", "0"),
            ("20/", "(3x^2 - 5*sin^2(2x)) / (3x^2 + 5*sin^2(3x))", "0"),
            ("21/", "x^2 / sin^2(x/2)", "0"),
            ("22/", "sin^4(1/4 x) / x^2", "0"),
            ("23/", "(2x^3) / sin(x)", "0"),
            ("24/", "sin^2(4x) / (5x)", "0"),
            ("25/", "x^3 / sin^2(2x)", "0"),
            ("26/", "sin^3(3x) / (-2x^3)", "0"),
            ("27/", "(x^3 + x*sin^2(x)) / sin^3(2x)", "0"),
            ("28/", "(x*tan^2(4x) + sin^3(x)) / (5x^3)", "0"),
            ("29/", "sin(a*x) / sin(b*x)", "0"),
            ("30/", "(tan(3x) + sin(3x)) / (2x + tan(4x))", "0"),
            ("31/", "(3x^4) / sin^4(x/3)", "0"),
            ("32/", "tan(n*x) / sin(n*x)", "0"),
            ("33/", "(tan(x) - sin(x)) / x", "0"),
            ("34/", "sin^3(sqrt(x)) / x", "0"),
            ("35/", "(tan(x) + 2*sin(2x)) / sin(a*x)", "0"),
            ("36/", "(tan(x) - sin(x)) / x^3", "0"),
        ],
    ),
    (
        "10) Calcule os limites trigonométricos, se existirem.",
        [
            ("1/", "(1 - cos(4x)) / x^2", "0"),
            ("2/", "(cos(5x) - 1) / x^2", "0"),
            ("3/", "x^2 / (1 - cos(3x))", "0"),
            ("4/", "x^2 / (2 - 2*cos(x/2))", "0"),
            ("5/", "(cos(x/4) - 1) / x^2", "0"),
            ("6/", "(1 - cos(a*x)) / x^2", "0"),
            ("7/", "(3*cos^2(x) - cos(x) - 2) / (1 - cos^2(x))", "0"),
            ("8/", "(1 - cos(sqrt(x))) / x", "0"),
            ("9/", "(cos^3(x) - 1) / x^2", "0"),
            ("10/", "(cos^3(x) - 1) / (1 - cos^2(x))", "0"),
            ("11/", "(1 - cos(x)*cos(2x)*cos(3x)) / x^2", "0"),
            ("12/", "(cos(2x) - cos(4x)) / x^2", "0"),
            ("13/", "(1 - cos(2x))(1 - cos(5x)) / x^4", "0"),
            ("14/", "(1 - cos(x)*cos(2x)) / x^2", "0"),
            ("15/", "(1 - cos^4(x)) / x^2", "0"),
        ],
    ),
    (
        "11) Calcule os limites trigonométricos, se existirem.",
        [
            ("1)", "(sin(x) + sin(2x) + sin(3x)) / (sin(4x) + sin(5x) + sin(6x))", "0"),
            ("2)", "(1 - cos(m*x) + sin(n*x)) / (1 - sin(m*x) - cos(n*x))", "0"),
            ("3)", "sin(sin(sin(x))) / x", "0"),
            ("4)", "(sin(x) - sin(x)*cos(x)) / tan^3(x)", "0"),
            ("5)", "(1 - cos(a*x)) / (1 - cos(b*x))", "0"),
            ("6)", "(1 + sin^2(x) - cos(2x)) / tan^2(x)", "0"),
            ("7)", "(cos(x) - cos(2x)) / (sin(x) - sin(2x))", "0"),
            ("8)", "(x*sin(20x)) / (1 - cos^3(3x))", "0"),
            ("9)", "(1 - cos^2(2020x)) / (-3x*sin(2020x))", "0"),
            ("10)", "(1 + x*sin(3x) - cos(4x)) / sin^2(x)", "0"),
            ("11)", "(1 - cos(1 - cos(x))) / sin^4(x)", "0"),
            ("12)", "(cos(2x) - cos(4x)) / (1 - cos(2x)*cos(4x))", "0"),
            ("13)", "sin(2019x + 2020x) / sin(2021x + 2022x)", "0"),
            ("14)", "(1 + 5*sin(4x) - cos(4x)) / (x + sin(3x))", "0"),
            ("15)", "(cos(x) - cos^2(2x)) / sin^2(3x)", "0"),
        ],
    ),
    (
        "12) Calcule os limites trigonométricos, se existirem.",
        [
            ("1)", "x / sqrt(1 - cos(x))", "0"),
            ("2)", "sqrt(1 - cos(x^2)) / (1 - cos(x))", "0"),
            ("3)", "sqrt(cos(x) - 1) / sin^2(x)", "0"),
            ("4)", "sqrt(1 - cos(x)) / sqrt(x^2)", "0"),
            ("5)", "(sqrt(3 + x) - sqrt(3)) / sin(2x)", "0"),
            ("6)", "sin(2020x) / (sqrt(2x + 1) - 1)", "0"),
            ("7)", "(sqrt(10x + 4) - 2) / sin(20x)", "0"),
            ("8)", "(sqrt(1 + sin(2020x)) - sqrt(1 - sin(2020x))) / x", "0"),
            ("9)", "(sqrt(1 + x^2) - cos(x)) / sin^2(2x)", "0"),
            ("10)", "(sqrt(1 + sin^2(x)) - cos(2x)) / x^2", "0"),
            ("11)", "sin^2(3x) / (sqrt(1 + x*sin(2x)) - cos(x))", "0"),
            ("12)", "(sqrt(1 + 2*sin(x)) - sqrt(1 - 3*sin(x))) / tan(2x)", "0"),
            ("13)", "(sqrt(2) - sqrt(1 + cos(x))) / tan^2(x)", "0"),
            ("14)", "(2020x - sin(x)) / sqrt(1 - cos(x))", "0"),
            ("15)", "(1 - sqrt(cos(x))) / sin^2(2x)", "0"),
            ("16)", "(1 + x - cos(2020x)) / (1 - sqrt(1 - sin(20x)))", "0"),
            ("17)", "(1 - cos(x)*sqrt(cos(2x))) / x^2", "0"),
            ("18)", "(cos(x) - sqrt(cos(2x))) / sin^2(x)", "0"),
            ("19)", "(sqrt(2) - sqrt(1 + cos(2020x))) / (x*tan(x))", "0"),
            ("20)", "(1 - sqrt(cos(x))) / (1 - cos(sqrt(2x)))", "0"),
            ("21)", "(sqrt(1 + sin^2(x)) - cos(x)) / (sqrt(cos(x)) - sqrt(cos(3x)))", "0"),
            ("22)", "(1 - sqrt(cos(x))) / (1 - sqrt(cos(3x)))", "0"),
            ("23)", "(1 - sqrt(cos(3x))) / (x*(1 - cos(sqrt(x))))", "0"),
            ("24)", "(1 - cos(x)*sqrt(cos(8x))) / (sin^2(x) + 3x^2)", "0"),
            ("25)", "(sqrt(x + cos(x)) - sqrt((1 + x)*cos(x))) / sin^2(20x)", "0"),
            ("26)", "(sqrt(1 + cos(x)) - sqrt(1 + cos(2x))) / (sqrt(cos(3x)) - sqrt(cos(4x)))", "0"),
            ("27)", "(cbrt(x - 1) + cbrt(x + 1))*sin(2x) / (1 - cos(pi*x))", "0"),
        ],
    ),
    (
        "13) Calcule os limites trigonométricos, se existirem.",
        [
            ("1)", "((cos(x))^x - 1) / (1 - cos^3(x))", "0"),
            ("2)", "(1 - 4*cos(x) + 3*cos^2(x)) / (4*cos^2(x) - 5 + cos^3(x))", "0"),
            ("3)", "((cos(x))^x - 1) / (1 - cos(x))", "0"),
            ("4)", "((cos(x))^x - 1) / ((cos(x))^x - 1)", "0"),
            ("5)", "(6*sin^2(x) - 7*sin(x) + 1) / (4*sin^2(x) - 4)", "pi/2"),
            ("6)", "(9*sin^3(x) - 7*sin(x) - 2) / (sin^2(x) - 6*sin(x) + 5)", "pi/2"),
            ("7)", "(sin^4(x) - 1) / (1 - sin^2(x))", "pi/2"),
            ("8)", "((sin(x))^x - 1) / (1 - sin(x))", "pi/2"),
            ("9)", "(8*tan^3(x) + 3*tan(x) - 5) / (1 - tan^2(x))", "pi/4"),
            ("10)", "(7*tan^3(x) + 2*tan(x) - 9) / (tan^2(x) - 1)", "pi/4"),
            ("11)", "(1 - tan^4(x)) / (tan^3(x) + 1)", "pi/4"),
            ("12)", "(tan^8(x) - 1) / (1 - 5*tan(x) + 4*tan^3(x))", "pi/4"),
            ("13)", "(3*cot^2(x) + 3*cot(x) - 6) / (cot^2(x) - 1)", "pi/4"),
            ("14)", "(9*cot^3(x) - 2*cot(x) + 7) / (cot^2(x) - 1)", "pi/4"),
            ("15)", "(1 - cot^4(x)) / (cot^2(x) + 1)", "pi/4"),
        ],
    ),
    (
        "14) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "(sin(x) - cos(x)) / cos(2x)", "pi/4"),
            ("2/", "(sin(2x) - cos(2x) - 1) / (cos(x) - sin(x))", "pi/4"),
            ("3/", "(cos^3(x) - sin^3(x)) / (1 - tan^2(x))", "pi/4"),
            ("4/", "(3 - 4*sin^2(x)) / (2*cos(x) - 1)", "pi/3"),
            ("5/", "(4*cos^2(x) - 3) / (1 - 2*sin(x))", "0"),
            ("6/", "(2*sin(x) - sin(2x)) / (cos^3(x) - 1)", "0"),
            ("7/", "(tan^2(x) - (1 + sqrt(3))*tan(x) + sqrt(3)) / (sin(x) - sqrt(3)*cos(x))", "0"),
            ("8/", "(cos^3(x) - sin^3(x)) / cos(2x)", "pi/4"),
        ],
    ),
    (
        "15) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "(2x - pi) / cos(x)", "pi/2"),
            ("2/", "cos(x) / (pi^2 - 4x^2)", "pi/2"),
            ("3/", "(1 - sin(x)) / (pi/2 - x)^2", "pi/2"),
            ("4/", "tan(2x) / sin(5x - pi/2)", "pi/2"),
            ("5/", "(pi/2 - x) / cos(x)", "pi/2"),
            ("6/", "(sin(x) + 1) / (2x + pi)^2", "pi/2"),
            ("7/", "(1 - sqrt(cos(x) + 1)) / (x - pi/2)", "pi/2"),
        ],
    ),
    (
        "16) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "sin(2020x) / sin(2021x)", "pi"),
            ("2/", "sin(40x) / (x - pi)", "pi"),
            ("3/", "(1 + cos(x)) / (x - pi)^2", "pi"),
            ("4/", "(1 - sin(x/2)) / (x - pi)^2", "pi"),
            ("5/", "(x^2 - pi^2) / sin(5x)", "pi"),
            ("6/", "(x - pi) / cos(x/2)", "pi"),
            ("7/", "(3 + 3*cos(x)) / (2x - 2*pi)^2", "pi"),
            ("8/", "sin(4x) / cos(x/2)", "pi"),
        ],
    ),
    (
        "17) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "(cos(x) - (1/sqrt(3))*sin(x)) / (3x - pi)", "pi/3"),
            ("2/", "(pi - 3x) / (sqrt(3) - 2*sin(x))", "pi/3"),
            ("3/", "(4x - pi) / (-2*cos(x) + 2*sin(x))", "pi/4"),
            ("4/", "sin(pi/4 - x) / (1 - sqrt(2)*sin(x))", "pi/4"),
            ("5/", "sin(pi/6 - x) / (1 - 2*sin(x))", "pi/6"),
            ("6/", "(cos(x) + sqrt(3)*sin(x)) / (6x + pi)", "-pi/6"),
            ("7/", "(2*sin(x) - 2*sqrt(3)*cos(x)) / (5*(pi - 3x))", "pi/3"),
            ("8/", "(sin(x) - cos(x)) / (x - pi/4)", "pi/4"),
        ],
    ),
    (
        "18) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "sin(x - 2) / (x^2 - 3x + 2)", "2"),
            ("2/", "sin(2*pi*x) / (x^3 - x^2 - x + 1)", "1"),
            ("3/", "(1 + cos(9*pi*x)) / (x - 1)^2", "1"),
            ("4/", "(1/2 - sin(pi*x / 6)) / (x - 1)^2", "1"),
            ("5/", "(1 - x^2 + tan(5*pi*x)) / (x - 1)", "1"),
            ("6/", "(1 - sin(pi/4 * x)) / (x - 2)^2", "4"),
            ("7/", "(x^2 - 2x + 1) / (1 - sin(pi/2 * x))", "1"),
            ("8/", "cos(pi/2 * x) / (x - 1)", "1"),
        ],
    ),
    (
        "19) Calcule os limites trigonométricos, se existem.",
        [
            ("1/", "(e^(6x) - 1) / x", "0"),
            ("2/", "(7*e^(5x) - 7) / (5x)", "0"),
            ("3/", "(e^(x + 3) - e^3) / (-2020x)", "0"),
            ("4/", "(7*e^(6x) - 5x - 7) / (4x)", "0"),
            ("5/", "(9*e^x + 7*e^(2x) - 16) / (e^x - 1)", "0"),
            ("6/", "(e^(sin^2(x)) - 1) / (2x^2)", "0"),
            ("7/", "(e^(e*x) - e^x) / x", "0"),
            ("8/", "(e^x - e^(6x)) / (sin(8x) - sin(9x))", "0"),
            ("9/", "(8*e^(sin(x)) - 8) / (e^(sin(x)) - 1)", "0"),
            ("10/", "(7*e^(3x) - 3*e^x - 4) / (e^(3x) + 8*e^(2x) - 9)", "0"),
            ("11/", "(x^2 + sin(2021x)) / (e^x - 1)", "0"),
            ("12/", "(e^(sin(x)) - 1) / sin^2(x)", "0"),
        ],
    ),
]


def _find_main_baseline(lines: List[str]) -> int:
    """Encontra a linha principal (barra de fração principal, chave central ou linha base inferior)."""
    best_idx = -1
    best_len = 0
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if stripped and all(ch == "─" for ch in stripped) and len(stripped) >= best_len:
            best_len = len(stripped)
            best_idx = idx
    if best_idx != -1:
        return best_idx
    # Se for chave por partes (⎨), alinha no meio; caso contrário (polinômios/potências com expoente acima), a base é a última linha
    for idx, line in enumerate(lines):
        if "⎨" in line:
            return idx
    return len(lines) - 1


def draw_limit_like_list(label: str, limit_header: str, pretty_input: str, output: str) -> str:
    """
    Desenha o item exatamente como na lista impressa:
      <num>   lim    <função 2D desenhada como no papel>
             x→...
      Limite: <resultado>
    """
    expr_lines = pretty_input.splitlines() or [pretty_input]
    base_row = _find_main_baseline(expr_lines)

    # Garante que haja uma linha logo abaixo de 'lim' para colocar 'x→ponto'
    if base_row + 1 >= len(expr_lines):
        expr_lines = expr_lines + [""]

    sub_text = limit_header.replace(" ", "")
    lim_width = max(len("lim"), len(sub_text))
    label_prefix = f"{label:<4} "
    blank_label = " " * len(label_prefix)

    rendered_rows: List[str] = []
    for r, expr_line in enumerate(expr_lines):
        left_lbl = label_prefix if r == base_row else blank_label
        if r == base_row:
            lim_col = "lim".center(lim_width)
        elif r == base_row + 1:
            lim_col = sub_text.center(lim_width)
        else:
            lim_col = " " * lim_width
        rendered_rows.append(f"{left_lbl}{lim_col}  {expr_line}".rstrip())

    rendered_rows.append(f"{blank_label}Limite: {output}")
    return "\n".join(rendered_rows)


def main() -> int:
    t0 = time.time()
    out_lines: List[str] = [
        "=" * 78,
        "LISTA DE LIMITES E CONTINUIDADE (Prof. Fernando Tosini)",
        "Resultados gerados automaticamente pela Calculadora Simbólica de Limites",
        "Fonte: docs/Lista_limites_atualizada.docx (335 exercícios — Seções 1 a 19)",
        "=" * 78,
        "",
    ]

    total = 0
    errors: List[str] = []

    for sec_title, items in SECTIONS:
        out_lines.append("-" * 78)
        out_lines.append(sec_title)
        out_lines.append("-" * 78)
        out_lines.append("")

        for label, expr, pt in items:
            total += 1
            try:
                res = calculate_limit(expr, pt)
                block = draw_limit_like_list(label, res.limit_header, res.pretty_input, res.output)
                out_lines.append(block)
                out_lines.append("")
            except Exception as exc:
                err_msg = f"ERRO em [{sec_title}] {label} {expr} (x->{pt}): {exc}"
                errors.append(err_msg)
                out_lines.append(err_msg)
                out_lines.append("")

    elapsed = time.time() - t0
    out_lines.append("=" * 78)
    out_lines.append(f"Total de limites processados: {total} | Erros de execução: {len(errors)} | Tempo: {elapsed:.2f}s")
    out_lines.append("=" * 78)

    out_path = ROOT / "saida_lista_limites.txt"
    out_path.write_text("\n".join(out_lines) + "\n", encoding="utf-8")

    print(f"Concluído! {total} limites processados em {elapsed:.2f}s. Erros: {len(errors)}")
    for e in errors:
        print(" ", e)
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
