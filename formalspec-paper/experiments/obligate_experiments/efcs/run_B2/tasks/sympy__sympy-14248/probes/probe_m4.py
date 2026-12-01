import sys as _efcs_sys
_EFCS_UNITS = ['\n\ndef probe_efcs_s0_r1_latex_matrix_subtraction():\n    """O03: _print_LatexPrinter in sympy.printing.latex.py should print matrix additions with subtraction notation (e.g., \'A - B\') instead of \'-1 B + A\' when one of the terms has a negative coefficient"""\n    from sympy import MatrixSymbol, latex, S\n    A = MatrixSymbol(\'A\', 2, 2)\n    B = MatrixSymbol(\'B\', 2, 2)\n    # Test case with nested multiplication that exposes different handling of coefficients\n    # Specifically: A - A*B - B, which in the original issue shows the problem\n    # Also test with explicit -1 coefficient to trigger different code paths\n    expr = A - A*B - B\n    return latex(expr)', '\n\ndef probe_efcs_s0_r2_latex_matrix_subtraction():\n    """O03: _print_LatexPrinter in sympy.printing.latex.py should print matrix additions with subtraction notation (e.g., \'A - B\') instead of \'-1 B + A\' when one of the terms has a negative coefficient"""\n    from sympy import MatrixSymbol, latex, S, MatMul\n    A = MatrixSymbol(\'A\', 2, 2)\n    B = MatrixSymbol(\'B\', 2, 2)\n    C = MatrixSymbol(\'C\', 2, 2)\n    \n    # Test case that exposes different handling of coefficients:\n    # 1. Terms with explicit -1 coefficient vs other negative coefficients\n    # 2. Nested multiplications where coefficient extraction matters\n    # 3. Cases where MatMul.as_coeff_mmul() returns different results\n    \n    # First, test with explicit -1 * MatMul to trigger coefficient handling paths\n    expr1 = A + (-1) * MatMul(A, B) + (-2) * B\n    \n    # Second, test with mixed positive/negative coefficients and nested structure\n    # This stresses the sign detection logic in different patches\n    expr2 = A + (-1) * MatMul(A, B) + (-1) * MatMul(B, C) + C\n    \n    # Third, test with zero coefficient term to expose boundary condition handling\n    # Some patches may handle zero differently or crash\n    expr3 = A + S.Zero * B + (-1) * MatMul(A, B)\n    \n    # Fourth, test with complex coefficient to expose number type handling\n    # Some patches check is_Rational, others use is_number, others use == -1\n    expr4 = A + (-S.Half) * B + (-1) * MatMul(A, B)\n    \n    # Return concatenated results to distinguish behaviors\n    # Each patch handles these cases differently based on their coefficient extraction logic\n    return (\n        f"expr1:{latex(expr1)}|"\n        f"expr2:{latex(expr2)}|"\n        f"expr3:{latex(expr3)}|"\n        f"expr4:{latex(expr4)}"\n    )', '\n\ndef probe_efcs_s1_r1_str_matrix_complex_subtraction():\n    """O02: str printer should handle complex matrix expressions with multiple subtractions\n    Tests A - A*B - B pattern from the issue, but with a case that exposes differences in how patches handle\n    negative coefficients beyond -1 (e.g., -2) and mixed positive/negative coefficients in MatMul terms"""\n    from sympy import MatrixSymbol, Integer\n    A = MatrixSymbol(\'A\', 2, 2)\n    B = MatrixSymbol(\'B\', 2, 2)\n    # Create expression with coefficient -2 instead of -1 to trigger different handling paths\n    # Also include a positive coefficient term to test sign handling in mixed scenarios\n    expr = A - 2*A*B - B + 3*A\n    return str(expr)', '\n\ndef probe_efcs_s1_r2_str_matrix_complex_subtraction():\n    """O02: str printer should handle complex matrix expressions with multiple subtractions\n    Tests A - A*B - B pattern from the issue, but with a case that exposes differences in how patches handle\n    negative coefficients beyond -1 (e.g., -2) and mixed positive/negative coefficients in MatMul terms.\n    Uses a MatrixSymbol multiplied by a rational coefficient (-1/2) to trigger different coefficient handling\n    paths in as_coeff_mmul() and sign detection logic across patches."""\n    from sympy import MatrixSymbol, Rational\n    A = MatrixSymbol(\'A\', 2, 2)\n    B = MatrixSymbol(\'B\', 2, 2)\n    # Create expression with fractional coefficient (-1/2) which exercises different coefficient\n    # extraction and sign handling paths than integers. Some patches only check for S.NegativeOne\n    # or exact -1, while others handle general negative rationals. Also includes zero coefficient\n    # term to test edge case handling in some patches\' logic.\n    expr = A - Rational(1, 2)*A*B - B\n    return str(expr)', '\n\ndef probe_efcs_s2_r1_latex_matrix_single_term():\n    """O03 [A vs D]: latex printer behavior for single-term MatAdd with negative coefficient\n    Tests MatAdd with a single term that has a negative coefficient (-1)*A to expose differences\n    in how patches handle unary minus vs binary minus in MatAdd printing"""\n    from sympy import MatrixSymbol, MatMul, S\n    A = MatrixSymbol(\'A\', 2, 2)\n    from sympy.matrices.expressions import MatAdd\n    # Create a single-term MatAdd with negative coefficient: (-1)*A\n    # This is the core issue - differences should appear when printing -A vs A\n    expr = MatAdd(MatMul(S.NegativeOne, A))\n    from sympy.printing.latex import latex\n    return latex(expr)', '\n\ndef probe_efcs_s2_r2_latex_matrix_single_term():\n    """O03 [A vs B vs C vs D]: latex printer behavior for MatAdd with mixed positive/negative terms and nested structure\n    Tests cases where patches differ in handling coefficient extraction, sign placement, and parenthesization:\n    - Multiple terms with different signs (A - B + C)\n    - Terms with non-unit negative coefficients (-2)*A to expose coefficient handling differences\n    - Nested expressions like A*(B - C) to trigger MatMul coefficient extraction logic\n    - Zero coefficient edge case to expose boundary condition handling"""\n    from sympy import MatrixSymbol, MatMul, S, MatAdd\n    A = MatrixSymbol(\'A\', 2, 2)\n    B = MatrixSymbol(\'B\', 2, 2)\n    C = MatrixSymbol(\'C\', 2, 2)\n    \n    # Create expression with multiple terms: A + (-2)*B + C\n    # This tests how patches handle non-unit negative coefficients in MatAdd\n    expr1 = MatAdd(A, MatMul(S(-2), B), C)\n    \n    # Create expression with nested MatMul: A*(B - C) which becomes A*B + (-1)*A*C\n    # This tests coefficient extraction from MatMul within MatAdd context\n    expr2 = MatAdd(MatMul(A, B), MatMul(S.NegativeOne, MatMul(A, C)))\n    \n    # Create expression with zero coefficient: 0*A + B to test edge case handling\n    expr3 = MatAdd(MatMul(S.Zero, A), B)\n    \n    from sympy.printing.latex import latex\n    # Return concatenated results to distinguish all patches\n    return f"expr1:{latex(expr1)}|expr2:{latex(expr2)}|expr3:{latex(expr3)}"']
for _efcs_i, _efcs_u in enumerate(_EFCS_UNITS):
    try:
        exec(compile(_efcs_u, '<unit%d>' % _efcs_i, 'exec'), globals())
    except BaseException as _efcs_e:
        _efcs_sys.stderr.write('unit %d failed: %s\n' % (_efcs_i, type(_efcs_e).__name__))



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
