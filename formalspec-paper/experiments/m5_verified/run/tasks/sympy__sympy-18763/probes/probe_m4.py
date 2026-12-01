def probe_01_subs_basic_latex():
    """PRESERVE: Basic Subs LaTeX printing without multiplication preserves current formatting"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_02_subs_multiplied_latex():
    """O03: 3*Subs(-x+y, (x,),(1,)) should produce parenthesized inner expression in LaTeX"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = 3 * Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_03_subs_negated_latex():
    """O03: -Subs(-x+y, (x,),(1,)) should parenthesize inner expression in LaTeX"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = -Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_04_subs_addition_latex():
    """O03: (x+1)*Subs(-x+y, (x,),(1,)) should parenthesize inner expression in LaTeX"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = (x + 1) * Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_05_subs_nested_addition_latex():
    """O03: Subs(x + y + z, (x, y), (1, 2)) should be parenthesized when multiplied"""
    from sympy import Subs
    from sympy.abc import x, y, z
    expr = 2 * Subs(x + y + z, (x, y), (1, 2))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_06_subs_single_term_latex():
    """PRESERVE: Subs(x, (x,),(1,)) multiplied should not add unnecessary parentheses"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = 5 * Subs(x, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_07_subs_multiplication_order_latex():
    """O03: Subs(-x+y, (x,),(1,)) * 3 should behave identically to 3 * Subs(-x+y, (x,),(1,))"""
    from sympy import Subs
    from sympy.abc import x, y
    expr1 = 3 * Subs(-x + y, (x,), (1,))
    expr2 = Subs(-x + y, (x,), (1,)) * 3
    from sympy.printing.latex import latex
    return (latex(expr1), latex(expr2))


def probe_08_subs_complex_inner_latex():
    """O03: Subs with complex inner expression like x*y - z**2 should be parenthesized when multiplied"""
    from sympy import Subs, symbols
    x, y, z = symbols('x y z')
    expr = 2 * Subs(x*y - z**2, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_09_subs_fraction_inner_latex():
    """O03: Subs with fractional inner expression like x/2 + y should be parenthesized when multiplied"""
    from sympy import Subs, Rational
    from sympy.abc import x, y
    expr = 3 * Subs(x*Rational(1, 2) + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_10_subs_parentheses_count():
    """O03: Count of '\\left(' and '\\right)' around inner expression in multiplied Subs"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = 3 * Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    tex = latex(expr)
    # Count parentheses around the inner expression part (before |_{...})
    inner_part = tex.split(r'\\right|_')[0]
    left_count = inner_part.count(r'\left(')
    right_count = inner_part.count(r'\right)')
    return (left_count, right_count)


def probe_11_subs_multiple_variables_latex():
    """O03: Subs with multiple variables like Subs(x+y+z, (x,y,z), (1,2,3)) multiplied"""
    from sympy import Subs, symbols
    x, y, z = symbols('x y z')
    expr = 2 * Subs(x + y + z, (x, y, z), (1, 2, 3))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_12_subs_constant_inner_latex():
    """PRESERVE: Subs with constant inner expression like Subs(5, (x,),(1,)) multiplied"""
    from sympy import Subs
    from sympy.abc import x
    expr = 3 * Subs(5, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_13_subs_unary_minus_inner_latex():
    """O03: Subs with unary minus inner expression like Subs(-x, (x,),(1,)) multiplied"""
    from sympy import Subs
    from sympy.abc import x
    expr = 2 * Subs(-x, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_14_subs_power_inner_latex():
    """O03: Subs with power inner expression like Subs(x**2, (x,),(1,)) multiplied"""
    from sympy import Subs
    from sympy.abc import x
    expr = 3 * Subs(x**2, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_15_subs_mixed_operations_latex():
    """O03: Subs with mixed operations like 2*x - y/3 + z**2 multiplied"""
    from sympy import Subs, Rational, symbols
    x, y, z = symbols('x y z')
    expr = 2 * Subs(2*x - y*Rational(1, 3) + z**2, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_16_subs_empty_tuple_latex():
    """PRESERVE: Subs with empty substitution tuple should still work"""
    from sympy import Subs
    from sympy.abc import x
    expr = 2 * Subs(x, (), ())
    from sympy.printing.latex import latex
    return latex(expr)


def probe_17_subs_single_element_tuple_latex():
    """O03: Subs with single-element tuples like Subs(-x+y, (x,), (1,)) multiplied"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = 4 * Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_18_subs_nested_subs_latex():
    """O03: Nested Subs like Subs(Subs(x+y, (x,),(1,)), (y,),(2,)) multiplied"""
    from sympy import Subs
    from sympy.abc import x, y
    inner = Subs(x + y, (x,), (1,))
    expr = 2 * Subs(inner, (y,), (2,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_19_subs_with_function_latex():
    """O03: Subs containing function calls like Subs(sin(x)+cos(y), (x,),(1,)) multiplied"""
    from sympy import Subs, sin, cos
    from sympy.abc import x, y
    expr = 3 * Subs(sin(x) + cos(y), (x,), (1,))
    from sympy.printing.latex import latex
    return latex(expr)


def probe_20_subs_zero_coefficient_latex():
    """PRESERVE: Subs multiplied by zero should still produce valid LaTeX"""
    from sympy import Subs
    from sympy.abc import x, y
    expr = 0 * Subs(-x + y, (x,), (1,))
    from sympy.printing.latex import latex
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
