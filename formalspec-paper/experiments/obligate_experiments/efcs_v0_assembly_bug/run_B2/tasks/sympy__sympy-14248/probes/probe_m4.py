



def probe_efcs_s0_r1_latex_matrix_subtraction():
    """O03: _print_LatexPrinter in sympy.printing.latex.py should print matrix additions with subtraction notation (e.g., 'A - B') instead of '-1 B + A' when one of the terms has a negative coefficient"""
    from sympy import MatrixSymbol, latex, S
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    # Test case with nested multiplication that exposes different handling of coefficients
    # Specifically: A - A*B - B, which in the original issue shows the problem
    # Also test with explicit -1 coefficient to trigger different code paths
    expr = A - A*B - B
    return latex(expr)

def probe_efcs_s0_r2_latex_matrix_subtraction():
    """O03: _print_LatexPrinter in sympy.printing.latex.py should print matrix additions with subtraction notation (e.g., 'A - B') instead of '-1 B + A' when one of the terms has a negative coefficient"""
    from sympy import MatrixSymbol, latex, S, MatMul
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    
    # Test case that exposes different handling of coefficients:
    # 1. Terms with explicit -1 coefficient vs other negative coefficients
    # 2. Nested multiplications where coefficient extraction matters
    # 3. Cases where MatMul.as_coeff_mmul() returns different results
    
    # First, test with explicit -1 * MatMul to trigger coefficient handling paths
    expr1 = A + (-1) * MatMul(A, B) + (-2) * B
    
    # Second, test with mixed positive/negative coefficients and nested structure
    # This stresses the sign detection logic in different patches
    expr2 = A + (-1) * MatMul(A, B) + (-1) * MatMul(B, C) + C
    
    # Third, test with zero coefficient term to expose boundary condition handling
    # Some patches may handle zero differently or crash
    expr3 = A + S.Zero * B + (-1) * MatMul(A, B)
    
    # Fourth, test with complex coefficient to expose number type handling
    # Some patches check is_Rational, others use is_number, others use == -1
    expr4 = A + (-S.Half) * B + (-1) * MatMul(A, B)
    
    # Return concatenated results to distinguish behaviors
    # Each patch handles these cases differently based on their coefficient extraction logic
    return (
        f"expr1:{latex(expr1)}|"
        f"expr2:{latex(expr2)}|"
        f"expr3:{latex(expr3)}|"
        f"expr4:{latex(expr4)}"
    )

def probe_efcs_s1_r1_str_matrix_complex_subtraction():
    """O02: str printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue, but with a case that exposes differences in how patches handle
    negative coefficients beyond -1 (e.g., -2) and mixed positive/negative coefficients in MatMul terms"""
    from sympy import MatrixSymbol, Integer
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    # Create expression with coefficient -2 instead of -1 to trigger different handling paths
    # Also include a positive coefficient term to test sign handling in mixed scenarios
    expr = A - 2*A*B - B + 3*A
    return str(expr)

def probe_efcs_s1_r2_str_matrix_complex_subtraction():
    """O02: str printer should handle complex matrix expressions with multiple subtractions
    Tests A - A*B - B pattern from the issue, but with a case that exposes differences in how patches handle
    negative coefficients beyond -1 (e.g., -2) and mixed positive/negative coefficients in MatMul terms.
    Uses a MatrixSymbol multiplied by a rational coefficient (-1/2) to trigger different coefficient handling
    paths in as_coeff_mmul() and sign detection logic across patches."""
    from sympy import MatrixSymbol, Rational
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    # Create expression with fractional coefficient (-1/2) which exercises different coefficient
    # extraction and sign handling paths than integers. Some patches only check for S.NegativeOne
    # or exact -1, while others handle general negative rationals. Also includes zero coefficient
    # term to test edge case handling in some patches' logic.
    expr = A - Rational(1, 2)*A*B - B
    return str(expr)

def probe_efcs_s2_r1_latex_matrix_single_term():
    """O03 [A vs D]: latex printer behavior for single-term MatAdd with negative coefficient
    Tests MatAdd with a single term that has a negative coefficient (-1)*A to expose differences
    in how patches handle unary minus vs binary minus in MatAdd printing"""
    from sympy import MatrixSymbol, MatMul, S
    A = MatrixSymbol('A', 2, 2)
    from sympy.matrices.expressions import MatAdd
    # Create a single-term MatAdd with negative coefficient: (-1)*A
    # This is the core issue - differences should appear when printing -A vs A
    expr = MatAdd(MatMul(S.NegativeOne, A))
    from sympy.printing.latex import latex
    return latex(expr)

def probe_efcs_s2_r2_latex_matrix_single_term():
    """O03 [A vs B vs C vs D]: latex printer behavior for MatAdd with mixed positive/negative terms and nested structure
    Tests cases where patches differ in handling coefficient extraction, sign placement, and parenthesization:
    - Multiple terms with different signs (A - B + C)
    - Terms with non-unit negative coefficients (-2)*A to expose coefficient handling differences
    - Nested expressions like A*(B - C) to trigger MatMul coefficient extraction logic
    - Zero coefficient edge case to expose boundary condition handling"""
    from sympy import MatrixSymbol, MatMul, S, MatAdd
    A = MatrixSymbol('A', 2, 2)
    B = MatrixSymbol('B', 2, 2)
    C = MatrixSymbol('C', 2, 2)
    
    # Create expression with multiple terms: A + (-2)*B + C
    # This tests how patches handle non-unit negative coefficients in MatAdd
    expr1 = MatAdd(A, MatMul(S(-2), B), C)
    
    # Create expression with nested MatMul: A*(B - C) which becomes A*B + (-1)*A*C
    # This tests coefficient extraction from MatMul within MatAdd context
    expr2 = MatAdd(MatMul(A, B), MatMul(S.NegativeOne, MatMul(A, C)))
    
    # Create expression with zero coefficient: 0*A + B to test edge case handling
    expr3 = MatAdd(MatMul(S.Zero, A), B)
    
    from sympy.printing.latex import latex
    # Return concatenated results to distinguish all patches
    return f"expr1:{latex(expr1)}|expr2:{latex(expr2)}|expr3:{latex(expr3)}"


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
