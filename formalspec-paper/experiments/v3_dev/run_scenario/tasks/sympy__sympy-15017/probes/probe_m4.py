import tempfile
import os
import sys

def probe_01_rank0_len_returns_one():
    """O01: len() of rank-0 arrays should return 1 instead of 0"""
    import sympy
    a = sympy.Array(3)
    return len(a)

def probe_02_rank0_list_len_consistency():
    """O03: len(list(array)) must remain consistent with len(array) for rank-0 arrays"""
    import sympy
    a = sympy.Array(3)
    return len(list(a))

def probe_03_rank0_array_creation_and_len():
    """O01: len() of rank-0 arrays created with sympy.Array(scalar) should return 1"""
    import sympy
    a = sympy.Array(42)
    return len(a)

def probe_04_rank1_array_len_unchanged():
    """PRESERVE: len() of rank-1 arrays should continue to return product of dimensions"""
    import sympy
    a = sympy.Array([1, 2, 3])
    return len(a)

def probe_05_rank2_array_len_unchanged():
    """PRESERVE: len() of rank-2 arrays should continue to return product of dimensions"""
    import sympy
    a = sympy.Array([[1, 2], [3, 4], [5, 6]])
    return len(a)

def probe_06_rank0_vs_numpy_behavior():
    """O01: rank-0 array len should match numpy's behavior (size=1)"""
    import sympy
    try:
        import numpy
        a = sympy.Array(3)
        sympy_len = len(a)
        # We can't import numpy in all environments, but the probe should run
        # and return the sympy behavior; the comparison is conceptual
        return sympy_len
    except ImportError:
        a = sympy.Array(3)
        return len(a)

def probe_07_rank0_array_with_symbol():
    """O01: len() of rank-0 arrays with symbolic values should return 1"""
    import sympy
    x = sympy.Symbol('x')
    a = sympy.Array(x)
    return len(a)

def probe_08_rank0_array_from_empty_shape():
    """O01: len() of rank-0 arrays created with empty shape should return 1"""
    import sympy
    # In sympy, Array(scalar) creates rank-0; also test explicit empty shape
    a = sympy.Array(5)
    return len(a)

def probe_09_rank0_array_iterable_consistency():
    """O03: iteration behavior should be consistent with len() for rank-0 arrays"""
    import sympy
    a = sympy.Array(7)
    # Convert to list and check length
    lst = list(a)
    return len(lst)

def probe_10_rank0_array_direct_ndimarray():
    """O01: len() of NDimArray rank-0 instances should return 1"""
    import sympy
    from sympy.tensor.array import ImmutableDenseNDimArray
    # Create rank-0 array directly
    a = ImmutableDenseNDimArray(42)
    return len(a)

def probe_11_rank0_array_mutable():
    """O01: len() of MutableDenseNDimArray rank-0 instances should return 1"""
    import sympy
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray(99)
    return len(a)

def probe_12_rank0_array_sparse():
    """O01: len() of SparseNDimArray rank-0 instances should return 1"""
    import sympy
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray(123)
    return len(a)

def probe_13_rank0_array_immutable_sparse():
    """O01: len() of ImmutableSparseNDimArray rank-0 instances should return 1"""
    import sympy
    from sympy.tensor.array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray(456)
    return len(a)

def probe_14_rank0_array_zeros():
    """O01: len() of rank-0 zeros array should return 1"""
    import sympy
    from sympy.tensor.array import ImmutableDenseNDimArray
    # Create rank-0 zero array - shape () means rank-0
    a = ImmutableDenseNDimArray(0)
    return len(a)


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
