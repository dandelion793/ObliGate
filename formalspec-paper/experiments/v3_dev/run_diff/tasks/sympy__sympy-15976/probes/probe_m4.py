import tempfile
import os
from sympy import symbols
from sympy.printing.mathml import mathml


def probe_01_x2_symbol():
    """O01: _print_Symbol should generate visible MathML output for symbols ending with numbers (like 'x2') when using presentation MathML."""
    x2, y, z = symbols('x2 y z')
    expr = x2*z + x2**3
    result = mathml(expr, printer='presentation')
    return result


def probe_02_x_symbol():
    """O02: _print_Symbol should preserve existing behavior for symbols without trailing numbers (like 'x')."""
    x, y, z = symbols('x y z')
    expr = x*z + x**3
    result = mathml(expr, printer='presentation')
    return result


def probe_03_x2_mi_content():
    """O03: MathML output for symbols ending with numbers should include proper <mi> elements with the symbol name as text content."""
    x2, y, z = symbols('x2 y z')
    expr = x2
    result = mathml(expr, printer='presentation')
    return result


def probe_04_x2_in_expression():
    """O04: MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted."""
    x2, y, z = symbols('x2 y z')
    # Test multiple trailing digit patterns
    expr = x2 + symbols('a10') + symbols('var99')
    result = mathml(expr, printer='presentation')
    return result


def probe_05_mathml_function_stability():
    """O05: The mathml function should continue to work correctly for all existing symbol cases while fixing the trailing-digit symbol issue."""
    # Test various symbol patterns that should remain unaffected
    a, b, c, alpha, beta = symbols('a b c alpha beta')
    expr = a*b + c**2 + alpha/beta
    result = mathml(expr, printer='presentation')
    return result


def probe_06_x2_with_subscript():
    """O01 [A vs B vs C vs D]: Symbol with trailing digit and subscript should render correctly."""
    x2_i = symbols('x2_i')
    result = mathml(x2_i, printer='presentation')
    return result


def probe_07_x2_with_superscript():
    """O01 [A vs B vs C vs D]: Symbol with trailing digit and superscript should render correctly."""
    x2_sq = symbols('x2^2')
    result = mathml(x2_sq, printer='presentation')
    return result


def probe_08_x2_with_both():
    """O01 [A vs B vs C vs D]: Symbol with trailing digit, subscript and superscript should render correctly."""
    x2_i_sq = symbols('x2_i^2')
    result = mathml(x2_i_sq, printer='presentation')
    return result


def probe_09_empty_symbol_name():
    """PRESERVE: Empty symbol name handling should remain unchanged."""
    # Create symbol with empty name (edge case)
    from sympy.core.symbol import Symbol
    s = Symbol('')
    try:
        result = mathml(s, printer='presentation')
    except Exception as e:
        result = f"ERROR: {type(e).__name__}"
    return result


def probe_10_greek_symbol():
    """PRESERVE: Greek symbols should remain unchanged."""
    from sympy import pi, E
    # Test built-in constants that are symbols
    result = mathml(pi + E, printer='presentation')
    return result


def probe_11_numeric_symbol():
    """PRESERVE: Purely numeric symbol names should be handled consistently."""
    # Symbols that look like numbers but are strings
    num_sym = symbols('123')
    result = mathml(num_sym, printer='presentation')
    return result


def probe_12_mixed_alphanumeric():
    """O04 [A vs B vs C vs D]: Symbol with digits in middle and end should render correctly."""
    mixed = symbols('ab12c34')
    result = mathml(mixed, printer='presentation')
    return result


def probe_13_single_digit_suffix():
    """O01 [A vs B vs C vs D]: Symbol with single digit suffix."""
    s = symbols('var1')
    result = mathml(s, printer='presentation')
    return result


def probe_14_two_digit_suffix():
    """O01 [A vs B vs C vs D]: Symbol with two digit suffix."""
    s = symbols('var12')
    result = mathml(s, printer='presentation')
    return result


def probe_15_three_digit_suffix():
    """O01 [A vs B vs C vs D]: Symbol with three digit suffix."""
    s = symbols('var123')
    result = mathml(s, printer='presentation')
    return result


def probe_16_symbol_with_underscore_digit():
    """O04 [A vs B vs C vs D]: Symbol with underscore followed by digit."""
    s = symbols('x_2')
    result = mathml(s, printer='presentation')
    return result


def probe_17_content_printer_stability():
    """PRESERVE: Content MathML printer should remain unaffected."""
    x2, y, z = symbols('x2 y z')
    expr = x2*z + x2**3
    result = mathml(expr, printer='content')
    return result


def probe_18_bold_matrix_symbol():
    """O02 [A vs B vs C vs D]: MatrixSymbol with trailing digits in bold style."""
    from sympy import MatrixSymbol
    M = MatrixSymbol('M2', 2, 2)
    # Try to use bold style if supported
    try:
        result = mathml(M, printer='presentation')
    except Exception as e:
        result = f"ERROR: {type(e).__name__}"
    return result


def probe_19_nested_expression():
    """O05 [A vs B vs C vs D]: Complex nested expression with trailing-digit symbols."""
    x2, y3, z4, a, b = symbols('x2 y3 z4 a b')
    expr = (x2 + y3) * (z4 - a) ** b
    result = mathml(expr, printer='presentation')
    return result


def probe_20_edge_case_no_letters():
    """O04 [A vs B vs C vs D]: Symbol consisting only of digits."""
    s = symbols('42')
    result = mathml(s, printer='presentation')
    return result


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
