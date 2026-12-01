def probe_01_bareiss_cancel_call():
    """O01: _eval_det_bareiss should not call cancel on symbolic expressions that may contain NaN values.
    Tests whether cancel is called during bareiss computation for symbolic matrix that triggers NaN comparison.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    # Matrix that causes the issue in f(5) from the report
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        # This should trigger the problematic cancel() call in bareiss if O01 is violated
        result = M._eval_det_bareiss()
        return str(type(result))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_bareiss_comparison_failure():
    """O02: bareiss function should avoid problematic comparison a.as_coeff_Mul()[0] < 0.
    Tests whether the Bareiss algorithm fails with 'Invalid NaN comparison' for symbolic matrices.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        # This should trigger the TypeError in expr.py __lt__ if O02 is violated
        result = M._eval_det_bareiss()
        return "NO_ERROR"
    except TypeError as e:
        if "Invalid NaN comparison" in str(e):
            return "INVALID_NAN_COMPARISON"
        else:
            return f"OTHER_TYPE_ERROR: {e}"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_03_fallback_to_berkowitz():
    """O03: _eval_det_bareiss should fall back to _eval_det_berkowitz when Bareiss fails.
    Tests whether determinant computation succeeds for n=5 matrix by falling back to Berkowitz.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        # This should succeed via fallback if O03 is satisfied
        result = M.det(method="bareiss")
        return str(type(result))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_n5_determinant_valid():
    """O04: Determinant for Matrix([[i + a*j for i in range(n)] for j in range(n)]) should return valid symbolic expression for all n>=1.
    Tests n=5 case specifically which was failing with nan or exception.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        result = det(M)
        # Check if result is a valid symbolic expression (not nan, not None, not error)
        if hasattr(result, 'is_number') and not result.is_number:
            return "SYMBOLIC"
        elif hasattr(result, 'is_Symbol') and result.is_Symbol:
            return "SYMBOLIC"
        else:
            return str(type(result))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_n4_still_works():
    """PRESERVE: Existing determinant computations for n=1,2,3,4 must continue to work unchanged.
    Tests n=4 case which was working before the change.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(4)] for j in range(4)])
    try:
        result = det(M)
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_n1_to_n4_consistency():
    """PRESERVE: Existing determinant computations for integer matrices and simple symbolic matrices (n=1,2,3,4) must continue to work unchanged.
    Tests consistency across small n values.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    results = []
    for n in range(1, 5):
        try:
            M = Matrix([[i + a*j for i in range(n)] for j in range(n)])
            result = det(M)
            results.append(str(result))
        except Exception as e:
            results.append(f"ERROR_{n}: {type(e).__name__}")
    return results

def probe_07_integer_matrix_still_works():
    """PRESERVE: Existing determinant computations for integer matrices must continue to work unchanged.
    Tests with pure integer matrix.
    """
    from sympy import Matrix, det
    M = Matrix([[1, 2], [3, 4]])
    try:
        result = det(M)
        return int(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_det_function_backwards_compatibility():
    """O06: The det function should continue to work for all existing use cases without breaking backward compatibility.
    Tests basic det() function call with various inputs.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    # Test cases that should work before and after
    test_cases = [
        Matrix([[1, 0], [0, 1]]),
        Matrix([[a, 1], [1, a]]),
        Matrix([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    ]
    results = []
    for M in test_cases:
        try:
            result = det(M)
            results.append("OK")
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    return results

def probe_09_n6_exception_handling():
    """O04: Determinant computation for n=6 should not raise TypeError: Invalid NaN comparison.
    Tests the specific n=6 case that was crashing with recursion and TypeError.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(6)] for j in range(6)])
    try:
        result = det(M)
        return "SUCCESS"
    except TypeError as e:
        if "Invalid NaN comparison" in str(e):
            return "INVALID_NAN_COMPARISON"
        else:
            return f"OTHER_TYPE_ERROR: {e}"
    except RecursionError:
        return "RECURSION_ERROR"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_10_bareiss_method_direct():
    """O03 [A vs C]: Different fallback behaviors when Bareiss fails.
    Tests direct call to _eval_det_bareiss to see if it falls back or raises.
    """
    from sympy import Matrix, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        result = M._eval_det_bareiss()
        return "BAREISS_SUCCESS"
    except (TypeError, ZeroDivisionError, ValueError):
        return "BAREISS_FALLBACK_TRIGGERED"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_11_berkowitz_consistency():
    """O03 [B vs D]: Different approaches to handling Bareiss failures - some patches modify bareiss directly, others modify _eval_det_bareiss.
    Tests whether berkowitz method gives same result as bareiss when it works.
    """
    from sympy import Matrix, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(3)] for j in range(3)])
    try:
        bareiss_result = M._eval_det_bareiss()
        berkowitz_result = M._eval_det_berkowitz()
        # Compare simplified forms
        from sympy import simplify
        if simplify(bareiss_result - berkowitz_result) == 0:
            return "CONSISTENT"
        else:
            return "INCONSISTENT"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_cancel_called_in_bareiss():
    """O01 [A vs B]: Different approaches to cancel() usage in bareiss.
    Tests whether cancel() is actually called during bareiss computation.
    """
    from sympy import Matrix, symbols, cancel
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(3)] for j in range(3)])
    # We can't directly observe internal calls, but we can check if result contains canceled form
    try:
        result = M._eval_det_bareiss()
        # Check if result looks like it went through cancel (simplified rational)
        if hasattr(result, 'as_numer_denom'):
            num, den = result.as_numer_denom()
            if den != 1:
                return "CANCELED_FORM"
            else:
                return "SIMPLE_FORM"
        else:
            return "NOT_RATIONAL"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_pivot_selection_robustness():
    """O02 [A vs B]: Different pivot selection strategies affecting NaN comparison.
    Tests pivot selection on matrix with symbolic zeros.
    """
    from sympy import Matrix, symbols
    a = symbols('a')
    # Create matrix where first column has symbolic zeros that might be misidentified
    M = Matrix([[0, 1, 2], [a, 3, 4], [0, 5, 6]])
    try:
        # This exercises _find_pivot logic
        from sympy.matrices.matrices import MatrixDeterminant
        # Use internal method to test pivot finding
        col = M[:, 0]
        # Simulate _find_pivot behavior
        for pos, val in enumerate(col):
            try:
                is_zero = val.is_zero
                if is_zero is True:
                    continue
                elif is_zero is False:
                    return f"PIVOT_FOUND_AT_{pos}"
                else:
                    # Try simplify
                    from sympy.simplify import simplify
                    sval = simplify(val)
                    if sval.is_zero is True:
                        continue
                    else:
                        return f"PIVOT_FOUND_AT_{pos}_WITH_SIMPLIFY"
            except Exception:
                return f"PIVOT_AT_{pos}_EXCEPTION"
        return "NO_PIVOT_FOUND"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_n5_result_structure():
    """O04 [A vs C]: Different approaches to handling n=5 case - some patches fallback, others try to fix the algorithm.
    Tests structure of result for n=5 to see if it's symbolic expression or something else.
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        result = det(M)
        # Check properties of result
        props = {
            'is_symbolic': not hasattr(result, 'is_number') or not result.is_number,
            'is_zero': hasattr(result, 'is_zero') and result.is_zero is True,
            'has_a': hasattr(result, 'free_symbols') and a in result.free_symbols,
            'type': str(type(result))
        }
        return props
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}

def probe_15_method_parameter_handling():
    """O06 [A vs B]: Different handling of method parameter in det() function.
    Tests whether det(method="bareiss") works the same as default det().
    """
    from sympy import Matrix, det, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(3)] for j in range(3)])
    try:
        default_result = det(M)
        bareiss_result = det(M, method="bareiss")
        from sympy import simplify
        if simplify(default_result - bareiss_result) == 0:
            return "METHODS_CONSISTENT"
        else:
            return "METHODS_INCONSISTENT"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_zoo_nan_detection():
    """O03 [A]: Patch A specifically checks for zoo and NaN in the result.
    Tests whether result contains NaN or zoo symbols.
    """
    from sympy import Matrix, det, symbols, S, zoo
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        result = det(M)
        # Check for NaN or zoo
        has_nan = False
        has_zoo = False
        if result is S.NaN:
            has_nan = True
        if result is zoo:
            has_zoo = True
        if hasattr(result, 'has'):
            if result.has(S.NaN):
                has_nan = True
            if result.has(zoo):
                has_zoo = True
        return {'has_nan': has_nan, 'has_zoo': has_zoo}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_17_recursive_bareiss_depth():
    """O04 [C]: Patch C adds recursion depth checking and zero division detection.
    Tests whether bareiss recursion terminates for problematic cases.
    """
    from sympy import Matrix, symbols
    a = symbols('a')
    M = Matrix([[i + a*j for i in range(4)] for j in range(4)])
    try:
        # This should complete without recursion issues
        result = M._eval_det_bareiss()
        return "RECURSION_OK"
    except RecursionError:
        return "RECURSION_ERROR"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"

def probe_18_expression_simplification():
    """O02 [D]: Patch D wraps the problematic comparison in try/except.
    Tests whether expressions with ambiguous sign comparisons succeed.
    """
    from sympy import symbols, Add, Mul
    a = symbols('a')
    # Create an expression that would cause the problematic comparison
    expr = Add(a, Mul(-1, a))  # a - a = 0, but sign comparison may fail
    try:
        # This exercises the factor_terms logic that contains the problematic comparison
        from sympy.core.exprtools import factor_terms
        result = factor_terms(expr)
        return "FACTOR_TERMS_SUCCESS"
    except TypeError as e:
        if "Invalid NaN comparison" in str(e):
            return "INVALID_NAN_COMPARISON"
        else:
            return f"OTHER_TYPE_ERROR: {e}"
    except Exception as e:
        return f"OTHER_ERROR: {type(e).__name__}"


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
