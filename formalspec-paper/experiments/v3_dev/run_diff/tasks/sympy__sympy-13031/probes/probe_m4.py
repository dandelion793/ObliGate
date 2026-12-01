def probe_01_hstack_zero_rows():
    """O01: hstack with zero-row matrices should return shape (0, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_02_vstack_zero_rows():
    """O02: vstack with zero-row matrices should have consistent behavior with hstack"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape

def probe_03_row_join_zero_cols_mismatch():
    """O03: row_join when self.cols == 0 and self.rows != other.rows should create null matrix with other.rows rows"""
    import sympy as sy
    M1 = sy.Matrix.zeros(2, 0)  # 2 rows, 0 cols
    M2 = sy.Matrix.zeros(3, 1)  # 3 rows, 1 col - different row count
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_04_col_join_zero_rows_mismatch():
    """O04: col_join when self.rows == 0 and self.cols != other.cols should create null matrix with other.cols cols"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)  # 0 rows, 2 cols
    M2 = sy.Matrix.zeros(1, 3)  # 1 row, 3 cols - different col count
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_05_hstack_nonzero_rows_preserved():
    """PRESERVE: hstack with non-zero row matrices must preserve existing behavior (1, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape

def probe_06_vstack_nonzero_rows_preserved():
    """PRESERVE: vstack with non-zero row matrices must preserve existing behavior"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape

def probe_07_hstack_empty_args():
    """PRESERVE: hstack with no arguments should work as before"""
    import sympy as sy
    try:
        result = sy.Matrix.hstack()
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_08_vstack_empty_args():
    """PRESERVE: vstack with no arguments should work as before"""
    import sympy as sy
    try:
        result = sy.Matrix.vstack()
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_09_row_join_zero_cols_same_rows():
    """O03 [A vs D]: row_join when self.cols == 0 and self.rows == other.rows should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(2, 0)  # 2 rows, 0 cols
    M2 = sy.Matrix.zeros(2, 1)  # 2 rows, 1 col - same row count
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_10_col_join_zero_rows_same_cols():
    """O04 [A vs D]: col_join when self.rows == 0 and self.cols == other.cols should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 3)  # 0 rows, 3 cols
    M2 = sy.Matrix.zeros(2, 3)  # 2 rows, 3 cols - same col count
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_11_hstack_single_matrix():
    """PRESERVE: hstack with single matrix should return that matrix"""
    import sympy as sy
    M = sy.Matrix.zeros(3, 4)
    result = sy.Matrix.hstack(M)
    return result.shape

def probe_12_vstack_single_matrix():
    """PRESERVE: vstack with single matrix should return that matrix"""
    import sympy as sy
    M = sy.Matrix.zeros(3, 4)
    result = sy.Matrix.vstack(M)
    return result.shape

def probe_13_row_join_sparse_vs_dense():
    """O03 [A vs B]: row_join behavior difference between [] and {} initialization for sparse matrices"""
    import sympy as sy
    # Test with sparse matrices to see if empty list vs empty dict matters
    try:
        # Create sparse matrices
        M1 = sy.SparseMatrix(2, 0, [])
        M2 = sy.SparseMatrix(3, 1, [1, 1, 1])
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_14_col_join_sparse_vs_dense():
    """O04 [A vs B]: col_join behavior difference between [] and {} initialization for sparse matrices"""
    import sympy as sy
    try:
        # Create sparse matrices
        M1 = sy.SparseMatrix(0, 2, [])
        M2 = sy.SparseMatrix(1, 3, [1, 1, 1])
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_15_hstack_reduce_vs_loop():
    """O06 [C vs others]: hstack implementation strategy - reduce vs explicit loop"""
    import sympy as sy
    # This probes whether hstack uses reduce or explicit loop by checking behavior
    # with mixed matrix types that might behave differently in reduce vs loop
    M1 = sy.Matrix.zeros(1, 1)
    M2 = sy.ImmutableMatrix([[1]])
    try:
        result = sy.Matrix.hstack(M1, M2)
        return (result.shape, type(result).__name__)
    except Exception as e:
        return type(e).__name__

def probe_16_vstack_reduce_vs_loop():
    """O06 [C vs others]: vstack implementation strategy - reduce vs explicit loop"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 1)
    M2 = sy.ImmutableMatrix([[1]])
    try:
        result = sy.Matrix.vstack(M1, M2)
        return (result.shape, type(result).__name__)
    except Exception as e:
        return type(e).__name__

def probe_17_row_join_zero_cols_zero_rows():
    """O03 [A vs D]: row_join with both matrices having zero columns but different row counts"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)  # 0 rows, 0 cols
    M2 = sy.Matrix.zeros(1, 0)  # 1 row, 0 cols
    try:
        result = M1.row_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_18_col_join_zero_rows_zero_cols():
    """O04 [A vs D]: col_join with both matrices having zero rows but different column counts"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)  # 0 rows, 0 cols
    M2 = sy.Matrix.zeros(0, 1)  # 0 rows, 1 col
    try:
        result = M1.col_join(M2)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_19_hstack_zero_matrix_first():
    """O01 [A vs C]: hstack behavior when first matrix is zero-dimensional"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    try:
        result = sy.Matrix.hstack(M1, M2, M3, M4)
        return result.shape
    except Exception as e:
        return type(e).__name__

def probe_20_hstack_nonzero_first():
    """O01 [A vs C]: hstack behavior when first matrix is non-zero dimensional"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(0, 0)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    try:
        result = sy.Matrix.hstack(M1, M2, M3, M4)
        return result.shape
    except Exception as e:
        return type(e).__name__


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
