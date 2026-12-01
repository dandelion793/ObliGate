def probe_01_rank0_len_returns_one():
    """O01: len() of rank-0 array returns 1 instead of 0"""
    from sympy import Array
    a = Array(3)
    return len(a)

def probe_02_rank1_len_returns_product():
    """O02: len() of rank-1 array returns product of dimensions (should be 3)"""
    from sympy import Array
    a = Array([1, 2, 3])
    return len(a)

def probe_03_rank2_len_returns_product():
    """O02: len() of rank-2 array returns product of dimensions (should be 6)"""
    from sympy import Array
    a = Array([[1, 2, 3], [4, 5, 6]])
    return len(a)

def probe_04_rank0_list_len_consistency():
    """O03: len(list(array)) equals len(array) for rank-0 arrays"""
    from sympy import Array
    a = Array(3)
    return (len(a), len(list(a)))

def probe_05_rank1_list_len_consistency():
    """O03: len(list(array)) equals len(array) for rank-1 arrays"""
    from sympy import Array
    a = Array([1, 2, 3])
    return (len(a), len(list(a)))

def probe_06_rank2_list_len_consistency():
    """O03: len(list(array)) equals len(array) for rank-2 arrays"""
    from sympy import Array
    a = Array([[1, 2], [3, 4], [5, 6]])
    return (len(a), len(list(a)))

def probe_07_zeros_rank0_len():
    """O01: len() of rank-0 zeros array returns 1"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros()
    return len(a)

def probe_08_zeros_rank1_len():
    """O02: len() of rank-1 zeros array returns dimension length"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(5)
    return len(a)

def probe_09_zeros_rank2_len():
    """O02: len() of rank-2 zeros array returns product of dimensions"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(2, 3)
    return len(a)

def probe_10_sparse_rank0_len():
    """O01: len() of rank-0 sparse array returns 1"""
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros()
    return len(a)

def probe_11_sparse_rank1_len():
    """O02: len() of rank-1 sparse array returns dimension length"""
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros(4)
    return len(a)

def probe_12_sparse_rank2_len():
    """O02: len() of rank-2 sparse array returns product of dimensions"""
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros(2, 3)
    return len(a)

def probe_13_immutable_rank0_len():
    """O01: len() of immutable rank-0 array returns 1"""
    from sympy.tensor.array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray(5)
    return len(a)

def probe_14_immutable_rank1_len():
    """O02: len() of immutable rank-1 array returns dimension length"""
    from sympy.tensor.array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray([1, 2, 3])
    return len(a)

def probe_15_immutable_rank2_len():
    """O02: len() of immutable rank-2 array returns product of dimensions"""
    from sympy.tensor.array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray([[1, 2], [3, 4]])
    return len(a)

def probe_16_shape_empty_tuple():
    """PRESERVE: rank-0 arrays have shape ()"""
    from sympy import Array
    a = Array(3)
    return a.shape

def probe_17_rank_zero():
    """PRESERVE: rank-0 arrays have rank 0"""
    from sympy import Array
    a = Array(3)
    return a.rank()

def probe_18_iterable_consistency():
    """PRESERVE: iteration over rank-0 array yields one element"""
    from sympy import Array
    a = Array(42)
    return list(a)

def probe_19_loop_size_rank0():
    """O01 [A vs B vs C vs D]: _loop_size for rank-0 arrays is set to 1 in constructors"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros()
    # Access _loop_size through public interface via len(), but we need to check the internal value
    # Since we can't access private attributes directly in probes, we use the fact that len() depends on it
    # This probe is redundant with others but ensures consistency
    return len(a)

def probe_20_array_creation_from_scalar():
    """PRESERVE: Array(3) creates a rank-0 array"""
    from sympy import Array
    a = Array(3)
    return (a.shape, a.rank())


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
