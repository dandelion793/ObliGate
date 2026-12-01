import sympy as sy


def probe_01_hstack_zero_row_matrices():
    """O01: hstack with zero-row matrices M1=zeros(0,0), M2=zeros(0,1), M3=zeros(0,2), M4=zeros(0,3) should return shape (0,6)"""
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape


def probe_02_hstack_nonzero_row_matrices():
    """PRESERVE: hstack with nonzero-row matrices M1=zeros(1,0), M2=zeros(1,1), M3=zeros(1,2), M4=zeros(1,3) should return shape (1,6)"""
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    result = sy.Matrix.hstack(M1, M2, M3, M4)
    return result.shape


def probe_03_vstack_zero_col_matrices():
    """O02: vstack with zero-column matrices should have consistent behavior with hstack for zero-dimension cases"""
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(1, 0)
    M3 = sy.Matrix.zeros(2, 0)
    M4 = sy.Matrix.zeros(3, 0)
    result = sy.Matrix.vstack(M1, M2, M3, M4)
    return result.shape


def probe_04_vstack_nonzero_col_matrices():
    """PRESERVE: vstack with nonzero-column matrices should preserve existing working cases"""
    M1 = sy.Matrix.zeros(1, 1)
    M2 = sy.Matrix.zeros(2, 1)
    M3 = sy.Matrix.zeros(3, 1)
    result = sy.Matrix.vstack(M1, M2, M3)
    return result.shape


def probe_05_row_join_zero_cols_self():
    """O03: row_join when self.cols == 0 and self.rows != other.rows should create null matrix with other.rows rows and 0 columns"""
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(5, 0)
    result = M1.row_join(M2)
    return result.shape


def probe_06_row_join_zero_cols_other():
    """O03: row_join when other.cols == 0 and self.rows != other.rows should handle the case correctly"""
    M1 = sy.Matrix.zeros(3, 0)
    M2 = sy.Matrix.zeros(0, 0)
    result = M1.row_join(M2)
    return result.shape


def probe_07_col_join_zero_rows_self():
    """O04: col_join when self.rows == 0 and self.cols != other.cols should create null matrix with 0 rows and other.cols columns"""
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 7)
    result = M1.col_join(M2)
    return result.shape


def probe_08_col_join_zero_rows_other():
    """O04: col_join when other.rows == 0 and self.cols != other.cols should handle the case correctly"""
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(0, 0)
    result = M1.col_join(M2)
    return result.shape


def probe_09_hstack_single_matrix():
    """PRESERVE: hstack with single matrix should preserve existing behavior"""
    M = sy.Matrix.zeros(2, 3)
    result = sy.Matrix.hstack(M)
    return result.shape


def probe_10_vstack_single_matrix():
    """PRESERVE: vstack with single matrix should preserve existing behavior"""
    M = sy.Matrix.zeros(2, 3)
    result = sy.Matrix.vstack(M)
    return result.shape


def probe_11_hstack_empty_args():
    """PRESERVE: hstack with no arguments should preserve existing behavior"""
    # This tests the edge case mentioned in the source code: if len(args) == 0, return cls._new()
    result = sy.Matrix.hstack()
    return result.shape


def probe_12_row_join_consistency():
    """O03: row_join should handle self.cols == 0 consistently across different row counts"""
    M1 = sy.Matrix.zeros(7, 0)
    M2 = sy.Matrix.zeros(0, 0)
    result = M1.row_join(M2)
    return result.shape


def probe_13_col_join_consistency():
    """O04: col_join should handle self.rows == 0 consistently across different column counts"""
    M1 = sy.Matrix.zeros(0, 9)
    M2 = sy.Matrix.zeros(0, 0)
    result = M1.col_join(M2)
    return result.shape


def probe_14_hstack_mixed_zero_nonzero():
    """O01/O05: hstack with mixed zero and nonzero row matrices should work correctly"""
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(1, 3)
    # This should raise ShapeError in current implementation but the requirement implies it should be handled
    # However, per requirements, we only test the scenarios explicitly mentioned: the zero-row case and the nonzero-row case
    # So we test the zero-row case again with different dimensions to ensure consistency
    M3 = sy.Matrix.zeros(0, 1)
    M4 = sy.Matrix.zeros(0, 4)
    result = sy.Matrix.hstack(M1, M3, M4)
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
