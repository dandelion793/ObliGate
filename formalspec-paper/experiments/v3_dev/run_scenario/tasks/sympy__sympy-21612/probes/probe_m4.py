import tempfile
import os
import sys
from pathlib import Path

def probe_01_complex_fraction_bracketing():
    """O02: `convert_frac` in `sympy/parsing/latex/_parse_latex_antlr.py` should produce `((a**3 + b)/c)/(1/(c**2))` when parsing `"\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}"`"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    return str(result)

def probe_02_simple_fraction():
    """O03: `convert_frac` in `sympy/parsing/latex/_parse_latex_antlr.py` should continue to produce correct results for simple fractions like `\frac{a}{b}` which should yield `a/b`"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a}{b}")
    return str(result)

def probe_03_differential_fraction():
    """O04: `convert_frac` in `sympy/parsing/latex/_parse_latex_antlr.py` should continue to handle differential fractions like `\frac{d}{dx}` correctly"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{d}{dx}")
    return str(result)

def probe_04_partial_derivative_fraction():
    """O05: `convert_frac` in `sympy/parsing/latex/_parse_latex_antlr.py` should continue to handle partial derivative fractions like `\frac{\\partial f}{\\partial x}` correctly"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{\\partial f}{\\partial x}")
    return str(result)

def probe_05_nested_fraction_structure():
    """O02: Verify the structure of the parsed complex fraction matches expected nested division"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    # Return the string representation to observe bracketing behavior
    return str(expr)

def probe_06_simple_fraction_division():
    """PRESERVE: Simple fraction division should remain a/b not a*b**(-1) in printed form"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a}{b}")
    return str(result)

def probe_07_complex_fraction_denominator():
    """O01: `convert_frac` should use Mul with Pow(-1) to preserve bracketing of complex denominators"""
    from sympy.parsing.latex import parse_latex
    expr = parse_latex("\\frac{\\frac{a^3+b}{c}}{\\frac{1}{c^2}}")
    # Observe the actual expression structure through string representation
    return str(expr)

def probe_08_differential_with_symbol():
    """O04: Differential fraction with symbol should be handled correctly"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{d}{dt}")
    return str(result)

def probe_09_partial_with_multiple_symbols():
    """O05: Partial derivative with multiple symbols should be handled correctly"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{\\partial^2 f}{\\partial x \\partial y}")
    return str(result)

def probe_10_fraction_with_numbers():
    """PRESERVE: Fraction with numbers should remain correct"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{2}{3}")
    return str(result)

def probe_11_fraction_with_power_in_denominator():
    """O02: Complex denominator with power should be properly bracketed"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a}{b^2}")
    return str(result)

def probe_12_nested_fraction_with_powers():
    """O02: Nested fraction with powers in both numerator and denominator"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a^2}{\\frac{b^3}{c}}")
    return str(result)

def probe_13_simple_fraction_with_subscript():
    """PRESERVE: Simple fraction with subscript should remain correct"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a_i}{b_j}")
    return str(result)

def probe_14_fraction_with_addition():
    """PRESERVE: Fraction with addition in numerator should remain correct"""
    from sympy.parsing.latex import parse_latex
    result = parse_latex("\\frac{a+b}{c}")
    return str(result)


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
