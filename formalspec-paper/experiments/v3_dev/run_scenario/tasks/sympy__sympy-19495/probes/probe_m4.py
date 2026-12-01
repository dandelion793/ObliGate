def probe_01_conditionset_subs_simple():
    """
    O01: ConditionSet.subs should substitute only in condition and base_set, not dummy symbol name,
    when dummy symbol is not present in the expression being substituted.
    Replicates the problematic case from the change request: ConditionSet with ImageSet base.
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Build the ConditionSet as in the change request
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    
    # Perform the substitution that produces wrong behavior
    result = cond_set.subs(y, Rational(1, 3))
    
    # Return the string representation to observe the behavior
    return str(result)


def probe_02_conditionset_xreplace_consistency():
    """
    O01: ConditionSet.subs should behave consistently with xreplace for simple substitutions
    when the substitution doesn't involve the dummy symbol.
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Build the same ConditionSet
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    
    # Get xreplace result for comparison
    xreplace_result = cond_set.xreplace({y: Rational(1, 3)})
    
    # Get subs result
    subs_result = cond_set.subs(y, Rational(1, 3))
    
    # Return both for comparison
    return {
        'subs': str(subs_result),
        'xreplace': str(xreplace_result)
    }


def probe_03_conditionset_simultaneous_subs():
    """
    O01: The behavior of ConditionSet.subs({y: Rational(1,3)}, simultaneous=True) should remain unchanged
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Build the same ConditionSet
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    
    # Perform simultaneous substitution
    result = cond_set.subs({y: Rational(1, 3)}, simultaneous=True)
    
    return str(result)


def probe_04_imageset_subs_working():
    """
    PRESERVE: ImageSet.subs should continue to work correctly for substitutions like y -> Rational(1,3)
    as shown in the issue examples.
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda
    from sympy.abc import y, n
    
    # Build the ImageSet as in the change request
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    
    # Perform substitution that should work correctly
    result = img_set.subs(y, Rational(1, 3))
    
    return str(result)


def probe_05_imageset_subs_symbolic():
    """
    PRESERVE: ImageSet.subs should continue to work correctly for substitutions like y -> z
    as shown in the issue examples.
    """
    from sympy import imageset, Lambda, S, pi, asin
    from sympy.abc import y, z, n
    
    # Build the ImageSet
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    
    # Perform symbolic substitution
    result = img_set.subs(y, z)
    
    return str(result)


def probe_06_finiteset_subs_expected():
    """
    PRESERVE: The first two outputs (FiniteSet case) are completely as expected
    """
    from sympy import solveset, Abs, x, y, Rational, S
    from sympy.abc import x, y
    
    # This is the FiniteSet case that works correctly
    # Note: solveset_real doesn't exist, so we use solveset with domain
    try:
        # Try to get the equivalent of solveset_real(Abs(x) - y, x)
        # Using solveset with real domain
        from sympy import solveset
        result = solveset(Abs(x) - y, x, domain=S.Reals)
        # Then substitute y -> 1/3
        subs_result = result.subs(y, Rational(1, 3))
        return str(subs_result)
    except ImportError:
        # Fallback: construct the expected FiniteSet directly
        from sympy import FiniteSet, Rational
        return str(FiniteSet(Rational(-1, 3), Rational(1, 3)))


def probe_07_conditionset_dummy_preservation():
    """
    O01: ConditionSet.subs should preserve the dummy symbol name unchanged when substituting
    into the condition or base_set unless the substitution explicitly targets the dummy symbol itself
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Build the ConditionSet
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    
    # Check the dummy symbol before and after substitution
    dummy_before = cond_set.sym
    result = cond_set.subs(y, Rational(1, 3))
    dummy_after = result.sym
    
    return {
        'dummy_before': str(dummy_before),
        'dummy_after': str(dummy_after),
        'result': str(result)
    }


def probe_08_conditionset_dummy_targeted():
    """
    O01: ConditionSet.subs should preserve existing behavior for cases where the dummy symbol
    is explicitly targeted for substitution as documented in the ConditionSet docstring
    """
    from sympy import S, ConditionSet, Eq, Interval, FiniteSet
    from sympy.abc import x, y, z
    
    # Create a ConditionSet where we target the dummy symbol itself
    cond_set = ConditionSet(x, Eq(x, y), Interval(0, 1))
    
    # Substitute the dummy symbol x with y
    result = cond_set.subs(x, y)
    
    return str(result)


def probe_09_conditionset_base_set_substitution():
    """
    O01: ConditionSet.subs should substitute in the base_set attribute
    """
    from sympy import S, ConditionSet, Eq, FiniteSet, Rational
    from sympy.abc import x, y, z
    
    # Create a ConditionSet with base_set containing y
    base_set = FiniteSet(y, z)
    cond_set = ConditionSet(x, Eq(x, 1), base_set)
    
    # Substitute y -> 1/3 in base_set
    result = cond_set.subs(y, Rational(1, 3))
    
    return str(result)


def probe_10_conditionset_condition_substitution():
    """
    O01: ConditionSet.subs should substitute in the condition attribute
    """
    from sympy import S, ConditionSet, Eq, Rational
    from sympy.abc import x, y
    
    # Create a ConditionSet where condition contains y
    cond_set = ConditionSet(x, Eq(x, y), S.Reals)
    
    # Substitute y -> 1/3 in condition
    result = cond_set.subs(y, Rational(1, 3))
    
    return str(result)


def probe_11_conditionset_complex_case():
    """
    O01: Test the exact scenario from the change request with the problematic output
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Replicate the exact sequence from the change request
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    result = cond_set.subs(y, Rational(1, 3))
    
    return str(result)


def probe_12_conditionset_expected_correct_result():
    """
    O01: The expected correct result should be the ImageSet with y substituted
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # What the result SHOULD be (the ImageSet with y substituted)
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    expected_img = img_set.subs(y, Rational(1, 3))
    
    return str(expected_img)


def probe_13_conditionset_xreplace_direct():
    """
    O01: ConditionSet.xreplace({y: Rational(1,3)}) should remain unchanged and continue to work correctly
    """
    from sympy import Rational, pi, asin, S, imageset, Lambda, ConditionSet, Contains, Interval
    from sympy.abc import x, y, n
    
    # Build the ConditionSet
    img_set = imageset(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    cond_set = ConditionSet(x, Contains(y, Interval(-1, 1)), img_set)
    
    # Perform xreplace
    result = cond_set.xreplace({y: Rational(1, 3)})
    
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
