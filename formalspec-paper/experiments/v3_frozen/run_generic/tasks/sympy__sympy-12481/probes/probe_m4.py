def probe_01_identity_double_cycle():
    """O01: Permutation([[0,1],[0,1]]) should construct the identity permutation instead of raising ValueError"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1]])
    return list(p)

def probe_02_left_to_right_application():
    """O02: Permutation([[0,1],[1,2]]) should apply cycles left-to-right: first [0,1] then [1,2]"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[1,2]])
    return list(p)

def probe_03_disjoint_cycles_preserved():
    """O03: Permutation([[1,2],[3,5]]) should preserve existing behavior for disjoint cycles"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[1,2],[3,5]])
    return list(p)

def probe_04_array_form_preserved():
    """O04: Permutation([0,2,1]) should preserve existing behavior for array form input"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([0,2,1])
    return list(p)

def probe_05_single_cycle_preserved():
    """O05: Permutation(1,2) should preserve existing behavior for single cycle input"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation(1,2)
    return list(p)

def probe_06_empty_input_preserved():
    """O06: Permutation() should preserve existing behavior for empty input"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation()
    return list(p)

def probe_07_identity_triple_cycle():
    """O01: Permutation([[0,1],[0,1],[0,1]]) should construct identity (odd number of same transposition)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1],[0,1]])
    return list(p)

def probe_08_non_disjoint_three_cycles():
    """O02: Permutation([[0,1],[1,2],[2,0]]) should apply left-to-right: [0,1] then [1,2] then [2,0]"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[1,2],[2,0]])
    return list(p)

def probe_09_identity_with_larger_elements():
    """O01: Permutation([[5,10],[5,10]]) should construct identity on relevant domain"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[5,10],[5,10]])
    return list(p)

def probe_10_mixed_disjoint_and_non_disjoint():
    """O02: Permutation([[0,1],[1,2],[3,4]]) should apply left-to-right with mixed disjoint/non-disjoint"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[1,2],[3,4]])
    return list(p)

def probe_11_single_element_cycle():
    """PRESERVE: Permutation([[0]]) should preserve existing behavior (singleton cycle)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0]])
    return list(p)

def probe_12_nested_cycle_structure():
    """PRESERVE: Permutation([[0,1,2],[3,4,5]]) should preserve existing behavior for disjoint cycles"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1,2],[3,4,5]])
    return list(p)

def probe_13_large_disjoint_cycles():
    """PRESERVE: Permutation([[0,100],[200,300]]) should preserve existing behavior for large disjoint cycles"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,100],[200,300]])
    return list(p)

def probe_14_identity_from_empty_list():
    """PRESERVE: Permutation([]) should preserve existing behavior for empty list input"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([])
    return list(p)

def probe_15_two_element_identity():
    """O01: Permutation([[0],[1]]) should be identity (trivial cycles)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0],[1]])
    return list(p)

def probe_16_non_disjoint_with_overlap():
    """O02: Permutation([[0,1,2],[2,3]]) should apply left-to-right: first [0,1,2] then [2,3]"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1,2],[2,3]])
    return list(p)

def probe_17_identity_via_self_inverse():
    """O01: Permutation([[0,1,2],[0,2,1]]) should be identity (inverse cycles applied left-to-right)"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1,2],[0,2,1]])
    return list(p)

def probe_18_zero_and_negative_elements():
    """PRESERVE: Permutation([[-1,0]]) should preserve existing behavior if supported, otherwise observe error"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[-1,0]])
    return list(p)

def probe_19_multiple_identity_cycles():
    """O01: Permutation([[0,1],[0,1],[2,3],[2,3]]) should be identity on {0,1,2,3}"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1],[0,1],[2,3],[2,3]])
    return list(p)

def probe_20_single_transposition():
    """PRESERVE: Permutation([[0,1]]) should preserve existing behavior for single transposition"""
    from sympy.combinatorics.permutations import Permutation
    p = Permutation([[0,1]])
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
