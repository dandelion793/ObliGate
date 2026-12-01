"""
Behaviour probes for the Matrix hstack/vstack 0-row/0-column join fix.
Each probe observes one concrete scenario and returns what it sees.
"""


def probe_01_row_join_0x0_with_0x1():
    """O01: row_join of 0x0 with 0x1 should produce shape (0,1)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 0).row_join(Matrix.zeros(0, 1))
    return result.shape


def probe_02_row_join_0row_nonzero_col():
    """O01: row_join of 0x1 with 0x2 should produce shape (0,3)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 1).row_join(Matrix.zeros(0, 2))
    return result.shape


def probe_03_row_join_0x0_with_0x3():
    """O01: row_join of 0x0 with 0x3 should produce shape (0,3)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 0).row_join(Matrix.zeros(0, 3))
    return result.shape


def probe_04_col_join_0x0_with_1x0():
    """O02: col_join of 0x0 with 1x0 should produce shape (1,0)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 0).col_join(Matrix.zeros(1, 0))
    return result.shape


def probe_05_col_join_0col_nonzero_row():
    """O02: col_join of 1x0 with 2x0 should produce shape (3,0)"""
    from sympy import Matrix
    result = Matrix.zeros(1, 0).col_join(Matrix.zeros(2, 0))
    return result.shape


def probe_06_col_join_0x0_with_3x0():
    """O02: col_join of 0x0 with 3x0 should produce shape (3,0)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 0).col_join(Matrix.zeros(3, 0))
    return result.shape


def probe_07_hstack_zero_rows_full():
    """O03: hstack of (0,0),(0,1),(0,2),(0,3) should produce shape (0,6)"""
    from sympy import Matrix
    result = Matrix.hstack(
        Matrix.zeros(0, 0),
        Matrix.zeros(0, 1),
        Matrix.zeros(0, 2),
        Matrix.zeros(0, 3),
    )
    return result.shape


def probe_08_hstack_two_zero_row():
    """O03: hstack of (0,1),(0,2) should produce shape (0,3)"""
    from sympy import Matrix
    result = Matrix.hstack(Matrix.zeros(0, 1), Matrix.zeros(0, 2))
    return result.shape


def probe_09_vstack_zero_cols_full():
    """O04: vstack of (0,0),(1,0),(2,0),(3,0) should produce shape (6,0)"""
    from sympy import Matrix
    result = Matrix.vstack(
        Matrix.zeros(0, 0),
        Matrix.zeros(1, 0),
        Matrix.zeros(2, 0),
        Matrix.zeros(3, 0),
    )
    return result.shape


def probe_10_vstack_two_zero_col():
    """O04: vstack of (1,0),(2,0) should produce shape (3,0)"""
    from sympy import Matrix
    result = Matrix.vstack(Matrix.zeros(1, 0), Matrix.zeros(2, 0))
    return result.shape


def probe_11_row_join_nonzero_rows():
    """O05: row_join of (1,0) with (1,1) should produce shape (1,1)"""
    from sympy import Matrix
    result = Matrix.zeros(1, 0).row_join(Matrix.zeros(1, 1))
    return result.shape


def probe_12_hstack_nonzero_rows():
    """O05: hstack of (1,0),(1,1),(1,2),(1,3) should produce shape (1,6)"""
    from sympy import Matrix
    result = Matrix.hstack(
        Matrix.zeros(1, 0),
        Matrix.zeros(1, 1),
        Matrix.zeros(1, 2),
        Matrix.zeros(1, 3),
    )
    return result.shape


def probe_13_col_join_nonzero_cols():
    """O06: col_join of (1,1) with (2,1) should produce shape (3,1)"""
    from sympy import Matrix
    result = Matrix.zeros(1, 1).col_join(Matrix.zeros(2, 1))
    return result.shape


def probe_14_row_join_0col_diff_rows():
    """O07: row_join of (2,0) with (3,1) should reshape self and produce shape (3,1)"""
    from sympy import Matrix
    result = Matrix.zeros(2, 0).row_join(Matrix.zeros(3, 1))
    return result.shape


def probe_15_col_join_0row_diff_cols():
    """O08: col_join of (0,2) with (1,3) should reshape self and produce shape (1,3)"""
    from sympy import Matrix
    result = Matrix.zeros(0, 2).col_join(Matrix.zeros(1, 3))
    return result.shape


def probe_16_preserve_row_join_normal():
    """PRESERVE: row_join of 2x2 with 2x3 should produce shape (2,5)"""
    from sympy import Matrix
    A = Matrix([[1, 2], [3, 4]])
    B = Matrix([[5, 6, 7], [8, 9, 10]])
    result = A.row_join(B)
    return result.shape


def probe_17_preserve_col_join_normal():
    """PRESERVE: col_join of 2x2 with 3x2 should produce shape (5,2)"""
    from sympy import Matrix
    A = Matrix([[1, 2], [3, 4]])
    B = Matrix([[5, 6], [7, 8], [9, 10]])
    result = A.col_join(B)
    return result.shape


def probe_18_preserve_hstack_identity():
    """PRESERVE: hstack of eye(2) and 2*eye(2) should produce shape (2,4)"""
    from sympy import Matrix
    result = Matrix.hstack(Matrix.eye(2), 2 * Matrix.eye(2))
    return result.shape


def probe_19_preserve_vstack_normal():
    """PRESERVE: vstack of two 2x2 matrices should produce shape (4,2)"""
    from sympy import Matrix
    A = Matrix([[1, 2], [3, 4]])
    B = Matrix([[5, 6], [7, 8]])
    result = Matrix.vstack(A, B)
    return result.shape


def probe_20_preserve_hstack_content():
    """PRESERVE: hstack of eye(2) and 2*eye(2) should have correct element values"""
    from sympy import Matrix
    result = Matrix.hstack(Matrix.eye(2), 2 * Matrix.eye(2))
    return result.tolist()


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
