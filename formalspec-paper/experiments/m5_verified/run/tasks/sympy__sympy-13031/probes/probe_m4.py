def probe_01_hstack_zero_row_matrix_shape():
    """PRESERVE: hstack of non-zero-row matrices preserves column sum in shape"""
    import sympy as sy
    M1 = sy.Matrix.zeros(1, 0)
    M2 = sy.Matrix.zeros(1, 1)
    M3 = sy.Matrix.zeros(1, 2)
    M4 = sy.Matrix.zeros(1, 3)
    return sy.Matrix.hstack(M1, M2, M3, M4).shape


def probe_02_hstack_zero_row_zero_col_matrix_shape():
    """O03: hstack of zero-row matrices with varying columns returns (0, sum_of_cols) in sympy 1.0 but (0, max_col) in 1.1"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 2)
    M4 = sy.Matrix.zeros(0, 3)
    return sy.Matrix.hstack(M1, M2, M3, M4).shape


def probe_03_hstack_single_zero_row_matrix():
    """PRESERVE: hstack of single zero-row matrix returns its own shape"""
    import sympy as sy
    M = sy.Matrix.zeros(0, 5)
    return sy.Matrix.hstack(M).shape


def probe_04_hstack_empty_arg_list():
    """PRESERVE: hstack with no arguments returns empty matrix"""
    import sympy as sy
    return sy.Matrix.hstack().shape


def probe_05_hstack_two_zero_row_matrices():
    """O03: hstack of two zero-row matrices with different column counts"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(0, 7)
    return sy.Matrix.hstack(M1, M2).shape


def probe_06_hstack_mixed_zero_and_nonzero_rows():
    """O03: hstack with mixed zero-row and non-zero-row matrices should raise ShapeError"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(1, 3)
    try:
        result = sy.Matrix.hstack(M1, M2)
        return ("success", result.shape)
    except Exception as e:
        return ("error", type(e).__name__)


def probe_07_hstack_zero_col_matrices():
    """O03: hstack of zero-column matrices (all same row count > 0)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(3, 0)
    M2 = sy.Matrix.zeros(3, 0)
    M3 = sy.Matrix.zeros(3, 0)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_08_hstack_zero_row_zero_col_edge_case():
    """O03: hstack of multiple (0,0) matrices"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 0)
    M3 = sy.Matrix.zeros(0, 0)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_09_vstack_zero_col_matrices():
    """PRESERVE: vstack behavior for zero-column matrices (not changed per CR, but verify consistency)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(2, 0)
    M2 = sy.Matrix.zeros(3, 0)
    M3 = sy.Matrix.zeros(1, 0)
    return sy.Matrix.vstack(M1, M2, M3).shape


def probe_10_vstack_zero_row_matrices():
    """PRESERVE: vstack of zero-row matrices (all same col count)"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(0, 4)
    M3 = sy.Matrix.zeros(0, 4)
    return sy.Matrix.vstack(M1, M2, M3).shape


def probe_11_hstack_with_identity():
    """PRESERVE: hstack involving identity matrix and zero-row matrix (boundary interaction)"""
    import sympy as sy
    I = sy.eye(0)  # 0x0 identity
    Z = sy.Matrix.zeros(0, 2)
    return sy.Matrix.hstack(I, Z).shape


def probe_12_hstack_symbolic_zero_row():
    """O03: hstack of zero-row symbolic matrices (same dimensions)"""
    import sympy as sy
    from sympy import symbols
    n, m = symbols('n m', integer=True, nonnegative=True)
    # Use concrete zero-row matrices since symbolic dims may not be supported in zeros()
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(0, 1)
    return sy.Matrix.hstack(M1, M2).shape


def probe_13_hstack_zero_row_one_element():
    """O03: hstack of zero-row matrices where one has 1 column, others 0"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 1)
    M3 = sy.Matrix.zeros(0, 0)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_14_hstack_zero_row_three_columns():
    """O03: hstack of zero-row matrices with columns [0, 3, 0]"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 3)
    M3 = sy.Matrix.zeros(0, 0)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_15_hstack_zero_row_all_zeros():
    """O03: hstack of zero-row matrices all with 0 columns"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 0)
    M2 = sy.Matrix.zeros(0, 0)
    M3 = sy.Matrix.zeros(0, 0)
    M4 = sy.Matrix.zeros(0, 0)
    return sy.Matrix.hstack(M1, M2, M3, M4).shape


def probe_16_hstack_zero_row_max_col_is_first():
    """O03: hstack where max column count is first matrix"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 5)
    M2 = sy.Matrix.zeros(0, 2)
    M3 = sy.Matrix.zeros(0, 3)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_17_hstack_zero_row_max_col_is_last():
    """O03: hstack where max column count is last matrix"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 1)
    M2 = sy.Matrix.zeros(0, 2)
    M3 = sy.Matrix.zeros(0, 5)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_18_hstack_zero_row_max_col_is_middle():
    """O03: hstack where max column count is middle matrix"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 2)
    M2 = sy.Matrix.zeros(0, 7)
    M3 = sy.Matrix.zeros(0, 3)
    return sy.Matrix.hstack(M1, M2, M3).shape


def probe_19_hstack_zero_row_two_matrices_equal_cols():
    """PRESERVE: hstack of two zero-row matrices with equal columns"""
    import sympy as sy
    M1 = sy.Matrix.zeros(0, 4)
    M2 = sy.Matrix.zeros(0, 4)
    return sy.Matrix.hstack(M1, M2).shape


def probe_20_hstack_zero_row_single_matrix():
    """PRESERVE: hstack of single zero-row matrix returns its shape"""
    import sympy as sy
    M = sy.Matrix.zeros(0, 10)
    return sy.Matrix.hstack(M).shape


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
