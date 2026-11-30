"""
Suíte automatizada de testes cobrindo os exemplos e exercícios das listas
da pasta docs/ (Prof. Fernando Tosini) e casos especiais de entrada/CLI.
"""

import pytest
import sympy as sp

from src.cli import main as cli_main
from src.engine import build_request, calculate_limit
from src.examples import DOC_EXAMPLES


@pytest.mark.parametrize(
    "expr,point,expected",
    [
        # Seção 1 - Limites elementares e existência
        ("(x + 5)/(x^2 + 1)", "1", "3"),
        ("(x^2 + x + 2)/(x - 2)", "2", "Não existe"),
        ("3x + 4", "4", "16"),
        ("cos x / (sin x + 1)", "0", "1"),
        ("sin 2x + cos 23x", "pi", "-1"),
        # Seção 2 e 3 - Indeterminações racionais 0/0
        ("(x^2 - 3x + 2)/(4x^2 - 7x + 3)", "1", "-1"),
        ("(1/(x + 2) - 1/2)/x", "0", "-1/4"),
        ("(x - 2)(x + 3)/(4 - x^2)", "2", "-5/4"),
        ("(x - a)^2 / (x^2 - a^2)", "a", "0 (supondo a ≠ 0)"),
        ("(x - 3)/(1/x^2 - 1/9)", "3", "-27/2"),
        ("((x + 2)^3 - 8)/(2x)", "0", "6"),
        ("(x^4 - x^3 - x^2 - 4x + 4)/(x^4 - 16)", "2", "3/8"),
        # Seção 4 - Polinômios de grau elevado e parâmetros
        ("(x^7 - 1)/(x^5 - 1)", "1", "7/5"),
        ("(x^2030 + 2020x - 2021)/(x^2020 - 1)", "1", "405/202"),
        ("((1 - ax)^n - 1)/x", "0", "-a*n"),
        ("(x^n - a^n)/(x - a)", "a", "a^(n - 1)*n"),
        # Seção 5 - Radicais
        ("(1 - sqrt(1 + x))/x", "0", "-1/2"),
        ("(x^3 - 8)/(sqrt(x + 2) - 2)", "2", "48"),
        ("(2*sqrt(x) - 6)/(x - 9)", "9", "1/3"),
        ("(sqrt(a) - sqrt(a - x))/x", "0", "1/(2*sqrt(a))"),
        ("(cbrt(x) - 1)/(x - 1)", "1", "1/3"),
        # Seção 6 - Limites no infinito (com gabarito impresso na lista)
        ("(x^2 + x - 1)/(x + 4)", "oo", "+∞"),
        ("(x^2 - 1)/(2x - 1)", "-oo", "-∞"),
        ("(x^2 - x + 2)/(x + 6)", "+-oo", "-∞: -∞ | +∞: +∞"),
        ("(x - 1)/(x^2 + 4)", "+-oo", "0"),
        ("(2x^3 - 9x^2 + 4)/(x^3 + x - 12)", "+-oo", "2"),
        ("(2x + 1)(3x + 1)(4x + 1)/(5x^3 - x^2 + x - 2)", "+-oo", "24/5"),
        ("((2x + 1)^4 - (x - 1)^4)/((2x + 1)^4 + (x - 1)^4)", "+-oo", "15/17"),
        ("(3x + 2)^5 / ((1 - 2x)^2 * (x + 1)^3)", "+-oo", "243/4"),
        # Seção 7 - Radicais no infinito (com gabarito impresso na lista)
        ("sqrt(x^2 + 3x + 4)/(x + 1)", "oo", "1"),
        ("(x + 1)/sqrt(x^2 - 3x + 2)", "+-oo", "-∞: -1 | +∞: 1"),
        ("(sqrt(9x^2 + x - 1) - x - 1)/(x + 3)", "+-oo", "-∞: -4 | +∞: 2"),
        ("(sqrt(9x^2 + 7x - 1) - sqrt(4x^2 + x + 6))/sqrt(16x^2 - x + 4)", "oo", "1/4"),
        ("sqrt(x + sqrt(x + sqrt(x))) / sqrt(x + 1)", "oo", "1"),
        ("x / cbrt(8x^3 + 2)", "oo", "1/2"),
        ("x / cbrt(8x^3 + 2)", "-oo", "1/2"),
        # Seção 8 - Indeterminações ∞ - ∞ (com gabarito impresso na lista)
        ("sqrt(x^2 + 1) - sqrt(x^2 - 1)", "oo", "0"),
        ("sqrt(x^2 + x + 1) - x", "oo", "1/2"),
        ("x * (sqrt(x^2 + 1) - sqrt(x^2 - 2))", "oo", "3/2"),
        ("cbrt(x^3 + x^2 + 1) - x", "oo", "1/3"),
        ("sqrt(4x^2 + x + 2) - cbrt(8x^3 + x + 1)", "oo", "1/4"),
        ("sqrt(16x^2 + 7x + 1) - sqrt(x^2 + 5x + 2) - sqrt(9x^2 + 4x + 3)", "oo", "-55/24"),
        ("sqrt(x^2 + x) + sqrt(x^2 + 2x) + sqrt(x^2 + 3x) - sqrt(9x^2 + 4x)", "oo", "7/3"),
        # Seção 9 e 10 - Limites trigonométricos (com gabarito impresso na lista)
        ("sen(3x)/(-2x)", "0", "-3/2"),
        ("sin(2020x)/sin(2021x)", "0", "2020/2021"),
        ("(sin(x)*sin(2x)*sin(3x)*sin(4x))/x^4", "0", "24"),
        ("(3x^2 - 5*sin^2(2x))/(3x^2 + 5*sin^2(3x))", "0", "-17/48"),
        ("(x*tg^2(4x) + sen^3(x))/(5x^3)", "0", "17/5"),
        ("sin(a*x)/sin(b*x)", "0", "a/b"),
        ("(tan(x) - sin(x))/x^3", "0", "1/2"),
        ("(1 - cos(4x))/x^2", "0", "8"),
        ("(1 - cos(a*x))/x^2", "0", "a^2/2"),
        ("(1 - cos(sqrt(x)))/x", "0", "1/2 (somente pela direita)"),
        ("(1 - cos(x)*cos(2x)*cos(3x))/x^2", "0", "7"),
        ("(1 - cos(2x))(1 - cos(5x))/x^4", "0", "25"),
        # Seções 11 a 19 - Trigonométricos deslocados e exponenciais
        ("sin(sin(sin(x)))/x", "0", "1"),
        ("(2x - pi)/cos(x)", "pi/2", "-2"),
        ("(1 + cos(x))/(x - pi)^2", "pi", "1/2"),
        ("(1 + cos(9*pi*x))/(x - 1)^2", "1", "81*pi^2/2"),
        ("(e^(6x) - 1)/x", "0", "6"),
        ("(7*e^(3x) - 3*e^x - 4)/(e^(3x) + 8*e^(2x) - 9)", "0", "18/19"),
        ("(e^(sin(x)) - 1)/sin^2(x)", "0", "Não existe"),
        # Funções por partes e módulo (introducao_Limites.docx e Lista_graficos)
        ("{ 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }", "1", "3"),
        ("{ x + 1, se x > 1; -x + 2, se x <= 1 }", "1+", "2"),
        ("{ x + 1, se x > 1; -x + 2, se x <= 1 }", "1-", "1"),
        ("{ x + 1, se x > 1; -x + 2, se x <= 1 }", "1", "Não existe"),
        ("|x| / x", "0+", "1"),
        ("|x| / x", "0-", "-1"),
        ("|x| / x", "0", "Não existe"),
    ],
)
def test_limits_from_docs(expr: str, point: str, expected: str) -> None:
    res = calculate_limit(expr, point)
    assert res.output == expected


def test_catalog_doc_examples() -> None:
    """Garante que todos os 15 exemplos em DOC_EXAMPLES batem com o gabarito."""
    for ex in DOC_EXAMPLES:
        res = calculate_limit(ex.expr, ex.point, raw_var=ex.var)
        assert res.output == ex.gabarito, f"Falha em {ex.id_ref}: obtido {res.output}, esperado {ex.gabarito}"


def test_unicode_and_paper_formatting() -> None:
    """Verifica suporte a Unicode colado de PDF/Word e renderização 2D somente da entrada."""
    res = calculate_limit("f(x) = (x² − 4) / (x − 2)", "2")
    assert "─" in res.pretty_input  # Barra de fração 2D
    assert res.output == "4"
    assert "\n" not in res.output  # Saída é estritamente o limite em linha limpa


def test_cli_negative_target_points(capsys: pytest.CaptureFixture[str]) -> None:
    """Garante que pontos iniciados por '-' (como -1 e -oo) funcionam direto na CLI."""
    code1 = cli_main(["(x^2 - 1)/(x + 1)", "-1"])
    out1 = capsys.readouterr().out
    assert code1 == 0
    assert "Limite: -2" in out1

    code2 = cli_main(["x / cbrt(8x^3 + 2)", "-oo"])
    out2 = capsys.readouterr().out
    assert code2 == 0
    assert "Limite: 1/2" in out2


def test_other_variable_auto_inference(capsys: pytest.CaptureFixture[str]) -> None:
    """Verifica inferência automática quando a função usa outra variável (ex.: t)."""
    req = build_request("(t^2 - 64)/(t - 8)", "8", raw_var="t")
    assert req.var == sp.Symbol("t", real=True)
    code = cli_main(["(t^2 - 64)/(t - 8)", "8"])
    out = capsys.readouterr().out
    assert code == 0
    assert "Limite: 16" in out


def test_input_order_preserved_without_reordering() -> None:
    """Garante que a função de entrada mantém a ordem exata digitada pelo usuário."""
    r1 = calculate_limit("(x^n - a^n) / (x - a)", "a")
    assert "- a" not in r1.pretty_input.splitlines()[0].lstrip()[:3]
    assert "x - a" in r1.pretty_input

    r2 = calculate_limit("ln(x) + 4x", "4")
    assert r2.pretty_input.strip() == "ln(x) + 4⋅x"

    r3 = calculate_limit("(sqrt(9x^2 + x - 1) - x - 1) / (x + 3)", "+-oo")
    # Não deve reordenar para '-x + √...'
    assert not any(line.strip().startswith("-x") for line in r3.pretty_input.splitlines())

    r4 = calculate_limit("sqrt(16x^2 + 7x + 1) - sqrt(x^2 + 5x + 2) - sqrt(9x^2 + 4x + 3)", "oo")
    # Com wrap_line=False, toda a diferença de 3 radicais permanece em apenas 3 linhas de altura (sem quebrar no meio)
    assert len(r4.pretty_input.splitlines()) == 3


@pytest.mark.parametrize(
    "expr,point,expected",
    [
        ("2sen(x) / x", "0", "2"),
        ("5sen^2 2x / x^2", "0", "20"),
        ("[(x + 3)^2 - 16] / (x^2 - 1)", "1", "4"),
        ("log_2(x - 2) + 1", "4", "2"),
        ("|log_{1/2}(x)| - 1", "2", "0"),
        ("[[x]] * x + 1", "2-", "3"),
        ("arcsen(x) / x", "0", "1"),
        ("(1/2)^(x - 2) + 1", "2", "2"),
        ("x^(-2/3) + 6", "8", "25/4"),
        ("(cbrt(x - 1) + cbrt(x + 1)) sen 2x / (1 - cos pi x)", "0", "8/(3*pi^2)"),
    ],
)
def test_unique_guide_cases(expr: str, point: str, expected: str) -> None:
    res = calculate_limit(expr, point)
    assert res.output == expected


def test_cli_guide_command(capsys: pytest.CaptureFixture[str]) -> None:
    code = cli_main(["--guia"])
    out = capsys.readouterr().out
    assert code == 0
    assert "Guia Completo de Funções" in out


@pytest.mark.parametrize(
    "expr,point,expected",
    [
        ("sin x^2 / x^2", "0", "1"),
        ("sqrt(1 - cos x^2) / (1 - cos x)", "0", "sqrt(2)"),
        ("e^x + ln(x)", "e", "1 + e^e"),
        ("(e^(x + 3) - e^3) / (-2020x)", "0", "-e^3/2020"),
        ("a^x", "oo", "Depende dos parâmetros"),
        ("(x^(n + 1) - n*x - n + 1) / (x - 1)", "1", "Depende dos parâmetros"),
        ("(x^r - a^r - n*a^(n - 1)*(x - a)) / (x - a)^2", "a", "Depende dos parâmetros"),
        ("((x + 1)^n - (1 + n*x)) / ((x + 1)^n - (1 + m*x))", "0", "0 (supondo m ≠ n)"),
        ("(x^2 - 3) / (sqrt(x^2 - 1) - sqrt(2))", "2", "sqrt(2) + sqrt(3)"),
        ("sqrt(x)", "0-", "Não existe (fora do domínio real)"),
        ("sqrt(x)", "0+", "0"),
        ("sqrt(x)", "0", "0 (somente pela direita)"),
        ("sqrt(-x)", "0", "0 (somente pela esquerda)"),
        ("ln(x)", "0-", "Não existe (fora do domínio real)"),
        ("ln(x)", "0+", "-∞"),
        ("ln(x)", "0", "-∞ (somente pela direita)"),
        ("sqrt(cos(x) - 1) / sin^2(x)", "0", "Não existe (fora do domínio real)"),
        ("sqrt(x^2 + x + 1) - sqrt(x^2 + 3x - 1)", "+-oo", "-∞: 1 | +∞: -1"),
        ("(1 - sqrt(cos(3x))) / (x*(1 - cos(sqrt(x))))", "0", "9/2 (somente pela direita)"),
    ],
)
def test_presentation_edge_cases(expr: str, point: str, expected: str) -> None:
    res = calculate_limit(expr, point)
    assert res.output == expected
