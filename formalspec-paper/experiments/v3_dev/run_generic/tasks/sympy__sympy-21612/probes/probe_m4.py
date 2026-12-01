def probe_01_complex_fraction_bracketing():
    """O02: parse_latex('\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}') should yield ((a**3 + b)/c)/(1/(c**2))"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return str(expr)

def probe_02_simple_fraction():
    """O03: parse_latex('\\frac{a}{b}') should yield a/b"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b}")
    return str(expr)

def probe_03_differential_fraction():
    """O04: parse_latex('\\frac{d}{dx}') should handle differential correctly (return derivative structure)"""
    from sympy.parsing.latex import parse_latex
    try:
        expr = parse_latex("\\frac{d}{dx}")
        # Check if it's a list (as expected for differential operator)
        return type(expr).__name__ + "_" + str(hasattr(expr, '__iter__') and not isinstance(expr, str))
    except Exception as e:
        return f"ERROR_{type(e).__name__}"

def probe_04_partial_derivative_fraction():
    """O05: parse_latex('\\frac{\\partial f}{\\partial x}') should handle partial derivative correctly"""
    from sympy.parsing.latex import parse_latex
    try:
        expr = parse_latex("\\frac{\\partial f}{\\partial x}")
        # Should be a Derivative instance
        return type(expr).__name__
    except Exception as e:
        return f"ERROR_{type(e).__name__}"

def probe_05_nested_fraction_depth_3():
    """O02: Three-level nested fraction to test bracketing robustness: \\frac{\\frac{\\frac{a}{b}}{c}}{d}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{\\frac{a}{b}}{c}}{d}")
    return str(expr)

def probe_06_fraction_with_power_in_denominator():
    """O02: Fraction with powered denominator: \\frac{a}{b^2}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b^2}")
    return str(expr)

def probe_07_fraction_with_sum_in_denominator():
    """O02: Fraction with sum in denominator: \\frac{a}{b+c}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{b+c}")
    return str(expr)

def probe_08_fraction_with_complex_numerator():
    """O02: Fraction with complex numerator: \\frac{a+b+c}{d}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a+b+c}{d}")
    return str(expr)

def probe_09_fraction_with_literal_one_numerator():
    """O01: Fraction with numerator 1: \\frac{1}{x} should yield Pow(x,-1)"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{1}{x}")
    return str(expr)

def probe_10_fraction_with_literal_one_denominator():
    """O03: Fraction with denominator 1: \\frac{x}{1} should yield x"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{x}{1}")
    return str(expr)

def probe_11_fraction_with_negative_numerator():
    """PRESERVE: Fraction with negative numerator: \\frac{-a}{b}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{-a}{b}")
    return str(expr)

def probe_12_fraction_with_parentheses_in_numerator():
    """PRESERVE: Fraction with parentheses in numerator: \\frac{(a+b)}{c}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{(a+b)}{c}")
    return str(expr)

def probe_13_fraction_with_parentheses_in_denominator():
    """PRESERVE: Fraction with parentheses in denominator: \\frac{a}{(b+c)}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{(b+c)}")
    return str(expr)

def probe_14_fraction_with_exponential_denominator():
    """O02: Fraction with exponential in denominator: \\frac{a}{e^{x}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{e^{x}}")
    return str(expr)

def probe_15_fraction_with_sqrt_in_denominator():
    """O02: Fraction with sqrt in denominator: \\frac{a}{\\sqrt{b}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\sqrt{b}}")
    return str(expr)

def probe_16_fraction_with_fraction_in_numerator_and_denominator():
    """O02: Symmetric double nested: \\frac{\\frac{a}{b}}{\\frac{c}{d}}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a}{b}}{\\frac{c}{d}}")
    return str(expr)

def probe_17_fraction_with_trig_in_denominator():
    """PRESERVE: Fraction with trig function in denominator: \\frac{a}{\\sin(x)}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\sin(x)}")
    return str(expr)

def probe_18_fraction_with_log_in_denominator():
    """PRESERVE: Fraction with log in denominator: \\frac{a}{\\log(b)}"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{a}{\\log(b)}")
    return str(expr)

def probe_19_fraction_with_derivatives_in_both_parts():
    """O04/O05: Mixed derivative and partial in same fraction: \\frac{\\frac{d}{dx}}{\\frac{\\partial f}{\\partial y}}"""
    from sympy.parsing.latex import parse_latex
    try:
        expr = parse_latex("\\frac{\\frac{d}{dx}}{\\frac{\\partial f}{\\partial y}}")
        return type(expr).__name__
    except Exception as e:
        return f"ERROR_{type(e).__name__}"

def probe_20_fraction_with_empty_parts():
    """PRESERVE: Edge case - empty numerator/denominator (should raise error)"""
    from sympy.parsing.latex import parse_latex
    try:
        # This may raise an exception, which is an observation
        expr = parse_latex("\\frac{}{a}")
        return str(expr)
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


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
