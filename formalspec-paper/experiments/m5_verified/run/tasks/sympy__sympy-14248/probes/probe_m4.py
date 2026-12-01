def probe_01_str_printer_matrix_diff():
    """PRESERVE: str printer should handle basic MatrixSymbol subtraction without crashing"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)


def probe_02_str_printer_matrix_negation():
    """PRESERVE: str printer should handle negated MatrixSymbol"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    expr = -A
    return str(expr)


def probe_03_str_printer_matrix_complex_diff():
    """O03: str printer should format A - A*B - B as 'A - A*B - B', not '(-1)*B + (-1)*A*B + A'"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)


def probe_04_str_printer_matrix_single_term():
    """PRESERVE: str printer should handle single MatrixSymbol correctly"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    return str(A)


def probe_05_str_printer_matrix_addition():
    """PRESERVE: str printer should handle MatrixSymbol addition correctly"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + B
    return str(expr)


def probe_06_pretty_printer_matrix_diff():
    """O03: pretty printer should format A - A*B - B as 'A - A⋅B - B', not '-A⋅B + A - B' or similar"""
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    # Capture pprint output
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        B = MatrixSymbol('B', 2, 2)
        expr = A - A*B - B
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout


def probe_07_pretty_printer_matrix_negation():
    """PRESERVE: pretty printer should handle negated MatrixSymbol"""
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        expr = -A
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout


def probe_08_pretty_printer_matrix_single_term():
    """PRESERVE: pretty printer should handle single MatrixSymbol correctly"""
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        pprint(A)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout


def probe_09_latex_printer_matrix_diff():
    """O03: latex printer should format A - A*B - B as 'A - A B - B', not '- A B - B + A' or similar"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)


def probe_10_latex_printer_matrix_negation():
    """PRESERVE: latex printer should handle negated MatrixSymbol"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    expr = -A
    return latex(expr)


def probe_11_latex_printer_matrix_addition():
    """PRESERVE: latex printer should handle MatrixSymbol addition correctly"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A + B
    return latex(expr)


def probe_12_latex_printer_matrix_single_term():
    """PRESERVE: latex printer should handle single MatrixSymbol correctly"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    return latex(A)


def probe_13_str_printer_matrix_nested_diff():
    """O03: str printer should handle nested differences like A - (B - C) correctly"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A - (B - C)
    return str(expr)


def probe_14_pretty_printer_matrix_nested_diff():
    """O03: pretty printer should handle nested differences like A - (B - C) correctly"""
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        B = MatrixSymbol('B', 2, 2)
        C = MatrixSymbol('C', 2, 2)
        expr = A - (B - C)
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout


def probe_15_latex_printer_matrix_nested_diff():
    """O03: latex printer should handle nested differences like A - (B - C) correctly"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A - (B - C)
    return latex(expr)


def probe_16_str_printer_matrix_zero_diff():
    """PRESERVE: str printer should handle A - A correctly"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    expr = A - A
    return str(expr)


def probe_17_pretty_printer_matrix_zero_diff():
    """PRESERVE: pretty printer should handle A - A correctly"""
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        expr = A - A
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout


def probe_18_latex_printer_matrix_zero_diff():
    """PRESERVE: latex printer should handle A - A correctly"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    expr = A - A
    return latex(expr)


def probe_19_str_printer_matrix_complex_chain():
    """O03: str printer should handle complex chains like A - B + C - D correctly"""
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    D = MatrixSymbol('D', 2, 2)
    expr = A - B + C - D
    return str(expr)


def probe_20_latex_printer_matrix_complex_chain():
    """O03: latex printer should handle complex chains like A - B + C - D correctly"""
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    D = MatrixSymbol('D', 2, 2)
    expr = A - B + C - D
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
