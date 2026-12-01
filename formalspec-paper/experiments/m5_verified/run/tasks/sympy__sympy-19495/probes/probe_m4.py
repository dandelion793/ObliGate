def probe_01_conditionset_subs_with_imageset():
    """PRESERVE: ConditionSet.subs should work correctly when base_set is ImageSet and substitution target is not the dummy symbol"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    # Construct ConditionSet with ImageSet base_set as in the issue
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    result = cond_set.subs(y, Rational(1, 3))
    # Return string representation to observe structure
    return str(result)


def probe_02_conditionset_subs_with_finiteset():
    """PRESERVE: ConditionSet.subs should work correctly when base_set is FiniteSet (as shown working in issue)"""
    from sympy import symbols, S, Rational, ConditionSet, FiniteSet, Contains, Interval
    x, y = symbols('x y')
    # Construct ConditionSet with FiniteSet base_set as in the issue
    fin_set = FiniteSet(-y, y)
    cond_set = ConditionSet(x, Contains(y, Interval(0, S.Infinity)), fin_set)
    result = cond_set.subs(y, Rational(1, 3))
    return str(result)


def probe_03_imageset_subs_direct():
    """PRESERVE: ImageSet.subs should work correctly (as confirmed working in issue)"""
    from sympy import symbols, S, pi, asin, Rational, imageset, Lambda
    y, n = symbols('y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    result = img_set.subs(y, Rational(1, 3))
    return str(result)


def probe_04_conditionset_xreplace_vs_subs():
    """PRESERVE: ConditionSet.xreplace should give different result than subs for same substitution"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    subs_result = cond_set.subs(y, Rational(1, 3))
    xreplace_result = cond_set.xreplace({y: Rational(1, 3)})
    return {
        'subs': str(subs_result),
        'xreplace': str(xreplace_result),
        'equal': subs_result == xreplace_result
    }


def probe_05_conditionset_simultaneous_subs():
    """PRESERVE: ConditionSet.subs with simultaneous=True should work correctly (as shown working in issue)"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    result = cond_set.subs({y: Rational(1, 3)}, simultaneous=True)
    return str(result)


def probe_06_conditionset_dummy_symbol_subs():
    """O01: ConditionSet.subs should not substitute into dummy symbol when substituting non-dummy variable"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    # Substitute y -> 1/3, should not affect dummy x
    result = cond_set.subs(y, Rational(1, 3))
    # Check if dummy symbol x appears in result's condition or base_set inappropriately
    return {
        'dummy_symbol': str(cond_set.sym),
        'result_str': str(result),
        'result_has_x_in_condition': 'x' in str(result).replace('x', '')  # crude check
    }


def probe_07_conditionset_subs_free_symbols():
    """O02: ConditionSet.subs should preserve correct free_symbols after substitution"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    result = cond_set.subs(y, Rational(1, 3))
    return {
        'original_free_symbols': sorted([str(s) for s in cond_set.free_symbols]),
        'result_free_symbols': sorted([str(s) for s in result.free_symbols])
    }


def probe_08_conditionset_subs_nested_condition():
    """O03: ConditionSet.subs should handle nested conditions correctly"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, And, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    # Create condition with nested And
    cond = And(Contains(y, Interval(-1, 1)), y > 0)
    cond_set = ConditionSet(x, cond, img_set)
    result = cond_set.subs(y, Rational(1, 3))
    return str(result)


def probe_09_conditionset_subs_dont_affect_dummy():
    """O04: ConditionSet.subs should never substitute into the dummy symbol itself"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    # Try to substitute x -> z (the dummy symbol) - should be handled specially
    z = symbols('z')
    try:
        result = cond_set.subs(x, z)
        return {
            'subs_x_to_z': str(result),
            'dummy_changed': str(result.sym) == 'z'
        }
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_10_conditionset_subs_with_complex_condition():
    """O05: ConditionSet.subs should handle complex conditions involving multiple variables"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, And, Interval, Eq
    x, y, z, n = symbols('x y z n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    # Complex condition with multiple variables
    cond = And(Contains(y, Interval(-1, 1)), Eq(z, y**2))
    cond_set = ConditionSet(x, cond, img_set)
    result = cond_set.subs(y, Rational(1, 3))
    return str(result)


def probe_11_conditionset_subs_empty_base_set():
    """O06: ConditionSet.subs should handle empty base_set correctly"""
    from sympy import symbols, S, EmptySet, ConditionSet, Contains, Interval
    x, y = symbols('x y')
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), EmptySet)
    result = cond_set.subs(y, S.One)
    return str(result)


def probe_12_conditionset_subs_universal_base_set():
    """O07: ConditionSet.subs should handle universal base_set correctly"""
    from sympy import symbols, S, UniversalSet, ConditionSet, Contains, Interval
    x, y = symbols('x y')
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), UniversalSet)
    result = cond_set.subs(y, S.One)
    return str(result)


def probe_13_conditionset_subs_true_condition():
    """O08: ConditionSet.subs should handle S.true condition correctly"""
    from sympy import symbols, S, ConditionSet, imageset, Lambda, pi, asin, Interval, UniversalSet
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, S.true, img_set)
    result = cond_set.subs(y, S.One)
    return str(result)


def probe_14_conditionset_subs_false_condition():
    """O09: ConditionSet.subs should handle S.false condition correctly"""
    from sympy import symbols, S, ConditionSet, imageset, Lambda, pi, asin, Interval, EmptySet
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, S.false, img_set)
    result = cond_set.subs(y, S.One)
    return str(result)


def probe_15_conditionset_subs_nested_conditionset():
    """O10: ConditionSet.subs should handle nested ConditionSet correctly"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, z, n = symbols('x y z n')
    # Inner ConditionSet
    inner_img = imageset(Lambda(n, 2*n*pi + asin(z)), S.Integers)
    inner_cond = ConditionSet(x, Contains(z, Interval(-1, 1)), inner_img)
    # Outer ConditionSet using inner as base_set
    outer_cond = ConditionSet(y, Contains(y, Interval(0, 1)), inner_cond)
    result = outer_cond.subs(z, Rational(1, 3))
    return str(result)


def probe_16_conditionset_subs_lambda_in_condition():
    """O11: ConditionSet.subs should handle conditions containing Lambda expressions"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval, Function
    x, y, n = symbols('x y n')
    f = Function('f')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    # Condition with Lambda
    cond = Contains(f(y), Interval(-1, 1))
    cond_set = ConditionSet(x, cond, img_set)
    result = cond_set.subs(y, Rational(1, 3))
    return str(result)


def probe_17_conditionset_subs_assumptions_preserved():
    """PRESERVE: ConditionSet.subs should preserve assumptions on symbols"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    # Create symbol with assumptions
    y_pos = symbols('y', positive=True)
    img_set = imageset(Lambda(n, 2*n*pi + asin(y_pos)), S.Integers)
    cond_set = ConditionSet(x, Contains(y_pos, Interval(-1, 1)), img_set)
    result = cond_set.subs(y_pos, Rational(1, 3))
    return {
        'original_y_assumptions': y_pos.assumptions0,
        'result_str': str(result)
    }


def probe_18_conditionset_subs_non_symbol_dummy():
    """O12: ConditionSet.subs should handle non-symbol dummy correctly (if possible)"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval, Dummy
    x, y, n = symbols('x y n')
    # Use Dummy as dummy symbol
    d = Dummy('d')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    try:
        cond_set = ConditionSet(d, Contains(y, Interval(-1, 1)), img_set)
        result = cond_set.subs(y, Rational(1, 3))
        return str(result)
    except Exception as e:
        return {'error': str(type(e).__name__)}


def probe_19_conditionset_subs_multiple_substitutions():
    """O13: ConditionSet.subs should handle multiple substitutions correctly"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, z, n = symbols('x y z n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y) + z), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    result = cond_set.subs({y: Rational(1, 3), z: S.Zero})
    return str(result)


def probe_20_conditionset_subs_boundary_values():
    """O14: ConditionSet.subs should handle boundary values of intervals correctly"""
    from sympy import symbols, S, pi, asin, Rational, ConditionSet, imageset, Lambda, Contains, Interval
    x, y, n = symbols('x y n')
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    # Substitute boundary values
    result_neg1 = cond_set.subs(y, S.NegativeOne)
    result_pos1 = cond_set.subs(y, S.One)
    return {
        'subs_neg1': str(result_neg1),
        'subs_pos1': str(result_pos1)
    }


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
