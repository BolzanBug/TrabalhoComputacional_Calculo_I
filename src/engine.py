"""
Motor de interpretação matemática, formatação 2D estilo papel (entrada)
preservando a ordem exata digitada pelo usuário, e cálculo simbólico
de limites utilizando SymPy.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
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

SUBSCRIPT_DIGITS = str.maketrans("0123456789+-/()", "₀₁₂₃₄₅₆₇₈₉₊₋⧸₍₎")

LN_DISPLAY_FUNC = sp.Function("ln")

FUNC_NAMES = (
    "asin|acos|atan|sinh|cosh|tanh|sin|cos|tan|cot|sec|csc|"
    "ln|log10|log2|log|sqrt|cbrt|root_or_sqrt|root|exp|floor|ceil|Abs|abs"
)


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

    result: list[str] = []
    open_bars = 0
    prev_non_space = ""

    for ch in text:
        if ch == "|":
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


def _replace_comma_decimals(text: str) -> str:
    """
    Converte vírgula decimal (ex.: 0,5 -> 0.5) apenas fora de chamadas de funções
    de múltiplos argumentos (como raiz(x, 3) ou log(x, 2)).
    """
    out: list[str] = []
    paren_stack: list[str] = []
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]
        if ch == "(":
            # Verifica qual identificador precede '('
            j = i - 1
            while j >= 0 and text[j].isspace():
                j -= 1
            end_id = j + 1
            while j >= 0 and (text[j].isalnum() or text[j] == "_"):
                j -= 1
            ident = text[j + 1 : end_id].lower()
            paren_stack.append(ident)
            out.append(ch)
            i += 1
            continue
        if ch == ")":
            if paren_stack:
                paren_stack.pop()
            out.append(ch)
            i += 1
            continue
        if (
            ch == ","
            and i > 0
            and i + 1 < n
            and text[i - 1].isdigit()
            and text[i + 1].isdigit()
            and (not paren_stack or paren_stack[-1] not in ("raiz", "root", "root_or_sqrt", "log", "soma", "sum"))
        ):
            out.append(".")
            i += 1
            continue
        out.append(ch)
        i += 1

    return "".join(out)


def _rewrite_log_base(text: str, for_display: bool) -> Tuple[str, dict[str, object]]:
    """
    Suporta log_2(x - 2) e log_{1/2}(x):
    - para cálculo (for_display=False): converte em log(arg, base)
    - para exibição (for_display=True): mantém notação visual log₂(...) sem expandir para ln/ln
    """
    extra_locals: dict[str, object] = {}
    counter = 0

    def _find_matching_paren(s: str, open_idx: int) -> int:
        depth = 0
        for idx in range(open_idx, len(s)):
            if s[idx] == "(":
                depth += 1
            elif s[idx] == ")":
                depth -= 1
                if depth == 0:
                    return idx
        raise ValueError("Parênteses desbalanceados após log_base.")

    pattern = re.compile(r"(?<![a-zA-Z_])log_(?:\{([^{}]+)\}|\(([^()]+)\)|([a-zA-Z0-9]+))\s*\(")
    while True:
        m = pattern.search(text)
        if not m:
            break
        base_str = (m.group(1) or m.group(2) or m.group(3) or "").strip()
        open_paren = m.end() - 1
        close_paren = _find_matching_paren(text, open_paren)
        arg_str = text[open_paren + 1 : close_paren]

        if for_display:
            counter += 1
            fn_alias = f"_logbase{counter}"
            sub_label = base_str.translate(SUBSCRIPT_DIGITS)
            extra_locals[fn_alias] = sp.Function(f"log{sub_label}")
            replacement = f"{fn_alias}({arg_str})"
        else:
            replacement = f"log({arg_str}, {base_str})"

        text = text[: m.start()] + replacement + text[close_paren + 1 :]

    return text, extra_locals


def _wrap_parenless_functions(text: str) -> str:
    """
    Converte aplicações sem parênteses como:
      'sin 3x', 'cos pi x', 'sin 2 pi x', 'cos^3 x', 'sin x cos 2x', 'ln x'
    em chamadas explícitas com parênteses, sem capturar operadores de soma/divisão
    nem invadir a próxima função trigonométrica.
    """
    # 1) Potências de funções sem parênteses: cos^3 x, sin^2 2x, cos^x x, sin^2 x^3
    pow_fn_pat = re.compile(
        r"(?<![a-zA-Z_])(sin|cos|tan|cot|sec|csc|ln|log)\s*(?:\^|\*\*)\s*([0-9a-zA-Z]+)\s+(?!\()"
        r"((?:(?!(?<![a-zA-Z_])(?:" + FUNC_NAMES + r")(?![a-zA-Z0-9_]))[a-zA-Z0-9_.\s*\^])+)"
    )
    text = pow_fn_pat.sub(lambda m: f"({m.group(1)}({m.group(3).strip()}))^{m.group(2)}", text)

    # 2) Funções simples sem parênteses: sin 3x, cos x^2, cos pi x, ln x, sqrt x
    simple_fn_pat = re.compile(
        r"(?<![a-zA-Z_])(sin|cos|tan|cot|sec|csc|ln|log|sqrt|cbrt)\s+(?!\(|(?:\^|\*\*))"
        r"((?:(?!(?<![a-zA-Z_])(?:" + FUNC_NAMES + r")(?![a-zA-Z0-9_]))[a-zA-Z0-9_.\s*\^])+)"
    )
    text = simple_fn_pat.sub(lambda m: f"{m.group(1)}({m.group(2).strip()})", text)
    return text


def _normalize_math_text(raw: str, for_display: bool = False) -> Tuple[str, dict[str, object]]:
    """Normaliza notação matemática em português, colchetes, símbolos Unicode e atalhos comuns."""
    text = raw.strip()
    if not text:
        raise ValueError("A função não pode estar vazia.")

    # Remove prefixos como "f(x) =", "y =", "g(t) ="
    text = re.sub(r"^[a-zA-Z]\s*\(\s*[a-zA-Z]\s*\)\s*=\s*", "", text)
    text = re.sub(r"^[yY]\s*=\s*", "", text)

    # Função maior inteiro [[x]] -> floor(x), e depois colchetes algébricos [...] -> (...)
    text = re.sub(r"\[\[\s*([^\[\]]+?)\s*\]\]", r"floor(\1)", text)
    text = text.replace("[", "(").replace("]", ")")

    # Logaritmos com base subscrita log_2(...), log_{1/2}(...), log_(1/2)(...) ANTES de converter chaves algébricas
    text, extra_locals = _rewrite_log_base(text, for_display=for_display)

    # Chaves usadas apenas como agrupamento algébrico (sem ';' nem 'se' nem desigualdades)
    if "{" in text and "}" in text and ";" not in text and not re.search(r"\bse\b|[<>!=]", text, flags=re.I):
        text = text.replace("{", "(").replace("}", ")")

    if text.count("(") != text.count(")"):
        raise ValueError("Parênteses '(' e ')' desbalanceados na função.")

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

    # Aliases em português: usa (?<![a-zA-Z_]) para funcionar mesmo colado em número (ex.: 2sen(x), 5tg^2(4x))
    pt_aliases = [
        (r"(?<![a-zA-Z_])arcsen(?![a-zA-Z0-9_])", "asin"),
        (r"(?<![a-zA-Z_])arccos(?![a-zA-Z0-9_])", "acos"),
        (r"(?<![a-zA-Z_])arctg(?![a-zA-Z0-9_])", "atan"),
        (r"(?<![a-zA-Z_])arctan(?![a-zA-Z0-9_])", "atan"),
        (r"(?<![a-zA-Z_])cotg(?![a-zA-Z0-9_])", "cot"),
        (r"(?<![a-zA-Z_])cossec(?![a-zA-Z0-9_])", "csc"),
        (r"(?<![a-zA-Z_])cosec(?![a-zA-Z0-9_])", "csc"),
        (r"(?<![a-zA-Z_])sen(?![a-zA-Z0-9_])", "sin"),
        (r"(?<![a-zA-Z_])tg(?![a-zA-Z0-9_])", "tan"),
        (r"(?<![a-zA-Z_])raiz3(?![a-zA-Z0-9_])", "cbrt"),
        (r"(?<![a-zA-Z_])raiz(?![a-zA-Z0-9_])", "root_or_sqrt"),
    ]
    for pattern, repl in pt_aliases:
        text = re.sub(pattern, repl, text)

    # Vírgula decimal fora de raiz(x, n) / log(x, b)
    text = _replace_comma_decimals(text)

    # Funções trigonométricas / log sem parênteses (ex.: sin 3x, cos pi x, cos^3 x)
    text = _wrap_parenless_functions(text)

    return text, extra_locals


def _build_local_dict(
    for_display: bool = False,
    extra_locals: Optional[dict[str, object]] = None,
) -> dict[str, object]:
    """Cria o dicionário de símbolos reais, constantes e funções para o parser SymPy."""
    def _cbrt(u: sp.Expr, **kwargs: object) -> sp.Expr:
        return sp.root(u, 3, evaluate=not for_display)

    def _root(u: sp.Expr, n: sp.Expr, **kwargs: object) -> sp.Expr:
        return sp.root(u, n, evaluate=not for_display)

    def _root_or_sqrt(u: sp.Expr, n: Optional[sp.Expr] = None, **kwargs: object) -> sp.Expr:
        if n is None:
            return sp.sqrt(u, evaluate=not for_display)
        return sp.root(u, n, evaluate=not for_display)

    def _log_disp(u: sp.Expr, base: Optional[sp.Expr] = None, **kwargs: object) -> sp.Expr:
        if base is None:
            return sp.Function("log")(u)
        sub_label = str(base).translate(SUBSCRIPT_DIGITS)
        return sp.Function(f"log{sub_label}")(u)

    def _soma(term: sp.Expr, idx_var: sp.Symbol, start: sp.Expr, end: sp.Expr, **kwargs: object) -> sp.Expr:
        if for_display:
            return sp.Sum(term, (idx_var, start, end))
        n_sym = sp.Symbol("_N_sum_tmp", integer=True, positive=True)
        closed = sp.Sum(term, (idx_var, start, n_sym)).doit()
        if isinstance(closed, sp.Piecewise):
            # Em limites (vizinhança furada), o ramo geral contínuo coincide por continuidade até no ponto isolado
            for branch_expr, branch_cond in closed.args:
                if branch_cond == sp.true:
                    return branch_expr.subs(n_sym, end)
        if not closed.has(sp.Sum):
            return closed.subs(n_sym, end)
        return sp.Sum(term, (idx_var, start, end)).doit()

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
        "cbrt": _cbrt,
        "root": _root,
        "root_or_sqrt": _root_or_sqrt,
        "soma": _soma,
        "Sum": _soma,
        "ln": LN_DISPLAY_FUNC if for_display else sp.log,
        "log": _log_disp if for_display else sp.log,
        "log10": (lambda u, **kw: sp.Function("log₁₀")(u)) if for_display else (lambda u, **kw: sp.log(u, 10)),
        "log2": (lambda u, **kw: sp.Function("log₂")(u)) if for_display else (lambda u, **kw: sp.log(u, 2)),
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

    for ch in "abcdfghijklmnopqrstuvwxyzABCDFGHIJKLMNOPQRSTUVWXYZ":
        if ch not in local:
            local[ch] = sp.Symbol(ch, real=True)

    if extra_locals:
        local.update(extra_locals)

    return local


def _clean_display_ast(node: sp.Basic, in_exponent: bool = False) -> sp.Basic:
    """
    Limpa artefatos do modo evaluate=False (como '1⋅(1/2)' -> '1/2' vertical e '-1⋅3' -> '-3')
    SEM reordenar nenhuma parcela de soma (Add) ou produto (Mul).
    """
    if not isinstance(node, sp.Basic) or node.is_Atom:
        return node

    if isinstance(node, sp.Pow):
        base = _clean_display_ast(node.args[0], in_exponent=in_exponent)
        exp = _clean_display_ast(node.args[1], in_exponent=True)
        return sp.Pow(base, exp, evaluate=False)

    args = [_clean_display_ast(a, in_exponent=in_exponent) for a in node.args]

    if isinstance(node, sp.Mul):
        # 1) Combina (-1, Int(n)) -> Int(-n) apenas quando não for -1 * (1/q) fora de expoente
        merged: list[sp.Basic] = []
        i = 0
        while i < len(args):
            cur = args[i]
            if (
                cur == sp.Integer(-1)
                and i + 1 < len(args)
                and isinstance(args[i + 1], sp.Integer)
                and int(args[i + 1]) != 1
            ):
                merged.append(sp.Integer(-int(args[i + 1])))
                i += 2
                continue
            merged.append(cur)
            i += 1

        # 2) Remove fator '1⋅' redundante; dentro de expoentes usa Rational compacto (ex.: -2/3)
        merged2: list[sp.Basic] = []
        i = 0
        while i < len(merged):
            cur = merged[i]
            if (
                in_exponent
                and isinstance(cur, sp.Integer)
                and i + 1 < len(merged)
                and isinstance(merged[i + 1], sp.Pow)
                and merged[i + 1].exp == sp.Integer(-1)
                and isinstance(merged[i + 1].base, sp.Integer)
                and int(merged[i + 1].base) != 0
            ):
                merged2.append(sp.Rational(int(cur), int(merged[i + 1].base)))
                i += 2
                continue
            if cur == sp.Integer(1) and len(merged) > 1:
                i += 1
                continue
            merged2.append(cur)
            i += 1

        if not merged2:
            return sp.Integer(1)
        if len(merged2) == 1:
            return merged2[0]
        return sp.Mul(*merged2, evaluate=False)

    if isinstance(node, sp.Add):
        return sp.Add(*args, evaluate=False)

    try:
        return node.func(*args, evaluate=False)
    except TypeError:
        return node.func(*args)


def _parse_single_expr(raw: str, for_display: bool) -> sp.Expr:
    """Interpreta uma expressão algébrica individual em modo display (ordem preservada) ou eval."""
    norm, extra = _normalize_math_text(raw, for_display=for_display)
    local = _build_local_dict(for_display=for_display, extra_locals=extra)
    parsed = parse_expr(
        norm,
        local_dict=local,
        transformations=TRANSFORMATIONS,
        evaluate=not for_display,
    )
    if for_display:
        parsed = _clean_display_ast(parsed)  # type: ignore[assignment]
    return parsed


def _parse_condition(cond_str: str, for_display: bool = False) -> sp.Basic:
    """Interpreta condições de funções definidas por partes (ex.: 'x < 1', '-2 <= x < 2', 'x = 1', 'x != 0')."""
    c = cond_str.strip()
    c = re.sub(r"^(se|if|para|for)\b\s*", "", c, flags=re.IGNORECASE).strip()
    if c.lower() in ("caso contrario", "caso contrário", "senao", "senão", "otherwise", "else", "true"):
        return sp.true

    chain_match = re.match(
        r"^(.+?)\s*(<=|<|>=|>)\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*(<=|<|>=|>)\s*(.+)$",
        c,
    )
    if chain_match:
        left_s, op1, mid_s, op2, right_s = chain_match.groups()
        left_e = _parse_single_expr(left_s, for_display=for_display)
        mid_e = _parse_single_expr(mid_s, for_display=for_display)
        right_e = _parse_single_expr(right_s, for_display=for_display)
        rel_map = {"<": sp.Lt, "<=": sp.Le, ">": sp.Gt, ">=": sp.Ge}
        return sp.And(
            rel_map[op1](left_e, mid_e, evaluate=not for_display),
            rel_map[op2](mid_e, right_e, evaluate=not for_display),
            evaluate=not for_display,
        )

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
            lhs = _parse_single_expr(lhs_s, for_display=for_display)
            rhs = _parse_single_expr(rhs_s, for_display=for_display)
            return builder(lhs, rhs, evaluate=not for_display)

    return _parse_single_expr(c, for_display=for_display)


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
    pieces: list[Tuple[sp.Expr, sp.Basic]] = []

    for branch in branches_raw:
        if "," in branch:
            expr_part, cond_part = branch.rsplit(",", 1)
        elif re.search(r"\bse\b", branch, flags=re.IGNORECASE):
            expr_part, cond_part = re.split(r"\bse\b", branch, maxsplit=1, flags=re.IGNORECASE)
        else:
            raise ValueError(
                f"Ramo inválido na função por partes: '{branch}'. "
                "Use o formato '{ expr1, se cond1; expr2, se cond2 }'."
            )

        expr_parsed = _parse_single_expr(expr_part, for_display=for_display)
        cond_parsed = _parse_condition(cond_part, for_display=for_display)
        pieces.append((expr_parsed, cond_parsed))

    return sp.Piecewise(*pieces, evaluate=not for_display)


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


def _is_piecewise_braces(text: str) -> bool:
    """Distingue função por partes '{ expr, se x < 1; ... }' de chaves algébricas '{ (x+1)/x }'."""
    if not (text.startswith("{") and text.endswith("}")):
        return False
    inner = text[1:-1]
    return bool(";" in inner or re.search(r"\b(se|if|para|for|senao|senão|else)\b|[<>!=]", inner, flags=re.I))


def parse_function(raw_expr: str) -> Tuple[sp.Expr, sp.Expr]:
    """
    Retorna (display_expr, eval_expr):
    - display_expr: preserva a EXATA ordem digitada pelo usuário (evaluate=False + order='none')
    - eval_expr: preparada para avaliação simbólica real rigorosa no SymPy
    """
    stripped = raw_expr.strip()
    stripped_no_prefix = re.sub(r"^[a-zA-Z]\s*\(\s*[a-zA-Z]\s*\)\s*=\s*", "", stripped)
    stripped_no_prefix = re.sub(r"^[yY]\s*=\s*", "", stripped_no_prefix).strip()

    try:
        if _is_piecewise_braces(stripped_no_prefix):
            display_expr = _parse_brace_piecewise(stripped_no_prefix, for_display=True)
            eval_expr = _parse_brace_piecewise(stripped_no_prefix, for_display=False)
        else:
            display_expr = _parse_single_expr(raw_expr, for_display=True)
            eval_expr = _parse_single_expr(raw_expr, for_display=False)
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

    if low in ("+-oo", "-+oo", "+-inf", "-+inf", "+-infinito", "-+infinito", "±oo", "±inf", "±infinito"):
        return "+-oo", "+-"

    if low in ("oo", "+oo", "inf", "+inf", "infinito", "+infinito"):
        return sp.oo, "-"

    if low in ("-oo", "-inf", "-infinito"):
        return -sp.oo, "+"

    direction = "+-"
    if explicit_dir and explicit_dir.strip() in ("+", "-", "+-"):
        direction = explicit_dir.strip()
    elif len(s_clean) >= 2 and s_clean[-1] in ("+", "-"):
        direction = s_clean[-1]
        s_clean = s_clean[:-1].strip()

    try:
        pt = _parse_single_expr(s_clean, for_display=False)
    except Exception as exc:
        raise ValueError(f"Ponto de limite inválido '{raw_point}': {exc}") from exc

    if pt == sp.oo:
        return sp.oo, "-"
    if pt == -sp.oo:
        return -sp.oo, "+"

    return pt, direction


def format_input_paper(display_expr: sp.Expr) -> str:
    """
    Renderiza SOMENTE a função de entrada em 2D Unicode estilo escrita no papel,
    sem quebrar linhas no meio (wrap_line=False) e sem reordenar termos (order='none').
    """
    return sp.pretty(
        display_expr,
        use_unicode=True,
        root_notation=True,
        wrap_line=False,
        order="none",
    )


def format_limit_header(var: sp.Symbol, point: sp.Basic | str, direction: str) -> str:
    """Formata cabeçalho compacto indicando a tendência do limite (ex.: 'x → 1⁺', 'x → ±∞')."""
    if point == "+-oo":
        pt_str = "±∞"
    elif point == sp.oo:
        pt_str = "+∞"
    elif point == -sp.oo:
        pt_str = "-∞"
    else:
        pt_str = _format_scalar_output(point).replace("pi", "π")
        if direction == "+":
            pt_str += "⁺"
        elif direction == "-":
            pt_str += "⁻"
    return f"{var.name} → {pt_str}"


class SideStatus(str, Enum):
    """Classificação matemática rigorosa da avaliação de um limite lateral."""
    OK = "ok"
    OUT_OF_DOMAIN = "out_of_domain"
    NON_EXISTENT = "non_existent"
    DEPENDS_ON_PARAMS = "depends_on_params"
    UNKNOWN = "unknown"


def _select_active_piecewise(expr: sp.Expr, var: sp.Symbol, test_pt: sp.Basic) -> sp.Expr:
    """Reduz ramos Piecewise apenas ao ramo ativo em x = test_pt para checagem de domínio."""
    if not expr.has(sp.Piecewise):
        return expr

    def _reduce_pw(pw: sp.Piecewise) -> sp.Expr:
        for branch_expr, cond in pw.args:
            if cond == sp.true:
                return _select_active_piecewise(branch_expr, var, test_pt)
            c_sub = cond.subs(var, test_pt)
            if c_sub == sp.true:
                return _select_active_piecewise(branch_expr, var, test_pt)
            if c_sub == sp.false:
                continue
            try:
                if bool(c_sub):
                    return _select_active_piecewise(branch_expr, var, test_pt)
            except Exception:
                return pw
        return sp. nan  # Nenhum ramo definido nesse ponto

    return expr.replace(lambda n: isinstance(n, sp.Piecewise), _reduce_pw)


def _is_real_on_side(eval_expr: sp.Expr, var: sp.Symbol, pt: sp.Basic, side: str) -> bool:
    """
    Verifica se a função está definida em R na vizinhança lateral analisada:
      - pt finito e side == '+': testa x = pt + eps
      - pt finito e side == '-': testa x = pt - eps
      - pt == +oo: testa x grande positivo
      - pt == -oo: testa x grande negativo
    """
    if pt == sp.oo:
        test_pts = (sp.Integer(10**7), sp.Integer(10**11))
        pt_syms: set[sp.Symbol] = set()
    elif pt == -sp.oo:
        test_pts = (sp.Integer(-(10**7)), sp.Integer(-(10**11)))
        pt_syms = set()
    else:
        deltas = (sp.Rational(1, 10**7), sp.Rational(1, 10**11))
        test_pts = tuple(pt + d if side == "+" else pt - d for d in deltas)
        pt_syms = pt.free_symbols

    for test_pt in test_pts:
        active = _select_active_piecewise(eval_expr, var, test_pt)
        if active == sp.nan:
            return False

        for node in sp.preorder_traversal(active):
            if isinstance(node, sp.Pow) and isinstance(node.exp, sp.Rational) and node.exp.q % 2 == 0:
                rad = node.base.subs(var, test_pt)
                if rad.free_symbols:
                    rad = sp.simplify(rad)
                if not rad.free_symbols:
                    val = complex(rad.evalf(40))
                    strict = bool(node.exp < 0)
                    if abs(val.imag) > 1e-25 or val.real < (1e-30 if strict else -1e-30):
                        return False
            elif isinstance(node, sp.log):
                larg = node.args[0].subs(var, test_pt)
                if larg.free_symbols:
                    larg = sp.simplify(larg)
                if not larg.free_symbols:
                    val = complex(larg.evalf(40))
                    if abs(val.imag) > 1e-25 or val.real <= 0:
                        return False
            elif isinstance(node, (sp.asin, sp.acos)):
                aarg = node.args[0].subs(var, test_pt)
                if aarg.free_symbols:
                    aarg = sp.simplify(aarg)
                if not aarg.free_symbols:
                    val = complex(aarg.evalf(40))
                    if abs(val.imag) > 1e-25 or abs(val.real) > 1 + 1e-25:
                        return False

        if not (active.free_symbols - {var}) and not pt_syms:
            try:
                gval = complex(active.subs(var, test_pt).evalf(40))
                if abs(gval.imag) > 1e-20:
                    return False
            except ZeroDivisionError:
                pass
            except Exception:
                pass

    return True


def _eval_one_side(
    eval_expr: sp.Expr,
    var: sp.Symbol,
    pt: sp.Basic,
    side: str,
) -> Tuple[SideStatus, Optional[sp.Basic], Tuple[str, ...]]:
    """Calcula um limite lateral (ou no infinito) de forma rigorosa em R."""
    if not _is_real_on_side(eval_expr, var, pt, side):
        return SideStatus.OUT_OF_DOMAIN, None, ()

    try:
        if pt in (sp.oo, -sp.oo):
            raw = sp.limit(eval_expr, var, pt)
        elif eval_expr.has(sp.Piecewise):
            h = sp.Symbol("_h_lim", positive=True, real=True)
            shifted = eval_expr.subs(var, pt + h if side == "+" else pt - h)
            raw = sp.limit(shifted, h, 0, "+")
        else:
            raw = sp.limit(eval_expr, var, pt, side)
    except NotImplementedError:
        return SideStatus.UNKNOWN, None, ()
    except Exception:
        return SideStatus.UNKNOWN, None, ()

    if raw.has(sp.Limit):
        return SideStatus.UNKNOWN, None, ()

    if raw in (sp.zoo, sp.nan) or raw.has(sp.AccumBounds) or raw.has(sp.zoo) or raw.has(sp.nan):
        return SideStatus.NON_EXISTENT, None, ()

    extra_syms = (eval_expr.free_symbols | (pt.free_symbols if isinstance(pt, sp.Basic) else set())) - {var}

    if raw not in (sp.oo, -sp.oo) and (raw.has(sp.oo) or raw.has(-sp.oo)):
        if raw.has(sp.I):
            return SideStatus.NON_EXISTENT, None, ()
        if extra_syms:
            dep_syms = sorted(s.name for s in (raw.free_symbols & extra_syms)) or sorted(s.name for s in extra_syms)
            return SideStatus.DEPENDS_ON_PARAMS, None, tuple(dep_syms)
        return SideStatus.NON_EXISTENT, None, ()

    if raw in (sp.oo, -sp.oo):
        return SideStatus.OK, raw, ()

    simplified = sp.simplify(raw)
    if simplified.has(sp.I):
        return SideStatus.NON_EXISTENT, None, ()

    # Racionaliza denominadores numéricos com radicais (ex.: -1/(-sqrt(3)+sqrt(2)) -> sqrt(2) + sqrt(3))
    if not simplified.free_symbols:
        try:
            rationalized = sp.radsimp(simplified)
            den_has_rad = any(
                isinstance(n, sp.Pow) and isinstance(n.exp, sp.Rational) and n.exp.q > 1
                for n in sp.preorder_traversal(sp.denom(simplified))
            )
            if den_has_rad or sp.count_ops(rationalized) <= sp.count_ops(simplified):
                simplified = rationalized
        except Exception:
            pass

    return SideStatus.OK, simplified, ()


def _find_hidden_param_assumptions(
    eval_expr: sp.Expr,
    display_expr: sp.Expr,
    raw_expr: str,
    var: sp.Symbol,
    pt: sp.Basic,
    result: sp.Basic,
) -> list[str]:
    """
    Detecta hipóteses implícitas sobre parâmetros usadas ao cancelar denominadores
    (ex.: Ex. 21 assume 'a ≠ 0'; Ex. 90 assume 'n ≠ m'; Ex. 99 assume 'r ≠ 0').
    """
    if pt in (sp.oo, -sp.oo) or result in (sp.oo, -sp.oo):
        return []
    extra = (eval_expr.free_symbols | display_expr.free_symbols | pt.free_symbols) - {var}
    if not extra:
        return []

    visible_den_syms = sp.denom(result).free_symbols
    conds: list[str] = []
    h = sp.Symbol("_h_ser", real=True)

    # Inclui também o denominador antes de cancelamentos automáticos (ex.: (x^r - 1)/(x^r - 1))
    candidates: list[sp.Expr] = [sp.cancel(eval_expr), eval_expr]
    try:
        disp_eval_like = display_expr.replace(LN_DISPLAY_FUNC, sp.log)
        if not disp_eval_like.has(sp.Sum):
            candidates.append(disp_eval_like)
    except Exception:
        pass

    def _order_key(sym: sp.Symbol) -> Tuple[int, str]:
        m = re.search(rf"\b{re.escape(sym.name)}\b", raw_expr)
        return (m.start() if m else 10**9, sym.name)

    for expr_form in candidates:
        if expr_form == eval_expr or expr_form == sp.cancel(eval_expr):
            _, den = sp.fraction(expr_form)
        else:
            # Em display_expr (evaluate=False), extrai fatores com expoente -1 no produto principal
            den_factors = [
                a.base for a in (expr_form.args if isinstance(expr_form, sp.Mul) else ())
                if isinstance(a, sp.Pow) and a.exp == sp.Integer(-1)
            ]
            den = sp.Mul(*den_factors) if den_factors else sp.Integer(1)

        if den == 1:
            continue
        try:
            ser = sp.series(den.subs(var, pt + h), h, 0, 3).removeO().expand()
        except Exception:
            continue

        lead = sp.Integer(0)
        for deg in range(0, 3):
            c = ser.subs(h, 0) if deg == 0 else ser.coeff(h, deg)
            if sp.simplify(c) != 0:
                lead = sp.factor(c)
                break
        if lead == 0:
            continue

        lead_syms = lead.free_symbols & extra
        if not lead_syms or lead_syms <= visible_den_syms:
            continue

        factors = lead.args if isinstance(lead, sp.Mul) else (lead,)
        for factor in factors:
            fsyms = factor.free_symbols & extra
            if not fsyms or fsyms <= visible_den_syms:
                continue
            if len(fsyms) == 1:
                s = next(iter(fsyms))
                sols = sp.solve(factor, s)
                for sol in sols:
                    note = f"{s} ≠ {_format_scalar_output(sol)}"
                    if note not in conds:
                        conds.append(note)
            elif len(fsyms) == 2:
                a_s, b_s = sorted(fsyms, key=_order_key)
                sols = sp.solve(factor, a_s)
                if len(sols) == 1 and sols[0] == b_s:
                    note = f"{a_s} ≠ {b_s}"
                    if note not in conds:
                        conds.append(note)

    return conds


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

    s = str(val)
    s = s.replace("**", "^")
    s = re.sub(r"\blog\(", "ln(", s)
    s = re.sub(r"\bE\b", "e", s)
    return s


def _format_depends_msg(params: Tuple[str, ...]) -> str:
    if params:
        return f"Depende de {', '.join(params)}"
    return "Depende dos parâmetros"


def _status_to_message(st: SideStatus, params: Tuple[str, ...] = ()) -> str:
    """Traduz status de não-existência/indeterminação em mensagem clara."""
    if st == SideStatus.OUT_OF_DOMAIN:
        return "não existe em ℝ (fora do domínio)"
    if st == SideStatus.DEPENDS_ON_PARAMS:
        return _format_depends_msg(params)
    if st == SideStatus.UNKNOWN:
        return "Não foi possível calcular"
    return "Não existe"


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
    preservando sua ordem original, e retorna o limite com rigor em R.
    """
    req = build_request(raw_expr, raw_point, raw_var=raw_var, explicit_dir=explicit_dir)
    pretty_in = format_input_paper(req.display_expr)
    header = format_limit_header(req.var, req.point, req.direction)

    # Caso 1: x -> +-oo
    if req.point == "+-oo":
        st_pos, l_pos, dep_pos = _eval_one_side(req.eval_expr, req.var, sp.oo, "-")
        st_neg, l_neg, dep_neg = _eval_one_side(req.eval_expr, req.var, -sp.oo, "+")

        if st_pos == SideStatus.OK and st_neg == SideStatus.OK:
            assert l_pos is not None and l_neg is not None
            if _limits_equal(l_pos, l_neg):
                return LimitResult(pretty_in, header, _format_scalar_output(l_pos), True)
            # Só usa ±∞ ou ±valor quando o sinal do resultado acompanha o sinal do infinito (+ em +∞ e - em -∞)
            if l_pos == sp.oo and l_neg == -sp.oo:
                return LimitResult(pretty_in, header, "±∞", True)
            if (
                l_pos not in (sp.oo, -sp.oo)
                and l_neg not in (sp.oo, -sp.oo)
                and sp.simplify(l_pos + l_neg) == 0
                and l_pos.is_positive is True
            ):
                return LimitResult(pretty_in, header, f"±{_format_scalar_output(l_pos)}", True)
            out_neg = _format_scalar_output(l_neg)
            out_pos = _format_scalar_output(l_pos)
            return LimitResult(pretty_in, header, f"-∞: {out_neg} | +∞: {out_pos}", True)

        if st_pos == SideStatus.OK and st_neg == SideStatus.OUT_OF_DOMAIN:
            assert l_pos is not None
            return LimitResult(pretty_in, header, f"{_format_scalar_output(l_pos)} (somente em +∞)", True)
        if st_neg == SideStatus.OK and st_pos == SideStatus.OUT_OF_DOMAIN:
            assert l_neg is not None
            return LimitResult(pretty_in, header, f"{_format_scalar_output(l_neg)} (somente em -∞)", True)

        if SideStatus.DEPENDS_ON_PARAMS in (st_pos, st_neg):
            merged_deps = tuple(sorted(set(dep_pos) | set(dep_neg)))
            return LimitResult(pretty_in, header, _format_depends_msg(merged_deps), False)
        if SideStatus.UNKNOWN in (st_pos, st_neg):
            return LimitResult(pretty_in, header, "Não foi possível calcular", False)
        if st_pos == SideStatus.OUT_OF_DOMAIN and st_neg == SideStatus.OUT_OF_DOMAIN:
            return LimitResult(pretty_in, header, "não existe em ℝ (fora do domínio)", False)
        return LimitResult(pretty_in, header, "Não existe", False)

    # Caso 2: x -> +oo ou x -> -oo
    if req.point in (sp.oo, -sp.oo):
        st, val, deps = _eval_one_side(req.eval_expr, req.var, req.point, req.direction)
        if st != SideStatus.OK or val is None:
            return LimitResult(pretty_in, header, _status_to_message(st, deps), False)
        return LimitResult(pretty_in, header, _format_scalar_output(val), True)

    # Caso 3: Limite lateral explícito (x -> a+ ou x -> a-)
    assert isinstance(req.point, sp.Basic)
    if req.direction in ("+", "-"):
        st, val, deps = _eval_one_side(req.eval_expr, req.var, req.point, req.direction)
        if st != SideStatus.OK or val is None:
            return LimitResult(pretty_in, header, _status_to_message(st, deps), False)
        assumptions = _find_hidden_param_assumptions(
            req.eval_expr, req.display_expr, req.raw_expr, req.var, req.point, val
        )
        suffix = f" (supondo {', '.join(assumptions)})" if assumptions else ""
        return LimitResult(pretty_in, header, f"{_format_scalar_output(val)}{suffix}", True)

    # Caso 4: Limite bilateral finito (x -> a)
    st_r, l_right, deps_r = _eval_one_side(req.eval_expr, req.var, req.point, "+")
    st_l, l_left, deps_l = _eval_one_side(req.eval_expr, req.var, req.point, "-")

    if st_r == SideStatus.OK and st_l == SideStatus.OK:
        assert l_right is not None and l_left is not None
        if not _limits_equal(l_right, l_left):
            return LimitResult(pretty_in, header, "Não existe", False)
        assumptions = _find_hidden_param_assumptions(
            req.eval_expr, req.display_expr, req.raw_expr, req.var, req.point, l_right
        )
        suffix = f" (supondo {', '.join(assumptions)})" if assumptions else ""
        return LimitResult(pretty_in, header, f"{_format_scalar_output(l_right)}{suffix}", True)

    # Se apenas um dos lados pertence ao domínio real D_f, informa explicitamente
    if st_r == SideStatus.OK and st_l == SideStatus.OUT_OF_DOMAIN:
        assert l_right is not None
        assumptions = _find_hidden_param_assumptions(
            req.eval_expr, req.display_expr, req.raw_expr, req.var, req.point, l_right
        )
        suffix = f" (supondo {', '.join(assumptions)})" if assumptions else ""
        return LimitResult(pretty_in, header, f"{_format_scalar_output(l_right)}{suffix} (somente pela direita)", True)

    if st_l == SideStatus.OK and st_r == SideStatus.OUT_OF_DOMAIN:
        assert l_left is not None
        assumptions = _find_hidden_param_assumptions(
            req.eval_expr, req.display_expr, req.raw_expr, req.var, req.point, l_left
        )
        suffix = f" (supondo {', '.join(assumptions)})" if assumptions else ""
        return LimitResult(pretty_in, header, f"{_format_scalar_output(l_left)}{suffix} (somente pela esquerda)", True)

    if st_r == SideStatus.OUT_OF_DOMAIN and st_l == SideStatus.OUT_OF_DOMAIN:
        return LimitResult(pretty_in, header, "não existe em ℝ (fora do domínio)", False)
    if SideStatus.DEPENDS_ON_PARAMS in (st_r, st_l):
        merged_deps = tuple(sorted(set(deps_r) | set(deps_l)))
        return LimitResult(pretty_in, header, _format_depends_msg(merged_deps), False)
    if SideStatus.UNKNOWN in (st_r, st_l):
        return LimitResult(pretty_in, header, "Não foi possível calcular", False)

    return LimitResult(pretty_in, header, "Não existe", False)
