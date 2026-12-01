def probe_b1g0_01_str_matrix_subtraction():
    """O02: str printer should show matrix subtraction as 'A - B' not '(-1)*B + A'
    Tests basic matrix subtraction with two MatrixSymbols.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)

def probe_b1g0_02_str_matrix_complex_subtraction():
    """O02: str printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)

def probe_b1g0_03_pretty_matrix_subtraction():
    """O01: pretty printer should show matrix subtraction as 'A - B' not '(-1)*B + A'
    Tests basic matrix subtraction with two MatrixSymbols.
    """
    from sympy import MatrixSymbol, pprint
    import io
    from contextlib import redirect_stdout
    
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    
    # Capture pprint output
    f = io.StringIO()
    with redirect_stdout(f):
        pprint(expr)
    return f.getvalue().strip()

def probe_b1g0_04_pretty_matrix_complex_subtraction():
    """O01: pretty printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue.
    """
    from sympy import MatrixSymbol, pprint
    import io
    from contextlib import redirect_stdout
    
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    
    # Capture pprint output
    f = io.StringIO()
    with redirect_stdout(f):
        pprint(expr)
    return f.getvalue().strip()

def probe_b1g0_05_latex_matrix_subtraction():
    """O03: latex printer should show matrix subtraction as 'A - B' not '-1 B + A'
    Tests basic matrix subtraction with two MatrixSymbols.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return latex(expr)

def probe_b1g0_06_latex_matrix_complex_subtraction():
    """O03: latex printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)

def probe_b1g0_07_str_regular_addition():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions
    Tests that regular addition still works as before.
    """
    from sympy import symbols
    x, y = symbols('x y')
    expr = x + y
    return str(expr)

def probe_b1g0_08_str_regular_subtraction():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions
    Tests that regular subtraction still works as before.
    """
    from sympy import symbols
    x, y = symbols('x y')
    expr = x - y
    return str(expr)

def probe_b1g0_09_matrix_symbol_isolation():
    """PRESERVE: printing behavior for MatrixSymbol objects in isolation must be preserved
    Tests MatrixSymbol printed alone.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    return str(A)

def probe_b1g0_10_matmul_isolation():
    """PRESERVE: printing behavior for MatMul objects must be preserved
    Tests MatMul printed alone (A*B).
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)

def probe_b1g0_11_str_negative_coefficient():
    """O02 [A vs D]: str printer behavior with negative coefficients in MatMul
    Tests expression like -2*A*B to see if coefficient handling differs.
    """
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(-2)*A*B
    return str(expr)

def probe_b1g0_12_pretty_negative_coefficient():
    """O01 [A vs C]: pretty printer behavior with negative coefficients in MatMul
    Tests expression like -2*A*B to see if coefficient handling differs.
    """
    from sympy import MatrixSymbol, Integer, pprint
    import io
    from contextlib import redirect_stdout
    
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(-2)*A*B
    
    # Capture pprint output
    f = io.StringIO()
    with redirect_stdout(f):
        pprint(expr)
    return f.getvalue().strip()

def probe_b1g0_13_latex_negative_coefficient():
    """O03 [A vs D]: latex printer behavior with negative coefficients in MatMul
    Tests expression like -2*A*B to see if coefficient handling differs.
    """
    from sympy import MatrixSymbol, Integer, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(-2)*A*B
    return latex(expr)

def probe_b1g0_14_str_single_negative_term():
    """O02 [A vs C vs D]: str printer behavior with single negative term
    Tests expression like -A to see if it prints as '-A' vs '(-1)*A'.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    expr = -A
    return str(expr)

def probe_b1g0_15_pretty_single_negative_term():
    """O01 [A vs C]: pretty printer behavior with single negative term
    Tests expression like -A to see if it prints as '-A' vs '(-1)*A'.
    """
    from sympy import MatrixSymbol, pprint
    import io
    from contextlib import redirect_stdout
    
    A = MatrixSymbol('A', 2, 2)
    expr = -A
    
    # Capture pprint output
    f = io.StringIO()
    with redirect_stdout(f):
        pprint(expr)
    return f.getvalue().strip()

def probe_b1g0_16_latex_single_negative_term():
    """O03 [A vs D]: latex printer behavior with single negative term
    Tests expression like -A to see if it prints as '-A' vs '-1 A'.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    expr = -A
    return latex(expr)

def probe_b1g0_17_str_three_term_mixed():
    """O02 [A vs C vs D]: str printer behavior with three-term mixed expression
    Tests A + B - C pattern to check ordering and sign handling.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A + B - C
    return str(expr)

def probe_b1g0_18_pretty_three_term_mixed():
    """O01 [A vs C]: pretty printer behavior with three-term mixed expression
    Tests A + B - C pattern to check ordering and sign handling.
    """
    from sympy import MatrixSymbol, pprint
    import io
    from contextlib import redirect_stdout
    
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A + B - C
    
    # Capture pprint output
    f = io.StringIO()
    with redirect_stdout(f):
        pprint(expr)
    return f.getvalue().strip()

def probe_b1g0_19_latex_three_term_mixed():
    """O03 [A vs D]: latex printer behavior with three-term mixed expression
    Tests A + B - C pattern to check ordering and sign handling.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A + B - C
    return latex(expr)

def probe_b1g0_20_str_zero_matrix():
    """PRESERVE: str printer must preserve behavior for edge cases like zero matrices
    Tests expression that might simplify to zero.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    expr = A - A
    return str(expr)




def probe_b1g1_01_str_subtraction():
    """O02: str printer should show A - B instead of (-1)*B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)

def probe_b1g1_02_pretty_subtraction():
    """O01: pretty printer should show A - B instead of (-1)*B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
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
        expr = A - B
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout

def probe_b1g1_03_latex_subtraction():
    """O03: latex printer should show A - B instead of -1 B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return latex(expr)

def probe_b1g1_04_str_complex_expression():
    """O02: str printer should handle complex matrix expression A - A*B - B correctly.
    This is the exact example from the change request.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)

def probe_b1g1_05_pretty_complex_expression():
    """O01: pretty printer should handle complex matrix expression A - A*B - B correctly.
    This is the exact example from the change request.
    """
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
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

def probe_b1g1_06_latex_complex_expression():
    """O03: latex printer should handle complex matrix expression A - A*B - B correctly.
    This is the exact example from the change request.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)

def probe_b1g1_07_str_single_matrix():
    """PRESERVE: str printer must preserve behavior for MatrixSymbol in isolation.
    Should just print 'A' without any changes.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    return str(A)

def probe_b1g1_08_pretty_single_matrix():
    """PRESERVE: pretty printer must preserve behavior for MatrixSymbol in isolation.
    Should just print 'A' without any changes.
    """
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

def probe_b1g1_09_latex_single_matrix():
    """PRESERVE: latex printer must preserve behavior for MatrixSymbol in isolation.
    Should just print 'A' without any changes.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    return latex(A)

def probe_b1g1_10_str_matmul():
    """PRESERVE: str printer must preserve behavior for MatMul objects like A*B.
    Should print 'A*B' without changes.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)

def probe_b1g1_11_pretty_matmul():
    """PRESERVE: pretty printer must preserve behavior for MatMul objects like A*B.
    Should print 'A⋅B' without changes.
    """
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        B = MatrixSymbol('B', 2, 2)
        expr = A*B
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout

def probe_b1g1_12_latex_matmul():
    """PRESERVE: latex printer must preserve behavior for MatMul objects like A*B.
    Should print 'A B' without changes.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return latex(expr)

def probe_b1g1_13_str_non_matrix_addition():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions.
    Should print 'x + y' not 'x - y' for positive terms.
    """
    from sympy import symbols
    x, y = symbols('x y')
    expr = x + y
    return str(expr)

def probe_b1g1_14_pretty_non_matrix_addition():
    """PRESERVE: pretty printer must preserve behavior for regular (non-matrix) expressions.
    Should print 'x + y' not 'x - y' for positive terms.
    """
    from sympy import symbols, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        x, y = symbols('x y')
        expr = x + y
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout

def probe_b1g1_15_latex_non_matrix_addition():
    """PRESERVE: latex printer must preserve behavior for regular (non-matrix) expressions.
    Should print 'x + y' not 'x - y' for positive terms.
    """
    from sympy import symbols, latex
    x, y = symbols('x y')
    expr = x + y
    return latex(expr)

def probe_b1g1_16_str_negative_coefficient():
    """O02 [A vs D]: str printer behavior with negative coefficient other than -1.
    Tests 2*A - B vs -2*A + B to see if patches handle coefficients > 1 correctly.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = 2*A - B
    return str(expr)

def probe_b1g1_17_pretty_negative_coefficient():
    """O01 [A vs D]: pretty printer behavior with negative coefficient other than -1.
    Tests 2*A - B vs -2*A + B to see if patches handle coefficients > 1 correctly.
    """
    from sympy import MatrixSymbol, pprint
    from io import StringIO
    import sys
    
    old_stdout = sys.stdout
    captured_output = StringIO()
    sys.stdout = captured_output
    
    try:
        A = MatrixSymbol('A', 2, 2)
        B = MatrixSymbol('B', 2, 2)
        expr = 2*A - B
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout

def probe_b1g1_18_latex_negative_coefficient():
    """O03 [A vs D]: latex printer behavior with negative coefficient other than -1.
    Tests 2*A - B vs -2*A + B to see if patches handle coefficients > 1 correctly.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = 2*A - B
    return latex(expr)

def probe_b1g1_19_str_multiple_negatives():
    """O02 [A vs C vs D]: str printer behavior with multiple negative terms.
    Tests A - B - C to see if patches handle chained subtractions correctly.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = A - B - C
    return str(expr)

def probe_b1g1_20_pretty_multiple_negatives():
    """O01 [A vs C vs D]: pretty printer behavior with multiple negative terms.
    Tests A - B - C to see if patches handle chained subtractions correctly.
    """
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
        expr = A - B - C
        pprint(expr)
        return captured_output.getvalue().strip()
    finally:
        sys.stdout = old_stdout




def probe_b1g2_01_str_matrix_subtraction():
    """O02: str printer should show A - B instead of (-1)*B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return str(expr)

def probe_b1g2_02_pretty_matrix_subtraction():
    """O01: pretty printer should show A - B instead of (-1)*B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
    from sympy import MatrixSymbol
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return pretty(expr)

def probe_b1g2_03_latex_matrix_subtraction():
    """O03: latex printer should show A - B instead of -1 B + A for matrix expressions.
    Tests basic subtraction with MatrixSymbol.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - B
    return latex(expr)

def probe_b1g2_04_str_matrix_complex_expression():
    """O02 [A vs C vs D]: str printer behavior for complex matrix expression A - A*B - B.
    Original example from the change request.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return str(expr)

def probe_b1g2_05_pretty_matrix_complex_expression():
    """O01 [A vs C vs D]: pretty printer behavior for complex matrix expression A - A*B - B.
    Original example from the change request.
    """
    from sympy import MatrixSymbol
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return pretty(expr)

def probe_b1g2_06_latex_matrix_complex_expression():
    """O03 [A vs C vs D]: latex printer behavior for complex matrix expression A - A*B - B.
    Original example from the change request.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A - A*B - B
    return latex(expr)

def probe_b1g2_07_str_regular_addition_preserved():
    """PRESERVE: str printer must preserve behavior for regular (non-matrix) expressions.
    Tests that regular Add expressions still print with + signs.
    """
    from sympy import symbols
    x, y = symbols('x y')
    expr = x + y
    return str(expr)

def probe_b1g2_08_pretty_regular_addition_preserved():
    """PRESERVE: pretty printer must preserve behavior for regular (non-matrix) expressions.
    Tests that regular Add expressions still print with + signs.
    """
    from sympy import symbols
    from sympy.printing.pretty import pretty
    x, y = symbols('x y')
    expr = x + y
    return pretty(expr)

def probe_b1g2_09_latex_regular_addition_preserved():
    """PRESERVE: latex printer must preserve behavior for regular (non-matrix) expressions.
    Tests that regular Add expressions still print with + signs.
    """
    from sympy import symbols, latex
    x, y = symbols('x y')
    expr = x + y
    return latex(expr)

def probe_b1g2_10_str_matrix_symbol_isolation():
    """PRESERVE: str printer must preserve behavior for MatrixSymbol in isolation.
    Tests that MatrixSymbol alone prints as 'A'.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    return str(A)

def probe_b1g2_11_pretty_matrix_symbol_isolation():
    """PRESERVE: pretty printer must preserve behavior for MatrixSymbol in isolation.
    Tests that MatrixSymbol alone prints as 'A'.
    """
    from sympy import MatrixSymbol
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    return pretty(A)

def probe_b1g2_12_latex_matrix_symbol_isolation():
    """PRESERVE: latex printer must preserve behavior for MatrixSymbol in isolation.
    Tests that MatrixSymbol alone prints as 'A'.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    return latex(A)

def probe_b1g2_13_str_matmul_isolation():
    """PRESERVE: str printer must preserve behavior for MatMul objects like A*B.
    Tests that MatMul alone prints with *.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return str(expr)

def probe_b1g2_14_pretty_matmul_isolation():
    """PRESERVE: pretty printer must preserve behavior for MatMul objects like A*B.
    Tests that MatMul alone prints with *.
    """
    from sympy import MatrixSymbol
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return pretty(expr)

def probe_b1g2_15_latex_matmul_isolation():
    """PRESERVE: latex printer must preserve behavior for MatMul objects like A*B.
    Tests that MatMul alone prints with *.
    """
    from sympy import MatrixSymbol, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = A*B
    return latex(expr)

def probe_b1g2_16_str_matrix_with_positive_coefficient():
    """O02 [A vs C vs D]: str printer behavior for matrix expression with positive coefficient like 2*A - B.
    Tests handling of non-unit coefficients.
    """
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    return str(expr)

def probe_b1g2_17_pretty_matrix_with_positive_coefficient():
    """O01 [A vs C vs D]: pretty printer behavior for matrix expression with positive coefficient like 2*A - B.
    Tests handling of non-unit coefficients.
    """
    from sympy import MatrixSymbol, Integer
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    return pretty(expr)

def probe_b1g2_18_latex_matrix_with_positive_coefficient():
    """O03 [A vs C vs D]: latex printer behavior for matrix expression with positive coefficient like 2*A - B.
    Tests handling of non-unit coefficients.
    """
    from sympy import MatrixSymbol, Integer, latex
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    expr = Integer(2)*A - B
    return latex(expr)

def probe_b1g2_19_str_matrix_nested_expression():
    """O02 [A vs C vs D]: str printer behavior for nested matrix expression like (A - B) + C.
    Tests interaction with parentheses and nested structure.
    """
    from sympy import MatrixSymbol
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = (A - B) + C
    return str(expr)

def probe_b1g2_20_pretty_matrix_nested_expression():
    """O01 [A vs C vs D]: pretty printer behavior for nested matrix expression like (A - B) + C.
    Tests interaction with parentheses and nested structure.
    """
    from sympy import MatrixSymbol
    from sympy.printing.pretty import pretty
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    expr = (A - B) + C
    return pretty(expr)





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
