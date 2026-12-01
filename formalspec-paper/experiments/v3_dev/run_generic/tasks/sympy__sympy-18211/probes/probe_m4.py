def probe_01_transcendental_eq_returns_conditionset():
    """O01: solveset returns ConditionSet instead of raising NotImplementedError for unsolvable transcendental equation n*cos(n) - 3*sin(n) = 0"""
    from sympy import symbols, cos, sin, Eq, S
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(eq, n, S.Reals)
    return type(result).__name__


def probe_02_transcendental_eq_conditionset_args():
    """O01: solveset returns ConditionSet with correct args for n*cos(n) - 3*sin(n) = 0"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(eq, n, S.Reals)
    if hasattr(result, '__class__') and result.__class__ == ConditionSet:
        return (str(result.sym), str(result.condition), str(result.base_set))
    return None


def probe_03_complex_inequality_notimplemented():
    """O03: solveset raises NotImplementedError for inequalities in complex domain (line 939-942)"""
    from sympy import symbols, S, Ne
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    # Complex inequality - should raise NotImplementedError per requirement
    try:
        solveset(Ne(x, 1), x, S.Complexes)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return type(e).__name__


def probe_04_unknown_relation_notimplemented():
    """O04: solveset raises NotImplementedError when relationship between value and 0 is unknown (line 1987-1988)"""
    from sympy import symbols, Function, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    f = Function('f')
    # Equation with unknown function - should raise NotImplementedError
    try:
        solveset(f(x), x, S.Reals)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return type(e).__name__


def probe_05_non_exact_domain_notimplemented():
    """O05: solveset raises NotImplementedError for equations not in exact domain requiring rational conversion (line 3415)"""
    from sympy import symbols, S, Eq
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    # Float coefficient equation - should raise NotImplementedError
    try:
        solveset(Eq(0.5*x + 1, 0), x, S.Reals)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return type(e).__name__


def probe_06_as_set_uses_solveset():
    """O06: Eq(...).as_set() returns same result as solveset(...) for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    solveset_result = solveset(eq, n, S.Reals)
    as_set_result = eq.as_set()
    return (type(solveset_result).__name__, type(as_set_result).__name__)


def probe_07_finite_set_preserved():
    """PRESERVE: solveset returns FiniteSet for solvable polynomial equation"""
    from sympy import symbols, Eq, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    eq = Eq(x**2 - 4, 0)
    result = solveset(eq, x, S.Reals)
    return type(result).__name__


def probe_08_empty_set_preserved():
    """PRESERVE: solveset returns EmptySet for unsatisfiable equation"""
    from sympy import symbols, Eq, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    eq = Eq(x**2 + 1, 0)
    result = solveset(eq, x, S.Reals)
    return type(result).__name__


def probe_09_real_inequality_conditionset():
    """PRESERVE: solveset returns ConditionSet for real inequality"""
    from sympy import symbols, S, Lt
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    ineq = Lt(x**2, 4)
    result = solveset(ineq, x, S.Reals)
    return type(result).__name__


def probe_10_linear_equation_finiteset():
    """PRESERVE: solveset returns FiniteSet for linear equation"""
    from sympy import symbols, Eq, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    eq = Eq(2*x - 4, 0)
    result = solveset(eq, x, S.Reals)
    return len(result) if hasattr(result, '__len__') else str(result)


def probe_11_trig_equation_finiteset():
    """PRESERVE: solveset returns FiniteSet for solvable trigonometric equation"""
    from sympy import symbols, sin, Eq, S, pi
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    eq = Eq(sin(x), 0)
    result = solveset(eq, x, Interval(0, 2*pi))
    return type(result).__name__


def probe_12_complex_domain_solution():
    """PRESERVE: solveset returns ImageSet for solvable complex equation"""
    from sympy import symbols, exp, Eq, S, I, pi
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    eq = Eq(exp(x), 1)
    result = solveset(eq, x, S.Complexes)
    return type(result).__name__


def probe_13_conditionset_sym_property():
    """O01: ConditionSet has correct sym property for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(eq, n, S.Reals)
    if isinstance(result, ConditionSet):
        return str(result.sym)
    return None


def probe_14_conditionset_condition_property():
    """O01: ConditionSet has correct condition property for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(eq, n, S.Reals)
    if isinstance(result, ConditionSet):
        return str(result.condition)
    return None


def probe_15_conditionset_base_set_property():
    """O01: ConditionSet has correct base_set property for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet, Reals
    from sympy.solvers.solveset import solveset
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = solveset(eq, n, S.Reals)
    if isinstance(result, ConditionSet):
        return str(result.base_set)
    return None


def probe_16_as_set_returns_conditionset():
    """O06: Eq(...).as_set() returns ConditionSet for transcendental equation"""
    from sympy import symbols, cos, sin, Eq, S
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = eq.as_set()
    return type(result).__name__


def probe_17_as_set_conditionset_args():
    """O06: Eq(...).as_set() returns ConditionSet with correct args"""
    from sympy import symbols, cos, sin, Eq, S, ConditionSet
    n = symbols('n')
    eq = Eq(n*cos(n) - 3*sin(n), 0)
    result = eq.as_set()
    if isinstance(result, ConditionSet):
        return (str(result.sym), str(result.condition), str(result.base_set))
    return None


def probe_18_solveset_complex_inequality_raises():
    """O03: solveset raises NotImplementedError for complex inequality with different form"""
    from sympy import symbols, S, Gt
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    try:
        solveset(Gt(x, 1), x, S.Complexes)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return type(e).__name__


def probe_19_solveset_symbolic_function_raises():
    """O04: solveset raises NotImplementedError for symbolic function equation"""
    from sympy import symbols, Function, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    f = Function('f')
    try:
        solveset(f(x) + 1, x, S.Reals)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return type(e).__name__


def probe_20_solveset_float_coefficient_raises():
    """O05: solveset raises NotImplementedError for float coefficient equation"""
    from sympy import symbols, Eq, S
    from sympy.solvers.solveset import solveset
    x = symbols('x')
    try:
        solveset(Eq(3.14*x - 2.71, 0), x, S.Reals)
        return "no_exception"
    except NotImplementedError:
        return "NotImplementedError"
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
