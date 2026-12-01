def probe_b1g0_01_transcendental_eq_as_set():
    """O01: Eq(n*cos(n) - 3*sin(n), 0).as_set() should return ConditionSet instead of raising NotImplementedError"""
    from sympy import Eq, cos, sin, S, n
    from sympy.abc import n
    try:
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        # Return type name and key attributes if ConditionSet
        if hasattr(result, '__class__') and result.__class__.__name__ == 'ConditionSet':
            return {
                'type': 'ConditionSet',
                'sym': str(result.sym),
                'condition_str': str(result.condition),
                'base_set_str': str(result.base_set)
            }
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_b1g0_02_finite_set_preserve():
    """PRESERVE: solveset(x**2 - 4, x) should still return FiniteSet for solvable equations"""
    from sympy import solveset, S, x
    result = solveset(x**2 - 4, x, S.Reals)
    if hasattr(result, '__class__') and result.__class__.__name__ == 'FiniteSet':
        return {'type': 'FiniteSet', 'elements': [str(e) for e in result]}
    return {'type': type(result).__name__}


def probe_b1g0_03_empty_set_preserve():
    """PRESERVE: solveset(x**2 + 1, x, S.Reals) should still return EmptySet for unsatisfiable equations"""
    from sympy import solveset, S, x
    result = solveset(x**2 + 1, x, S.Reals)
    if hasattr(result, '__class__') and result.__class__.__name__ == 'EmptySet':
        return {'type': 'EmptySet'}
    return {'type': type(result).__name__}


def probe_b1g0_04_inequality_real_domain():
    """O02: solve_univariate_inequality(x > 0, x) should still return ConditionSet for inequalities in real domain"""
    from sympy import solve_univariate_inequality, x, S
    result = solve_univariate_inequality(x > 0, x, relational=False)
    if hasattr(result, '__class__') and result.__class__.__name__ == 'ConditionSet':
        return {'type': 'ConditionSet', 'base_set_str': str(result.base_set)}
    return {'type': type(result).__name__}


def probe_b1g0_05_complex_inequality_not_implemented():
    """O03: solveset(x > 0, x, S.Complexes) should continue to raise NotImplementedError (line 939-942)"""
    from sympy import solveset, x, S
    try:
        result = solveset(x > 0, x, S.Complexes)
        return {'result_type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_06_unknown_relation_not_implemented():
    """O04: solveset(f(x) > 0, x) where f is unknown should continue to raise NotImplementedError (line 1987-1988)"""
    from sympy import solveset, x, S, Function
    f = Function('f')
    try:
        result = solveset(f(x) > 0, x, S.Reals)
        return {'result_type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_07_non_exact_domain_not_implemented():
    """O05: solveset(0.5*x - 1, x) should continue to raise NotImplementedError for non-exact domain (line 3415)"""
    from sympy import solveset, x, S
    try:
        result = solveset(0.5*x - 1, x, S.Reals)
        return {'result_type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_08_as_set_vs_solveset_consistency():
    """O06: Eq(n*cos(n) - 3*sin(n), 0).as_set() should equal solveset(Eq(...), n, S.Reals)"""
    from sympy import Eq, cos, sin, S, n, solveset
    from sympy.abc import n
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    try:
        as_set_result = eq.as_set()
        solveset_result = solveset(eq, n, S.Reals)
        # Compare types and string representations
        return {
            'as_set_type': type(as_set_result).__name__,
            'solveset_type': type(solveset_result).__name__,
            'types_match': type(as_set_result).__name__ == type(solveset_result).__name__,
            'as_set_str': str(as_set_result),
            'solveset_str': str(solveset_result)
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_09_conditionset_import_location():
    """O01 [A vs C]: Different import locations for ConditionSet may affect availability"""
    from sympy import ConditionSet, S, n
    from sympy.abc import n
    # Test basic ConditionSet creation to verify import works
    try:
        cs = ConditionSet(n, n > 0, S.Reals)
        return {'type': 'ConditionSet', 'created': True}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g0_10_solveset_transcendental_direct():
    """O01: solveset(n*cos(n) - 3*sin(n), n, S.Reals) should return ConditionSet instead of raising NotImplementedError"""
    from sympy import solveset, cos, sin, S, n
    from sympy.abc import n
    try:
        result = solveset(n*cos(n) - 3*sin(n), n, S.Reals)
        if hasattr(result, '__class__') and result.__class__.__name__ == 'ConditionSet':
            return {
                'type': 'ConditionSet',
                'sym': str(result.sym),
                'condition_str': str(result.condition),
                'base_set_str': str(result.base_set)
            }
        else:
            return {'type': type(result).__name__}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_b1g0_11_inequality_fallback_behavior():
    """O02 [B vs D]: Different fallback behaviors for inequality solving failure - solveset vs ConditionSet direct"""
    from sympy import solve_univariate_inequality, x, S, Eq
    # Force a case that would trigger the except block
    # Using a complex expression that solve_univariate_inequality likely can't handle
    try:
        # This expression is unlikely to be solved by solve_univariate_inequality
        expr = x * cos(x) - 3 * sin(x) > 0
        result = solve_univariate_inequality(expr, x, relational=False)
        return {'direct_result': type(result).__name__}
    except NotImplementedError:
        # The patches differ in what they return here
        try:
            from sympy.solvers.solveset import solveset
            fallback1 = solveset(expr, x, S.Reals)
            return {'fallback_solveset': type(fallback1).__name__}
        except Exception as e1:
            try:
                from sympy.sets import ConditionSet
                fallback2 = ConditionSet(x, expr, S.Reals)
                return {'fallback_conditionset': type(fallback2).__name__}
            except Exception as e2:
                return {'both_fail': [type(e1).__name__, type(e2).__name__]}
    except Exception as e:
        return {'other_error': type(e).__name__}


def probe_b1g0_12_import_resolution():
    """O01 [A vs B vs C vs D]: Different import statements may cause NameError or different behavior"""
    # Test which imports are available in each patch context
    # We'll try to access the imported names that differ between patches
    imports = []
    
    # Check ConditionSet import location A uses: from sympy.sets import ConditionSet
    try:
        from sympy.sets import ConditionSet
        imports.append('sets_ConditionSet')
    except ImportError:
        pass
    
    # Check ConditionSet import location C uses: from sympy.sets.conditionset import ConditionSet
    try:
        from sympy.sets.conditionset import ConditionSet
        imports.append('conditionset_ConditionSet')
    except ImportError:
        pass
    
    # Check solveset import B uses: from sympy.solvers.solveset import solveset
    try:
        from sympy.solvers.solveset import solveset
        imports.append('solveset_import')
    except ImportError:
        pass
    
    # Check S import D uses: from sympy.sets import ConditionSet, S
    try:
        from sympy.sets import S
        imports.append('sets_S')
    except ImportError:
        pass
    
    return {'available_imports': imports}


def probe_b1g0_13_complex_inequality_fallback():
    """O03 [B vs others]: If solveset is used as fallback for complex inequality, behavior differs"""
    from sympy import x, S, Eq
    try:
        # This should raise NotImplementedError per O03
        from sympy.solvers.solveset import solveset
        result = solveset(x > 0, x, S.Complexes)
        return {'solveset_returns': type(result).__name__}
    except Exception as e:
        return {'solveset_error': type(e).__name__}


def probe_b1g0_14_transcendental_with_solveset_call():
    """O01 [B vs D]: When solveset is called directly in patch B vs direct ConditionSet in D"""
    from sympy import n, cos, sin, S
    from sympy.abc import n
    # Create the transcendental expression
    expr = n*cos(n) - 3*sin(n)
    try:
        # This is what patch B would do in the fallback
        from sympy.solvers.solveset import solveset
        result = solveset(expr, n, S.Reals)
        return {'solveset_result_type': type(result).__name__}
    except Exception as e:
        return {'solveset_error': type(e).__name__}


def probe_b1g0_15_inequality_fallback_consistency():
    """O02 [A vs C vs D]: All should return ConditionSet for inequality fallback, but with different imports"""
    from sympy import x, S
    try:
        # Try to trigger the fallback path with a hard inequality
        # Using an expression that solve_univariate_inequality likely can't handle
        from sympy.core.relational import Lt
        expr = Lt(x * cos(x), sin(x))
        # We can't call _eval_as_set directly, so we test the imports work
        from sympy.sets import ConditionSet
        cs = ConditionSet(x, expr, S.Reals)
        return {'conditionset_created': True, 'type': type(cs).__name__}
    except Exception as e:
        return {'error': type(e).__name__}




def probe_b1g1_01_transcendental_eq_as_set():
    """O01: Eq(n*cos(n) - 3*sin(n), 0).as_set() should return ConditionSet instead of raising NotImplementedError"""
    from sympy import Eq, cos, sin, S, n
    from sympy.abc import n
    try:
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        if hasattr(result, '__class__') and 'ConditionSet' in str(result.__class__):
            return {'type': 'ConditionSet', 'symbol': str(result.sym), 'condition': str(result.condition)}
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_02_finite_solution_preserve():
    """PRESERVE: solveset(x-1, x) should still return FiniteSet(1)"""
    from sympy import solveset, S, x
    try:
        result = solveset(x-1, x, S.Complexes)
        return {'type': type(result).__name__, 'elements': [str(e) for e in result] if hasattr(result, '__iter__') else []}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_03_empty_solution_preserve():
    """PRESERVE: solveset(x**2 + 1, x, S.Reals) should still return EmptySet"""
    from sympy import solveset, S, x
    try:
        result = solveset(x**2 + 1, x, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_04_inequality_real_domain_preserve():
    """PRESERVE: solveset(x > 0, x, S.Reals) should still return Interval(0, oo, True, False)"""
    from sympy import solveset, S, x, oo
    try:
        result = solveset(x > 0, x, S.Reals)
        return {'type': type(result).__name__, 'args': [str(a) for a in result.args]}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_05_complex_inequality_not_implemented():
    """O03: solveset(x > 0, x, S.Complexes) should continue to raise NotImplementedError"""
    from sympy import solveset, S, x
    try:
        result = solveset(x > 0, x, S.Complexes)
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_06_unknown_relation_not_implemented():
    """O04: solveset(f(x) > 0, x) where f is unknown should continue to raise NotImplementedError"""
    from sympy import solveset, S, x, Function
    f = Function('f')
    try:
        result = solveset(f(x) > 0, x, S.Reals)
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_07_non_exact_domain_not_implemented():
    """O05: solveset(0.5*x - 1, x) should continue to raise NotImplementedError"""
    from sympy import solveset, S, x
    try:
        result = solveset(0.5*x - 1, x, S.Reals)
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_08_as_set_equality_consistency():
    """O06: Eq(x-1, 0).as_set() should equal solveset(x-1, x, S.Reals)"""
    from sympy import Eq, solveset, S, x
    try:
        eq_result = Eq(x-1, 0).as_set()
        solve_result = solveset(x-1, x, S.Reals)
        return {
            'eq_type': type(eq_result).__name__,
            'solve_type': type(solve_result).__name__,
            'equal': str(eq_result) == str(solve_result)
        }
    except Exception as e:
        return type(e).__name__


def probe_b1g1_09_transcendental_solveset_direct():
    """O01: solveset(n*cos(n) - 3*sin(n), n, S.Reals) should return ConditionSet instead of raising NotImplementedError"""
    from sympy import solveset, S, cos, sin, n
    from sympy.abc import n
    try:
        result = solveset(n*cos(n) - 3*sin(n), n, S.Reals)
        if hasattr(result, '__class__') and 'ConditionSet' in str(result.__class__):
            return {'type': 'ConditionSet', 'symbol': str(result.sym)}
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_10_conditionset_import_path():
    """O01 [A vs C vs D]: Different patches import ConditionSet from different locations - check which import works"""
    # This probe tests the actual behavior by trying to access ConditionSet through different paths
    # Since we can't know which patch is applied, we test the public interface that should work regardless
    from sympy.sets import ConditionSet
    from sympy import S, n, cos, sin, Eq
    try:
        # Create a simple ConditionSet to verify it's available
        cs = ConditionSet(n, Eq(n*cos(n) - 3*sin(n), 0), S.Reals)
        return {'type': 'ConditionSet', 'available': True}
    except Exception as e:
        return {'type': 'ConditionSet', 'available': False, 'error': type(e).__name__}


def probe_b1g1_11_solveset_vs_as_set_transcendental():
    """O06 [B vs others]: Patch B uses solveset() in _eval_as_set, which may cause recursion or different behavior"""
    from sympy import Eq, cos, sin, n, S
    from sympy.abc import n
    try:
        # This exercises the as_set path that would use solveset in Patch B
        # If Patch B is applied, this should work without recursion
        result = Eq(n*cos(n) - 3*sin(n), 0).as_set()
        return {'type': type(result).__name__, 'is_conditionset': 'ConditionSet' in str(type(result))}
    except RecursionError:
        return 'RecursionError'
    except Exception as e:
        return type(e).__name__


def probe_b1g1_12_inequality_fallback_behavior():
    """O02 [A vs C vs D]: Different patches use different ConditionSet imports - test inequality fallback"""
    from sympy import S, x
    try:
        # This will trigger the _eval_as_set fallback for inequalities
        # The different import statements in patches A, C, D may affect availability
        from sympy.core.relational import Eq, Ne, Lt
        # Use a simple inequality that might fail in some configurations
        rel = Lt(x**2 + 1, 0)  # Always false, but may trigger different code paths
        try:
            result = rel.as_set()
            return {'type': type(result).__name__}
        except NotImplementedError:
            # If as_set fails, try direct solveset call
            from sympy.solvers.solveset import solveset
            result = solveset(rel, x, S.Reals)
            return {'type': type(result).__name__}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_13_complex_domain_inequality_consistency():
    """O03 [all patches]: All patches should preserve NotImplementedError for complex inequalities"""
    from sympy import solveset, S, x
    try:
        # Test the exact case mentioned in O03 (inequalities in complex domain)
        result = solveset(x > 1, x, S.Complexes)
        return {'type': type(result).__name__}
    except NotImplementedError:
        return 'NotImplementedError'
    except Exception as e:
        return type(e).__name__


def probe_b1g1_14_symbolic_function_inequality():
    """O04 [all patches]: Test unknown relation case with symbolic function"""
    from sympy import solveset, S, x, Function
    f = Function('f')
    try:
        # This should trigger the "relationship between value and 0 is unknown" case
        result = solveset(f(x), x, S.Reals)
        return {'type': type(result).__name__}
    except NotImplementedError:
        return 'NotImplementedError'
    except Exception as e:
        return type(e).__name__


def probe_b1g1_15_float_coefficient_equation():
    """O05 [all patches]: Test non-exact domain case with float coefficients"""
    from sympy import solveset, S, x
    try:
        # This should trigger the "equations not in exact domain" case
        result = solveset(0.1*x - 0.3, x, S.Reals)
        return {'type': type(result).__name__}
    except NotImplementedError:
        return 'NotImplementedError'
    except Exception as e:
        return type(e).__name__


def probe_b1g1_16_conditionset_attributes():
    """O01 [A vs C vs D]: Check ConditionSet attributes are accessible regardless of import path"""
    from sympy.sets import ConditionSet
    from sympy import S, x, Eq
    try:
        cs = ConditionSet(x, Eq(x, 0), S.Reals)
        return {
            'has_sym': hasattr(cs, 'sym'),
            'has_condition': hasattr(cs, 'condition'),
            'has_base_set': hasattr(cs, 'base_set'),
            'sym_type': type(cs.sym).__name__
        }
    except Exception as e:
        return {'error': type(e).__name__}


def probe_b1g1_17_as_set_with_simple_eq():
    """PRESERVE: Eq(x, 2).as_set() should still work and return FiniteSet"""
    from sympy import Eq, solveset, S, x
    try:
        result = Eq(x, 2).as_set()
        return {'type': type(result).__name__, 'elements': list(result) if hasattr(result, '__iter__') else []}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_18_transcendental_with_different_symbol():
    """O01 [all patches]: Test with different symbol to ensure general applicability"""
    from sympy import solveset, S, cos, sin, y
    from sympy.abc import y
    try:
        result = solveset(y*cos(y) - 2*sin(y), y, S.Reals)
        return {'type': type(result).__name__, 'is_conditionset': 'ConditionSet' in str(type(result))}
    except Exception as e:
        return type(e).__name__


def probe_b1g1_19_nested_conditionset():
    """O02: Verify ConditionSet can be nested properly in returned structures"""
    from sympy import solveset, S, x, cos, sin
    try:
        # This should create a ConditionSet
        result = solveset(x*cos(x) - sin(x), x, S.Reals)
        if hasattr(result, '__class__') and 'ConditionSet' in str(result.__class__):
            return {
                'type': 'ConditionSet',
                'symbol_in_condition': str(result.sym) in str(result.condition),
                'base_set_is_reals': str(result.base_set) == 'Reals'
            }
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_b1g1_20_inequality_with_conditionset_fallback():
    """O02 [A vs C vs D]: Test inequality fallback produces proper ConditionSet"""
    from sympy import S, x, Lt
    try:
        # Create an inequality that likely fails solve_univariate_inequality
        # but should fall back to ConditionSet
        rel = Lt(x**3 - x - 1, 0)
        result = rel.as_set()
        return {'type': type(result).__name__, 'is_conditionset': 'ConditionSet' in str(type(result))}
    except Exception as e:
        return type(e).__name__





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
