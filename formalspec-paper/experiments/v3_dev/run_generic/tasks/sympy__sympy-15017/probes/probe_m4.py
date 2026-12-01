def probe_01_rank0_len_returns_one():
    """O01: len() of rank-0 array returns 1"""
    import sympy
    a = sympy.Array(3)
    return len(a)


def probe_02_rank0_list_len_consistent():
    """O03: len(list(array)) equals len(array) for rank-0 arrays"""
    import sympy
    a = sympy.Array(3)
    return (len(a), len(list(a)))


def probe_03_rank1_len_product_of_dims():
    """O02: len() of rank-1 array returns product of dimensions (i.e., number of elements)"""
    import sympy
    a = sympy.Array([1, 2, 3])
    return len(a)


def probe_04_rank2_len_product_of_dims():
    """O02: len() of rank-2 array returns product of dimensions"""
    import sympy
    a = sympy.Array([[1, 2], [3, 4], [5, 6]])
    return len(a)


def probe_05_rank3_len_product_of_dims():
    """O02: len() of rank-3 array returns product of dimensions"""
    import sympy
    a = sympy.Array([[[1], [2]], [[3], [4]]])
    return len(a)


def probe_06_empty_shape_len_zero():
    """PRESERVE: len() of array with empty shape () returns 0 (no change requested)"""
    import sympy
    # Create scalar via empty shape
    a = sympy.Array(5, shape=())
    return len(a)


def probe_07_scalar_from_int_shape_none():
    """PRESERVE: len() of Array(int) with no shape specified returns correct value (pre-change behavior baseline)"""
    import sympy
    a = sympy.Array(42)
    return len(a)


def probe_08_scalar_from_float_shape_none():
    """PRESERVE: len() of Array(float) with no shape returns correct value"""
    import sympy
    a = sympy.Array(3.14)
    return len(a)


def probe_09_scalar_from_symbol_shape_none():
    """PRESERVE: len() of Array(symbol) with no shape returns correct value"""
    import sympy
    x = sympy.Symbol('x')
    a = sympy.Array(x)
    return len(a)


def probe_10_rank0_iterable_consistency():
    """O03: iteration over rank-0 array yields exactly one element, matching len()"""
    import sympy
    a = sympy.Array(99)
    elements = list(a)
    return (len(elements), elements)


def probe_11_rank0_array_shape_is_empty_tuple():
    """PRESERVE: rank-0 array has shape == () — unchanged requirement"""
    import sympy
    a = sympy.Array(7)
    return a.shape


def probe_12_rank0_array_rank_is_zero():
    """PRESERVE: rank-0 array has rank() == 0 — unchanged requirement"""
    import sympy
    a = sympy.Array(-5)
    return a.rank()


def probe_13_immutable_dense_rank0_len():
    """O01: ImmutableDenseNDimArray rank-0 len returns 1"""
    import sympy
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray(42)
    return len(a)


def probe_14_mutable_dense_rank0_len():
    """O01: MutableDenseNDimArray rank-0 len returns 1"""
    import sympy
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    a = MutableDenseNDimArray(42)
    return len(a)


def probe_15_sparse_rank0_len():
    """O01: ImmutableSparseNDimArray rank-0 len returns 1"""
    import sympy
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray(42)
    return len(a)


def probe_16_mutable_sparse_rank0_len():
    """O01: MutableSparseNDimArray rank-0 len returns 1"""
    import sympy
    from sympy.tensor.array.sparse_ndim_array import MutableSparseNDimArray
    a = MutableSparseNDimArray(42)
    return len(a)


def probe_17_rank0_array_loop_size():
    """PRESERVE: _loop_size of rank-0 array is 1 (internal invariant)"""
    import sympy
    a = sympy.Array(123)
    return a._loop_size


def probe_18_rank0_array_iteration_yields_scalar():
    """O03: iterating rank-0 array yields the scalar itself (not a container)"""
    import sympy
    a = sympy.Array(42)
    return list(a)


def probe_19_rank0_array_indexing_works():
    """PRESERVE: indexing rank-0 array with () works and returns scalar"""
    import sympy
    a = sympy.Array(999)
    return a[()]


def probe_20_rank0_array_to_list_returns_singleton():
    """PRESERVE: tolist() on rank-0 array returns scalar (not wrapped)"""
    import sympy
    a = sympy.Array(77)
    return a.tolist()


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
