def probe_01_str_matrix_subtraction():
    """O02: str printer should show matrix subtraction as 'A - B' not '(-1)*B + A'
    Tests basic matrix subtraction with two MatrixSymbols"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)

def probe_02_str_matrix_complex_subtraction():
    """O02: str printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)

def probe_03_pretty_matrix_subtraction():
    """O01: pretty printer should show matrix subtraction as 'A - B' not '(-1)*B + A'
    Tests basic matrix subtraction"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_04_pretty_matrix_complex_subtraction():
    """O01: pretty printer should handle complex matrix expressions
    Tests A - A*B - B pattern"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_05_latex_matrix_subtraction():
    """O03: latex printer should show matrix subtraction as 'A - B' not '-1 B + A'
    Tests basic matrix subtraction"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return latex(expr)

def probe_06_latex_matrix_complex_subtraction():
    """O03: latex printer should handle complex matrix expressions
    Tests A - A*B - B pattern"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)

def probe_07_str_regular_addition():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions
    Tests that regular Add expressions still work correctly"""
    from sympy import symbols
    x, y = symbols('x y')
    expr = x + y
    return str(expr)

def probe_08_str_regular_subtraction():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions
    Tests that regular subtraction still works correctly"""
    from sympy import symbols
    x, y = symbols('x y')
    expr = x - y
    return str(expr)

def probe_09_matrix_symbol_isolation():
    """PRESERVE: printing behavior for MatrixSymbol objects in isolation must be preserved
    Tests MatrixSymbol alone (not in sums)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    return str(A)

def probe_10_matmul_isolation():
    """PRESERVE: printing behavior for MatMul objects must be preserved
    Tests MatMul alone (not in sums)"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)

def probe_11_str_matrix_single_term():
    """O02 [A vs D]: str printer behavior for single-term MatAdd (edge case)
    Tests MatAdd with just one term to ensure no extra spaces or signs"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    from sympy.matrices.expressions import MatAdd
    expr = MatAdd(A)
    return str(expr)

def probe_12_pretty_matrix_single_term():
    """O01 [A vs D]: pretty printer behavior for single-term MatAdd
    Tests MatAdd with just one term"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    from sympy.matrices.expressions import MatAdd
    expr = MatAdd(A)
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_13_latex_matrix_single_term():
    """O03 [A vs D]: latex printer behavior for single-term MatAdd
    Tests MatAdd with just one term"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    from sympy.matrices.expressions import MatAdd
    expr = MatAdd(A)
    from sympy.printing.latex import latex
    return latex(expr)

def probe_14_str_matrix_negative_coefficient():
    """O02 [A vs C vs D]: str printer behavior for negative coefficients other than -1
    Tests 2*A - B pattern to see if coefficient handling differs"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    return str(expr)

def probe_15_pretty_matrix_negative_coefficient():
    """O01 [A vs C vs D]: pretty printer behavior for negative coefficients other than -1
    Tests 2*A - B pattern"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_16_latex_matrix_negative_coefficient():
    """O03 [A vs C vs D]: latex printer behavior for negative coefficients other than -1
    Tests 2*A - B pattern"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    from sympy.printing.latex import latex
    return latex(expr)

def probe_17_str_matrix_zero_term():
    """O02 [A vs C vs D]: str printer behavior with zero terms (edge case)
    Tests A + 0 - B pattern"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + Integer(0) - B
    return str(expr)

def probe_18_pretty_matrix_zero_term():
    """O01 [A vs C vs D]: pretty printer behavior with zero terms
    Tests A + 0 - B pattern"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + Integer(0) - B
    from sympy.printing.pretty import pretty
    return pretty(expr)

def probe_19_latex_matrix_zero_term():
    """O03 [A vs C vs D]: latex printer behavior with zero terms
    Tests A + 0 - B pattern"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + Integer(0) - B
    from sympy.printing.latex import latex
    return latex(expr)

def probe_20_str_matrix_nested_expression():
    """O02 [A vs C vs D]: str printer behavior with nested expressions
    Tests (A - B) - C pattern to see handling of nested MatAdd"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = (A - B) - C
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
