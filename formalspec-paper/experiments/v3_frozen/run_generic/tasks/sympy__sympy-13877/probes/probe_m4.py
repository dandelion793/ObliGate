def probe_01_bareiss_no_cancel_on_symbolic():
    """O01: _eval_det_bareiss should not call cancel on symbolic expressions that may contain NaN values"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # Create symbolic matrix that triggers Bareiss path
    mat = Matrix([[i + a*j for i in range(3)] for j in range(3)])
    # We'll observe whether cancel is called by checking if the result contains nan or raises TypeError
    # But since we can't intercept cancel calls directly, we observe the outcome of det computation
    try:
        result = mat._eval_det_bareiss()
        return {'type': 'success', 'result': str(result)}
    except Exception as e:
        return {'type': 'exception', 'name': type(e).__name__, 'message': str(e)}


def probe_02_bareiss_no_nan_comparison():
    """O02: bareiss function should avoid problematic comparison a.as_coeff_Mul()[0] < 0"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # This matrix size (5) triggered the NaN comparison error in the report
    mat = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        result = mat._eval_det_bareiss()
        return {'type': 'success', 'result': str(result)}
    except TypeError as e:
        if "Invalid NaN comparison" in str(e):
            return {'type': 'nan_comparison_error', 'message': str(e)}
        else:
            return {'type': 'other_type_error', 'message': str(e)}
    except Exception as e:
        return {'type': 'other_exception', 'name': type(e).__name__, 'message': str(e)}


def probe_03_bareiss_fallback_to_berkowitz():
    """O03: _eval_det_bareiss should fall back to _eval_det_berkowitz when Bareiss fails"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # Use matrix size 6 which caused recursion and then NaN comparison in original report
    mat = Matrix([[i + a*j for i in range(6)] for j in range(6)])
    try:
        # Try bareiss directly
        bareiss_result = mat._eval_det_bareiss()
        return {'type': 'bareiss_success', 'result': str(bareiss_result)}
    except (TypeError, RuntimeError, RecursionError) as e:
        # If bareiss fails, check if fallback mechanism works by calling berkowitz directly
        try:
            berk_result = mat._eval_det_berkowitz()
            return {'type': 'fallback_works', 'berkowitz_result': str(berk_result)}
        except Exception as e2:
            return {'type': 'fallback_failed', 'bareiss_error': type(e).__name__, 'berkowitz_error': type(e2).__name__}
    except Exception as e:
        return {'type': 'unexpected_error', 'name': type(e).__name__, 'message': str(e)}


def probe_04_symbolic_determinant_all_n():
    """O04: determinant computation should return valid symbolic expression for all n >= 1"""
    from sympy import Matrix, symbols, simplify
    a = symbols('a')
    results = {}
    for n in [1, 2, 3, 4, 5, 6]:
        try:
            mat = Matrix([[i + a*j for i in range(n)] for j in range(n)])
            det_result = mat.det()
            # Check if result is a valid expression (not nan, not None, not raising)
            if hasattr(det_result, 'is_number') and not det_result.is_number:
                results[n] = {'status': 'symbolic', 'expr_str': str(det_result)}
            elif det_result == float('nan') or str(det_result) == 'nan':
                results[n] = {'status': 'nan'}
            else:
                results[n] = {'status': 'numeric', 'value': float(det_result) if det_result.is_number else str(det_result)}
        except Exception as e:
            results[n] = {'status': 'exception', 'error': type(e).__name__, 'message': str(e)}
    return results


def probe_05_integer_matrices_unchanged():
    """PRESERVE: Existing determinant computations for integer matrices must continue to work unchanged"""
    from sympy import Matrix, Integer
    # Test standard integer matrices
    test_cases = [
        Matrix([[1, 2], [3, 4]]),  # 2x2
        Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]]),  # 3x3 identity
        Matrix([[2, 3, 1], [1, 2, 3], [3, 1, 2]]),  # 3x3 arbitrary
        Matrix([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]),  # 4x4 singular
    ]
    results = []
    for mat in test_cases:
        try:
            det_val = mat.det()
            results.append({'matrix_size': f'{mat.rows}x{mat.cols}', 'det': int(det_val) if det_val.is_Integer else float(det_val)})
        except Exception as e:
            results.append({'matrix_size': f'{mat.rows}x{mat.cols}', 'error': type(e).__name__})
    return results


def probe_06_simple_symbolic_matrices_unchanged():
    """PRESERVE: Existing determinant computations for simple symbolic matrices (n=1,2,3,4) must continue to work unchanged"""
    from sympy import Matrix, symbols
    a = symbols('a')
    results = {}
    for n in [1, 2, 3, 4]:
        try:
            mat = Matrix([[i + a*j for i in range(n)] for j in range(n)])
            det_result = mat.det()
            # Store simplified string representation for comparison
            results[n] = str(det_result)
        except Exception as e:
            results[n] = f"ERROR: {type(e).__name__}"
    return results


def probe_07_det_function_backward_compatibility():
    """PRESERVE: The det function should continue to work for all existing use cases"""
    from sympy import Matrix, det, symbols
    a = symbols('a')
    test_cases = [
        Matrix([[1, 2], [3, 4]]),
        Matrix([[a, 1], [1, a]]),
        Matrix([[1, 0, 0], [0, 2, 0], [0, 0, 3]]),
    ]
    results = []
    for mat in test_cases:
        try:
            result = det(mat)
            results.append({'input_type': 'Matrix', 'size': f'{mat.rows}x{mat.cols}', 'result': str(result)})
        except Exception as e:
            results.append({'input_type': 'Matrix', 'size': f'{mat.rows}x{mat.cols}', 'error': type(e).__name__})
    return results


def probe_08_bareiss_method_explicit():
    """O03: Test explicit bareiss method call with symbolic matrix to verify fallback behavior"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # Matrix that should trigger issues in bareiss but work in berkowitz
    mat = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        # Try with bareiss method explicitly
        result = mat.det(method='bareiss')
        return {'method': 'bareiss', 'status': 'success', 'result': str(result)}
    except (TypeError, RuntimeError, RecursionError) as e:
        # Try berkowitz as fallback
        try:
            berk_result = mat.det(method='berkowitz')
            return {'method': 'bareiss_failed_berkowitz_works', 'berkowitz_result': str(berk_result)}
        except Exception as e2:
            return {'method': 'both_failed', 'bareiss_error': type(e).__name__, 'berkowitz_error': type(e2).__name__}
    except Exception as e:
        return {'method': 'bareiss_unexpected_error', 'error': type(e).__name__}


def probe_09_cancel_call_observation():
    """O01: Observe whether cancel is called during bareiss computation by checking result properties"""
    from sympy import Matrix, symbols, cancel
    a = symbols('a')
    # Small matrix where we can inspect the computation flow
    mat = Matrix([[a, 1], [1, a]])
    try:
        # Get bareiss result
        result = mat._eval_det_bareiss()
        # Check if result contains cancel-related artifacts
        result_str = str(result)
        has_cancel_artifact = ('cancel' in result_str.lower() or 
                              'fraction' in result_str.lower() or
                              'denominator' in result_str.lower())
        return {'result': result_str, 'has_cancel_artifact': has_cancel_artifact}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_10_lu_method_alternative():
    """O03: Verify LU method works as alternative for problematic symbolic matrices"""
    from sympy import Matrix, symbols
    a = symbols('a')
    mat = Matrix([[i + a*j for i in range(5)] for j in range(5)])
    try:
        lu_result = mat.det(method='lu')
        return {'method': 'lu', 'result': str(lu_result)}
    except Exception as e:
        return {'method': 'lu', 'error': type(e).__name__, 'message': str(e)}


def probe_11_matrix_creation_stability():
    """O04: Verify matrix creation itself doesn't fail for the problematic pattern"""
    from sympy import Matrix, symbols
    a = symbols('a')
    results = {}
    for n in [1, 2, 3, 4, 5, 6]:
        try:
            mat = Matrix([[i + a*j for i in range(n)] for j in range(n)])
            results[n] = {'status': 'created', 'rows': mat.rows, 'cols': mat.cols}
        except Exception as e:
            results[n] = {'status': 'creation_failed', 'error': type(e).__name__}
    return results


def probe_12_determinant_expression_class():
    """PRESERVE: Determinant class doit() method should work without breaking"""
    from sympy import Matrix, Determinant
    # Test the Determinant expression class directly
    mat = Matrix([[1, 2], [3, 4]])
    det_expr = Determinant(mat)
    try:
        result = det_expr.doit()
        return {'expression_type': 'Determinant', 'result': int(result)}
    except Exception as e:
        return {'expression_type': 'Determinant', 'error': type(e).__name__}


def probe_13_symbolic_matrix_with_zero_pivot():
    """O02: Test bareiss with matrix that has symbolic zero pivot to trigger comparison issues"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # Create matrix where first column has symbolic zeros that might cause comparison issues
    mat = Matrix([[0, a], [a, 0]])
    try:
        result = mat._eval_det_bareiss()
        return {'matrix': 'zero_pivot', 'result': str(result)}
    except TypeError as e:
        if "Invalid NaN comparison" in str(e):
            return {'matrix': 'zero_pivot', 'nan_comparison': True}
        else:
            return {'matrix': 'zero_pivot', 'other_type_error': str(e)}
    except Exception as e:
        return {'matrix': 'zero_pivot', 'other_error': type(e).__name__}


def probe_14_nested_symbolic_expressions():
    """O04: Test with more complex symbolic entries to ensure robustness"""
    from sympy import Matrix, symbols, sin, cos
    a, b = symbols('a b')
    # More complex symbolic entries
    mat = Matrix([[a + sin(b), a - cos(b)], [a * b, a**2 + b**2]])
    try:
        result = mat.det()
        return {'complex_symbols': True, 'result': str(result)}
    except Exception as e:
        return {'complex_symbols': True, 'error': type(e).__name__}


def probe_15_empty_matrix_edge_case():
    """PRESERVE: Empty matrix determinant should remain S.One"""
    from sympy import Matrix
    empty_mat = Matrix(0, 0, [])
    try:
        result = empty_mat.det()
        return {'empty_matrix': True, 'result': str(result)}
    except Exception as e:
        return {'empty_matrix': True, 'error': type(e).__name__}


def probe_16_one_by_one_matrix():
    """PRESERVE: 1x1 matrix determinant should be the element itself"""
    from sympy import Matrix, symbols
    a = symbols('a')
    mat = Matrix([[a]])
    try:
        result = mat.det()
        return {'1x1_matrix': True, 'result': str(result)}
    except Exception as e:
        return {'1x1_matrix': True, 'error': type(e).__name__}


def probe_17_large_integer_matrix():
    """PRESERVE: Large integer matrix should still work with bareiss"""
    from sympy import Matrix
    # 4x4 integer matrix with larger numbers
    mat = Matrix([[10, 20, 30, 40], [50, 60, 70, 80], [90, 100, 110, 120], [130, 140, 150, 160]])
    try:
        result = mat.det()
        return {'large_int_matrix': True, 'result': int(result)}
    except Exception as e:
        return {'large_int_matrix': True, 'error': type(e).__name__}


def probe_18_method_parameter_handling():
    """O06: det() method parameter handling should be preserved"""
    from sympy import Matrix
    mat = Matrix([[1, 2], [3, 4]])
    results = {}
    for method in ['bareiss', 'berkowitz', 'lu']:
        try:
            result = mat.det(method=method)
            results[method] = {'status': 'success', 'result': int(result)}
        except Exception as e:
            results[method] = {'status': 'error', 'error': type(e).__name__}
    return results


def probe_19_symbolic_determinant_simplification():
    """O04: Result should be simplifiable and not contain nan"""
    from sympy import Matrix, symbols, simplify
    a = symbols('a')
    mat = Matrix([[i + a*j for i in range(3)] for j in range(3)])
    try:
        det_result = mat.det()
        simplified = simplify(det_result)
        # Check if result contains 'nan' string or is float('nan')
        has_nan = False
        if hasattr(det_result, 'is_number') and det_result.is_number:
            try:
                float_val = float(det_result)
                has_nan = (float_val != float_val)  # nan check
            except:
                pass
        return {
            'original': str(det_result),
            'simplified': str(simplified),
            'has_nan': has_nan,
            'is_symbolic': not det_result.is_number
        }
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_20_bareiss_recursion_depth():
    """O02: Check if bareiss recursion is properly bounded for symbolic matrices"""
    from sympy import Matrix, symbols
    a = symbols('a')
    # Test recursion depth with increasing n
    depths = {}
    for n in [2, 3, 4]:
        try:
            mat = Matrix([[i + a*j for i in range(n)] for j in range(n)])
            # We can't measure recursion depth directly, but we can observe if it completes
            result = mat._eval_det_bareiss()
            depths[n] = {'status': 'completed', 'result_length': len(str(result))}
        except RecursionError:
            depths[n] = {'status': 'recursion_error'}
        except Exception as e:
            depths[n] = {'status': 'other_error', 'error': type(e).__name__}
    return depths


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
