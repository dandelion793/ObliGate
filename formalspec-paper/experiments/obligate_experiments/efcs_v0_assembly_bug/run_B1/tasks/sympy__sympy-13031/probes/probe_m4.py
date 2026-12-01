def probe_b1g0_01_hstack_zero_rows():
    """O01: hstack with zero-row matrices should return shape (0, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g0_02_vstack_zero_rows():
    """O02: vstack with zero-row matrices should have consistent behavior with hstack"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g0_03_row_join_zero_cols_mismatch():
    """O03: row_join when self.cols == 0 and self.rows != other.rows should create null matrix with other.rows rows"""
    import sympy as sy
    # Create zero-column matrix with 0 rows, join with matrix having 2 rows
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(2, 1)
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_04_col_join_zero_rows_mismatch():
    """O04: col_join when self.rows == 0 and self.cols != other.cols should create null matrix with 0 rows and other.cols columns"""
    import sympy as sy
    # Create zero-row matrix with 0 columns, join with matrix having 3 columns
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(1, 3)
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_05_hstack_nonzero_rows_preserve():
    """PRESERVE: hstack with non-zero row matrices must preserve existing behavior (1, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g0_06_hstack_implementation_strategy():
    """O06: hstack should continue to use reduce(kls.row_join, args) strategy"""
    import sympy as sy
    # This tests whether the implementation approach affects behavior for normal case
    M1 = sy.Matrix([[1]])
    M2 = sy.Matrix([[2]])
    result = sy.Matrix.hstack(M1, M2)
    return result.shape

def probe_b1g0_07_row_join_zero_cols_same_rows():
    """O03 [A vs D]: row_join when self.cols == 0 and self.rows == other.rows should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(3, 0)
    M2 = sy.Matrix.zeros(3, 2)
    result = M1.row_join(M2)
    return result.shape

def probe_b1g0_08_col_join_zero_rows_same_cols():
    """O04 [A vs D]: col_join when self.rows == 0 and self.cols == other.cols should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(2, 4)
    result = M1.col_join(M2)
    return result.shape

def probe_b1g0_09_hstack_empty_args():
    """O01 [C vs others]: hstack with no arguments should return empty matrix"""
    import sympy as sy
    result = sy.Matrix.hstack()
    return result.shape

def probe_b1g0_10_vstack_empty_args():
    """O02 [C vs others]: vstack with no arguments should return empty matrix"""
    import sympy as sy
    result = sy.Matrix.vstack()
    return result.shape

def probe_b1g0_11_row_join_zero_matrix_with_nonzero():
    """O03 [A vs B]: row_join with zero-column matrix and different row count - test sparse vs dense behavior"""
    import sympy as sy
    # Test with sparse matrix to see if patch differences manifest
    M1 = sy.SparseMatrix(0, 0, [])
    M2 = sy.SparseMatrix(5, 2, lambda i,j: 1)
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_12_col_join_zero_matrix_with_nonzero():
    """O04 [A vs B]: col_join with zero-row matrix and different column count - test sparse vs dense behavior"""
    import sympy as sy
    # Test with sparse matrix to see if patch differences manifest
    M1 = sy.SparseMatrix(0, 0, [])
    M2 = sy.SparseMatrix(3, 7, lambda i,j: 1)
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_13_hstack_single_matrix():
    """PRESERVE: hstack with single matrix should return that matrix unchanged"""
    import sympy as sy
    M = sy.Matrix([[1, 2], [3, 4]])
    result = sy.Matrix.hstack(M)
    return result.shape

def probe_b1g0_14_vstack_single_matrix():
    """PRESERVE: vstack with single matrix should return that matrix unchanged"""
    import sympy as sy
    M = sy.Matrix([[1, 2], [3, 4]])
    result = sy.Matrix.vstack(M)
    return result.shape

def probe_b1g0_15_row_join_zero_cols_different_rows_sparse():
    """O03 [A vs B]: row_join with zero-cols sparse matrix and different rows - check empty list vs dict initialization"""
    import sympy as sy
    M1 = sy.SparseMatrix(0, 0, [])
    M2 = sy.SparseMatrix(4, 1, lambda i,j: i+1)
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_16_col_join_zero_rows_different_cols_sparse():
    """O04 [A vs B]: col_join with zero-rows sparse matrix and different cols - check empty list vs dict initialization"""
    import sympy as sy
    M1 = sy.SparseMatrix(0, 0, [])
    M2 = sy.SparseMatrix(1, 5, lambda i,j: j+1)
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_17_hstack_zero_and_nonzero_mixed():
    """O01 [A vs C]: hstack mixing zero-row and non-zero-row matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(3, 1)
    M3 = sy.Matrix.zeros(0, 3)
    try:
        result = sy.Matrix.hstack(M1, M2, M3)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)

def probe_b1g0_18_vstack_zero_and_nonzero_mixed():
    """O02 [A vs C]: vstack mixing zero-row and non-zero-row matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(2, 0)
    M2 = sy.Matrix.zeros(0, 0)
    M3 = sy.Matrix.zeros(1, 0)
    try:
        result = sy.Matrix.vstack(M1, M2, M3)
        return result.shape
    except Exception as e:
        return str(type(e).__name__)




def probe_b1g1_01_hstack_zero_rows():
    """O01: hstack with zero-row matrices should return shape (0, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g1_02_vstack_zero_rows():
    """O02: vstack with zero-row matrices should have consistent behavior with hstack"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g1_03_row_join_zero_cols_mismatch():
    """O03: row_join when self.cols == 0 and self.rows != other.rows should handle null matrix stacking"""
    import sympy as sy
    # Create matrix with 0 columns but 2 rows, join with matrix having 3 rows
    M1 = sy.Matrix.zeros(2, 0)
    M2 = sy.Matrix.zeros(3, 1)
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_04_col_join_zero_rows_mismatch():
    """O04: col_join when self.rows == 0 and self.cols != other.cols should handle null matrix stacking"""
    import sympy as sy
    # Create matrix with 0 rows but 2 columns, join with matrix having 3 columns
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(1, 3)
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_05_hstack_nonzero_rows_preserve():
    """PRESERVE: hstack with non-zero row matrices must preserve existing behavior (1,6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g1_06_vstack_nonzero_cols_preserve():
    """PRESERVE: vstack with non-zero column matrices must preserve existing behavior"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(2, 1)
    result = sy.Matrix.vstack(M1, M2, M3)
    return result.shape

def probe_b1g1_07_hstack_empty_args():
    """PRESERVE: hstack with empty args should work as before"""
    import sympy as sy
    try:
        result = sy.Matrix.hstack()
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_08_vstack_empty_args():
    """PRESERVE: vstack with empty args should work as before"""
    import sympy as sy
    try:
        result = sy.Matrix.vstack()
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_09_row_join_zero_cols_same_rows():
    """O03 [A vs D]: row_join when self.cols == 0 and self.rows == other.rows should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(3, 0)
    M2 = sy.Matrix.zeros(3, 2)
    result = M1.row_join(M2)
    return result.shape

def probe_b1g1_10_col_join_zero_rows_same_cols():
    """O04 [A vs D]: col_join when self.rows == 0 and self.cols == other.cols should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(2, 4)
    result = M1.col_join(M2)
    return result.shape

def probe_b1g1_11_hstack_mixed_zero_nonzero():
    """O01 [A vs C]: hstack with mixed zero and non-zero row matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(2, 1)
    M3 = sy.Matrix.zeros(0, 1)
    try:
        result = sy.Matrix.hstack(M1, M2, M3)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_12_vstack_mixed_zero_nonzero():
    """O02 [A vs C]: vstack with mixed zero and non-zero row matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(0, 0)
    M3 = sy.Matrix.zeros(2, 0)
    try:
        result = sy.Matrix.vstack(M1, M2, M3)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_13_row_join_zero_cols_different_rows_sparse():
    """O03 [A vs B]: row_join with sparse matrices when self.cols == 0 and self.rows != other.rows"""
    import sympy as sy
    # Use sparse matrix to trigger sparse-specific code paths
    M1 = sy.SparseMatrix(2, 0, [])
    M2 = sy.SparseMatrix(3, 1, [1])
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_14_col_join_zero_rows_different_cols_sparse():
    """O04 [A vs B]: col_join with sparse matrices when self.rows == 0 and self.cols != other.cols"""
    import sympy as sy
    # Use sparse matrix to trigger sparse-specific code paths
    M1 = sy.SparseMatrix(0, 2, {})
    M2 = sy.SparseMatrix(1, 3, [1, 2, 3])
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_b1g1_15_hstack_implementation_strategy():
    """O06: hstack should continue to use reduce(kls.row_join, args) or equivalent"""
    import sympy as sy
    # This probes whether the implementation strategy is preserved by checking
    # if hstack behaves identically to manual row_join chaining
    M1 = sy.Matrix.zeros(2, 1)
    M2 = sy.Matrix.zeros(2, 2)
    M3 = sy.Matrix.zeros(2, 3)
    
    # Manual chaining
    manual = M1.row_join(M2).row_join(M3)
    
    # hstack
    hstack_result = sy.Matrix.hstack(M1, M2, M3)
    
    return (manual.shape == hstack_result.shape) and (manual.rows == hstack_result.rows) and (manual.cols == hstack_result.cols)

def probe_b1g1_16_vstack_implementation_strategy():
    """O06: vstack should continue to use reduce(kls.col_join, args) or equivalent"""
    import sympy as sy
    # This probes whether the implementation strategy is preserved by checking
    # if vstack behaves identically to manual col_join chaining
    M1 = sy.Matrix.zeros(1, 2)
    M2 = sy.Matrix.zeros(2, 2)
    M3 = sy.Matrix.zeros(3, 2)
    
    # Manual chaining
    manual = M1.col_join(M2).col_join(M3)
    
    # vstack
    vstack_result = sy.Matrix.vstack(M1, M2, M3)
    
    return (manual.shape == vstack_result.shape) and (manual.rows == vstack_result.rows) and (manual.cols == vstack_result.cols)

def probe_b1g1_17_row_join_zero_cols_empty_other():
    """O03 [A vs D]: row_join when self.cols == 0 and other is empty"""
    import sympy as sy
    M1 = sy.Matrix.zeros(5, 0)
    M2 = sy.Matrix.zeros(5, 0)
    result = M1.row_join(M2)
    return result.shape

def probe_b1g1_18_col_join_zero_rows_empty_other():
    """O04 [A vs D]: col_join when self.rows == 0 and other is empty"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 5)
    M2 = sy.Matrix.zeros(0, 5)
    result = M1.col_join(M2)
    return result.shape

def probe_b1g1_19_hstack_zero_matrix_first():
    """O01 [C vs others]: hstack with zero matrix first in args"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    # Test order sensitivity - patch C changes implementation to iterative rather than reduce
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_b1g1_20_hstack_zero_matrix_last():
    """O01 [C vs others]: hstack with zero matrix last in args"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(0, 2)
    M3 = sy.Matrix.zeros(0, 3)
    M4 = sy.Matrix.zeros(0, 0)
    # Test order sensitivity - patch C changes implementation to iterative rather than reduce
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape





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
