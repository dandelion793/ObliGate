"""PROBES for the factor extension=True bug fix.

Each probe observes behavior without asserting. They are designed to be run
on unchanged code and all patches to distinguish behavioral differences.
"""

def probe_01_extension_i_multivariate():
    """O01: factor(x*y - x - y + 1, extension=[I]) should return (x - 1)*(y - 1)"""
    from sympy import factor, I, symbols
    x, y = symbols('x y')
    z = x*y - x - y + 1
    result = factor(z, extension=[I])
    # Return string representation to avoid object identity issues
    return str(result)


def probe_02_no_extension_multivariate():
    """O02: factor(x*y - x - y + 1) should return (x - 1)*(y - 1)"""
    from sympy import factor, symbols
    x, y = symbols('x y')
    z = x*y - x - y + 1
    result = factor(z)
    return str(result)


def probe_03_extension_i_univariate():
    """O03: factor(x**2 + 1, extension=[I]) should return (x - I)*(x + I)"""
    from sympy import factor, I, symbols
    x = symbols('x')
    expr = x**2 + 1
    result = factor(expr, extension=[I])
    return str(result)


def probe_04_extension_sqrt2():
    """O04: factor(x**2 - 2, extension=sqrt(2)) should return (x - sqrt(2))*(x + sqrt(2))"""
    from sympy import factor, sqrt, symbols
    x = symbols('x')
    expr = x**2 - 2
    result = factor(expr, extension=sqrt(2))
    return str(result)


def probe_05_modulus_2():
    """O05: factor(x**2 + 1, modulus=2) should return (x + 1)**2"""
    from sympy import factor, symbols
    x = symbols('x')
    expr = x**2 + 1
    result = factor(expr, modulus=2)
    return str(result)


def probe_06_no_extension_univariate():
    """PRESERVE: factor(x**2 + 1) should preserve existing behavior (no factorization over Q)"""
    from sympy import factor, symbols
    x = symbols('x')
    expr = x**2 + 1
    result = factor(expr)
    return str(result)


def probe_07_no_extension_constant():
    """PRESERVE: factor(5) should preserve existing behavior (returns 5)"""
    from sympy import factor
    result = factor(5)
    return str(result)


def probe_08_no_extension_linear():
    """PRESERVE: factor(2*x + 4) should preserve existing behavior (returns 2*(x + 2))"""
    from sympy import factor, symbols
    x = symbols('x')
    expr = 2*x + 4
    result = factor(expr)
    return str(result)


def probe_09_extension_i_complex_coeff():
    """O01: factor with extension=[I] on complex coefficient polynomial"""
    from sympy import factor, I, symbols
    x = symbols('x')
    expr = (x - I)*(x + 2*I)  # x**2 + I*x + 2
    expanded = expr.expand()
    result = factor(expanded, extension=[I])
    return str(result)


def probe_10_extension_i_higher_degree():
    """O01: factor with extension=[I] on quartic that factors completely"""
    from sympy import factor, I, symbols
    x = symbols('x')
    # (x-1)(x+1)(x-I)(x+I) = (x**2-1)(x**2+1) = x**4 - 1
    expr = x**4 - 1
    result = factor(expr, extension=[I])
    return str(result)


def probe_11_extension_i_mixed_vars():
    """O01: factor with extension=[I] on polynomial with mixed variables and constants"""
    from sympy import factor, I, symbols
    x, y = symbols('x y')
    # (x-1)*(y-I) = x*y - I*x - y + I
    z = x*y - I*x - y + I
    result = factor(z, extension=[I])
    return str(result)


def probe_12_extension_i_real_part_only():
    """O01: factor with extension=[I] on polynomial that has real coefficients but needs complex extension"""
    from sympy import factor, I, symbols
    x = symbols('x')
    # x**2 + 4 = (x - 2*I)*(x + 2*I)
    expr = x**2 + 4
    result = factor(expr, extension=[I])
    return str(result)


def probe_13_extension_empty_list():
    """PRESERVE: factor with extension=[] should behave like no extension"""
    from sympy import factor, symbols
    x = symbols('x')
    expr = x**2 + 1
    result = factor(expr, extension=[])
    return str(result)


def probe_14_extension_i_trivial():
    """O01: factor with extension=[I] on linear polynomial (should be unchanged)"""
    from sympy import factor, I, symbols
    x = symbols('x')
    expr = x - 5
    result = factor(expr, extension=[I])
    return str(result)


def probe_15_extension_i_constant_term():
    """O01: factor with extension=[I] on constant polynomial"""
    from sympy import factor, I
    result = factor(7, extension=[I])
    return str(result)


def probe_16_extension_i_nested():
    """O01: factor with extension=[I] on nested expression"""
    from sympy import factor, I, symbols, expand
    x, y = symbols('x y')
    # (x-1)*(y-1)*(x-I) expanded
    expr = expand((x-1)*(y-1)*(x-I))
    result = factor(expr, extension=[I])
    return str(result)


def probe_17_extension_i_mixed_real_complex():
    """O01: factor with extension=[I] on polynomial with both real and imaginary coefficients"""
    from sympy import factor, I, symbols
    x = symbols('x')
    # (x - 1 - I)*(x - 1 + I) = (x-1)**2 + 1 = x**2 - 2*x + 2
    expr = x**2 - 2*x + 2
    result = factor(expr, extension=[I])
    return str(result)


def probe_18_no_extension_multivariate_higher():
    """PRESERVE: factor on multivariate polynomial without extension should preserve behavior"""
    from sympy import factor, symbols
    x, y = symbols('x y')
    # (x-1)**2*(y+2) = x**2*y + 2*x**2 - 2*x*y - 4*x + y + 2
    expr = x**2*y + 2*x**2 - 2*x*y - 4*x + y + 2
    result = factor(expr)
    return str(result)


def probe_19_extension_i_zero_polynomial():
    """PRESERVE: factor(0, extension=[I]) should preserve existing behavior (returns 0)"""
    from sympy import factor
    result = factor(0, extension=[I])
    return str(result)


def probe_20_extension_i_negative_coeff():
    """O01: factor with extension=[I] on polynomial with negative coefficients"""
    from sympy import factor, I, symbols
    x = symbols('x')
    # x**2 + 2*x + 2 = (x + 1 - I)*(x + 1 + I)
    expr = x**2 + 2*x + 2
    result = factor(expr, extension=[I])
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
