def probe_01_real_symbols_with_exp_sinh_piecewise():
    """O01: subs should not raise PolynomialError for exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with real symbols"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    # This should not raise PolynomialError
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_02_nonreal_symbols_with_exp_sinh_piecewise():
    """PRESERVE: subs should preserve existing behavior for non-real symbols"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_03_exp_sinh_piecewise_without_division():
    """PRESERVE: subs should preserve existing behavior when division by z is removed"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True))))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_04_exp_cosh_piecewise_with_real_symbols():
    """O02: subs should preserve existing behavior for cosh (which also triggers the error)"""
    from sympy import symbols, exp, cosh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_05_exp_tanh_piecewise_with_real_symbols():
    """O02: subs should preserve existing behavior for tanh (which also triggers the error)"""
    from sympy import symbols, exp, tanh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_06_sin_piecewise_with_real_symbols():
    """PRESERVE: subs should preserve existing behavior for sin (which doesn't trigger the error)"""
    from sympy import symbols, sin, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sin(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_07_log_piecewise_with_real_symbols():
    """PRESERVE: subs should preserve existing behavior for log (which doesn't trigger the error)"""
    from sympy import symbols, log, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = log(Piecewise((x, y > x), (y, True)) / z)
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_08_cache_consistency_real_symbols():
    """O05: behavior should be consistent regardless of cache state"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    # First run with cache cleared
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    first_result = expr.subs({1: 1.0})
    
    # Second run without clearing cache
    second_result = expr.subs({1: 1.0})
    
    return (type(first_result).__name__, type(second_result).__name__)


def probe_09_z_not_real_but_x_y_real():
    """O04: fix should handle case where x and y are real but z is not real"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    z = symbols('z')
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_10_polynomial_error_still_raised_for_legitimate_cases():
    """O03: legitimate PolynomialError cases should still be raised"""
    from sympy import symbols, Poly, clear_cache
    clear_cache()
    x = symbols('x')
    # This should still raise PolynomialError for legitimate polynomial-related issues
    try:
        Poly(x, x, domain='ZZ')
        # If no error, check if we can trigger a legitimate one
        from sympy import Piecewise
        y = symbols('y')
        pw = Piecewise((x, y > 0), (x**2, True))
        # Try to create a case that legitimately causes PolynomialError
        # We'll use a known pattern that should trigger it in unchanged code
        from sympy.polys.polyerrors import PolynomialError
        # Since we can't easily trigger it without the specific bug context,
        # we'll test that PolynomialError exists and can be imported
        return "PolynomialError_exists"
    except Exception as e:
        return type(e).__name__


def probe_11_exp_sinh_piecewise_with_complex_symbols():
    """PRESERVE: subs should preserve behavior for complex symbols"""
    from sympy import symbols, exp, sinh, Piecewise, I, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', complex=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_12_empty_substitution_dict():
    """Edge case: empty substitution dict should work"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({})
    return type(result).__name__


def probe_13_multiple_substitutions():
    """Edge case: multiple substitutions should work"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({1: 1.0, 2: 2.0})
    return type(result).__name__


def probe_14_piecewise_only_no_exp():
    """O02: subs should preserve behavior for Piecewise without exp wrapper"""
    from sympy import symbols, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = Piecewise((x, y > x), (y, True)) / z
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_15_sinh_only_no_exp_no_division():
    """O02: subs should preserve behavior for sinh without exp and without division"""
    from sympy import symbols, sinh, Piecewise, clear_cache
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = sinh(Piecewise((x, y > x), (y, True)))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_16_polynomial_error_importable():
    """Check that PolynomialError is available for detection"""
    from sympy.polys.polyerrors import PolynomialError
    return PolynomialError.__name__


def probe_17_subs_on_simple_expression():
    """PRESERVE: basic subs functionality should remain intact"""
    from sympy import symbols, clear_cache
    clear_cache()
    x = symbols('x')
    expr = x**2 + 2*x + 1
    result = expr.subs({x: 2})
    return int(result)


def probe_18_piecewise_with_different_conditions():
    """Edge case: different Piecewise conditions"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, x > 0), (y, True)) / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_19_nested_piecewise():
    """Edge case: nested Piecewise"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    inner = Piecewise((x, y > x), (y, True))
    outer = Piecewise((inner, x > 0), (z, True))
    expr = exp(sinh(outer / z))
    result = expr.subs({1: 1.0})
    return type(result).__name__


def probe_20_subs_with_symbol_replacement():
    """Edge case: substituting symbols instead of numbers"""
    from sympy import symbols, exp, sinh, Piecewise, clear_cache
    clear_cache()
    x, y, z, a = symbols('x y z a', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    result = expr.subs({x: a})
    return type(result).__name__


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
