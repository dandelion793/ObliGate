def probe_01_sinh_piecewise_real_subs():
    """PRESERVE: subs({1: 1.0}) on exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with real symbols should not raise PolynomialError"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_02_sinh_piecewise_nonreal_subs():
    """PRESERVE: subs({1: 1.0}) on same expression without real assumptions should succeed"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_03_cosh_piecewise_real_subs():
    """O03: subs({1: 1.0}) on exp(cosh(Piecewise((x, y > x), (y, True)) / z)) with real symbols should raise PolynomialError"""
    from sympy import symbols, exp, cosh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_04_tanh_piecewise_real_subs():
    """O04: subs({1: 1.0}) on exp(tanh(Piecewise((x, y > x), (y, True)) / z)) with real symbols should raise PolynomialError"""
    from sympy import symbols, exp, tanh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_05_sinh_piecewise_no_division():
    """O05: subs({1: 1.0}) on exp(sinh(Piecewise((x, y > x), (y, True)))) with real symbols should succeed (no division by z)"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True))))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_06_sinh_piecewise_no_exp():
    """O06: subs({1: 1.0}) on sinh(Piecewise((x, y > x), (y, True)) / z) with real symbols should succeed (no exp wrapper)"""
    from sympy import symbols, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sinh(Piecewise((x, y > x), (y, True)) / z)
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_07_sin_piecewise_real_subs():
    """O07: subs({1: 1.0}) on sin(Piecewise((x, y > x), (y, True)) / z) with real symbols should raise PolynomialError (like hyperbolic cases)"""
    from sympy import symbols, sin, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sin(Piecewise((x, y > x), (y, True)) / z)
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_08_log_piecewise_real_subs():
    """O08: subs({1: 1.0}) on log(Piecewise((x, y > x), (y, True)) / z) with real symbols should raise PolynomialError (like hyperbolic cases)"""
    from sympy import symbols, log, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = log(Piecewise((x, y > x), (y, True)) / z)
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_09_sinh_piecewise_z_not_real():
    """O09: subs({1: 1.0}) on exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with only x,y real (z not real) should succeed"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    z = symbols('z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_10_sinh_piecewise_x_only_real():
    """O10: subs({1: 1.0}) on exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with only x real should succeed"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x = symbols('x', real=True)
    y, z = symbols('y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_11_sinh_piecewise_y_only_real():
    """O11: subs({1: 1.0}) on exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with only y real should succeed"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    y = symbols('y', real=True)
    x, z = symbols('x z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_12_sinh_piecewise_cache_effect():
    """PRESERVE: Second subs call after first failure should succeed (cache effect)"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    # First call - may fail
    try:
        expr.subs({1: 1.0})
        first_success = True
    except Exception:
        first_success = False
    # Second call
    try:
        result = expr.subs({1: 1.0})
        second_type = type(result).__name__
    except Exception as e:
        second_type = type(e).__name__
    return (first_success, second_type)


def probe_13_sinh_piecewise_complex_subs():
    """PRESERVE: subs with complex replacement should behave consistently"""
    from sympy import symbols, exp, sinh, Piecewise, I
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0 + I})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_14_sinh_piecewise_empty_subs():
    """PRESERVE: subs with empty dict should return same expression type"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_15_sinh_piecewise_nested_subs():
    """O15: subs with nested dictionary containing Piecewise should be handled"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    # Try substituting a symbol that appears in the Piecewise
    try:
        result = expr.subs({x: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_16_sinh_piecewise_assumption_interaction():
    """O16: Verify behavior when assumptions are set differently on individual Piecewise args"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x = symbols('x', real=True)
    y = symbols('y', real=False)
    z = symbols('z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_17_sinh_piecewise_multiple_replacements():
    """O17: subs with multiple replacements including both numbers and symbols"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({1: 1.0, x: 2.0, y: 3.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_18_sinh_piecewise_symbolic_replacement():
    """O18: subs with symbolic replacement (not numeric) should succeed"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    a = symbols('a')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result = expr.subs({x: a})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_19_sinh_piecewise_deep_nesting():
    """O19: subs on deeply nested expression with multiple Piecewise layers"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    inner = Piecewise((x, y > x), (y, True))
    middle = Piecewise((inner, x > 0), (z, True))
    expr = exp(sinh(middle / z))
    try:
        result = expr.subs({1: 1.0})
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


def probe_20_sinh_piecewise_polynomial_error_message():
    """O20: When PolynomialError is raised, message contains 'Piecewise generators'"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    from sympy.polys.polyerrors import PolynomialError
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        expr.subs({1: 1.0})
        return "no_error"
    except PolynomialError as e:
        return "PolynomialError" in str(e) and "Piecewise generators" in str(e)
    except Exception as e:
        return f"other_error_{type(e).__name__}"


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
