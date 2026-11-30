"""
Motor de interpretação matemática, formatação 2D estilo papel (entrada)
e cálculo simbólico de limites utilizando SymPy.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional, Tuple

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    function_exponentiation,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

TRANSFORMATIONS = standard_transformations + (
    convert_xor,
    function_exponentiation,
    implicit_multiplication_application,
)

SUPERSCRIPT_MAP = str.maketrans({
    "⁰": "^0",
    "¹": "^1",
    "²": "^2",
    "³": "^3",
    "⁴": "^4",
    "⁵": "^5",
    "⁶": "^6",
    "⁷": "^7",
    "⁸": "^8",
    "⁹": "^9",
})

LN_DISPLAY_FUNC = sp.Function("ln")


@dataclass
class LimitRequest:
    """Representa o pedido de cálculo de limite já interpretado."""
    raw_expr: str
    display_expr: sp.Expr
    eval_expr: sp.Expr
    var: sp.Symbol
    point: sp.Basic | str  # sp.Expr, sp.oo, -sp.oo, ou "+-oo"
    direction: str         # "+-", "+", "-"


@dataclass
class LimitResult:
    """Representa o resultado do cálculo do limite."""
    pretty_input: str      # Somente a função de entrada formatada como no papel (2D Unicode)
    limit_header: str      # Descrição compacta da tendência, ex.: "x → 1"
    output: str            # Somente o valor do limite (string limpa de saída)
    exists: bool


def _replace_abs_bars(text: str) -> str:
    """Converte barras de módulo |expr| (inclusive aninhadas/sequenciais) em Abs(expr)."""
    if "|" not in text:
        return text

    # Usa contagem de abertura/fechamento baseada no contexto sintático
    result: list[str] = []
    open_bars = 0
    prev_non_space = ""

    for ch in text:
        if ch == "|":
            # Uma barra abre Abs( se estiver no início ou após operador / '(' / ',' / ';'
            is_opening = (
                open_bars == 0
                or prev_non_space in ("", "(", "[", "{", ",", ";", "+", "-", "*", "/", "^", "=", "<", ">")
            )
            if is_opening:
                result.append("Abs(")
                open_bars += 1
                prev_non_space = "("
            else:
                result.append(")")
                open_bars -= 1
                prev_non_space = ")"
        else:
            result.append(ch)
            if not ch.isspace():
                prev_non_space = ch

    if open_bars != 0:
        raise ValueError("Barras de módulo '|' desbalanceadas na função.")

    return "".join(result)


def _normalize_math_text(raw: str) -> str:
    """Normaliza notação matemática em português, símbolos Unicode e atalhos comuns."""
    text = raw.strip()
    if not text:
        raise ValueError("A função não pode estar vazia.")

    # Remove prefixos como "f(x) =", "y =", "g(t) ="
    text = re.sub(r"^[a-zA-Z]\s*\(\s*[a-zA-Z]\s*\)\s*=\s*", "", text)
    text = re.sub(r"^[yY]\s*=\s*", "", text)

    # Normaliza caracteres Unicode comuns de PDFs/Word
    text = text.translate(SUPERSCRIPT_MAP)
    text = (
        text.replace("−", "-")
        .replace("–", "-")
        .replace("—", "-")
        .replace("×", "*")
        .replace("⋅", "*")
        .replace("·", "*")
        .replace("÷", "/")
        .replace("π", "pi")
        .replace("∞", "oo")
        .replace("≤", "<=")
        .replace("≥", ">=")
        .replace("≠", "!=")
    )

    # Raízes com símbolo Unicode: √(x+1) -> sqrt(x+1), √x -> sqrt(x), ∛(x) -> cbrt(x)
    text = re.sub(r"∛\s*\(", "cbrt(", text)
    text = re.sub(r"∛\s*([a-zA-Z0-9_]+)", r"cbrt(\1)", text)
    text = re.sub(r"√\s*\(", "sqrt(", text)
    text = re.sub(r"√\s*([a-zA-Z0-9_]+)", r"sqrt(\1)", text)

    # Barras de módulo |...| -> Abs(...)
    text = _replace_abs_bars(text)

    # Aliases em português para funções trigonométricas e raízes (com fronteira de palavra)
    pt_aliases = [
        (r"\barcsen\b", "asin"),
        (r"\barccos\b", "acos"),
        (r"\barctg\b", "atan"),
        (r"\barctan\b", "atan"),
        (r"\bcotg\b", "cot"),
        (r"\bcossec\b", "csc"),
        (r"\bcosec\b", "csc"),
        (r"\bsen\b", "sin"),
        (r"\btg\b", "tan"),
        (r"\braiz3\b", "cbrt"),
        (r"\braiz\b", "root_or_sqrt"),
    ]
    for pattern, repl in pt_aliases:
        text = re.sub(pattern, repl, text)

    # Suporte a potências trigonométricas sem parênteses, ex.: "sin^2 2x" ou "cos^3 x"
    # (Quando há parênteses, ex.: "sin^2(2x)", function_exponentiation do SymPy já resolve)
    text = re.sub(
        r"\b(sin|cos|tan|cot|sec|csc|ln|log)\s*(?:\^|\*\*)\s*([0-9]+)\s+(?!\()([0-9]*[a-zA-Z_][a-zA-Z0-9_]*)",
        r"\1^\2(\3)",
        text,
    )

    # Suporte a função trigonométrica aplicada sem parênteses simples: "sin 3x", "cos 2020x", "ln x"
    text = re.sub(
        r"\b(sin|cos|tan|cot|sec|csc|ln|log|sqrt|cbrt)\s+(?!\()([0-9]*[a-zA-Z_][a-zA-Z0-9_]*)",
        r"\1(\2)",
        text,
    )

    return text


def _build_local_dict(for_display: bool = False) -> dict[str, object]:
    """Cria o dicionário de símbolos reais, constantes e funções para o parser SymPy."""
    def _root_or_sqrt(u: sp.Expr, n: Optional[sp.Expr] = None) -> sp.Expr:
        if n is None:
            return sp.sqrt(u)
        return sp.root(u, n)

    local: dict[str, object] = {
        "e": sp.E,
        "E": sp.E,
        "pi": sp.pi,
        "oo": sp.oo,
        "inf": sp.oo,
        "infinito": sp.oo,
        "Abs": sp.Abs,
        "abs": sp.Abs,
        "sqrt": sp.sqrt,
        "cbrt": lambda u: sp.root(u, 3),
        "root": sp.root,
        "root_or_sqrt": _root_or_sqrt,
        "ln": LN_DISPLAY_FUNC if for_display else sp.log,
        "log": sp.log,
        "log10": lambda u: sp.log(u, 10),
        "log2": lambda u: sp.log(u, 2),
        "sin": sp.sin,
        "cos": sp.cos,
        "tan": sp.tan,
        "cot": sp.cot,
        "sec": sp.sec,
        "csc": sp.csc,
        "asin": sp.asin,
        "acos": sp.acos,
        "atan": sp.atan,
        "sinh": sp.sinh,
        "cosh": sp.cosh,
        "tanh": sp.tanh,
        "exp": sp.exp,
        "floor": sp.floor,
        "ceil": sp.ceiling,
        "Piecewise": sp.Piecewise,
        "Eq": sp.Eq,
        "Ne": sp.Ne,
        "And": sp.And,
        "Or": sp.Or,
    }

    # Pré-registra letras latinas como símbolos reais (exceto 'e' e 'E', que são número de Euler)
    for ch in "abcdfghijklmnopqrstuvwxyzABCDFGHIJKLMNOPQRSTUVWXYZ":
        if ch not in local:
            local[ch] = sp.Symbol(ch, real=True)

    return local


def _parse_condition(cond_str: str, for_display: bool = False) -> sp.Basic:
    """Interpreta condições de funções definidas por partes (ex.: 'x < 1', '-2 <= x < 2', 'x = 1', 'x != 0')."""
    c = cond_str.strip()
    c = re.sub(r"^(se|if|para|for)\b\s*", "", c, flags=re.IGNORECASE).strip()
    if c.lower() in ("caso contrario", "caso contrário", "senao", "senão", "otherwise", "else", "true"):
        return sp.true

    local = _build_local_dict(for_display=for_display)

    # Intervalo duplo, ex.: "-2 <= x < 2" ou "-pi/2 < x < 0"
    chain_match = re.match(
        r"^(.+?)\s*(<=|<|>=|>)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*(<=|<|>=|>)\s*(.+)$",
        c,
    )
    if chain_match:
        left_s, op1, mid_s, op2, right_s = chain_match.groups()
        left_e = parse_expr(_normalize_math_text(left_s), local_dict=local, transformations=TRANSFORMATIONS)
        mid_e = parse_expr(_normalize_math_text(mid_s), local_dict=local, transformations=TRANSFORMATIONS)
        right_e = parse_expr(_normalize_math_text(right_s), local_dict=local, transformations=TRANSFORMATIONS)
        rel_map = {"<": sp.Lt, "<=": sp.Le, ">": sp.Gt, ">=": sp.Ge}
        return sp.And(rel_map[op1](left_e, mid_e), rel_map[op2](mid_e, right_e))

    # Igualdade / diferença / desigualdade simples
    for op_token, builder in (
        ("!=", sp.Ne),
        ("<=", sp.Le),
        (">=", sp.Ge),
        ("==", sp.Eq),
        ("=", sp.Eq),
        ("<", sp.Lt),
        (">", sp.Gt),
    ):
        if op_token in c:
            lhs_s, rhs_s = c.split(op_token, 1)
            lhs = parse_expr(_normalize_math_text(lhs_s), local_dict=local, transformations=TRANSFORMATIONS)
            rhs = parse_expr(_normalize_math_text(rhs_s), local_dict=local, transformations=TRANSFORMATIONS)
            return builder(lhs, rhs)

    return parse_expr(_normalize_math_text(c), local_dict=local, transformations=TRANSFORMATIONS)


def _parse_brace_piecewise(raw: str, for_display: bool = False) -> sp.Expr:
    """
    Converte notação em chaves estilo papel:
      { 4 - x^2, se x < 1; 2, se x = 1; 2 + x^2, se x > 1 }
    em sp.Piecewise.
    """
    inner = raw.strip()[1:-1].strip()
    if not inner:
        raise ValueError("Função por partes vazia.")

    branches_raw = [b.strip() for b in inner.split(";") if b.strip()]
    local = _build_local_dict(for_display=for_display)
    pieces: list[Tuple[sp.Expr, sp.Basic]] = []

    for branch in branches_raw:
        # Separa expressão e condição pela última vírgula ou por " se "
        if "," in branch:
            expr_part, cond_part = branch.rsplit(",", 1)
        elif re.search(r"\bse\b", branch, flags=re.IGNORECASE):
            expr_part, cond_part = re.split(r"\bse\b", branch, maxsplit=1, flags=re.IGNORECASE)
        else:
            raise ValueError(
                f"Ramo inválido na função por partes: '{branch}'. "
                "Use o formato '{ expr1, se cond1; expr2, se cond2 }'."
            )

        expr_parsed = parse_expr(
            _normalize_math_text(expr_part),
            local_dict=local,
            transformations=TRANSFORMATIONS,
        )
        cond_parsed = _parse_condition(cond_part, for_display=for_display)
        pieces.append((expr_parsed, cond_parsed))

    return sp.Piecewise(*pieces, evaluate=False if for_display else True)


def _to_real_odd_roots(expr: sp.Expr) -> sp.Expr:
    """
    Converte potências racionais de denominador ímpar (como raiz cúbica cbrt / root(u, 3))
    para sp.real_root no cálculo em R, evitando ramos complexos quando a base é negativa.
    """
    def _is_odd_rational_pow(node: sp.Basic) -> bool:
        if not isinstance(node, sp.Pow):
            return False
        exp = node.exp
        return isinstance(exp, sp.Rational) and exp.q > 1 and (exp.q % 2 == 1)

    def _convert(node: sp.Pow) -> sp.Expr:
        p, q = int(node.exp.p), int(node.exp.q)
        return sp.real_root(node.base, q) ** p

    return expr.replace(_is_odd_rational_pow, _convert)


def parse_function(raw_expr: str) -> Tuple[sp.Expr, sp.Expr]:
    """
    Retorna (display_expr, eval_expr):
    - display_expr: preserva notação visual de papel (raízes n-ésimas, ln(x), ramos Piecewise)
    - eval_expr: preparada para avaliação simbólica real rigorosa no SymPy
    """
    stripped = raw_expr.strip()
    stripped_no_prefix = re.sub(r"^[a-zA-Z]\s*\(\s*[a-zA-Z]\s*\)\s*=\s*", "", stripped)
    stripped_no_prefix = re.sub(r"^[yY]\s*=\s*", "", stripped_no_prefix).strip()

    try:
        if stripped_no_prefix.startswith("{") and stripped_no_prefix.endswith("}"):
            display_expr = _parse_brace_piecewise(stripped_no_prefix, for_display=True)
            eval_expr = _parse_brace_piecewise(stripped_no_prefix, for_display=False)
        else:
            norm = _normalize_math_text(raw_expr)
            display_expr = parse_expr(
                norm,
                local_dict=_build_local_dict(for_display=True),
                transformations=TRANSFORMATIONS,
            )
            eval_expr = parse_expr(
                norm,
                local_dict=_build_local_dict(for_display=False),
                transformations=TRANSFORMATIONS,
            )
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(f"Não foi possível interpretar a função '{raw_expr}': {exc}") from exc

    eval_expr = _to_real_odd_roots(eval_expr)
    return display_expr, eval_expr


def parse_target_point(raw_point: str, explicit_dir: Optional[str] = None) -> Tuple[sp.Basic | str, str]:
    """
    Interpreta o ponto de tendência do limite e a direção:
    Exemplos aceitos:
      '1', '-2', '1/2', 'pi/4', 'e', 'a'
      '2+', '0-', '-1+', '(pi/2)-'
      'oo', '+oo', 'inf', 'infinito', '+∞'
      '-oo', '-inf', '-infinito', '-∞'
      '+-oo', '+-inf', '+-infinito', '±oo', '±∞'
    """
    s = raw_point.strip()
    if not s:
        raise ValueError("O ponto para onde a variável tende não pode estar vazio.")

    s_clean = (
        s.replace("−", "-")
        .replace("–", "-")
        .replace("∞", "oo")
        .replace("π", "pi")
        .strip()
    )

    low = s_clean.lower().replace(" ", "")

    # Mais ou menos infinito (±∞)
    if low in ("+-oo", "-+oo", "+-inf", "-+inf", "+-infinito", "-+infinito", "±oo", "±inf", "±infinito"):
        return "+-oo", "+-"

    # Infinito positivo
    if low in ("oo", "+oo", "inf", "+inf", "infinito", "+infinito"):
        return sp.oo, "-"

    # Infinito negativo
    if low in ("-oo", "-inf", "-infinito"):
        return -sp.oo, "+"

    # Detecta sufixo de limite lateral ('+' ou '-') no final do ponto, ex.: '2+', '0-', '-1+'
    direction = "+-"
    if explicit_dir and explicit_dir.strip() in ("+", "-", "+-"):
        direction = explicit_dir.strip()
    elif len(s_clean) >= 2 and s_clean[-1] in ("+", "-"):
        direction = s_clean[-1]
        s_clean = s_clean[:-1].strip()

    try:
        pt = parse_expr(
            _normalize_math_text(s_clean),
            local_dict=_build_local_dict(for_display=False),
            transformations=TRANSFORMATIONS,
        )
    except Exception as exc:
        raise ValueError(f"Ponto de limite inválido '{raw_point}': {exc}") from exc

    if pt == sp.oo:
        return sp.oo, "-"
    if pt == -sp.oo:
        return -sp.oo, "+"

    return pt, direction


def format_input_paper(display_expr: sp.Expr) -> str:
    """Renderiza SOMENTE a função de entrada em 2D Unicode estilo escrita no papel."""
    return sp.pretty(display_expr, use_unicode=True, root_notation=True)


def format_limit_header(var: sp.Symbol, point: sp.Basic | str, direction: str) -> str:
    """Formata cabeçalho compacto indicando a tendência do limite (ex.: 'x → 1⁺', 'x → ±∞')."""
    if point == "+-oo":
        pt_str = "±∞"
    elif point == sp.oo:
        pt_str = "+∞"
    elif point == -sp.oo:
        pt_str = "-∞"
    else:
        pt_str = _format_scalar_output(point)
        if direction == "+":
            pt_str += "⁺"
        elif direction == "-":
            pt_str += "⁻"
    return f"{var.name} → {pt_str}"


def _is_non_existent(val: sp.Basic) -> bool:
    """Verifica se o resultado simbólico representa limite inexistente em R."""
    if val in (sp.zoo, sp.nan):
        return True
    if val.has(sp.AccumBounds) or val.has(sp.Limit) or val.has(sp.zoo) or val.has(sp.nan):
        return True
    # Verifica unidade imaginária após simplificação
    if val not in (sp.oo, -sp.oo):
        simp = sp.simplify(val)
        if simp.has(sp.I):
            return True
    return False


def _eval_one_side(eval_expr: sp.Expr, var: sp.Symbol, pt: sp.Basic, side: str) -> Optional[sp.Basic]:
    """Calcula um limite lateral (ou no infinito) de forma segura em R."""
    try:
        if pt in (sp.oo, -sp.oo):
            raw = sp.limit(eval_expr, var, pt)
        elif eval_expr.has(sp.Piecewise):
            # Substituição rigorosa x = pt ± h (h -> 0+) evita simplificação prematura no ponto x = pt
            h = sp.Symbol("_h_lim", positive=True, real=True)
            shifted = eval_expr.subs(var, pt + h if side == "+" else pt - h)
            raw = sp.limit(shifted, h, 0, "+")
        else:
            raw = sp.limit(eval_expr, var, pt, side)
    except Exception:
        return None

    if _is_non_existent(raw):
        return None

    if raw in (sp.oo, -sp.oo):
        return raw

    return sp.simplify(raw)


def _limits_equal(a: sp.Basic, b: sp.Basic) -> bool:
    """Compara dois valores de limite (incluindo +oo, -oo e expressões simbólicas/radicais)."""
    if a == b:
        return True
    if a in (sp.oo, -sp.oo) or b in (sp.oo, -sp.oo):
        return False
    try:
        return sp.simplify(a - b) == 0
    except Exception:
        return False


def _format_scalar_output(val: sp.Basic) -> str:
    """Formata o valor final do limite em texto limpo de uma única linha."""
    if val == sp.oo:
        return "+∞"
    if val == -sp.oo:
        return "-∞"

    # Substitui log natural por ln e E por e para leitura matemática natural
    s = str(val)
    s = s.replace("**", "^")
    s = re.sub(r"\blog\(", "ln(", s)
    s = re.sub(r"\bE\b", "e", s)
    return s


def build_request(
    raw_expr: str,
    raw_point: str,
    raw_var: str = "x",
    explicit_dir: Optional[str] = None,
) -> LimitRequest:
    """Constrói e valida uma requisição completa de cálculo de limite."""
    var_name = raw_var.strip() or "x"
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", var_name) or var_name in ("e", "E", "pi", "oo"):
        raise ValueError(f"Variável inválida: '{raw_var}'.")

    var = sp.Symbol(var_name, real=True)
    display_expr, eval_expr = parse_function(raw_expr)
    point, direction = parse_target_point(raw_point, explicit_dir=explicit_dir)

    return LimitRequest(
        raw_expr=raw_expr,
        display_expr=display_expr,
        eval_expr=eval_expr,
        var=var,
        point=point,
        direction=direction,
    )


def calculate_limit(
    raw_expr: str,
    raw_point: str,
    raw_var: str = "x",
    explicit_dir: Optional[str] = None,
) -> LimitResult:
    """
    Interpreta a função, gera a representação estilo papel da função de entrada
    e retorna estritamente o limite na saída.
    """
    req = build_request(raw_expr, raw_point, raw_var=raw_var, explicit_dir=explicit_dir)
    pretty_in = format_input_paper(req.display_expr)
    header = format_limit_header(req.var, req.point, req.direction)

    # Caso 1: x -> +-oo (calcula +oo e -oo)
    if req.point == "+-oo":
        l_pos = _eval_one_side(req.eval_expr, req.var, sp.oo, "-")
        l_neg = _eval_one_side(req.eval_expr, req.var, -sp.oo, "+")
        if l_pos is None and l_neg is None:
            return LimitResult(pretty_in, header, "Não existe", False)
        if l_pos is not None and l_neg is not None:
            if _limits_equal(l_pos, l_neg):
                return LimitResult(pretty_in, header, _format_scalar_output(l_pos), True)
            # Simetria ±L (como ±∞, ±1, ±1/3 nas listas)
            if (l_pos == sp.oo and l_neg == -sp.oo) or (l_pos == -sp.oo and l_neg == sp.oo):
                return LimitResult(pretty_in, header, "±∞", True)
            if l_pos not in (sp.oo, -sp.oo) and l_neg not in (sp.oo, -sp.oo):
                if sp.simplify(l_pos + l_neg) == 0:
                    abs_s = _format_scalar_output(sp.Abs(l_pos))
                    return LimitResult(pretty_in, header, f"±{abs_s}", True)
            out_pos = _format_scalar_output(l_pos)
            out_neg = _format_scalar_output(l_neg)
            return LimitResult(pretty_in, header, f"{out_neg}, {out_pos}", True)
        # Se apenas um dos lados no infinito existe em R
        only = l_pos if l_pos is not None else l_neg
        assert only is not None
        return LimitResult(pretty_in, header, _format_scalar_output(only), True)

    # Caso 2: x -> +oo ou x -> -oo
    if req.point in (sp.oo, -sp.oo):
        val = _eval_one_side(req.eval_expr, req.var, req.point, req.direction)
        if val is None:
            return LimitResult(pretty_in, header, "Não existe", False)
        return LimitResult(pretty_in, header, _format_scalar_output(val), True)

    # Caso 3: Limite lateral explícito (x -> a+ ou x -> a-)
    assert isinstance(req.point, sp.Basic)
    if req.direction in ("+", "-"):
        val = _eval_one_side(req.eval_expr, req.var, req.point, req.direction)
        if val is None:
            return LimitResult(pretty_in, header, "Não existe", False)
        return LimitResult(pretty_in, header, _format_scalar_output(val), True)

    # Caso 4: Limite bilateral finito (x -> a): existe somente se L+ == L-
    l_right = _eval_one_side(req.eval_expr, req.var, req.point, "+")
    l_left = _eval_one_side(req.eval_expr, req.var, req.point, "-")

    if l_right is None or l_left is None:
        return LimitResult(pretty_in, header, "Não existe", False)

    if not _limits_equal(l_right, l_left):
        return LimitResult(pretty_in, header, "Não existe", False)

    return LimitResult(pretty_in, header, _format_scalar_output(l_right), True)
