def probe_01_float_eq_false_symmetric():
    """O01: Float.__eq__ should return False when comparing Float(0.0) to S.false"""
    from sympy import S
    from sympy.core.numbers import Float
    f = Float(0.0)
    return f == S.false


def probe_02_booleanfalse_eq_float_symmetric():
    """O02: BooleanFalse.__eq__ should return False when comparing S.false to Float(0.0)"""
    from sympy import S
    from sympy.core.numbers import Float
    f = Float(0.0)
    return S.false == f


def probe_03_integer_false_inequality():
    """O03: S(0) == S.false should continue to return False"""
    from sympy import S
    return S(0) == S.false


def probe_04_false_integer_inequality():
    """O04: S.false == S(0) should continue to return False"""
    from sympy import S
    return S.false == S(0)


def probe_05_float_self_equality():
    """O05: S(0.0) == S(0.0) should continue to return True"""
    from sympy import S
    f = S(0.0)
    return f == f


def probe_06_false_self_equality():
    """O06: S.false == S.false should continue to return True"""
    from sympy import S
    return S.false == S.false


def probe_07_integer_self_equality():
    """O07: S(0) == S(0) should continue to return True"""
    from sympy import S
    return S(0) == S(0)


def probe_08_float_integer_inequality():
    """O08: S(0.0) == S(0) should continue to return False (different types)"""
    from sympy import S
    return S(0.0) == S(0)


def probe_09_false_integer_inequality_preserve():
    """PRESERVE: S.false == S(0) should continue to return False (maintaining current behavior)"""
    from sympy import S
    return S.false == S(0)


def probe_10_float_zero_vs_false_ordering():
    """O01, O02: Check symmetry: both S(0.0) == S.false and S.false == S(0.0) must be equal"""
    from sympy import S
    a = S(0.0) == S.false
    b = S.false == S(0.0)
    return (a, b)


def probe_11_float_zero_vs_integer_zero():
    """O08: S(0.0) == S(0) should be False, confirming type distinction"""
    from sympy import S
    return S(0.0) == S(0)


def probe_12_float_zero_vs_false_with_explicit_float():
    """O01, O02: Use explicit Float constructor to verify behavior is consistent"""
    from sympy import S
    from sympy.core.numbers import Float
    f = Float(0.0)
    return (f == S.false, S.false == f)


def probe_13_integer_vs_false_asymmetric_check():
    """PRESERVE: Confirm S(0) == S.false and S.false == S(0) both remain False"""
    from sympy import S
    return (S(0) == S.false, S.false == S(0))


def probe_14_float_nonzero_vs_false():
    """PRESERVE: S(1.0) == S.false should remain False (not covered by requirements but important edge case)"""
    from sympy import S
    return S(1.0) == S.false


def probe_15_float_negative_zero_vs_false():
    """PRESERVE: S(-0.0) == S.false should behave same as S(0.0) == S.false (IEEE -0.0)"""
    from sympy import S
    return S(-0.0) == S.false


def probe_16_true_vs_float_zero():
    """PRESERVE: S.true == S(0.0) should remain False (symmetric check for true)"""
    from sympy import S
    return S.true == S(0.0)


def probe_17_float_zero_vs_true():
    """PRESERVE: S(0.0) == S.true should remain False (symmetric check for true)"""
    from sympy import S
    return S(0.0) == S.true


def probe_18_float_zero_creation_method():
    """O01, O02: Test different ways to create 0.0 float to ensure consistent behavior"""
    from sympy import S
    from sympy.core.numbers import Float
    # Different creation methods
    f1 = S(0.0)
    f2 = Float(0.0)
    f3 = Float('0.0')
    return (f1 == S.false, S.false == f1,
            f2 == S.false, S.false == f2,
            f3 == S.false, S.false == f3)


def probe_19_float_precision_consistency():
    """PRESERVE: S(0.0) == S(0.0) with different precisions should still be True"""
    from sympy.core.numbers import Float
    f1 = Float(0.0, precision=15)
    f2 = Float(0.0, precision=53)
    return f1 == f2


def probe_20_booleanfalse_eq_float_method_direct():
    """O02: Direct call to BooleanFalse.__eq__ method with Float(0.0)"""
    from sympy import S
    from sympy.core.numbers import Float
    f = Float(0.0)
    # Call __eq__ directly to observe its behavior
    return S.false.__eq__(f)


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
