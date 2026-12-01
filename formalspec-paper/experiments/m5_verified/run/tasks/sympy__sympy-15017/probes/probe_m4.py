def probe_01_rank0_array_len():
    """PRESERVE: len() of rank-0 array returns 0 in current implementation"""
    import sympy
    a = sympy.Array(3)
    return len(a)

def probe_02_rank0_array_list_len():
    """PRESERVE: len(list(array)) of rank-0 array returns 1"""
    import sympy
    a = sympy.Array(3)
    return len(list(a))

def probe_03_rank0_array_shape():
    """PRESERVE: shape of rank-0 array is empty tuple"""
    import sympy
    a = sympy.Array(3)
    return a.shape

def probe_04_rank0_array_rank():
    """PRESERVE: rank of rank-0 array is 0"""
    import sympy
    a = sympy.Array(3)
    return a.rank()

def probe_05_rank0_array_loop_size():
    """PRESERVE: _loop_size of rank-0 array is 0"""
    import sympy
    a = sympy.Array(3)
    return a._loop_size

def probe_06_rank1_array_len():
    """PRESERVE: len() of rank-1 array returns correct element count"""
    import sympy
    a = sympy.Array([1, 2, 3])
    return len(a)

def probe_07_rank2_array_len():
    """PRESERVE: len() of rank-2 array returns correct element count"""
    import sympy
    a = sympy.Array([[1, 2], [3, 4]])
    return len(a)

def probe_08_rank0_array_iterable():
    """PRESERVE: rank-0 array is iterable and yields one element"""
    import sympy
    a = sympy.Array(3)
    elements = list(a)
    return len(elements)

def probe_09_rank0_array_first_element():
    """PRESERVE: first element of rank-0 array accessed via indexing"""
    import sympy
    a = sympy.Array(3)
    return a[()]

def probe_10_rank0_array_tolist():
    """PRESERVE: tolist() of rank-0 array returns scalar value"""
    import sympy
    a = sympy.Array(3)
    return a.tolist()

def probe_11_rank0_array_str():
    """PRESERVE: string representation of rank-0 array"""
    import sympy
    a = sympy.Array(3)
    return str(a)

def probe_12_rank0_array_repr():
    """PRESERVE: repr of rank-0 array"""
    import sympy
    a = sympy.Array(3)
    return repr(a)

def probe_13_rank0_array_equals_self():
    """PRESERVE: rank-0 array equals itself"""
    import sympy
    a = sympy.Array(3)
    return a == a

def probe_14_rank0_array_not_equals_different():
    """PRESERVE: rank-0 array does not equal different scalar"""
    import sympy
    a = sympy.Array(3)
    b = sympy.Array(4)
    return a == b

def probe_15_rank0_array_immutable():
    """PRESERVE: rank-0 array is immutable (no __setitem__)"""
    import sympy
    a = sympy.Array(3)
    try:
        a[()] = 5
        return "setitem_allowed"
    except TypeError:
        return "setitem_blocked"

def probe_16_rank0_array_as_mutable():
    """PRESERVE: rank-0 array has as_mutable method"""
    import sympy
    a = sympy.Array(3)
    try:
        mutable = a.as_mutable()
        return type(mutable).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_rank0_array_as_immutable():
    """PRESERVE: rank-0 array has as_immutable method"""
    import sympy
    a = sympy.Array(3)
    try:
        immutable = a.as_immutable()
        return type(immutable).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_rank0_array_diff():
    """PRESERVE: rank-0 array diff method works"""
    import sympy
    from sympy.abc import x
    a = sympy.Array(x)
    try:
        result = a.diff(x)
        return type(result).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_rank0_array_applyfunc():
    """PRESERVE: rank-0 array applyfunc works"""
    import sympy
    a = sympy.Array(3)
    try:
        result = a.applyfunc(lambda x: x*2)
        return result[()]
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_rank0_array_addition():
    """PRESERVE: rank-0 array addition with same shape works"""
    import sympy
    a = sympy.Array(3)
    b = sympy.Array(4)
    try:
        result = a + b
        return result[()]
    except Exception as e:
        return f"error: {type(e).__name__}"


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
