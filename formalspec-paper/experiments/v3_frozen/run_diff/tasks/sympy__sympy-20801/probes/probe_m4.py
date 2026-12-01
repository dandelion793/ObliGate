def probe_01_float_false_symmetry():
    """O01 [A vs C vs D]: S(0.0) == S.false should return False after patch"""
    from sympy import S
    return S(0.0) == S.false

def probe_02_false_float_symmetry():
    """O02 [A vs C vs D]: S.false == S(0.0) should return False after patch"""
    from sympy import S
    return S.false == S(0.0)

def probe_03_zero_false_asymmetry():
    """O03 [A vs C vs D]: S(0) == S.false should continue to return False"""
    from sympy import S
    return S(0) == S.false

def probe_04_false_zero_asymmetry():
    """O04 [A vs C vs D]: S.false == S(0) should continue to return False"""
    from sympy import S
    return S.false == S(0)

def probe_05_float_self_equality():
    """O05: S(0.0) == S(0.0) should continue to return True"""
    from sympy import S
    return S(0.0) == S(0.0)

def probe_06_false_self_equality():
    """O06: S.false == S.false should continue to return True"""
    from sympy import S
    return S.false == S.false

def probe_07_zero_self_equality():
    """O07: S(0) == S(0) should continue to return True"""
    from sympy import S
    return S(0) == S(0)

def probe_08_float_zero_type_mismatch():
    """O08: S(0.0) == S(0) should continue to return False"""
    from sympy import S
    return S(0.0) == S(0)

def probe_09_false_zero_numeric():
    """O09: S.false == S(0) should continue to return False"""
    from sympy import S
    return S.false == S(0)

def probe_10_float_true_comparison():
    """PRESERVE: S(0.0) == S.true should remain False (not mentioned but important symmetry)"""
    from sympy import S
    return S(0.0) == S.true

def probe_11_true_false_comparison():
    """PRESERVE: S.true == S.false should remain False"""
    from sympy import S
    return S.true == S.false

def probe_12_float_nonzero_false():
    """PRESERVE: S(1.0) == S.false should remain False"""
    from sympy import S
    return S(1.0) == S.false

def probe_13_negative_zero_false():
    """PRESERVE: S(-0.0) == S.false should remain consistent with S(0.0) behavior"""
    from sympy import S
    return S(-0.0) == S.false

def probe_14_float_false_reverse_order():
    """O01/O02 [B vs C]: Test reverse order comparison to detect patch differences in handling"""
    from sympy import S
    return S.false == S(0.0)

def probe_15_bool_false_comparison():
    """PRESERVE: S(0.0) == False should remain consistent with current behavior"""
    from sympy import S
    return S(0.0) == False

def probe_16_false_bool_comparison():
    """PRESERVE: False == S(0.0) should remain consistent with current behavior"""
    from sympy import S
    return False == S(0.0)

def probe_17_float_integer_zero_comparison():
    """PRESERVE: S(0.0) == 0 should remain consistent"""
    from sympy import S
    return S(0.0) == 0

def probe_18_false_integer_zero_comparison():
    """PRESERVE: S.false == 0 should remain consistent"""
    from sympy import S
    return S.false == 0

def probe_19_float_small_nonzero():
    """PRESERVE: S(1e-100) == S.false should remain False"""
    from sympy import S
    return S(1e-100) == S.false

def probe_20_float_large_zero():
    """PRESERVE: S(0.0) == S(0.0) with different precision should remain True"""
    from sympy import S, Float
    f1 = Float('0.0', precision=15)
    f2 = Float('0.0', precision=53)
    return f1 == f2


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
