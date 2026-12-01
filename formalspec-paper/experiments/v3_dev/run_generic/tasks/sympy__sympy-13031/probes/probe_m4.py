def probe_01_hstack_zero_row_matrices():
    """O01: hstack with M1=zeros(0,0), M2=zeros(0,1), M3=zeros(0,2), M4=zeros(0,3) returns shape (0, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape


def probe_02_hstack_nonzero_row_matrices():
    """O05: hstack with M1=zeros(1,0), M2=zeros(1,1), M3=zeros(1,2), M4=zeros(1,3) returns shape (1, 6)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape


def probe_03_vstack_zero_col_matrices():
    """O02: vstack with matrices having zero columns should be consistent with hstack behavior for zero-row cases"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(1, 0)
    M3 = sy.Matrix.zeros(2, 0)
    M4 = sy.Matrix.zeros(3, 0)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape


def probe_04_vstack_zero_row_matrices():
    """O02: vstack with all zero-row matrices should preserve consistency (e.g., zeros(0,1), zeros(0,2), zeros(0,3))"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(0, 2)
    M3 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.vstack(M1, M2, M3)
    return result.shape


def probe_05_row_join_self_cols_zero_other_rows_mismatch():
    """O03: row_join when self.cols == 0 and self.rows != other.rows should create null matrix with other.rows rows and 0 cols"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)  # 0x0 matrix
    M2 = sy.Matrix.zeros(5, 0)  # 5x0 matrix
    result = M1.row_join(M2)
    return result.shape


def probe_06_row_join_self_cols_zero_other_rows_match():
    """PRESERVE: row_join when self.cols == 0 and self.rows == other.rows should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(3, 0)  # 3x0 matrix
    M2 = sy.Matrix.zeros(3, 4)  # 3x4 matrix
    result = M1.row_join(M2)
    return result.shape


def probe_07_col_join_self_rows_zero_other_cols_mismatch():
    """O04: col_join when self.rows == 0 and self.cols != other.cols should create null matrix with 0 rows and other.cols cols"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)  # 0x0 matrix
    M2 = sy.Matrix.zeros(0, 7)  # 0x7 matrix
    result = M1.col_join(M2)
    return result.shape


def probe_08_col_join_self_rows_zero_other_cols_match():
    """PRESERVE: col_join when self.rows == 0 and self.cols == other.cols should work normally"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 5)  # 0x5 matrix
    M2 = sy.Matrix.zeros(4, 5)  # 4x5 matrix
    result = M1.col_join(M2)
    return result.shape


def probe_09_hstack_single_matrix():
    """PRESERVE: hstack with single argument should return that matrix unchanged"""
    import sympy as sy
    M = sy.Matrix([[1, 2], [3, 4]])
    result = sy.Matrix.hstack(M)
    return result.shape


def probe_10_hstack_empty_args():
    """PRESERVE: hstack with no arguments should return empty matrix"""
    import sympy as sy
    result = sy.Matrix.hstack()
    return result.shape


def probe_11_row_join_zero_by_zero_with_nonzero():
    """O03: row_join of 0x0 matrix with nonzero matrix should handle dimension mismatch correctly"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(2, 3)
    result = M1.row_join(M2)
    return result.shape


def probe_12_col_join_zero_by_zero_with_nonzero():
    """O04: col_join of 0x0 matrix with nonzero matrix should handle dimension mismatch correctly"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(2, 3)
    result = M1.col_join(M2)
    return result.shape


def probe_13_hstack_mixed_zero_and_nonzero_rows():
    """O01/O05 boundary: hstack with some zero-row and some nonzero-row matrices (should raise error or handle consistently)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(1, 3)
    try:
        result = sy.Matrix.hstack(M1, M2)
        return ("success", result.shape)
    except Exception as e:
        return ("error", type(e).__name__)


def probe_14_vstack_mixed_zero_and_nonzero_cols():
    """O02 boundary: vstack with some zero-col and some nonzero-col matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(2, 0)
    M2 = sy.Matrix.zeros(3, 4)
    try:
        result = sy.Matrix.vstack(M1, M2)
        return ("success", result.shape)
    except Exception as e:
        return ("error", type(e).__name__)


def probe_15_row_join_self_rows_zero_other_cols_nonzero():
    """O03 edge case: row_join where self.rows == 0 but self.cols > 0 and other has different rows"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 5)  # 0x5
    M2 = sy.Matrix.zeros(7, 3)  # 7x3
    try:
        result = M1.row_join(M2)
        return ("success", result.shape)
    except Exception as e:
        return ("error", type(e).__name__)


def probe_16_col_join_self_cols_zero_other_rows_nonzero():
    """O04 edge case: col_join where self.cols == 0 but self.rows > 0 and other has different cols"""
    import sympy as sy
    M1 = sy.Matrix.zeros(4, 0)  # 4x0
    M2 = sy.Matrix.zeros(3, 6)  # 3x6
    try:
        result = M1.col_join(M2)
        return ("success", result.shape)
    except Exception as e:
        return ("error", type(e).__name__)


def probe_17_hstack_implementation_strategy():
    """O06: hstack should use reduce(kls.row_join, args) - verify by checking behavior matches sequential row_join"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    
    # Direct hstack
    hstack_result = sy.Matrix.hstack(M1, M2, M3, M4)
    
    # Manual reduce equivalent
    kls = type(M1)
    manual_result = M1.row_join(M2).row_join(M3).row_join(M4)
    
    return (hstack_result.shape, manual_result.shape)


def probe_18_vstack_implementation_strategy():
    """O06: vstack should use reduce(kls.col_join, args) - verify by checking behavior matches sequential col_join"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(0, 3)
    M3 = sy.Matrix.zeros(0, 4)
    
    # Direct vstack
    vstack_result = sy.Matrix.vstack(M1, M2, M3)
    
    # Manual reduce equivalent
    kls = type(M1)
    manual_result = M1.col_join(M2).col_join(M3)
    
    return (vstack_result.shape, manual_result.shape)


def probe_19_row_join_consistency_with_hstack():
    """O03/O06: row_join behavior should be consistent with hstack's use of it for zero-column cases"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    
    # hstack of three matrices
    hstack_result = sy.Matrix.hstack(M1, M2, M3)
    
    # row_join chain
    rowjoin_result = M1.row_join(M2).row_join(M3)
    
    return (hstack_result.shape, rowjoin_result.shape)


def probe_20_col_join_consistency_with_vstack():
    """O04/O06: col_join behavior should be consistent with vstack's use of it for zero-row cases"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    
    # vstack of three matrices
    vstack_result = sy.Matrix.vstack(M1, M2, M3)
    
    # col_join chain
    coljoin_result = M1.col_join(M2).col_join(M3)
    
    return (vstack_result.shape, coljoin_result.shape)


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
