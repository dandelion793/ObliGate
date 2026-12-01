import tempfile
import os
from sympy import Eq, cos, sin, S, symbols
from sympy.solvers.solveset import solveset
from sympy.sets.conditionset import ConditionSet


def probe_01_transcendental_equation():
    """O01: solveset should return ConditionSet instead of raising NotImplementedError for unsolvable transcendental equations like n*cos(n) - 3*sin(n) = 0"""
    n = symbols('n')
    expr = n*cos(n) - 3*sin(n)
    eq = Eq(expr, 0)
    return solveset(eq, n, domain=S.Reals)


def probe_02_as_set_method():
    """O06: Eq(...).as_set() should return ConditionSet instead of raising NotImplementedError for the same transcendental equation"""
    n = symbols('n')
    expr = n*cos(n) - 3*sin(n)
    eq = Eq(expr, 0)
    return eq.as_set()


def probe_03_finite_solution():
    """PRESERVE: solveset should preserve existing behavior for solvable equations (returning FiniteSet)"""
    x = symbols('x')
    eq = Eq(x**2 - 4, 0)
    return solveset(eq, x, domain=S.Reals)


def probe_04_empty_solution():
    """PRESERVE: solveset should preserve existing behavior for unsatisfiable equations (returning EmptySet)"""
    x = symbols('x')
    eq = Eq(x**2 + 1, 0)
    return solveset(eq, x, domain=S.Reals)


def probe_05_real_inequality():
    """PRESERVE: solveset should preserve existing behavior for real inequalities (returning ConditionSet)"""
    x = symbols('x')
    ineq = x > 0
    return solveset(ineq, x, domain=S.Reals)


def probe_06_complex_inequality_not_implemented():
    """O03: solveset should continue to raise NotImplementedError for inequalities in complex domain"""
    x = symbols('x')
    ineq = x > 0
    return solveset(ineq, x, domain=S.Complexes)


def probe_07_unknown_relation_not_implemented():
    """O04: solveset should continue to raise NotImplementedError when relationship between value and 0 is unknown"""
    # This tests the case where we have an expression whose sign is unknown
    # Following the pattern from line 1987-1988, we use a symbolic constant
    x, a = symbols('x a')
    eq = Eq(x - a, 0)
    # The original code raises NotImplementedError when 'a' is not known to be real/finite
    # We test with a generic symbol that has no assumptions
    return solveset(eq, x, domain=S.Reals)


def probe_08_non_exact_domain_not_implemented():
    """O05: solveset should continue to raise NotImplementedError for equations not in exact domain requiring rational conversion"""
    # Test with a floating point number that would require rational conversion
    x = symbols('x')
    # Using a float like 0.5 would trigger the rational conversion path
    eq = Eq(x - 0.5, 0)
    return solveset(eq, x, domain=S.Reals)


def probe_09_conditionset_constructor():
    """PRESERVE: ConditionSet constructor should work as expected for the intended result"""
    n = symbols('n')
    expr = n*cos(n) - 3*sin(n)
    eq = Eq(expr, 0)
    return ConditionSet(n, eq, S.Reals)


def probe_10_solveset_vs_as_set_consistency():
    """O06: Eq(...).as_set() should return the same result as solveset(...) for the transcendental equation"""
    n = symbols('n')
    expr = n*cos(n) - 3*sin(n)
    eq = Eq(expr, 0)
    solveset_result = solveset(eq, n, domain=S.Reals)
    as_set_result = eq.as_set()
    return (solveset_result, as_set_result)


def probe_11_trig_identity_solved():
    """PRESERVE: solveset should handle simple trigonometric equations that are solvable"""
    x = symbols('x')
    eq = Eq(sin(x), 0)
    return solveset(eq, x, domain=S.Reals)


def probe_12_complex_equation_solved():
    """PRESERVE: solveset should handle simple complex equations"""
    x = symbols('x')
    eq = Eq(x - 1, 0)
    return solveset(eq, x, domain=S.Complexes)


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
