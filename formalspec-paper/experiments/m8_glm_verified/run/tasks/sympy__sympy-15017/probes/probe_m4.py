"""
Behaviour probes for the NDimArray rank-0 __len__ change request.
Each probe observes; it never asserts.
"""

def probe_01_len_rank0_sympy_array():
    """O02: len(sympy.Array(3)) should return 1 (currently returns 0)."""
    from sympy import Array
    return len(Array(3))


def probe_02_len_rank0_immutable_dense():
    """O01: NDimArray.__len__ should return 1 for rank-0 ImmutableDenseNDimArray."""
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    return len(ImmutableDenseNDimArray(3))


def probe_03_len_rank0_mutable_dense():
    """O01: NDimArray.__len__ should return 1 for rank-0 MutableDenseNDimArray."""
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    return len(MutableDenseNDimArray(3))


def probe_04_len_rank0_immutable_sparse():
    """O01: NDimArray.__len__ should return 1 for rank-0 ImmutableSparseNDimArray."""
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    return len(ImmutableSparseNDimArray(3))


def probe_05_len_rank0_mutable_sparse():
    """O01: NDimArray.__len__ should return 1 for rank-0 MutableSparseNDimArray."""
    from sympy.tensor.array.sparse_ndim_array import MutableSparseNDimArray
    return len(MutableSparseNDimArray(3))


def probe_06_len_list_rank0_dense():
    """O03: len(list(sympy.Array(3))) should continue to return 1."""
    from sympy import Array
    return len(list(Array(3)))


def probe_07_loop_size_rank0_immutable_dense():
    """O04: _loop_size for rank-0 ImmutableDenseNDimArray should be 1."""
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    return int(ImmutableDenseNDimArray(3)._loop_size)


def probe_08_loop_size_rank0_mutable_dense():
    """O04: _loop_size for rank-0 MutableDenseNDimArray should be 1."""
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    return int(MutableDenseNDimArray(3)._loop_size)


def probe_09_loop_size_rank0_immutable_sparse():
    """O04: _loop_size for rank-0 ImmutableSparseNDimArray should be 1."""
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    return int(ImmutableSparseNDimArray(3)._loop_size)


def probe_10_loop_size_rank0_mutable_sparse():
    """O04: _loop_size for rank-0 MutableSparseNDimArray should be 1."""
    from sympy.tensor.array.sparse_ndim_array import MutableSparseNDimArray
    return int(MutableSparseNDimArray(3)._loop_size)


def probe_11_len_rank2_dense():
    """O05: __len__ for rank >= 1 arrays must return product of shape dimensions."""
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    return len(MutableDenseNDimArray.zeros(3, 3))


def probe_12_index_rank0_int0():
    """O06: Indexing rank-0 array with integer index 0 should return the scalar value."""
    from sympy import Array
    return int(Array(3)[0])


def probe_13_index_rank0_empty_tuple():
    """O06: Indexing rank-0 array with empty tuple should return the scalar value."""
    from sympy import Array
    return int(Array(3)[()])


def probe_14_preserve_shape_rank0():
    """PRESERVE: Shape of rank-0 arrays should be ()."""
    from sympy import Array
    return tuple(Array(3).shape)


def probe_15_preserve_rank_rank0():
    """PRESERVE: Rank of rank-0 arrays should be 0."""
    from sympy import Array
    return Array(3).rank()


def probe_16_preserve_len_rank1():
    """PRESERVE: len of rank-1 array should return its first dimension size."""
    from sympy import Array
    return len(Array([1, 2, 3]))


def probe_17_preserve_len_rank3():
    """PRESERVE: len of rank-3 array should return product of all dimensions."""
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    return len(MutableDenseNDimArray.zeros(2, 3, 4))


def probe_18_index_rank0_out_of_bounds():
    """PRESERVE: Indexing rank-0 array with index 1 should raise ValueError."""
    from sympy import Array
    return Array(3)[1]


def probe_19_iter_sparse_rank0():
    """O01: Iterating over rank-0 sparse array should yield one element (currently yields zero)."""
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray(3)
    return len(list(a))


def probe_20_str_rank0():
    """PRESERVE: String representation of rank-0 array should be the scalar value."""
    from sympy import Array
    return str(Array(3))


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
