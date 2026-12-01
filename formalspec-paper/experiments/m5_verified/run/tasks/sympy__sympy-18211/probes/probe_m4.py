def probe_01_solveset_trig_equation():
    """O03: solveset should return ConditionSet instead of raising NotImplementedError for Eq(n*cos(n) - 3*sin(n), 0)"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(expr, n, S.Reals)
    # Return type name and whether it's a ConditionSet
    return {'type': type(result).__name__, 'is_conditionset': hasattr(result, 'condition') and hasattr(result, 'base_set')}


def probe_02_as_set_trig_equation():
    """O03: as_set() should return ConditionSet instead of raising NotImplementedError for Eq(n*cos(n) - 3*sin(n), 0)"""
    from sympy import Eq, cos, sin, S, symbols
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    n = symbols('n')
    # as_set is called on the equation object
    try:
        result = expr.as_set()
        return {'type': type(result).__name__, 'is_conditionset': type(result).__name__ == 'ConditionSet'}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_03_solveset_simple_linear():
    """PRESERVE: solveset should continue to work correctly for simple linear equations"""
    from sympy import Eq, S, symbols
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    expr = Eq(2*x + 1, 0)
    result = solveset(expr, x, S.Reals)
    return {'type': type(result).__name__, 'is_finiteset': type(result).__name__ == 'FiniteSet'}


def probe_04_solveset_quadratic():
    """PRESERVE: solveset should continue to work correctly for quadratic equations"""
    from sympy import Eq, S, symbols
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    expr = Eq(x**2 - 4, 0)
    result = solveset(expr, x, S.Reals)
    return {'type': type(result).__name__, 'size': len(result) if hasattr(result, '__len__') else None}


def probe_05_solveset_empty():
    """PRESERVE: solveset should handle unsolvable equations consistently"""
    from sympy import Eq, S, symbols, I
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    # Equation with no real solutions
    expr = Eq(x**2 + 1, 0)
    result = solveset(expr, x, S.Reals)
    return {'type': type(result).__name__, 'is_emptysset': type(result).__name__ == 'EmptySet'}


def probe_06_conditionset_creation():
    """PRESERVE: ConditionSet constructor should work as expected"""
    from sympy import Eq, S, symbols
    from sympy.sets.conditionset import ConditionSet
    n = symbols('n')
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    cs = ConditionSet(n, expr, S.Reals)
    return {'type': type(cs).__name__, 'sym_name': str(cs.sym), 'condition_str': str(cs.condition)}


def probe_07_solveset_complex_domain():
    """O03: solveset with complex domain should not raise NotImplementedError for trig equations"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    try:
        result = solveset(expr, n, S.Complexes)
        return {'type': type(result).__name__, 'is_conditionset': type(result).__name__ == 'ConditionSet'}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_08_solveset_symbolic_coefficient():
    """O03: solveset should handle symbolic coefficients in trig equations"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n, a = symbols('n a')
    expr = Eq(n*cos(n) - a*sin(n), 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_09_solveset_multiple_symbols():
    """O03: solveset with multiple symbols should behave consistently"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n, m = symbols('n m')
    expr = Eq(n*cos(m) - 3*sin(m), 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_10_solveset_assumed_symbol():
    """O03: solveset with assumed symbols should not crash"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n', real=True)
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_11_as_set_simple_equation():
    """PRESERVE: as_set should continue to work for simple equations"""
    from sympy import Eq, S, symbols
    x = symbols('x')
    expr = Eq(x - 1, 0)
    try:
        result = expr.as_set()
        return {'type': type(result).__name__, 'is_finiteset': type(result).__name__ == 'FiniteSet'}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_12_solveset_transcendental():
    """O03: solveset should handle other transcendental equations similarly"""
    from sympy import Eq, exp, S, symbols
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    expr = Eq(exp(x) - x, 0)
    try:
        result = solveset(expr, x, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_13_conditionset_base_set():
    """PRESERVE: ConditionSet base_set property should be accessible"""
    from sympy import Eq, S, symbols
    from sympy.sets.conditionset import ConditionSet
    x = symbols('x')
    expr = Eq(x**2 - 1, 0)
    cs = ConditionSet(x, expr, S.Reals)
    return {'base_set_type': type(cs.base_set).__name__, 'base_set_str': str(cs.base_set)}


def probe_14_solveset_no_solution():
    """O03: solveset should return ConditionSet even when no explicit solution exists"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    # More complex transcendental equation
    expr = Eq(n**2 * cos(n) - sin(n)**2, 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'type': type(result).__name__, 'has_condition': hasattr(result, 'condition')}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_15_as_set_with_domain():
    """O03: as_set with domain specification should not raise NotImplementedError"""
    from sympy import Eq, cos, sin, Interval, symbols
    n = symbols('n')
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    try:
        # Try calling as_set with domain - though as_set doesn't take domain arg, 
        # we test the behavior when domain is implied
        result = expr.as_set()
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_16_solveset_zero_rhs():
    """O03: solveset should handle equations with zero RHS consistently"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    expr = Eq(n*cos(n) - 3*sin(n), 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'rhs_zero': True, 'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


def probe_17_conditionset_condition_property():
    """PRESERVE: ConditionSet condition property should be accessible"""
    from sympy import Eq, S, symbols
    from sympy.sets.conditionset import ConditionSet
    x = symbols('x')
    expr = Eq(x**2 - 4, 0)
    cs = ConditionSet(x, expr, S.Reals)
    return {'condition_type': type(cs.condition).__name__, 'condition_str': str(cs.condition)}


def probe_18_solveset_nested_trig():
    """O03: solveset should handle nested trigonometric expressions"""
    from sympy import Eq, cos, sin, S, symbols
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    expr = Eq(cos(sin(n)) - 0.5, 0)
    try:
        result = solveset(expr, n, S.Reals)
        return {'type': type(result).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__}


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
