import sys
import traceback

def probe_01_hnf_row_count_preservation():
    """PRESERVE: hermite_normal_form should preserve row count for standard 3x3 example from docs"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[12, 6, 4], [3, 9, 6], [2, 16, 14]])
        result = hermite_normal_form(m)
        return {"rows": result.rows, "cols": result.cols, "shape": result.shape}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_02_hnf_rank_deficient_input():
    """O02: hermite_normal_form should not drop rows when input has full row rank"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        # Input with full row rank (2x3 matrix with rank 2)
        m = Matrix([[5, 8, 12], [0, 0, 1]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "rank": m.rank()}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_03_flip_transpose_workaround():
    """O06: The specific flip/transpose workaround should produce expected 2-row result"""
    try:
        import numpy as np
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        # This is the exact expression from the bug report
        inner = np.flip(np.array([[5, 8, 12], [0, 0, 1]]))
        flipped_matrix = Matrix(inner.T)
        hnf_result = hermite_normal_form(flipped_matrix)
        final_result = Matrix(np.flip(hnf_result.T))
        return {
            "final_rows": final_result.rows,
            "final_cols": final_result.cols,
            "final_matrix": [[int(final_result[i,j]) for j in range(final_result.cols)] for i in range(final_result.rows)]
        }
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_04_hnf_check_rank_false_default():
    """O05: When check_rank=False (default), hermite_normal_form should not perform rank-based row removal"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[5, 8, 12], [0, 0, 1]])
        # Explicitly use default check_rank=False
        result = hermite_normal_form(m, check_rank=False)
        return {"input_rows": m.rows, "output_rows": result.rows, "check_rank_used": False}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_05_hnf_check_rank_true():
    """O05: When check_rank=True, behavior should be different but still preserve rows for full-rank input"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[5, 8, 12], [0, 0, 1]])
        result = hermite_normal_form(m, check_rank=True)
        return {"input_rows": m.rows, "output_rows": result.rows, "check_rank_used": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_06_hnf_empty_matrix():
    """O01: hermite_normal_form should preserve row count for edge case - empty matrix"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix(0, 3, [])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "input_cols": m.cols, "output_cols": result.cols}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_07_hnf_single_row():
    """O01: hermite_normal_form should preserve row count for single-row matrix"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1, 2, 3, 4]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "input_data": list(m.row(0))}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_08_hnf_single_column():
    """O01: hermite_normal_form should preserve row count for single-column matrix"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1], [2], [3], [4]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "input_data": [m[i,0] for i in range(m.rows)]}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_09_hnf_zero_matrix():
    """O02: hermite_normal_form should not drop rows for zero matrix (all rows are linearly dependent but must be preserved)"""
    try:
        from sympy import Matrix, zeros
        from sympy.matrices.normalforms import hermite_normal_form
        m = zeros(3, 4)  # 3x4 zero matrix
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "zero_matrix_all_zeros": all(result[i,j] == 0 for i in range(result.rows) for j in range(result.cols))}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_10_hnf_with_D_parameter():
    """O01: hermite_normal_form should preserve row count when D parameter is provided"""
    try:
        from sympy import Matrix, Integer
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[5, 8, 12], [0, 0, 1]])
        # Use D parameter as described in docstring
        result = hermite_normal_form(m, D=Integer(100))
        return {"input_rows": m.rows, "output_rows": result.rows, "D_used": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_11_hnf_integer_domain():
    """PRESERVE: hermite_normal_form should work correctly with integer domain matrices"""
    try:
        from sympy import Matrix, ZZ
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[12, 6, 4], [3, 9, 6], [2, 16, 14]])
        result = hermite_normal_form(m, domain=ZZ)
        return {"input_rows": m.rows, "output_rows": result.rows, "domain": "ZZ"}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_12_hnf_negative_entries():
    """O02: hermite_normal_form should preserve rows for matrices with negative entries"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[-5, 8, -12], [0, 0, -1]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "has_negatives": any(m[i,j] < 0 for i in range(m.rows) for j in range(m.cols))}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_13_hnf_large_numbers():
    """O01: hermite_normal_form should preserve row count for matrices with large integers"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1000000, 2000000, 3000000], [4000000, 5000000, 6000000]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "large_numbers_used": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_14_hnf_rational_entries():
    """PRESERVE: hermite_normal_form should handle rational entries appropriately"""
    try:
        from sympy import Matrix, Rational
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[Rational(1,2), Rational(3,4)], [Rational(5,6), Rational(7,8)]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "has_rationals": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_15_hnf_modulo_behavior():
    """O03: Check that _hermite_normal_form doesn't use problematic column slicing by testing internal behavior indirectly"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        # This tests the behavior that would be affected by column slicing issues
        # A matrix where intermediate column operations might cause row loss
        m = Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]])  # Identity matrix
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "identity_preserved": result.equals(m)}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_16_hnf_two_identical_rows():
    """O02: hermite_normal_form should preserve rows even when some rows are identical (linearly dependent)"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1, 2, 3], [1, 2, 3], [4, 5, 6]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "identical_rows_input": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_17_hnf_transposed_input():
    """O01: hermite_normal_form should preserve row count for transposed matrices"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1, 2], [3, 4], [5, 6]])  # 3x2 matrix
        result = hermite_normal_form(m)
        return {"input_shape": m.shape, "output_shape": result.shape, "transposed_like": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_18_hnf_domain_matrix_conversion():
    """PRESERVE: hermite_normal_form should work through DomainMatrix conversion correctly"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        m = Matrix([[1, 2, 3], [4, 5, 6]])
        result = hermite_normal_form(m)
        # Check that conversion path works
        return {"input_rows": m.rows, "output_rows": result.rows, "conversion_test": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}

def probe_19_hnf_error_cases():
    """O01: hermite_normal_form should raise appropriate errors for invalid inputs, not silently drop rows"""
    try:
        from sympy import Matrix
        from sympy.matrices.normalforms import hermite_normal_form
        # Test with non-integer matrix to trigger domain error
        m = Matrix([[1.5, 2.5], [3.5, 4.5]])
        result = hermite_normal_form(m)
        return {"input_type": "float", "output_rows": result.rows}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e), "input_type": "float"}

def probe_20_hnf_symbolic_entries():
    """O01: hermite_normal_form should preserve row count for symbolic matrices (if supported)"""
    try:
        from sympy import Matrix, symbols
        from sympy.matrices.normalforms import hermite_normal_form
        x, y = symbols('x y')
        m = Matrix([[x, y], [0, 1]])
        result = hermite_normal_form(m)
        return {"input_rows": m.rows, "output_rows": result.rows, "symbolic": True}
    except Exception as e:
        return {"error": str(type(e).__name__), "message": str(e)}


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
