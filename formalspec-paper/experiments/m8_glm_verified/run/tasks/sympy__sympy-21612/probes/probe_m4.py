def probe_01_compound_denom_frac():
    """O01: Wrap denominator in parentheses when it's a compound expression (nested frac)."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\frac{a^3+b}{c}}{\frac{1}{c^2}}")
    return str(expr)

def probe_02_simple_frac():
    """O02: Preserve existing behavior for simple (non-compound) denominators."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{a}{b}")
    return str(expr)

def probe_03_simple_num():
    """O03: Preserve existing behavior for simple numerators."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{1}{c}")
    return str(expr)

def probe_04_nested_num():
    """O04: Correctly handle nested fractions in the numerator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\frac{a}{b}}{c}")
    return str(expr)

def probe_05_nested_both():
    """O05: Correctly handle nested fractions in both numerator and denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\frac{a}{b}}{\frac{c}{d}}")
    return str(expr)

def probe_06_diff_op():
    """O06: Preserve existing behavior for differential fraction handling."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{dy}{dx}")
    return str(expr)

def probe_07_partial_op():
    """O06: Preserve existing behavior for partial derivative fraction handling."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\partial y}{\partial x}")
    return str(expr)

def probe_08_deeply_nested_denom():
    """O01: Wrap denominator in parentheses for deeply nested fractions."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{1}{\frac{a}{\frac{b}{c}}}")
    return str(expr)

def probe_09_frac_addition_denom():
    """PRESERVE: Preserve existing behavior for addition in denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{1}{a+b}")
    return str(expr)

def probe_10_frac_mult_denom():
    """PRESERVE: Preserve existing behavior for multiplication in denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{1}{ab}")
    return str(expr)

def probe_11_nested_frac_num_compound():
    """O04: Correctly handle nested compound fractions in the numerator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\frac{a+b}{c}}{d}")
    return str(expr)

def probe_12_nested_frac_denom_compound():
    """O01: Wrap compound denominator in parentheses for nested fraction."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{a}{\frac{b+c}{d}}")
    return str(expr)

def probe_13_diff_op_expr():
    """O06: Preserve existing behavior for differential with expression."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{d(x^2)}{dx}")
    return str(expr)

def probe_14_partial_op_expr():
    """O06: Preserve existing behavior for partial derivative with expression."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\partial (x^2)}{\partial x}")
    return str(expr)

def probe_15_simple_frac_with_power():
    """PRESERVE: Preserve existing behavior for simple fractions with powers."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{a^2}{b^3}")
    return str(expr)

def probe_16_nested_frac_same_var():
    """O05: Correctly handle nested fractions with same variable in numerator and denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{\frac{1}{x}}{\frac{1}{x}}")
    return str(expr)

def probe_17_frac_in_num_power():
    """PRESERVE: Preserve existing behavior for fraction in power of numerator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{x^{\frac{1}{2}}}{y}")
    return str(expr)

def probe_18_simple_nested_denom():
    """O01: Wrap denominator in parentheses for simple nested fraction in denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{a}{\frac{b}{c}}")
    return str(expr)

def probe_19_unit_nested_denom():
    """O01: Wrap denominator in parentheses for unit nested fraction in denominator."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{1}{\frac{1}{x}}")
    return str(expr)

def probe_20_diff_op_prefix():
    """O06: Preserve existing behavior for differential prefix fraction handling."""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex(r"\frac{d}{dx} x^2")
    return str(expr)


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
