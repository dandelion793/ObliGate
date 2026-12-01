def probe_01_real_symbols_with_subs():
    """O01: Check if subs({1: 1.0}) raises PolynomialError for exp(sinh(Piecewise((x, y > x), (y, True)) / z)) with real symbols x,y"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    from sympy.polys.polyerrors import PolynomialError
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except PolynomialError as e:
        if "Piecewise generators do not make sense" in str(e):
            return "polynomial_error"
        else:
            return f"other_polynomial_error: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_02_nonreal_symbols_with_subs():
    """PRESERVE: Check subs behavior with non-real symbols (should not raise PolynomialError)"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z')  # no real=True
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_no_exp_with_subs():
    """PRESERVE: Check subs behavior without exp wrapper (should not raise PolynomialError)"""
    from sympy import symbols, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = sinh(Piecewise((x, y > x), (y, True)) / z)
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_no_division_with_subs():
    """PRESERVE: Check subs behavior without division by z (should not raise PolynomialError)"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True))))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_cosh_instead_of_sinh():
    """O02: Check subs behavior with cosh instead of sinh (should raise PolynomialError in original bug)"""
    from sympy import symbols, exp, cosh, Piecewise, subs
    from sympy.core.cache import clear_cache
    from sympy.polys.polyerrors import PolynomialError
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(cosh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except PolynomialError as e:
        if "Piecewise generators do not make sense" in str(e):
            return "polynomial_error"
        else:
            return f"other_polynomial_error: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_06_tanh_instead_of_sinh():
    """O02: Check subs behavior with tanh instead of sinh (should raise PolynomialError in original bug)"""
    from sympy import symbols, exp, tanh, Piecewise, subs
    from sympy.core.cache import clear_cache
    from sympy.polys.polyerrors import PolynomialError
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(tanh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except PolynomialError as e:
        if "Piecewise generators do not make sense" in str(e):
            return "polynomial_error"
        else:
            return f"other_polynomial_error: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_07_sin_instead_of_sinh():
    """PRESERVE: Check subs behavior with sin instead of sinh (should not raise PolynomialError)"""
    from sympy import symbols, exp, sin, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sin(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_log_instead_of_exp():
    """PRESERVE: Check subs behavior with log instead of exp (should not raise PolynomialError)"""
    from sympy import symbols, log, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = log(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_cache_consistency():
    """O05: Check if behavior is consistent regardless of cache state"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    # First run with cache cleared
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    try:
        result1 = expr.subs({1: 1.0})
        first_works = True
    except Exception:
        first_works = False
    
    # Second run without clearing cache
    try:
        result2 = expr.subs({1: 1.0})
        second_works = True
    except Exception:
        second_works = False
    
    return (first_works, second_works)

def probe_10_z_not_real():
    """O04: Check subs behavior when only x,y are real but z is not"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y = symbols('x y', real=True)
    z = symbols('z')  # not real
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_11_complex_subs():
    """O03: Check that legitimate polynomial errors still occur (not suppressed)"""
    from sympy import symbols, Poly, subs
    from sympy.polys.polyerrors import PolynomialError
    
    x = symbols('x')
    # Create a case where PolynomialError should legitimately occur
    try:
        # This should trigger PolynomialError in some contexts
        p = Poly(x**2 + 1, x)
        # Try to do something that would cause PolynomialError
        # Using subs on a Poly object directly might not be right, so test basic poly error path
        from sympy.polys.polytools import gcd
        from sympy import S
        try:
            gcd(S.One, x)  # This might trigger PolynomialError in some versions
            return "no_poly_error"
        except PolynomialError:
            return "legitimate_poly_error"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_12_piecewise_only():
    """O02: Check subs behavior on Piecewise alone (should not raise PolynomialError)"""
    from sympy import symbols, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y = symbols('x y', real=True)
    expr = Piecewise((x, y > x), (y, True))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_exp_only():
    """PRESERVE: Check subs behavior on exp alone (should not raise PolynomialError)"""
    from sympy import symbols, exp, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x = symbols('x', real=True)
    expr = exp(x)
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_sinh_only():
    """PRESERVE: Check subs behavior on sinh alone (should not raise PolynomialError)"""
    from sympy import symbols, sinh, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x = symbols('x', real=True)
    expr = sinh(x)
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_nested_hyperbolic():
    """O02: Check subs behavior with nested hyperbolic functions"""
    from sympy import symbols, exp, sinh, cosh, Piecewise, subs
    from sympy.core.cache import clear_cache
    from sympy.polys.polyerrors import PolynomialError
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(cosh(Piecewise((x, y > x), (y, True)) / z)))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except PolynomialError as e:
        if "Piecewise generators do not make sense" in str(e):
            return "polynomial_error"
        else:
            return f"other_polynomial_error: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_16_multiple_subs():
    """O01: Check subs with multiple substitutions (not just {1: 1.0})"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0, 2: 2.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_symbol_subs():
    """O01: Check subs with symbol substitution (not just numeric)"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z, a = symbols('x y z a', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({a: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_empty_subs():
    """PRESERVE: Check subs with empty dictionary"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_complex_expression():
    """O02: Check subs on more complex expression with multiple operations"""
    from sympy import symbols, exp, sinh, Piecewise, Add, Mul, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z)) + x * y
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_z_real_too():
    """O04: Check subs when all symbols x,y,z are real"""
    from sympy import symbols, exp, sinh, Piecewise, subs
    from sympy.core.cache import clear_cache
    
    clear_cache()
    x, y, z = symbols('x y z', real=True)
    expr = exp(sinh(Piecewise((x, y > x), (y, True)) / z))
    
    try:
        result = expr.subs({1: 1.0})
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"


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
