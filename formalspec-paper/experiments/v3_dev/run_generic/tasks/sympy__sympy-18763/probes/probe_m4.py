def probe_01_subs_neg_expr_with_mul():
    """O01: 3*Subs(-x+y, (x,), (1,)) should produce LaTeX with parenthesized expression"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 3 * Subs(-x + y, (x,), (1,))
    return latex(expr)

def probe_02_subs_simple_atom():
    """O02: Subs(x, (x,), (1,)) should produce LaTeX without unnecessary parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(x, (x,), (1,))
    return latex(expr)

def probe_03_subs_mul_precedence_consistency():
    """O03: _print_Subs uses PRECEDENCE['Mul'] for parenthesizing, same as other constructs"""
    from sympy.printing.latex import LatexPrinter
    from sympy.printing.precedence import PRECEDENCE
    # Check that PRECEDENCE["Mul"] is defined and numeric
    return PRECEDENCE.get("Mul", None)

def probe_04_subs_add_expr():
    """O01: Subs with Add expression inside should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y, z
    expr = 2 * Subs(x + y + z, (x,), (1,))
    return latex(expr)

def probe_05_subs_sub_expr():
    """O01: Subs with subtraction expression should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = -5 * Subs(x - y, (x,), (2,))
    return latex(expr)

def probe_06_subs_mul_expr():
    """O01: Subs with Mul expression should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 7 * Subs(x * y, (x,), (3,))
    return latex(expr)

def probe_07_subs_pow_expr():
    """O02: Subs with Pow expression should not be over-parenthesized when standalone"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = Subs(x**2, (x,), (4,))
    return latex(expr)

def probe_08_subs_nested_add():
    """O01: Subs with nested Add should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y, z
    expr = 4 * Subs((x + y) + z, (x,), (5,))
    return latex(expr)

def probe_09_subs_simple_mul_no_paren():
    """O02: Subs(x*y, (x,), (1,)) standalone should not have outer parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = Subs(x * y, (x,), (1,))
    return latex(expr)

def probe_10_subs_neg_one_coeff():
    """O01: Subs with negative coefficient should handle parentheses correctly"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = -1 * Subs(-x + y, (x,), (1,))
    return latex(expr)

def probe_11_subs_rational_coeff():
    """O01: Subs with rational coefficient should parenthesize inner expression"""
    from sympy import Subs, latex, Rational
    from sympy.abc import x, y
    expr = Rational(1, 2) * Subs(x - y, (x,), (1,))
    return latex(expr)

def probe_12_subs_complex_expr():
    """O01: Subs with complex expression (Add + Mul) should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y, z
    expr = 3 * Subs(x * y + z, (x,), (2,))
    return latex(expr)

def probe_13_subs_preserve_simple_symbol():
    """PRESERVE: Subs(z, (z,), (0,)) should remain simple without parentheses"""
    from sympy import Subs, latex
    from sympy.abc import z
    expr = Subs(z, (z,), (0,))
    return latex(expr)

def probe_14_subs_preserve_number():
    """PRESERVE: Subs(5, (x,), (1,)) should remain simple without parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(5, (x,), (1,))
    return latex(expr)

def probe_15_subs_preserve_negative_number():
    """PRESERVE: Subs(-3, (x,), (1,)) should remain simple without unnecessary parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(-3, (x,), (1,))
    return latex(expr)

def probe_16_subs_preserve_mul_standalone():
    """PRESERVE: Subs(x*y, (x,), (1,)) standalone should not add extra parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = Subs(x * y, (x,), (1,))
    return latex(expr)

def probe_17_subs_preserve_pow_standalone():
    """PRESERVE: Subs(x**3, (x,), (1,)) standalone should not add extra parentheses"""
    from sympy import Subs, latex
    from sympy.abc import x
    expr = Subs(x**3, (x,), (1,))
    return latex(expr)

def probe_18_subs_strict_precedence_check():
    """O03: Verify that parenthesize is called with strict=True and PRECEDENCE['Mul']"""
    # This probe observes the behavior by checking if the printer's parenthesize method
    # would apply to a typical Subs expression at Mul precedence
    from sympy.printing.latex import LatexPrinter
    from sympy.printing.precedence import precedence_traditional, PRECEDENCE
    from sympy import Add, Symbol
    x, y = Symbol('x'), Symbol('y')
    expr = Add(x, y, evaluate=False)  # Ensures it's an Add object
    prec_val = precedence_traditional(expr)
    mul_prec = PRECEDENCE.get("Mul", 0)
    # Return what would happen with strict=True at Mul precedence
    return {
        'expr_precedence': prec_val,
        'mul_precedence': mul_prec,
        'needs_parentheses_strict': prec_val < mul_prec,
        'needs_parentheses_nonstrict': prec_val <= mul_prec
    }

def probe_19_subs_mixed_signs():
    """O01: Subs with mixed signs like -x - y should be parenthesized when multiplied"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 2 * Subs(-x - y, (x,), (1,))
    return latex(expr)

def probe_20_subs_zero_coeff():
    """PRESERVE: 0*Subs(...) should still work and produce appropriate LaTeX"""
    from sympy import Subs, latex
    from sympy.abc import x, y
    expr = 0 * Subs(x + y, (x,), (1,))
    return latex(expr)


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
