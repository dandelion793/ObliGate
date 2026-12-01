def probe_01_transcendental_eq_as_set():
    """O01: Eq(n*cos(n) - 3*sin(n), 0).as_set() should return ConditionSet instead of raising NotImplementedError"""
    from sympy import Eq, cos, sin, S, n
    try:
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        # Return type name and basic structure info
        if hasattr(result, '__class__'):
            return {'type': result.__class__.__name__, 'base_set': str(result.base_set) if hasattr(result, 'base_set') else None}
        return str(result)
    except Exception as e:
        return {'error': type(e).__name__}

def probe_02_finite_solution_preserve():
    """PRESERVE: solveset(x**2 - 4, x) should still return FiniteSet for solvable equations"""
    from sympy import solveset, x, S
    result = solveset(x**2 - 4, x, S.Reals)
    return {'type': result.__class__.__name__, 'elements': sorted([float(e) for e in result]) if hasattr(result, '__iter__') else None}

def probe_03_empty_solution_preserve():
    """PRESERVE: solveset(x**2 + 1, x, S.Reals) should still return EmptySet for unsatisfiable equations"""
    from sympy import solveset, x, S
    result = solveset(x**2 + 1, x, S.Reals)
    return {'type': result.__class__.__name__}

def probe_04_real_inequality_preserve():
    """PRESERVE: solveset(x > 0, x, S.Reals) should still return ConditionSet for real inequalities"""
    from sympy import solveset, x, S
    result = solveset(x > 0, x, S.Reals)
    return {'type': result.__class__.__name__, 'condition_str': str(result.condition) if hasattr(result, 'condition') else None}

def probe_05_complex_inequality_not_implemented():
    """O03: solveset(x > 0, x, S.Complexes) should continue to raise NotImplementedError for complex inequalities"""
    from sympy import solveset, x, S
    try:
        result = solveset(x > 0, x, S.Complexes)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_06_unknown_relation_not_implemented():
    """O04: solveset with unknown relation (e.g., symbolic comparison) should raise NotImplementedError"""
    from sympy import solveset, x, Symbol
    a = Symbol('a')
    try:
        result = solveset(x - a, x, S.Reals)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_07_non_exact_domain_not_implemented():
    """O05: solveset with non-exact domain requiring rational conversion should raise NotImplementedError"""
    from sympy import solveset, x, S, Float
    try:
        # Using Float should trigger the rational conversion path
        result = solveset(x**2 - 2.5, x, S.Reals)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_08_as_set_equality_consistency():
    """O06: Eq(x**2 - 4, 0).as_set() should equal solveset(x**2 - 4, x, S.Reals)"""
    from sympy import Eq, solveset, x, S
    eq_result = Eq(x**2 - 4, 0).as_set()
    solve_result = solveset(x**2 - 4, x, S.Reals)
    return {
        'eq_type': eq_result.__class__.__name__,
        'solve_type': solve_result.__class__.__name__,
        'eq_equal_solve': str(eq_result) == str(solve_result)
    }

def probe_09_transcendental_eq_solveset_direct():
    """O01: solveset(n*cos(n) - 3*sin(n), n, S.Reals) should return ConditionSet instead of raising NotImplementedError"""
    from sympy import solveset, n, cos, sin, S
    try:
        result = solveset(n*cos(n) - 3*sin(n), n, S.Reals)
        return {'type': result.__class__.__name__, 'base_set': str(result.base_set) if hasattr(result, 'base_set') else None}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_inequality_as_set_fallback():
    """O01 [A vs B vs C vs D]: _eval_as_set for inequality should use appropriate fallback (ConditionSet vs solveset)"""
    from sympy import Lt, x, S
    # This exercises the patched _eval_as_set method on Relational
    try:
        # Create an inequality that solve_univariate_inequality cannot handle
        # Using a transcendental inequality that's known to fail
        from sympy import cos
        expr = Lt(x * cos(x), 1)
        result = expr._eval_as_set()
        return {'type': result.__class__.__name__, 'condition_str': str(result.condition) if hasattr(result, 'condition') else None}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_import_resolution_differences():
    """O01 [A vs C vs D]: Different import statements in patches affect available names"""
    from sympy import ConditionSet, S
    # Test that ConditionSet is available and works as expected
    try:
        from sympy.abc import x
        cs = ConditionSet(x, x > 0, S.Reals)
        return {'type': cs.__class__.__name__, 'base_set': str(cs.base_set)}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_12_solveset_vs_conditionset_fallback():
    """O01 [B vs others]: Patch B uses solveset() in fallback, others use ConditionSet() directly"""
    from sympy import Eq, n, cos, sin, S
    try:
        # This will test whether the fallback calls solveset (which might recurse) or creates ConditionSet directly
        # We'll check behavior by examining the result structure
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        return {'type': result.__class__.__name__, 'has_solveset_call': hasattr(result, 'condition') and 'solveset' in str(result.condition)}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_complex_domain_inequality_line939():
    """O03: Verify complex inequality behavior matches line 939-942 documentation"""
    from sympy import solveset, x, S, I
    try:
        # Complex inequality should fail
        result = solveset(x > 1, x, S.Complexes)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_14_unknown_relation_line1987():
    """O04: Verify unknown relation behavior matches line 1987-1988"""
    from sympy import solveset, x, Symbol
    y = Symbol('y', real=None)
    try:
        result = solveset(x - y, x, S.Reals)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_15_non_exact_line3415():
    """O05: Verify non-exact domain behavior matches line 3415"""
    from sympy import solveset, x, S, Float
    try:
        result = solveset(x**2 - Float(2.5), x, S.Reals)
        return {'type': result.__class__.__name__}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_16_conditionset_import_location():
    """O01 [A vs C]: Different import locations for ConditionSet (sympy.sets.conditionset vs sympy.sets)"""
    from sympy import ConditionSet, S
    from sympy.abc import x
    try:
        cs = ConditionSet(x, x > 0, S.Reals)
        return {'import_works': True, 'type': cs.__class__.__name__}
    except Exception as e:
        return {'import_works': False, 'error': type(e).__name__}

def probe_17_solveset_module_reference():
    """O01 [B]: Patch B imports solveset, which may cause recursion or different behavior"""
    from sympy import Eq, n, cos, sin, S
    try:
        # If B is applied, this might call solveset recursively
        # We'll detect by checking if result has nested structure
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        return {'type': result.__class__.__name__, 'nested_solveset': 'solveset' in str(result) if hasattr(result, '__str__') else False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_18_reals_import_resolution():
    """O01 [D]: Patch D imports S directly, others may not have S available"""
    from sympy import S, ConditionSet, x
    try:
        cs = ConditionSet(x, x > 0, S.Reals)
        return {'s_reals_available': True, 'base_set': str(cs.base_set)}
    except Exception as e:
        return {'s_reals_available': False, 'error': type(e).__name__}

def probe_19_inequality_fallback_consistency():
    """PRESERVE: Real inequality fallback should be consistent across patches"""
    from sympy import Lt, x, S
    try:
        # Simple inequality that should work in all cases
        result = Lt(x, 5)._eval_as_set()
        return {'type': result.__class__.__name__, 'interval': str(result) if hasattr(result, '__str__') else None}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_20_transcendental_inequality_fallback():
    """O01 [A vs B vs C vs D]: Different fallbacks for transcendental inequalities"""
    from sympy import Lt, x, cos, S
    try:
        # Transcendental inequality that solve_univariate_inequality cannot solve
        expr = Lt(x * cos(x), 0.5)
        result = expr._eval_as_set()
        return {'type': result.__class__.__name__, 'base_set_type': result.base_set.__class__.__name__ if hasattr(result, 'base_set') else None}
    except Exception as e:
        return {'error': type(e).__name__}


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
