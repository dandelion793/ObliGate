"""
Behaviour probes for the PolynomialError fix in subs() with hyperbolic
functions and Piecewise arguments.
"""


def probe_01_sinh_real_subs():
    """O01: exp(sinh(Piecewise((x, y>x), (y, True))/z)) with real x,y,
    subs({1:1.0}) should not raise PolynomialError"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_02_cosh_real_subs():
    """O02: exp(cosh(Piecewise((x, y>x), (y, True))/z)) with real x,y,
    subs({1:1.0}) should not raise PolynomialError"""
    from sympy import symbols, exp, cosh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_03_tanh_real_subs():
    """O03: exp(tanh(Piecewise((x, y>x), (y, True))/z)) with real x,y,
    subs({1:1.0}) should not raise PolynomialError"""
    from sympy import symbols, exp, tanh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_04_cache_consistency_sinh():
    """O04: subs on exp(sinh(Piecewise...)) result should be consistent
    regardless of cache state"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x1, y1, z1 = symbols('x y z', real=True)
    expr1 = exp(sinh(Piecewise((x1, y1 > x1), (y1, True)) / z1))
    result1 = expr1.subs({1: 1.0})
    x2, y2, z2 = symbols('x y z', real=True)
    expr2 = exp(sinh(Piecewise((x2, y2 > x2), (y2, True)) / z2))
    result2 = expr2.subs({1: 1.0})
    return (str(result1), str(result2), str(result1) == str(result2))


def probe_05_cache_consistency_cosh():
    """O04: subs on exp(cosh(Piecewise...)) result should be consistent
    regardless of cache state"""
    from sympy import symbols, exp, cosh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x1, y1, z1 = symbols('x y z', real=True)
    expr1 = exp(cosh(Piecewise((x1, y1 > x1), (y1, True)) / z1))
    result1 = expr1.subs({1: 1.0})
    x2, y2, z2 = symbols('x y z', real=True)
    expr2 = exp(cosh(Piecewise((x2, y2 > x2), (y2, True)) / z2))
    result2 = expr2.subs({1: 1.0})
    return (str(result1), str(result2), str(result1) == str(result2))


def probe_06_cache_consistency_tanh():
    """O04: subs on exp(tanh(Piecewise...)) result should be consistent
    regardless of cache state"""
    from sympy import symbols, exp, tanh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x1, y1, z1 = symbols('x y z', real=True)
    expr1 = exp(tanh(Piecewise((x1, y1 > x1), (y1, True)) / z1))
    result1 = expr1.subs({1: 1.0})
    x2, y2, z2 = symbols('x y z', real=True)
    expr2 = exp(tanh(Piecewise((x2, y2 > x2), (y2, True)) / z2))
    result2 = expr2.subs({1: 1.0})
    return (str(result1), str(result2), str(result1) == str(result2))


def probe_07_no_real_symbols():
    """O05: exp(sinh(Piecewise((x, y>x), (y, True))/z)) without real=True
    should continue to work without error"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_08_no_exp_sinh_real():
    """O06: sinh(Piecewise((x, y>x), (y, True))/z) with real x,y,
    subs({1:1.0}) should continue to work without error"""
    from sympy import symbols, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sinh(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return str(result)


def probe_09_no_div_by_z():
    """O07: exp(sinh(Piecewise((x, y>x), (y, True)))) with real x,y,
    subs({1:1.0}) should continue to work without error"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True))))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_10_preserve_sin_real_subs():
    """PRESERVE: exp(sin(Piecewise((x, y>x), (y, True))/z)) with real x,y,
    subs({1:1.0}) should work without error (trig, not hyperbolic)"""
    from sympy import symbols, exp, sin, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sin(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_11_preserve_cosh_no_exp():
    """PRESERVE: cosh(Piecewise((x, y>x), (y, True))/z) with real x,y,
    subs({1:1.0}) should work without error (no outer exp)"""
    from sympy import symbols, cosh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = cosh(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return str(result)


def probe_12_preserve_tanh_no_exp():
    """PRESERVE: tanh(Piecewise((x, y>x), (y, True))/z) with real x,y,
    subs({1:1.0}) should work without error (no outer exp)"""
    from sympy import symbols, tanh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = tanh(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return str(result)


def probe_13_preserve_sinh_no_real_no_exp():
    """PRESERVE: sinh(Piecewise((x, y>x), (y, True))/z) without real
    assumptions, subs({1:1.0}) should work without error"""
    from sympy import symbols, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y, z = symbols('x y z')
    expr = sinh(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return str(result)


def probe_14_preserve_simple_sinh():
    """PRESERVE: exp(sinh(x/z)) with real x, subs({1:1.0}) should work
    without error (no Piecewise)"""
    from sympy import symbols, exp, sinh
    from sympy.core.cache import clear_cache
    clear_cache()
    x, z = symbols('x z', real=True)
    expr = exp(sinh(x / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_15_only_x_real():
    """O01 edge: exp(sinh(Piecewise((x, y>x), (y, True))/z)) with only
    x real, y and z not real — tests partial real assumptions"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x = symbols('x', real=True)
    y, z = symbols('y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_16_z_real_xy_not():
    """O05 edge: exp(sinh(Piecewise((x, y>x), (y, True))/z)) with only
    z real, x and y not real — tests that z's realness alone doesn't trigger"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y')
    z = symbols('z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_17_xy_real_z_not():
    """O01 edge: exp(sinh(Piecewise((x, y>x), (y, True))/z)) with x,y
    real but z not real — matches the reported condition exactly"""
    from sympy import symbols, exp, sinh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    z = symbols('z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_18_cosh_no_div_z():
    """O07 edge: exp(cosh(Piecewise((x, y>x), (y, True)))) with real x,y,
    no division by z — tests cosh variant without the division trigger"""
    from sympy import symbols, exp, cosh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True))))
    result = expr.subs({1: 1.0})
    return str(result)


def probe_19_tanh_no_div_z():
    """O07 edge: exp(tanh(Piecewise((x, y>x), (y, True)))) with real x,y,
    no division by z — tests tanh variant without the division trigger"""
    from sympy import symbols, exp, tanh, Piecewise
    from sympy.core.cache import clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True))))
    result = expr.subs({1: 1.0})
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
