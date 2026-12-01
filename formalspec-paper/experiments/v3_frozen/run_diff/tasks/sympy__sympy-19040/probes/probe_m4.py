def probe_01_multivariate_extension_I():
    """O01: factor(x*y - x - y + 1, extension=[I]) should return (x - 1)*(y - 1)"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    z = x*y - x - y + 1
    result = factor(z, extension=[I])
    # Return string representation to observe structure
    return str(result)

def probe_02_multivariate_no_extension():
    """O02: factor(x*y - x - y + 1) should return (x - 1)*(y - 1)"""
    from sympy import symbols, factor
    x, y = symbols('x y')
    z = x*y - x - y + 1
    result = factor(z)
    return str(result)

def probe_03_univariate_complex_extension():
    """O03: factor(x**2 + 1, extension=[I]) should return (x - I)*(x + I)"""
    from sympy import symbols, factor, I
    x = symbols('x')
    result = factor(x**2 + 1, extension=[I])
    return str(result)

def probe_04_univariate_sqrt_extension():
    """O04: factor(x**2 - 2, extension=sqrt(2)) should return (x - sqrt(2))*(x + sqrt(2))"""
    from sympy import symbols, factor, sqrt
    x = symbols('x')
    result = factor(x**2 - 2, extension=sqrt(2))
    return str(result)

def probe_05_modulus_extension():
    """O05: factor(x**2 + 1, modulus=2) should return (x + 1)**2"""
    from sympy import symbols, factor
    x = symbols('x')
    result = factor(x**2 + 1, modulus=2)
    return str(result)

def probe_06_preserve_no_extension_behavior():
    """PRESERVE: factor with no extension parameter should preserve existing behavior for various inputs"""
    from sympy import symbols, factor
    x, y = symbols('x y')
    # Test several common cases that should remain unchanged
    cases = [
        x**2 - 1,
        x**3 - 8,
        x**2 + 2*x + 1,
        x*y + x + y + 1
    ]
    results = []
    for expr in cases:
        try:
            result = factor(expr)
            results.append(str(result))
        except Exception as e:
            results.append(f"ERROR: {type(e).__name__}")
    return results

def probe_07_multivariate_extension_empty_list():
    """O01 [A vs B vs C]: factor with extension=[] on multivariate polynomial"""
    from sympy import symbols, factor
    x, y = symbols('x y')
    z = x*y - x - y + 1
    try:
        result = factor(z, extension=[])
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_multivariate_extension_I_with_order_yx():
    """O01 [B vs C]: factor with extension=[I] but different generator order"""
    from sympy import symbols, factor, I, Poly
    x, y = symbols('x y')
    z = x*y - x - y + 1
    # Force different variable ordering by creating Poly first
    try:
        poly = Poly(z, y, x, extension=[I])
        result = poly.factor_list()
        # Extract factors as expressions
        factors = []
        for f, k in result[1]:
            factors.extend([str(f.as_expr())] * k)
        return factors
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_univariate_extension_I_high_degree():
    """O03 [A vs C]: factor(x**4 + 1, extension=[I]) - higher degree test"""
    from sympy import symbols, factor, I
    x = symbols('x')
    result = factor(x**4 + 1, extension=[I])
    return str(result)

def probe_10_multivariate_extension_I_with_constant():
    """O01 [A vs B]: factor with extension=[I] on polynomial with constant term only"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    # Constant polynomial
    result = factor(5, extension=[I])
    return str(result)

def probe_11_multivariate_extension_I_mixed_terms():
    """O01 [B vs C]: factor with extension=[I] on polynomial with mixed degrees"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    z = (x-1)*(y-1)*(x+1)
    result = factor(z.expand(), extension=[I])
    return str(result)

def probe_12_preserve_modulus_behavior():
    """PRESERVE: factor with modulus should work the same with/without extension parameter"""
    from sympy import symbols, factor
    x = symbols('x')
    # Test modulus behavior is preserved
    try:
        result1 = factor(x**2 + 1, modulus=3)
        result2 = factor(x**2 + 1, modulus=5)
        return [str(result1), str(result2)]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_multivariate_extension_I_zero_polynomial():
    """O01 [A vs B vs C]: factor(0, extension=[I]) edge case"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    try:
        result = factor(0, extension=[I])
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_univariate_extension_complex_number():
    """O03 [A vs C]: factor(x**2 + 4, extension=[2*I])"""
    from sympy import symbols, factor, I
    x = symbols('x')
    result = factor(x**2 + 4, extension=[2*I])
    return str(result)

def probe_15_multivariate_extension_I_linear_factors():
    """O01 [B vs C]: factor with extension=[I] on linear multivariate polynomial"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    z = x + y - 2
    result = factor(z, extension=[I])
    return str(result)

def probe_16_preserve_extension_none_behavior():
    """PRESERVE: factor with extension=None should behave like no extension"""
    from sympy import symbols, factor
    x, y = symbols('x y')
    z = x*y - x - y + 1
    try:
        result1 = factor(z)
        result2 = factor(z, extension=None)
        return [str(result1), str(result2)]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_multivariate_extension_I_nested():
    """O01 [A vs B]: factor with extension=[I] on nested multivariate"""
    from sympy import symbols, factor, I
    x, y, z = symbols('x y z')
    expr = (x-1)*(y-1)*(z-1)
    result = factor(expr.expand(), extension=[I])
    return str(result)

def probe_18_univariate_extension_I_irreducible():
    """O03 [A vs C]: factor(x**2 + x + 1, extension=[I]) - irreducible over Q but reducible over C"""
    from sympy import symbols, factor, I
    x = symbols('x')
    result = factor(x**2 + x + 1, extension=[I])
    return str(result)

def probe_19_multivariate_extension_I_symmetric():
    """O01 [B vs C]: factor with extension=[I] on symmetric polynomial"""
    from sympy import symbols, factor, I
    x, y = symbols('x y')
    z = x**2 + y**2 - 2*x*y
    result = factor(z.expand(), extension=[I])
    return str(result)

def probe_20_preserve_multiple_extensions():
    """PRESERVE: factor with multiple extensions should work consistently"""
    from sympy import symbols, factor, I, sqrt
    x = symbols('x')
    try:
        result1 = factor(x**4 - 4, extension=[I, sqrt(2)])
        result2 = factor(x**4 - 4, extension=[sqrt(2), I])
        return [str(result1), str(result2)]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
