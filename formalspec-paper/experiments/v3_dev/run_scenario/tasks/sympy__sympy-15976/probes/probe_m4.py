import tempfile
import os
import sympy
from sympy.printing.mathml import mathml


def probe_01_x2_symbol():
    """O01: The `_print_Symbol` method in the MathML printer should generate visible MathML output for symbols ending with numbers (like 'x2') when using presentation MathML."""
    x2, y, z = sympy.symbols('x2 y z')
    expr = x2*z + x2**3
    return mathml(expr, printer='presentation')


def probe_02_x_symbol():
    """PRESERVE: The `_print_Symbol` method in the MathML printer should preserve existing behavior for symbols without trailing numbers (like 'x')."""
    x, y, z = sympy.symbols('x y z')
    expr = x*z + x**3
    return mathml(expr, printer='presentation')


def probe_03_x2_in_mi_element():
    """O03: The MathML output for symbols ending with numbers should include proper `<mi>` elements with the symbol name as text content, not empty or malformed elements."""
    x2, y, z = sympy.symbols('x2 y z')
    expr = x2
    result = mathml(expr, printer='presentation')
    return result


def probe_04_x_symbol_in_mi_element():
    """PRESERVE: The MathML output for symbols without trailing numbers should include proper `<mi>` elements with the symbol name as text content."""
    x = sympy.Symbol('x')
    result = mathml(x, printer='presentation')
    return result


def probe_05_x1_symbol():
    """O04: The MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted from output."""
    x1, y, z = sympy.symbols('x1 y z')
    expr = x1*z + x1**2
    return mathml(expr, printer='presentation')


def probe_06_y2_symbol():
    """O04: The MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted from output."""
    y2, a, b = sympy.symbols('y2 a b')
    expr = y2*a + b
    return mathml(expr, printer='presentation')


def probe_07_x2_only():
    """O01: The `_print_Symbol` method in the MathML printer should generate visible MathML output for symbols ending with numbers (like 'x2') when using presentation MathML."""
    x2 = sympy.Symbol('x2')
    return mathml(x2, printer='presentation')


def probe_08_x23_symbol():
    """O04: The MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted from output."""
    x23, p, q = sympy.symbols('x23 p q')
    expr = x23*p + q**2
    return mathml(expr, printer='presentation')


def probe_09_x_symbol_with_sub():
    """PRESERVE: The MathML printer should preserve existing behavior for symbols without trailing numbers (like 'x') when they have subscripts."""
    x_i = sympy.Symbol('x_i')
    return mathml(x_i, printer='presentation')


def probe_10_x2_with_sub():
    """O04: The MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted from output."""
    x2_i = sympy.Symbol('x2_i')
    return mathml(x2_i, printer='presentation')


def probe_11_x2_y3_mixed():
    """O05: The `mathml` function in `sympy/printing/mathml.py` should continue to work correctly for all existing symbol cases while fixing the trailing-digit symbol issue."""
    x2, y3, z = sympy.symbols('x2 y3 z')
    expr = x2*y3 + z
    return mathml(expr, printer='presentation')


def probe_12_x_y_z_mixed():
    """PRESERVE: The `mathml` function in `sympy/printing/mathml.py` should continue to work correctly for all existing symbol cases while fixing the trailing-digit symbol issue."""
    x, y, z = sympy.symbols('x y z')
    expr = x*y + z
    return mathml(expr, printer='presentation')


def probe_13_x2_with_sup():
    """O04: The MathML printer should handle symbol names that contain digits at the end correctly, ensuring they are not treated as numeric literals or omitted from output."""
    x2_i = sympy.Symbol('x2^i')
    return mathml(x2_i, printer='presentation')


def probe_14_x2_y_mixed():
    """O05: The `mathml` function in `sympy/printing/mathml.py` should continue to work correctly for all existing symbol cases while fixing the trailing-digit symbol issue."""
    x2, y = sympy.symbols('x2 y')
    expr = x2 + y
    return mathml(expr, printer='presentation')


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
