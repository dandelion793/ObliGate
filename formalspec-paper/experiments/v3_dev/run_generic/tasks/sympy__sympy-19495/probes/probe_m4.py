def probe_01_conditionset_subs_dummy_not_targeted():
    """O01: ConditionSet.subs should substitute only in condition and base_set, not dummy symbol name when dummy not present in substitution"""
    from sympy import ConditionSet, Symbol, S, Eq, imageset, Lambda, pi, Rational, Interval
    x, y = Symbol('x'), Symbol('y')
    # Create ConditionSet with ImageSet as base_set, like in the issue
    img_set = imageset(Lambda(Symbol('n'), 2*Symbol('n')*pi + Symbol('y')), S.Integers)
    cond_set = ConditionSet(x, Symbol('y') <= 1, img_set)
    # Substitute y -> 1/3, dummy x should remain unchanged
    result = cond_set.subs(y, Rational(1, 3))
    return (str(result.sym), str(result.condition), str(result.base_set))


def probe_02_conditionset_subs_xreplace_consistency():
    """O01: ConditionSet.subs should behave consistently with xreplace for simple substitutions when dummy not targeted"""
    from sympy import ConditionSet, Symbol, S, Eq, imageset, Lambda, pi, Rational
    x, y = Symbol('x'), Symbol('y')
    img_set = imageset(Lambda(Symbol('n'), 2*Symbol('n')*pi + Symbol('y')), S.Integers)
    cond_set = ConditionSet(x, Symbol('y') <= 1, img_set)
    subs_result = cond_set.subs(y, Rational(1, 3))
    xreplace_result = cond_set.xreplace({y: Rational(1, 3)})
    return (str(subs_result), str(xreplace_result))


def probe_03_conditionset_subs_simultaneous_unchanged():
    """O01: ConditionSet.subs(..., simultaneous=True) should remain unchanged"""
    from sympy import ConditionSet, Symbol, S, imageset, Lambda, pi, Rational
    x, y = Symbol('x'), Symbol('y')
    img_set = imageset(Lambda(Symbol('n'), 2*Symbol('n')*pi + Symbol('y')), S.Integers)
    cond_set = ConditionSet(x, Symbol('y') <= 1, img_set)
    result = cond_set.subs({y: Rational(1, 3)}, simultaneous=True)
    return str(result)


def probe_04_imageset_subs_y_to_rational():
    """O01: ImageSet.subs should work correctly for y -> Rational(1,3)"""
    from sympy import imageset, Lambda, Symbol, S, pi, Rational
    n, y = Symbol('n'), Symbol('y')
    img_set = imageset(Lambda(n, 2*n*pi + y), S.Integers)
    result = img_set.subs(y, Rational(1, 3))
    return str(result)


def probe_05_imageset_subs_y_to_z():
    """O01: ImageSet.subs should work correctly for y -> z"""
    from sympy import imageset, Lambda, Symbol, S, pi
    n, y, z = Symbol('n'), Symbol('y'), Symbol('z')
    img_set = imageset(Lambda(n, 2*n*pi + y), S.Integers)
    result = img_set.subs(y, z)
    return str(result)


def probe_06_conditionset_subs_dummy_targeted():
    """O01: ConditionSet.subs should preserve existing behavior when dummy symbol is explicitly targeted"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, x < y, FiniteSet(x, y))
    # Substitute dummy x -> y (targeting dummy)
    result = cond_set.subs(x, y)
    return str(result)


def probe_07_conditionset_subs_dummy_targeted_non_symbol():
    """O01: ConditionSet.subs should ignore dummy replacement with non-symbol"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, x < 1, FiniteSet(x, y))
    # Substitute dummy x -> 1 (non-symbol)
    result = cond_set.subs(x, 1)
    return str(result)


def probe_08_conditionset_subs_in_condition_only():
    """O01: ConditionSet.subs should substitute only in condition when substitution affects condition but not base_set"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet, And
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, And(x < y, y > 0), FiniteSet(1, 2, 3))
    result = cond_set.subs(y, 5)
    return (str(result.sym), str(result.condition), str(result.base_set))


def probe_09_conditionset_subs_in_base_set_only():
    """O01: ConditionSet.subs should substitute only in base_set when substitution affects base_set but not condition"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, x < 10, FiniteSet(y, 2, 3))
    result = cond_set.subs(y, 5)
    return (str(result.sym), str(result.condition), str(result.base_set))


def probe_10_conditionset_subs_free_symbols():
    """O01: ConditionSet.free_symbols should exclude dummy symbol"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, x < y, FiniteSet(y, 2, 3))
    return list(str(s) for s in cond_set.free_symbols)


def probe_11_conditionset_subs_nested_conditionset():
    """O01: ConditionSet.subs should handle nested ConditionSet correctly"""
    from sympy import ConditionSet, Symbol, S, Eq, And
    x, y, z = Symbol('x'), Symbol('y'), Symbol('z')
    inner = ConditionSet(y, y < z, S.Integers)
    outer = ConditionSet(x, x < y, inner)
    result = outer.subs(z, 5)
    return (str(result.sym), str(result.condition), str(result.base_set))


def probe_12_conditionset_subs_empty_base_set():
    """O01: ConditionSet.subs should handle empty base_set correctly"""
    from sympy import ConditionSet, Symbol, S, EmptySet, Eq
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, x < y, EmptySet)
    result = cond_set.subs(y, 5)
    return str(result)


def probe_13_preserve_imageset_subs_rational():
    """PRESERVE: ImageSet.subs should continue to work correctly for y -> Rational(1,3) as shown in issue"""
    from sympy import imageset, Lambda, Symbol, S, pi, Rational
    n, y = Symbol('n'), Symbol('y')
    img_set = imageset(Lambda(n, 2*n*pi + y), S.Integers)
    result = img_set.subs(y, Rational(1, 3))
    return str(result)


def probe_14_preserve_imageset_subs_symbol():
    """PRESERVE: ImageSet.subs should continue to work correctly for y -> z as shown in issue"""
    from sympy import imageset, Lambda, Symbol, S, pi
    n, y, z = Symbol('n'), Symbol('y'), Symbol('z')
    img_set = imageset(Lambda(n, 2*n*pi + y), S.Integers)
    result = img_set.subs(y, z)
    return str(result)


def probe_15_preserve_conditionset_xreplace():
    """PRESERVE: ConditionSet.xreplace should remain unchanged and continue to work correctly"""
    from sympy import ConditionSet, Symbol, S, imageset, Lambda, pi, Rational
    x, y = Symbol('x'), Symbol('y')
    img_set = imageset(Lambda(Symbol('n'), 2*Symbol('n')*pi + y), S.Integers)
    cond_set = ConditionSet(x, y <= 1, img_set)
    result = cond_set.xreplace({y: Rational(1, 3)})
    return str(result)


def probe_16_preserve_conditionset_subs_simultaneous():
    """PRESERVE: ConditionSet.subs(..., simultaneous=True) should remain unchanged"""
    from sympy import ConditionSet, Symbol, S, imageset, Lambda, pi, Rational
    x, y = Symbol('x'), Symbol('y')
    img_set = imageset(Lambda(Symbol('n'), 2*Symbol('n')*pi + y), S.Integers)
    cond_set = ConditionSet(x, y <= 1, img_set)
    result = cond_set.subs({y: Rational(1, 3)}, simultaneous=True)
    return str(result)


def probe_17_conditionset_subs_true_condition():
    """O01: ConditionSet.subs should handle case where condition becomes S.true"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    cond_set = ConditionSet(x, Eq(y, y), FiniteSet(1, 2, 3))
    result = cond_set.subs(y, 5)
    return str(result)


def probe_18_conditionset_subs_finite_set_condition():
    """O01: ConditionSet.subs should handle deprecated FiniteSet condition correctly"""
    from sympy import ConditionSet, Symbol, S, FiniteSet
    x, y = Symbol('x'), Symbol('y')
    # This creates a ConditionSet with FiniteSet condition (deprecated)
    cond_set = ConditionSet(x, FiniteSet(y-1, y+1), S.Reals)
    result = cond_set.subs(y, 5)
    return (str(result.sym), str(result.condition), str(result.base_set))


def probe_19_conditionset_subs_assumptions_preserved():
    """O01: ConditionSet.subs should preserve dummy symbol assumptions when substituting into condition/base_set"""
    from sympy import ConditionSet, Symbol, S, Eq, FiniteSet
    x = Symbol('x', real=True)
    y = Symbol('y', real=True)
    cond_set = ConditionSet(x, x < y, FiniteSet(1, 2, 3))
    result = cond_set.subs(y, 5)
    return result.sym.is_real


def probe_20_conditionset_subs_complex_condition():
    """O01: ConditionSet.subs should handle complex condition with multiple symbols"""
    from sympy import ConditionSet, Symbol, S, And, Eq
    x, y, z = Symbol('x'), Symbol('y'), Symbol('z')
    cond_set = ConditionSet(x, And(Eq(x + y, z), y > 0), S.Reals)
    result = cond_set.subs({y: 2, z: 5})
    return (str(result.sym), str(result.condition), str(result.base_set))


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
