def probe_b1g0_01_rank0_len_returns_one():
    """O01: len() of rank-0 array returns 1 instead of 0
    Tests the core requirement with a simple scalar array.
    """
    from sympy import Array
    a = Array(3)
    return len(a)


def probe_b1g0_02_rank1_len_returns_product():
    """O02: len() of rank-1 array returns product of dimensions (i.e., number of elements)
    Tests that non-scalar arrays still work correctly.
    """
    from sympy import Array
    a = Array([1, 2, 3])
    return len(a)


def probe_b1g0_03_rank2_len_returns_product():
    """O02: len() of rank-2 array returns product of dimensions
    Tests multi-dimensional case for O02.
    """
    from sympy import Array
    a = Array([[1, 2], [3, 4], [5, 6]])
    return len(a)


def probe_b1g0_04_list_consistency_rank0():
    """O03: len(list(array)) equals len(array) for rank-0 arrays
    Tests consistency between len() and list iteration for scalars.
    """
    from sympy import Array
    a = Array(3)
    return (len(a), len(list(a)))


def probe_b1g0_05_list_consistency_rank1():
    """O03: len(list(array)) equals len(array) for rank-1 arrays
    Tests consistency for non-scalar arrays.
    """
    from sympy import Array
    a = Array([1, 2, 3])
    return (len(a), len(list(a)))


def probe_b1g0_06_list_consistency_rank2():
    """O03: len(list(array)) equals len(array) for rank-2 arrays
    Tests consistency for 2D arrays.
    """
    from sympy import Array
    a = Array([[1, 2], [3, 4]])
    return (len(a), len(list(a)))


def probe_b1g0_07_zeros_rank0():
    """O01 [A vs B vs C vs D]: len() of zeros() rank-0 array
    Tests Array.zeros() with no dimensions - this exercises _loop_size initialization in constructors.
    """
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros()
    return len(a)


def probe_b1g0_08_zeros_rank1():
    """O02 [A vs B vs C vs D]: len() of zeros() rank-1 array
    Tests Array.zeros() with one dimension to verify product calculation works.
    """
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(5)
    return len(a)


def probe_b1g0_09_zeros_rank2():
    """O02 [A vs B vs C vs D]: len() of zeros() rank-2 array
    Tests Array.zeros() with two dimensions to verify product calculation works.
    """
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(2, 3)
    return len(a)


def probe_b1g0_10_sparse_rank0():
    """O01 [A vs B vs C vs D]: len() of sparse rank-0 array
    Tests sparse array implementation which has separate _loop_size logic.
    """
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros()
    return len(a)


def probe_b1g0_11_sparse_rank1():
    """O02 [A vs B vs C vs D]: len() of sparse rank-1 array
    Tests sparse array with one dimension.
    """
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros(4)
    return len(a)


def probe_b1g0_12_reshape_rank0_to_rank1():
    """O02 [A vs B vs C vs D]: reshape of rank-0 array fails appropriately
    Tests that reshaping a rank-0 array to rank-1 fails with correct error message,
    which depends on _loop_size being set correctly (1 vs 0).
    """
    from sympy.tensor.array import MutableDenseNDimArray
    try:
        a = MutableDenseNDimArray.zeros()
        a.reshape(1)
        return "no_error"
    except ValueError as e:
        return str(e)


def probe_b1g0_13_reshape_rank1_to_rank0():
    """O01 [A vs B vs C vs D]: reshape of rank-1 array to rank-0
    Tests reshaping a 1-element array to rank-0, which should succeed and have len=1.
    """
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray([5])
    b = a.reshape()
    return len(b)


def probe_b1g0_14_iterate_rank0():
    """O03 [C vs others]: iteration over rank-0 array yields exactly one element
    Patch C modifies __iter__ for sparse arrays but not dense ones; this tests dense iteration.
    """
    from sympy import Array
    a = Array(42)
    elements = list(a)
    return (len(elements), elements[0] if elements else None)


def probe_b1g0_15_iterate_sparse_rank0():
    """O03 [C vs others]: iteration over sparse rank-0 array
    Patch C specifically modifies __iter__ for SparseNDimArray, so this probes that difference.
    """
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros()
    elements = list(a)
    return (len(elements), elements[0] if elements else None)


def probe_b1g0_16_array_creation_from_scalar():
    """PRESERVE: Array(3) creates rank-0 array
    Tests that scalar creation still works as before (not changed by any patch).
    """
    from sympy import Array
    a = Array(3)
    return a.rank()


def probe_b1g0_17_array_creation_from_list():
    """PRESERVE: Array([1,2,3]) creates rank-1 array
    Tests list creation preserves rank (not changed by patches).
    """
    from sympy import Array
    a = Array([1, 2, 3])
    return a.rank()


def probe_b1g0_18_array_creation_from_nested_list():
    """PRESERVE: Array([[1,2],[3,4]]) creates rank-2 array
    Tests nested list creation preserves rank (not changed by patches).
    """
    from sympy import Array
    a = Array([[1, 2], [3, 4]])
    return a.rank()


def probe_b1g0_19_getitem_rank0():
    """PRESERVE: rank-0 array indexing with () returns scalar value
    Tests that accessing rank-0 array with empty tuple still works.
    """
    from sympy import Array
    a = Array(42)
    return a[()]


def probe_b1g0_20_shape_rank0():
    """PRESERVE: rank-0 array has empty shape tuple
    Tests that shape property remains unchanged for rank-0 arrays.
    """
    from sympy import Array
    a = Array(42)
    return a.shape




def probe_b1g1_01_rank0_len_returns_one():
    """O01: len() of rank-0 array returns 1 instead of 0
    Tests the core requirement with a simple scalar array.
    """
    from sympy import Array
    a = Array(3)
    return len(a)


def probe_b1g1_02_rank1_len_returns_product():
    """O02: len() of rank-1 array returns product of dimensions (should be 5)
    Tests that non-scalar arrays still compute length correctly.
    """
    from sympy import Array
    a = Array([1, 2, 3, 4, 5])
    return len(a)


def probe_b1g1_03_rank2_len_returns_product():
    """O02: len() of rank-2 array returns product of dimensions (should be 6)
    Tests that multi-dimensional arrays still compute length correctly.
    """
    from sympy import Array
    a = Array([[1, 2, 3], [4, 5, 6]])
    return len(a)


def probe_b1g1_04_list_consistency_rank0():
    """O03: len(list(array)) equals len(array) for rank-0 arrays
    Tests consistency between len() and list iteration for scalars.
    """
    from sympy import Array
    a = Array(3)
    return (len(a), len(list(a)))


def probe_b1g1_05_list_consistency_rank1():
    """O03: len(list(array)) equals len(array) for rank-1 arrays
    Tests consistency for 1D arrays to ensure no regression.
    """
    from sympy import Array
    a = Array([1, 2, 3, 4, 5])
    return (len(a), len(list(a)))


def probe_b1g1_06_list_consistency_rank2():
    """O03: len(list(array)) equals len(array) for rank-2 arrays
    Tests consistency for 2D arrays to ensure no regression.
    """
    from sympy import Array
    a = Array([[1, 2], [3, 4], [5, 6]])
    return (len(a), len(list(a)))


def probe_b1g1_07_zeros_rank0():
    """O01 [A vs B vs C vs D]: len() of zeros() rank-0 array
    Different patches may handle shape=() differently in zeros() factory.
    """
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray.zeros()
    return len(a)


def probe_b1g1_08_zeros_rank1():
    """O02 [A vs B vs C vs D]: len() of zeros() rank-1 array
    Tests if zeros() with single dimension works correctly across patches.
    """
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray.zeros(7)
    return len(a)


def probe_b1g1_09_zeros_rank2():
    """O02 [A vs B vs C vs D]: len() of zeros() rank-2 array
    Tests if zeros() with two dimensions works correctly across patches.
    """
    from sympy.tensor.array.dense_ndim_array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray.zeros(3, 4)
    return len(a)


def probe_b1g1_10_sparse_rank0():
    """O01 [A vs B vs C vs D]: len() of sparse rank-0 array
    Sparse arrays may have different _loop_size initialization logic.
    """
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray({}, ())
    return len(a)


def probe_b1g1_11_sparse_rank1():
    """O02 [A vs B vs C vs D]: len() of sparse rank-1 array
    Tests sparse array length calculation for non-scalar case.
    """
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray([1, 2, 3], (3,))
    return len(a)


def probe_b1g1_12_iterable_consistency():
    """PRESERVE: rank-0 array iteration yields exactly one element
    Ensures list(a) for rank-0 still produces [scalar] regardless of patch.
    """
    from sympy import Array
    a = Array(42)
    return list(a)


def probe_b1g1_13_shape_property_rank0():
    """PRESERVE: rank-0 array shape is empty tuple
    Verifies shape property remains unchanged for rank-0 arrays.
    """
    from sympy import Array
    a = Array(3)
    return a.shape


def probe_b1g1_14_rank_property_rank0():
    """PRESERVE: rank-0 array rank is 0
    Verifies rank() method returns 0 for scalars regardless of patch.
    """
    from sympy import Array
    a = Array(3)
    return a.rank()


def probe_b1g1_15_reshape_preserve():
    """PRESERVE: reshape operation preserves elements count for non-rank0
    Ensures reshape behavior is not broken by patches.
    """
    from sympy import Array
    a = Array([1, 2, 3, 4], (2, 2))
    b = a.reshape(4)
    return (len(a), len(b))


def probe_b1g1_16_array_creation_from_scalar():
    """O01 [A vs B vs C vs D]: Array(5) creates rank-0 array
    Different patches might affect how scalar-only creation is handled.
    """
    from sympy import Array
    a = Array(5)
    return (a.shape, len(a))


def probe_b1g1_17_array_creation_from_empty_tuple():
    """O01 [A vs B vs C vs D]: Array((), shape=()) edge case
    Tests explicit empty shape creation which may interact with _loop_size logic.
    """
    from sympy import Array
    a = Array((), shape=())
    return len(a)


def probe_b1g1_18_mutable_dense_rank0():
    """O01 [A vs B vs C vs D]: MutableDenseNDimArray rank-0 construction
    Tests mutable array variant which may have different initialization paths.
    """
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    a = MutableDenseNDimArray([42], ())
    return len(a)


def probe_b1g1_19_mutable_dense_rank1():
    """O02 [A vs B vs C vs D]: MutableDenseNDimArray rank-1 construction
    Tests mutable array with single dimension to ensure no regression.
    """
    from sympy.tensor.array.dense_ndim_array import MutableDenseNDimArray
    a = MutableDenseNDimArray([1, 2, 3], (3,))
    return len(a)


def probe_b1g1_20_sparse_iter_consistency():
    """O03 [C vs others]: sparse rank-0 array iteration consistency
    Patch C specifically modifies __iter__ for sparse arrays, so this tests that behavior.
    """
    from sympy.tensor.array.sparse_ndim_array import ImmutableSparseNDimArray
    a = ImmutableSparseNDimArray({}, ())
    return (len(a), len(list(a)))




def probe_b1g2_01_rank0_len_returns_one():
    """O01: len() of rank-0 array returns 1 instead of 0"""
    from sympy import Array
    a = Array(3)
    return len(a)

def probe_b1g2_02_rank1_len_returns_product():
    """O02: len() of rank-1 array returns product of dimensions (should be 3)"""
    from sympy import Array
    a = Array([1, 2, 3])
    return len(a)

def probe_b1g2_03_rank2_len_returns_product():
    """O02: len() of rank-2 array returns product of dimensions (should be 6)"""
    from sympy import Array
    a = Array([[1, 2, 3], [4, 5, 6]])
    return len(a)

def probe_b1g2_04_list_consistency_rank0():
    """O03: len(list(array)) equals len(array) for rank-0 arrays"""
    from sympy import Array
    a = Array(3)
    return (len(a), len(list(a)))

def probe_b1g2_05_list_consistency_rank1():
    """O03: len(list(array)) equals len(array) for rank-1 arrays"""
    from sympy import Array
    a = Array([1, 2, 3])
    return (len(a), len(list(a)))

def probe_b1g2_06_list_consistency_rank2():
    """O03: len(list(array)) equals len(array) for rank-2 arrays"""
    from sympy import Array
    a = Array([[1, 2], [3, 4], [5, 6]])
    return (len(a), len(list(a)))

def probe_b1g2_07_zeros_rank0():
    """PRESERVE: MutableDenseNDimArray.zeros() with no args creates rank-0 array"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros()
    return (a.rank(), len(a), list(a))

def probe_b1g2_08_zeros_rank1():
    """PRESERVE: MutableDenseNDimArray.zeros() with single dimension"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(5)
    return (a.rank(), len(a), a.shape)

def probe_b1g2_09_zeros_rank2():
    """PRESERVE: MutableDenseNDimArray.zeros() with two dimensions"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros(2, 3)
    return (a.rank(), len(a), a.shape)

def probe_b1g2_10_reshape_rank0_to_rank1():
    """O02 [A vs B vs C vs D]: reshape of rank-0 array should fail or succeed consistently"""
    from sympy.tensor.array import MutableDenseNDimArray
    a = MutableDenseNDimArray.zeros()
    try:
        b = a.reshape(1)
        return ("success", b.rank(), len(b))
    except Exception as e:
        return ("error", type(e).__name__)

def probe_b1g2_11_iterate_rank0():
    """O03 [C vs others]: iteration over rank-0 array should yield one element"""
    from sympy import Array
    a = Array(42)
    items = list(a)
    return (len(items), items[0] if items else None)

def probe_b1g2_12_indexing_rank0():
    """O01 [C vs others]: indexing rank-0 array with () should work, with integers should fail"""
    from sympy import Array
    a = Array(99)
    results = []
    try:
        results.append(("empty_tuple", a[()]))
    except Exception as e:
        results.append(("empty_tuple_error", type(e).__name__))
    try:
        results.append(("int_index", a[0]))
    except Exception as e:
        results.append(("int_index_error", type(e).__name__))
    return results

def probe_b1g2_13_sparse_rank0_len():
    """O01 [A vs B vs C vs D]: len() of sparse rank-0 array"""
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros()
    return len(a)

def probe_b1g2_14_sparse_rank1_len():
    """O02 [A vs B vs C vs D]: len() of sparse rank-1 array"""
    from sympy.tensor.array import MutableSparseNDimArray
    a = MutableSparseNDimArray.zeros(7)
    return len(a)

def probe_b1g2_15_immutable_rank0_len():
    """O01 [A vs B vs C vs D]: len() of immutable dense rank-0 array"""
    from sympy.tensor.array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray(5)
    return len(a)

def probe_b1g2_16_immutable_rank1_len():
    """O02 [A vs B vs C vs D]: len() of immutable dense rank-1 array"""
    from sympy.tensor.array import ImmutableDenseNDimArray
    a = ImmutableDenseNDimArray([1, 2, 3])
    return len(a)

def probe_b1g2_17_array_creation_from_scalar():
    """PRESERVE: Array(42) creates rank-0 array"""
    from sympy import Array
    a = Array(42)
    return (a.rank(), a.shape, len(a))

def probe_b1g2_18_array_creation_from_list():
    """PRESERVE: Array([1,2,3]) creates rank-1 array"""
    from sympy import Array
    a = Array([1, 2, 3])
    return (a.rank(), a.shape, len(a))

def probe_b1g2_19_array_creation_from_nested_list():
    """PRESERVE: Array([[1,2],[3,4]]) creates rank-2 array"""
    from sympy import Array
    a = Array([[1, 2], [3, 4]])
    return (a.rank(), a.shape, len(a))

def probe_b1g2_20_loop_size_attribute():
    """PRESERVE: _loop_size attribute consistency with len()"""
    from sympy import Array
    a = Array(7)
    return (len(a), getattr(a, '_loop_size', 'missing'))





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
