import tempfile
import os
from sympy import MatrixSymbol, pprint, latex

def probe_01_str_printing():
    """O02: _print_Add in sympy/printing/str.py should print matrix additions with subtraction notation (e.g., A - B) instead of (-1)*B + A when one of the terms has a negative coefficient"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)

def probe_02_pretty_printing():
    """O01: _print_MatAdd in sympy/printing/pretty/pretty.py should print matrix additions with subtraction notation (e.g., A - B) instead of (-1)*B + A when one of the terms has a negative coefficient"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    # Capture pretty output as string
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_03_latex_printing():
    """O03: _print_LatexPrinter in sympy/printing/latex.py should print matrix additions with subtraction notation (e.g., A - B) instead of -1 B + A when one of the terms has a negative coefficient"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)

def probe_04_regular_add_preserved():
    """PRESERVE: The printing behavior for regular (non-matrix) expressions must be preserved unchanged"""
    from sympy import symbols, Add
    x, y, z = symbols('x y z')
    expr = x - y - z
    return str(expr)

def probe_05_matrix_symbol_isolation_preserved():
    """PRESERVE: The printing behavior for MatrixSymbol objects in isolation (not in sums) must be preserved unchanged"""
    A = MatrixSymbol('A', 2, 2)
    return str(A)

def probe_06_matmul_preserved():
    """PRESERVE: The printing behavior for MatMul objects (like A*B) must be preserved unchanged"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)

def probe_07_pretty_regular_add_preserved():
    """PRESERVE: The printing behavior for regular (non-matrix) expressions must be preserved unchanged (pretty)"""
    from sympy import symbols, Add
    x, y, z = symbols('x y z')
    expr = x - y - z
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_08_latex_regular_add_preserved():
    """PRESERVE: The printing behavior for regular (non-matrix) expressions must be preserved unchanged (latex)"""
    from sympy import symbols, Add
    x, y, z = symbols('x y z')
    expr = x - y - z
    return latex(expr)

def probe_09_pretty_matrix_symbol_isolation_preserved():
    """PRESERVE: The printing behavior for MatrixSymbol objects in isolation (not in sums) must be preserved unchanged (pretty)"""
    A = MatrixSymbol('A', 2, 2)
    from sympy.printing.pretty import pretty
    return pretty(A)

def probe_10_pretty_matmul_preserved():
    """PRESERVE: The printing behavior for MatMul objects (like A*B) must be preserved unchanged (pretty)"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_11_latex_matrix_symbol_isolation_preserved():
    """PRESERVE: The printing behavior for MatrixSymbol objects in isolation (not in sums) must be preserved unchanged (latex)"""
    A = MatrixSymbol('A', 2, 2)
    return latex(A)

def probe_12_latex_matmul_preserved():
    """PRESERVE: The printing behavior for MatMul objects (like A*B) must be preserved unchanged (latex)"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return latex(expr)

def probe_13_str_simple_matrix_difference():
    """O02: _print_Add should handle simple matrix difference A - B correctly"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)

def probe_14_latex_simple_matrix_difference():
    """O03: _print_LatexPrinter should handle simple matrix difference A - B correctly"""
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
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
