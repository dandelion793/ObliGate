def probe_01_mod_3i_2():
    """O01: Mod(3*i, 2) should return Mod(i, 2) where i is integer symbol"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    # Return string representation to observe structural equality
    return str(result)

def probe_02_mod_4i_4():
    """O02: Mod(4*i, 4) should return 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(4*i, 4)
    return str(result)

def probe_03_mod_3ix_2iy():
    """O03: (3*i*x) % (2*i*y) should return i*Mod(3*x, 2*y)"""
    from sympy import Symbol, Mod
    i, x, y = Symbol('i', integer=True), Symbol('x'), Symbol('y')
    result = (3*i*x) % (2*i*y)
    return str(result)

def probe_04_mod_5_3():
    """O04: Mod(5, 3) should return 2 (numeric case)"""
    from sympy import Mod
    result = Mod(5, 3)
    return int(result)

def probe_05_mod_7_2():
    """O04: Mod(7, 2) should return 1 (another numeric case)"""
    from sympy import Mod
    result = Mod(7, 2)
    return int(result)

def probe_06_mod_3k_2_symbol_k():
    """O01 [B vs D]: Mod(3*k, 2) with k as integer symbol (different variable name)"""
    from sympy import Symbol, Mod
    k = Symbol('k', integer=True)
    result = Mod(3*k, 2)
    return str(result)

def probe_07_mod_6i_2():
    """O01 [C vs D]: Mod(6*i, 2) should simplify to 0 when i is integer"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(6*i, 2)
    return str(result)

def probe_08_mod_3i_4():
    """O01 [B vs C]: Mod(3*i, 4) - should NOT simplify to Mod(i, 4) since gcd(3,4)=1 but 3 doesn't divide 4"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3*i, 4)
    return str(result)

def probe_09_mod_3i_2_noninteger():
    """PRESERVE: Mod(3*i, 2) with i NOT integer should NOT simplify"""
    from sympy import Symbol, Mod
    i = Symbol('i')  # no integer assumption
    result = Mod(3*i, 2)
    return str(result)

def probe_10_mod_3i_2_negative():
    """PRESERVE: Mod(-3*i, 2) with i integer - should handle sign correctly"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(-3*i, 2)
    return str(result)

def probe_11_mod_3i_2_complex():
    """PRESERVE: Mod(3*i, 2) with i complex should NOT simplify"""
    from sympy import Symbol, Mod, I
    i = Symbol('i', complex=True)
    result = Mod(3*i, 2)
    return str(result)

def probe_12_mod_3i_2_assumptions():
    """O01 [A vs B vs C vs D]: Check if simplification depends on integer assumption being explicit"""
    from sympy import Symbol, Mod
    # Test with different assumption combinations
    i1 = Symbol('i1', integer=True)
    i2 = Symbol('i2', integer=False)
    i3 = Symbol('i3', positive=True)  # positive implies integer? No, but test behavior
    results = []
    results.append(str(Mod(3*i1, 2)))
    results.append(str(Mod(3*i2, 2)))
    results.append(str(Mod(3*i3, 2)))
    return results

def probe_13_mod_9i_3():
    """O01 [B vs D]: Mod(9*i, 3) should simplify to 0 when i is integer"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(9*i, 3)
    return str(result)

def probe_14_mod_3i_2_nested():
    """O01 [C vs D]: Nested case: Mod(3*Mod(i, 5), 2) - should not break existing nested behavior"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3*Mod(i, 5), 2)
    return str(result)

def probe_15_mod_3i_2_addition():
    """PRESERVE: Mod(3*i + 5, 2) should preserve existing behavior (not simplified by this change)"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(3*i + 5, 2)
    return str(result)

def probe_16_mod_3i_2_multiplication():
    """O01 [B vs C]: Mod(3*i*j, 2) with two integer symbols - should simplify if both are integers"""
    from sympy import Symbol, Mod
    i, j = Symbol('i', integer=True), Symbol('j', integer=True)
    result = Mod(3*i*j, 2)
    return str(result)

def probe_17_mod_3i_2_rational():
    """PRESERVE: Mod(3*i/2, 2) with i integer - should not simplify incorrectly"""
    from sympy import Symbol, Mod, Rational
    i = Symbol('i', integer=True)
    result = Mod(3*i/2, 2)
    return str(result)

def probe_18_test_mod_contains_assert():
    """O05: Check if test_Mod contains the required assertion (by attempting to run it)"""
    # We can't directly check test file content, but we can check if the assertion would pass
    # by evaluating the condition that the test checks
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    # This is what the test asserts: Mod(3*i, 2) == Mod(i, 2)
    left = Mod(3*i, 2)
    right = Mod(i, 2)
    # Return whether they are structurally equal (what the test would check)
    return str(left) == str(right)

def probe_19_mod_3i_2_large_coefficient():
    """O01 [D vs others]: Mod(15*i, 5) should simplify to 0"""
    from sympy import Symbol, Mod
    i = Symbol('i', integer=True)
    result = Mod(15*i, 5)
    return str(result)

def probe_20_mod_3i_2_mixed_terms():
    """O03 [B vs C]: (3*i*x + 2*i*y) % (2*i) should preserve existing distributive behavior"""
    from sympy import Symbol, Mod
    i, x, y = Symbol('i', integer=True), Symbol('x'), Symbol('y')
    result = (3*i*x + 2*i*y) % (2*i)
    return str(result)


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
