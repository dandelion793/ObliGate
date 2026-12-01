def probe_01_conditionset_subs_dummy_not_targeted():
    """O01: ConditionSet.subs should not change dummy symbol name when substituting into condition/base_set unless substitution explicitly targets dummy itself.
    Reproduces the core issue: ConditionSet with ImageSet base where y->1/3 should preserve dummy 'x' and substitute only in condition/base_set.
    """
    from sympy import ConditionSet, ImageSet, Lambda, S, pi, asin, Rational
    from sympy.abc import x, y, n
    
    # Build the problematic ConditionSet from the issue: {x | x ∊ {2⋅π⋅n + asin(y) | n ∊ ℤ} ∧ (y ∈ [-1, 1])}
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    conditionset_expr = ConditionSet(x, S.Contains(y, S.Interval(-1,1)), imageset_expr)
    
    # Apply subs(y, 1/3) - this should preserve dummy 'x' and substitute only in condition and base_set
    result = conditionset_expr.subs(y, Rational(1,3))
    
    # Observe: dummy symbol should remain 'x', not become '1/3' or 'y'
    # Also check that base_set was substituted correctly (should contain asin(1/3))
    return {
        'dummy_symbol': str(result.sym),
        'condition_str': str(result.condition),
        'base_set_str': str(result.base_set),
        'is_conditionset': isinstance(result, type(conditionset_expr)),
        'has_asin_1_3': 'asin(1/3)' in str(result.base_set)
    }

def probe_02_conditionset_subs_xreplace_consistency():
    """O01: ConditionSet.subs should behave consistently with xreplace for simple substitutions when dummy not involved.
    Compare subs vs xreplace for y->1/3 on same ConditionSet.
    """
    from sympy import ConditionSet, ImageSet, Lambda, S, pi, asin, Rational
    from sympy.abc import x, y, n
    
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    conditionset_expr = ConditionSet(x, S.Contains(y, S.Interval(-1,1)), imageset_expr)
    
    subs_result = conditionset_expr.subs(y, Rational(1,3))
    xreplace_result = conditionset_expr.xreplace({y: Rational(1,3)})
    
    return {
        'subs_dummy': str(subs_result.sym),
        'xreplace_dummy': str(xreplace_result.sym),
        'subs_base_str': str(subs_result.base_set),
        'xreplace_base_str': str(xreplace_result.base_set),
        'subs_eq_xreplace': str(subs_result) == str(xreplace_result)
    }

def probe_03_conditionset_subs_simultaneous_unchanged():
    """PRESERVE: ConditionSet.subs({y: Rational(1,3)}, simultaneous=True) should remain unchanged and continue to work correctly."""
    from sympy import ConditionSet, ImageSet, Lambda, S, pi, asin, Rational
    from sympy.abc import x, y, n
    
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    conditionset_expr = ConditionSet(x, S.Contains(y, S.Interval(-1,1)), imageset_expr)
    
    # This should work and give the expected result: {2⋅π⋅n + asin(1/3) | n ∊ ℤ}
    result = conditionset_expr.subs({y: Rational(1,3)}, simultaneous=True)
    
    return {
        'result_type': type(result).__name__,
        'result_str': str(result),
        'is_imageset': 'ImageSet' in str(type(result)) or hasattr(result, 'lamda') or '2*pi*n + asin(1/3)' in str(result)
    }

def probe_04_conditionset_subs_dummy_targeted():
    """O01: ConditionSet.subs should preserve existing behavior when dummy symbol is explicitly targeted for substitution.
    Test substitution of dummy symbol itself (x -> z) as documented in docstring examples.
    """
    from sympy import ConditionSet, S, Eq
    from sympy.abc import x, y, z
    
    # From docstring: ConditionSet(x, x < 1, {x, z}).subs(x, y)
    condset = ConditionSet(x, Eq(x, y), S.FiniteSet(x, z))
    result = condset.subs(x, y)
    
    return {
        'original_dummy': str(condset.sym),
        'result_dummy': str(result.sym),
        'result_base_str': str(result.base_set),
        'result_condition_str': str(result.condition)
    }

def probe_05_imageset_subs_y_to_rational():
    """PRESERVE: ImageSet.subs should continue to work correctly for y -> Rational(1,3)"""
    from sympy import ImageSet, Lambda, S, pi, asin, Rational
    from sympy.abc import n, y
    
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    result = imageset_expr.subs(y, Rational(1,3))
    
    return {
        'result_str': str(result),
        'contains_asin_1_3': 'asin(1/3)' in str(result),
        'is_imageset': isinstance(result, type(imageset_expr))
    }

def probe_06_imageset_subs_y_to_z():
    """PRESERVE: ImageSet.subs should continue to work correctly for y -> z"""
    from sympy import ImageSet, Lambda, S, pi, asin
    from sympy.abc import n, y, z
    
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    result = imageset_expr.subs(y, z)
    
    return {
        'result_str': str(result),
        'contains_asin_z': 'asin(z)' in str(result),
        'is_imageset': isinstance(result, type(imageset_expr))
    }

def probe_07_conditionset_subs_true_condition():
    """O01 [A vs B vs C vs D]: Behavior when condition becomes S.true after substitution.
    The patches differ on what happens when cond is S.true: A removes the special case, B/D return base, C has conditional logic.
    """
    from sympy import ConditionSet, S, Eq
    from sympy.abc import x, y
    
    # Create ConditionSet where condition becomes trivially true after substitution
    # {x | x == y ∧ y ∈ Reals} then substitute y->5, so condition becomes x==5 which is not S.true
    # Better: use condition that simplifies to S.true, like Contains(y, S.Reals) when y is real
    # But simpler: use condition that is always true after substitution
    condset = ConditionSet(x, S.true, S.FiniteSet(1,2,3))
    # Now substitute something - but condition is already S.true
    result = condset.subs(x, 5)  # This should trigger the S.true branch
    
    return {
        'result_type': type(result).__name__,
        'result_str': str(result),
        'is_emptyset': str(result) == 'EmptySet',
        'is_finiteset': 'FiniteSet' in str(type(result)) or 'FiniteSet' in str(result)
    }

def probe_08_conditionset_subs_false_condition():
    """O01 [A vs B vs C vs D]: Behavior when condition becomes S.false after substitution.
    All patches should handle this similarly via the early return in __new__, but let's verify.
    """
    from sympy import ConditionSet, S, Eq
    from sympy.abc import x, y
    
    # Create ConditionSet with condition that will become false
    # {x | x > 10} with base_set = {1,2,3} -> should become EmptySet
    condset = ConditionSet(x, Eq(x, 100), S.FiniteSet(1,2,3))
    result = condset.subs(x, 5)  # This won't make condition false, but the construction does
    
    # Better: construct directly with false condition
    # The __new__ method handles S.false by returning EmptySet
    try:
        condset_false = ConditionSet(x, S.false, S.FiniteSet(1,2,3))
        return {'result_type': type(condset_false).__name__, 'result_str': str(condset_false)}
    except Exception as e:
        return {'error': str(e)}

def probe_09_conditionset_subs_nested_conditionset():
    """O01: Test substitution in nested ConditionSet where dummy symbol conflicts might occur."""
    from sympy import ConditionSet, S, Eq, Contains
    from sympy.abc import x, y, z
    
    # From docstring example: ConditionSet(x, x < y, ConditionSet(y, x + y < 2, S.Integers))
    inner = ConditionSet(y, x + y < 2, S.Integers)
    outer = ConditionSet(x, x < y, inner)
    
    # Substitute y -> 1, should affect condition and inner base_set but not outer dummy x
    result = outer.subs(y, 1)
    
    return {
        'outer_dummy': str(outer.sym),
        'result_dummy': str(result.sym),
        'result_condition': str(result.condition),
        'result_base_str': str(result.base_set)
    }

def probe_10_conditionset_subs_contains_in_condition():
    """O01 [A vs B vs C vs D]: Test substitution when condition contains Contains relation.
    The original issue shows Contains(y, Interval(-1,1)) becoming Contains(1/3, ...) which is correct,
    but patches differ on handling when condition becomes S.true.
    """
    from sympy import ConditionSet, S, Contains, Interval
    from sympy.abc import x, y
    
    # {x | y ∈ [-1,1]} with base_set = UniversalSet
    condset = ConditionSet(x, Contains(y, Interval(-1,1)), S.UniversalSet)
    result = condset.subs(y, S.Rational(1,3))
    
    return {
        'result_condition_str': str(result.condition),
        'result_base_str': str(result.base_set),
        'contains_rational': '1/3' in str(result.condition) and 'Contains' in str(result.condition)
    }

def probe_11_conditionset_subs_simultaneous_vs_normal():
    """O01: Verify simultaneous=True behaves differently from normal subs when dummy is involved."""
    from sympy import ConditionSet, S, Eq
    from sympy.abc import x, y
    
    condset = ConditionSet(x, Eq(x, y), S.FiniteSet(x, y))
    
    normal_result = condset.subs(y, 5)
    simultaneous_result = condset.subs({y: 5}, simultaneous=True)
    
    return {
        'normal_dummy': str(normal_result.sym),
        'simultaneous_dummy': str(simultaneous_result.sym),
        'normal_base': str(normal_result.base_set),
        'simultaneous_base': str(simultaneous_result.base_set),
        'normal_condition': str(normal_result.condition),
        'simultaneous_condition': str(simultaneous_result.condition)
    }

def probe_12_conditionset_subs_non_symbol_replacement():
    """O01: Test substitution with non-symbol (like integer) targeting dummy symbol.
    From docstring: ConditionSet(y, y < 1, {y, z}).subs(y, 1) should keep dummy y."""
    from sympy import ConditionSet, S, Eq
    from sympy.abc import y, z
    
    condset = ConditionSet(y, y < 1, S.FiniteSet(y, z))
    result = condset.subs(y, 1)
    
    return {
        'original_dummy': str(condset.sym),
        'result_dummy': str(result.sym),
        'result_base_str': str(result.base_set),
        'result_condition_str': str(result.condition)
    }

def probe_13_solveset_real_subs_consistency():
    """O01: Test the exact example from the issue: solveset_real(Abs(x) - y, x).subs(y, 1/3)"""
    from sympy import solveset_real, Abs, Rational, S
    from sympy.abc import x, y
    
    # This is the first example that works correctly
    result = solveset_real(Abs(x) - y, x).subs(y, Rational(1,3))
    
    return {
        'result_str': str(result),
        'result_type': type(result).__name__,
        'is_finiteset': 'FiniteSet' in str(type(result)) or 'FiniteSet' in str(result),
        'contains_neg_pos': '-1/3' in str(result) and '1/3' in str(result)
    }

def probe_14_conditionset_subs_complex_condition():
    """O01 [A vs B vs C vs D]: Test substitution in ConditionSet with complex condition that might simplify to S.true."""
    from sympy import ConditionSet, S, And, Eq, Contains, Interval
    from sympy.abc import x, y
    
    # {x | (y ∈ [-1,1]) & (x > 0)} with base_set = Reals
    condition = And(Contains(y, Interval(-1,1)), x > 0)
    condset = ConditionSet(x, condition, S.Reals)
    
    # Substitute y -> 0, which makes first part true, so condition becomes (True & x>0) => x>0
    result = condset.subs(y, 0)
    
    return {
        'result_condition_str': str(result.condition),
        'result_base_str': str(result.base_set),
        'simplified_condition': 'x > 0' in str(result.condition) or 'And' not in str(result.condition)
    }

def probe_15_conditionset_subs_dont_substitute_dummy_name():
    """O01: Critical test - verify dummy symbol name is never substituted when it's not the target.
    The bug was that subs(y, 1/3) was changing dummy 'x' to '1/3' in the output representation.
    """
    from sympy import ConditionSet, ImageSet, Lambda, S, pi, asin, Rational
    from sympy.abc import x, y, n
    
    imageset_expr = ImageSet(Lambda(n, 2*n*pi + asin(y)), S.Integers)
    conditionset_expr = ConditionSet(x, S.Contains(y, S.Interval(-1,1)), imageset_expr)
    
    result = conditionset_expr.subs(y, Rational(1,3))
    
    # The dummy symbol must remain 'x', not become '1/3' or 'y'
    # Also the condition should not contain 'x' being replaced by '1/3'
    return {
        'dummy_symbol': str(result.sym),
        'dummy_is_x': str(result.sym) == 'x',
        'condition_has_x': 'x' in str(result.condition),
        'condition_has_1_3': '1/3' in str(result.condition),
        'base_has_x': 'x' in str(result.base_set),
        'base_has_1_3': '1/3' in str(result.base_set)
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
