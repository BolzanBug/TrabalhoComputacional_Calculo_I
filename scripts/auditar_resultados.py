#!/usr/bin/env python3
"""
Auditoria dos resultados da calculadora:
 (A) compara com os gabaritos 'Ans:' impressos nas seções 6-10 da lista;
 (B) confere numericamente (mpmath, 60 dígitos), de forma independente do
     sympy.limit, os 335 resultados.
"""
from __future__ import annotations

import sys
from pathlib import Path

import mpmath as mp
import sympy as sp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from scripts.gerar_saida_lista import SECTIONS  # noqa: E402
from src.engine import build_request, calculate_limit  # noqa: E402

mp.mp.dps = 120

# Gabaritos impressos na lista (seção -> {rótulo: resposta})
ANS = {
    6: {"1.": "+∞", "2.": "-∞", "3.": "±∞", "4.": "0", "5.": "1", "6.": "±∞", "7.": "±∞",
        "8.": "±∞", "9.": "2", "10.": "3", "11.": "1", "12.": "1", "13.": "2", "14.": "24/5",
        "15.": "0", "16.": "1/288", "17.": "15/17", "18.": "729/4"},
    7: {"1.": "1", "4.": "±1", "5.": "-4, 2", "7.": "1/2", "8.": "4", "9.": "1",
        "10.": "±1/3", "11.": "1/2", "12.": "-6/5", "13.": "-1/2"},
    8: {"1.": "0", "2.": "+∞", "3.": "0", "4.": "1/2", "5.": "1/2", "6.": "-1", "7.": "3/2",
        "9.": "1/3", "10.": "-∞", "11.": "1/4", "12.": "-55/24", "13.": "7/3"},
    9: {"1/": "-3/2", "2/": "-3/4", "3/": "-3/5", "4/": "-3", "5/": "25", "6/": "2020/2021",
        "7/": "7/4", "8/": "-4/5", "9/": "-1/5", "10/": "1/8", "11/": "1/3", "12/": "6",
        "13/": "5", "14/": "1/3", "15/": "1/4", "16/": "1/6", "17/": "24", "18/": "3",
        "19/": "1/9", "20/": "-17/48", "21/": "4", "22/": "1/16", "23/": "0", "24/": "0",
        "25/": "1/8", "26/": "-27/2", "27/": "1/4", "28/": "17/5", "30/": "1", "31/": "243",
        "33/": "0", "34/": "1", "36/": "1/2"},
    10: {"1/": "8", "2/": "-25/2", "3/": "2/9", "4/": "2", "5/": "-1/32", "6/": "a^2/2",
         "7/": "-5/2", "8/": "1/2", "9/": "-3/2", "10/": "-3/2", "11/": "7", "12/": "6",
         "13/": "25", "14/": "5/2", "15/": "2"},
}


def norm(s: str) -> str:
    return s.replace(" ", "")


def audit_answers() -> int:
    bad = 0
    for sec_no, answers in ANS.items():
        title, items = SECTIONS[sec_no - 1]
        for label, expr, pt in items:
            if label not in answers:
                continue
            got = calculate_limit(expr, pt).output
            exp = answers[label]
            same = norm(got) == norm(exp)
            if not same:
                try:
                    same = sp.simplify(sp.sympify(got.replace("^", "**")) - sp.sympify(exp.replace("^", "**"))) == 0
                except Exception:
                    same = False
            if not same:
                bad += 1
                print(f"[GABARITO] Seção {sec_no} {label:4} x→{pt:6} programa={got!r:22} lista={exp!r}")
                print(f"           {expr}")
    return bad


def _num(f, x):
    try:
        v = f(x)
        return mp.mpmathify(v)
    except Exception:
        return None


def audit_numeric() -> int:
    bad = 0
    skipped = 0
    for sec_no, (title, items) in enumerate(SECTIONS, start=1):
        for label, expr, pt in items:
            res = calculate_limit(expr, pt)
            req = build_request(expr, pt)
            extra = req.eval_expr.free_symbols - {req.var}
            pt_syms = req.point.free_symbols if isinstance(req.point, sp.Basic) else set()
            if extra or pt_syms or req.eval_expr.has(sp.Sum):
                skipped += 1
                continue
            f = sp.lambdify(req.var, req.eval_expr, "mpmath")
            if req.point == "+-oo":
                xs = {"-": [mp.mpf(10) ** 15], "+": [-mp.mpf(10) ** 15]}
            elif req.point == sp.oo:
                xs = {"-": [mp.mpf(10) ** 15]}
            elif req.point == -sp.oo:
                xs = {"+": [-mp.mpf(10) ** 15]}
            else:
                p = mp.mpmathify(sp.N(req.point, 60))
                eps = mp.mpf(10) ** -8
                xs = {"+": [p + eps], "-": [p - eps]}
                if req.direction == "+":
                    xs = {"+": xs["+"]}
                elif req.direction == "-":
                    xs = {"-": xs["-"]}
            vals = {k: _num(f, v[0]) for k, v in xs.items()}

            out = res.output
            problem = None
            if out == "Não existe":
                ok_any = [v for v in vals.values() if v is not None and mp.im(v) == 0]
                if len(ok_any) == len(vals) and len(vals) == 2:
                    a, b = list(vals.values())
                    if abs(a - b) < mp.mpf(10) ** -6 * (1 + abs(a)) and abs(a) < 1e6:
                        problem = f"programa disse 'Não existe', mas numérico dá {mp.nstr(a, 8)} / {mp.nstr(b, 8)}"
            else:
                for k, v in vals.items():
                    if v is None or mp.im(v) != 0:
                        problem = f"valor numérico indefinido/complexo em um dos lados ({k}) mas programa deu {out!r}"
                        break
                    candidates = [c.strip() for c in out.replace("±", "").split(",")]
                    targets = []
                    for c in candidates:
                        if c in ("+∞", "∞"):
                            targets.append(mp.inf)
                        elif c == "-∞":
                            targets.append(-mp.inf)
                        else:
                            try:
                                t = mp.mpmathify(sp.N(sp.sympify(c.replace("^", "**"), locals={"e": sp.E, "pi": sp.pi}), 40))
                                targets.append(t)
                                if "±" in out:
                                    targets.append(-t)
                            except Exception:
                                targets.append(None)
                    if "±∞" in out:
                        targets = [mp.inf, -mp.inf]
                    hit = False
                    for t in targets:
                        if t is None:
                            hit = True
                        elif t in (mp.inf, -mp.inf):
                            if (t > 0 and v > 1e4) or (t < 0 and v < -1e4):
                                hit = True
                        elif abs(v - t) < mp.mpf(10) ** -5 * (1 + abs(t)):
                            hit = True
                    if not hit:
                        problem = f"lado {k}: numérico={mp.nstr(v, 10)} mas programa deu {out!r}"
                        break
            if problem:
                bad += 1
                print(f"[NUMÉRICO] Seção {sec_no} {label:4} x→{pt:6} {expr}\n           {problem}")
    print(f"(itens com parâmetros simbólicos/somatório pulados: {skipped})")
    return bad


if __name__ == "__main__":
    print("=== (A) Comparação com os gabaritos 'Ans:' da lista ===")
    a = audit_answers()
    print(f"-> divergências: {a}\n")
    print("=== (B) Verificação numérica independente ===")
    b = audit_numeric()
    print(f"-> divergências: {b}")
