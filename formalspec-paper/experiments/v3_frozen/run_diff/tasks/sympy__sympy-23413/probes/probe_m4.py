def probe_01_row_count_preservation():
    """PRESERVE: hermite_normal_form should return same number of rows as input for standard 3x3 case from docs.
    Uses the example from the docstring to verify existing behavior is preserved."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[12, 6, 4], [3, 9, 6], [2, 16, 14]])
    result = hermite_normal_form(m)
    return result.rows

def probe_02_rank_deficient_matrix():
    """O02: hermite_normal_form should not drop rows when input has full row rank.
    Test with a 2x3 matrix that has rank 2 (full row rank) but may be misidentified as rank-deficient."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # Matrix with two linearly independent rows
    m = Matrix([[1, 0, 0], [0, 1, 0]])
    result = hermite_normal_form(m)
    return result.rows

def probe_03_flip_transpose_case():
    """O06: The fix should ensure the flip/transpose case produces correct 2x3 result.
    This is the exact failing example from the bug report."""
    import numpy as np
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # The problematic expression from the bug report
    arr = np.array([[5, 8, 12], [0, 0, 1]])
    flipped_arr = np.flip(arr)
    matrix = Matrix(flipped_arr.T)
    hnf_result = hermite_normal_form(matrix)
    final_result = Matrix(np.flip(hnf_result.T))
    return (final_result.rows, final_result.cols)

def probe_04_check_rank_false_default():
    """O05: When check_rank=False (default), should not perform rank-based row removal.
    Test with a matrix that might be incorrectly identified as rank-deficient."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # Matrix that appears to have dependent rows but isn't
    m = Matrix([[1, 1, 0], [0, 0, 1], [1, 1, 1]])
    result = hermite_normal_form(m, check_rank=False)
    return result.rows

def probe_05_check_rank_true_behavior():
    """O05: Verify behavior with check_rank=True still works correctly."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[1, 0, 0], [0, 1, 0]])
    result = hermite_normal_form(m, check_rank=True)
    return result.rows

def probe_06_empty_matrix():
    """O01: hermite_normal_form should preserve row count even for edge cases like empty matrices."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # 0x3 matrix
    m = Matrix(0, 3, [])
    result = hermite_normal_form(m)
    return result.rows

def probe_07_single_row_matrix():
    """O01: Test with single row matrix to verify row preservation."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[1, 2, 3, 4]])
    result = hermite_normal_form(m)
    return result.rows

def probe_08_single_column_matrix():
    """O01: Test with single column matrix to verify row preservation."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[1], [2], [3]])
    result = hermite_normal_form(m)
    return result.rows

def probe_09_m_by_n_matrix_m_gt_n():
    """O01/O02: Test with m > n matrix where all rows should be preserved."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # 4x2 matrix with full column rank but more rows than columns
    m = Matrix([[1, 0], [0, 1], [1, 1], [2, 3]])
    result = hermite_normal_form(m)
    return result.rows

def probe_10_m_by_n_matrix_n_gt_m():
    """O01/O02: Test with n > m matrix where all rows should be preserved."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # 2x4 matrix
    m = Matrix([[1, 0, 0, 0], [0, 1, 0, 0]])
    result = hermite_normal_form(m)
    return result.rows

def probe_11_zero_matrix():
    """O01: Test with zero matrix to verify row preservation."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[0, 0, 0], [0, 0, 0]])
    result = hermite_normal_form(m)
    return result.rows

def probe_12_d_parameter_usage():
    """O04: Verify behavior with D parameter is preserved (should not break existing functionality)."""
    from sympy import Matrix, ZZ
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[12, 6, 4], [3, 9, 6], [2, 16, 14]])
    # Use D parameter as in the docstring example
    result = hermite_normal_form(m, D=100)
    return result.rows

def probe_13_flip_transpose_specific_values():
    """O06: Check the exact expected values from the bug report for the flip/transpose case."""
    import numpy as np
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # The exact matrix from the bug report
    arr = np.array([[5, 8, 12], [0, 0, 1]])
    flipped_arr = np.flip(arr)
    matrix = Matrix(flipped_arr.T)
    hnf_result = hermite_normal_form(matrix)
    final_result = Matrix(np.flip(hnf_result.T))
    # Return the actual matrix content as list of lists for comparison
    return final_result.tolist()

def probe_14_rank_calculation_consistency():
    """O02: Verify that rank calculation doesn't cause row dropping for matrices with apparent dependencies."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # Matrix where second row looks dependent but isn't due to integer constraints
    m = Matrix([[2, 4], [1, 2], [3, 6]])
    result = hermite_normal_form(m)
    return result.rows

def probe_15_domain_matrix_conversion():
    """O01: Test that domain matrix conversion preserves dimensions."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # Test with explicit domain
    m = Matrix([[1, 2, 3], [4, 5, 6]])
    result = hermite_normal_form(m)
    return (m.rows, result.rows, m.cols, result.cols)

def probe_16_hnf_with_d_parameter_and_check_rank():
    """O05: Test combination of D parameter and check_rank=True to ensure no row dropping."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    m = Matrix([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
    result = hermite_normal_form(m, D=10, check_rank=True)
    return result.rows

def probe_17_non_square_full_rank():
    """O02: Test non-square matrix with full rank (min(m,n)) to ensure no row dropping."""
    from sympy import Matrix
    from sympy.matrices.normalforms import hermite_normal_form
    # 3x2 matrix with rank 2 (full column rank)
    m = Matrix([[1, 0], [0, 1], [1, 1]])
    result = hermite_normal_form(m)
    return result.rows

def probe_18_integer_domain_preservation():
    """O01: Verify integer domain handling preserves row count."""
    from sympy import Matrix, Integer
    from sympy.matrices.normalforms import hermite_normal_form
    # Matrix with explicit Integer entries
    m = Matrix([[Integer(5), Integer(8), Integer(12)], [Integer(0), Integer(0), Integer(1)]])
    result = hermite_normal_form(m)
    return result.rows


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
