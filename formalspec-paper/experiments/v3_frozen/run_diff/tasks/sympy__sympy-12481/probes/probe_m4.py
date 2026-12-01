def probe_01_identity_double_cycle():
    """O01: Permutation([[0,1],[0,1]]) should construct identity permutation instead of raising ValueError"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1]])
    return list(p)

def probe_02_left_to_right_order():
    """O02: Permutation([[0,1],[1,2]]) should apply cycles left-to-right: first [0,1] then [1,2]"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[1,2]])
    return list(p)

def probe_03_disjoint_cycles_preserved():
    """O03: Permutation([[1,2],[3,5]]) should still work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[1,2],[3,5]])
    return list(p)

def probe_04_array_form_preserved():
    """O04: Permutation([0,2,1]) should still work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([0,2,1])
    return list(p)

def probe_05_single_cycle_preserved():
    """O05: Permutation(1,2) should still work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation(1,2)
    return list(p)

def probe_06_empty_input_preserved():
    """O06: Permutation() should still work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation()
    return list(p)

def probe_07_non_disjoint_three_cycles():
    """O02 [B vs D]: Permutation([[0,1],[0,1],[0,1]]) should apply three times (identity)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1],[0,1]])
    return list(p)

def probe_08_singleton_in_non_disjoint():
    """O01 [A vs B vs C vs D]: Permutation([[0],[0,1]]) - singleton 0 appears in another cycle"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0],[0,1]])
    return list(p)

def probe_09_complex_non_disjoint():
    """O02 [D vs others]: Permutation([[0,1,2],[1,3]]) should apply left-to-right: [0,1,2] then [1,3]"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1,2],[1,3]])
    return list(p)

def probe_10_disjoint_with_large_numbers():
    """O03 [A vs B vs C vs D]: Permutation([[10,20],[30,40]]) should work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[10,20],[30,40]])
    return list(p)

def probe_11_mixed_cycle_lengths():
    """O02 [D vs others]: Permutation([[0,1],[0,2,3]]) should apply left-to-right"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,2,3]])
    return list(p)

def probe_12_error_on_array_duplicates():
    """PRESERVE: Permutation([0,1,0]) should still raise ValueError for array form duplicates"""
    from sympy.combinatorics.permutations import Permutation
    try:
        p = Permutation([0,1,0])
        return list(p)
    except ValueError as e:
        return str(e)

def probe_13_error_on_mixed_input_types():
    """PRESERVE: Permutation([[0,1], 2, 3]) should still raise TypeError or similar"""
    from sympy.combinatorics.permutations import Permutation
    try:
        p = Permutation([[0,1], 2, 3])
        return list(p)
    except Exception as e:
        return type(e).__name__

def probe_14_identity_from_triple_overlap():
    """O01 [C vs D]: Permutation([[0,1],[0,1],[0,1]]) should be identity (same as probe_07 but testing different patch behavior)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1],[0,1]])
    return list(p)

def probe_15_inverse_cycles():
    """O02 [D vs others]: Permutation([[0,1],[0,1]]) is identity, but Permutation([[0,1],[1,0]]) should be same"""
    from sympy.combinatorics.permutations import Permutation
    p1 = Permutation([[0,1],[0,1]])
    p2 = Permutation([[0,1],[1,0]])
    return [list(p1), list(p2)]

def probe_16_large_disjoint_cycles():
    """O03 [A vs B vs C vs D]: Permutation([[100,200],[300,400,500]]) should work as before"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[100,200],[300,400,500]])
    return list(p)

def probe_17_nested_non_disjoint():
    """O02 [D vs others]: Permutation([[0,1,2,3],[2,3,4]]) should apply left-to-right"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1,2,3],[2,3,4]])
    return list(p)

def probe_18_singleton_only():
    """O01 [A vs others]: Permutation([[0],[1],[2]]) should be identity and not raise error"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0],[1],[2]])
    return list(p)

def probe_19_error_on_non_cycle_duplicates():
    """PRESERVE: Permutation([0,1,2,0]) should still raise ValueError for duplicate in array form"""
    from sympy.combinatorics.permutations import Permutation
    try:
        p = Permutation([0,1,2,0])
        return list(p)
    except ValueError as e:
        return str(e)

def probe_20_three_element_non_disjoint():
    """O02 [D vs others]: Permutation([[0,1],[1,2],[2,0]]) should give specific result based on left-to-right application"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[1,2],[2,0]])
    return list(p)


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
