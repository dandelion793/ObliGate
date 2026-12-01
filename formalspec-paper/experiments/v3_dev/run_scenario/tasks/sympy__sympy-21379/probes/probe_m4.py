import tempfile
import os
from sympy import *
from sympy.core.cache import clear_cache


def probe_01_real_symbols_with_clear_cache():
    """O01: subs method should not raise PolynomialError when substituting {1: 1.0} into exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with real symbols x and y after cache clear"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_02_nonreal_symbols_with_clear_cache():
    """PRESERVE: subs should work fine with non-real symbols (original working case)"""
    clear_cache()
    x, y, z = symbols('x y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_03_real_symbols_without_clear_cache():
    """O05: behavior should be consistent regardless of cache state - should work without clearing cache"""
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_04_cosh_instead_of_sinh():
    """O02: error should only be fixed for the specific case; cosh should still fail with PolynomialError in the problematic scenario"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_05_tanh_instead_of_sinh():
    """O02: error should only be fixed for the specific case; tanh should still fail with PolynomialError in the problematic scenario"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_06_no_division_by_z():
    """O02: error goes away if removing division by z, so this should work fine"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True))))
    return expr.subs({1: 1.0})


def probe_07_no_exp_wrapper():
    """O02: error goes away if removing exp, so this should work fine"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sinh(Piecewise((x, y > x), (y, True)) / z)
    return expr.subs({1: 1.0})


def probe_08_sin_instead_of_sinh():
    """O02: sin should still work fine (as mentioned in issue that most unary functions work except the problematic ones)"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sin(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_09_log_instead_of_sinh():
    """O02: log should still work fine (as mentioned in issue that most unary functions work except the problematic ones)"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(log(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_10_z_not_real():
    """O04: fix should handle case where x and y are real but z is not real"""
    clear_cache()
    x, y, z = symbols('x y z', real=True), symbols('z')
    # Re-create symbols properly: x,y real, z not necessarily real
    x, y = symbols('x y', real=True)
    z = symbols('z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_11_only_x_real():
    """O04: fix should handle case where only x is real (y not real)"""
    clear_cache()
    x = symbols('x', real=True)
    y, z = symbols('y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_12_only_y_real():
    """O04: fix should handle case where only y is real (x not real)"""
    clear_cache()
    y = symbols('y', real=True)
    x, z = symbols('x z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0})


def probe_13_complex_substitution():
    """O03: legitimate polynomial-related errors should still occur - test with complex substitution that might trigger different error paths"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    # Try a substitution that might involve polynomial operations on Piecewise
    return expr.subs({x: I})


def probe_14_multiple_substitutions():
    """O01: subs should handle multiple substitutions without PolynomialError"""
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    return expr.subs({1: 1.0, 2: 2.0})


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
