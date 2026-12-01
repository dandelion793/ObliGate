def probe_01_q_pochhammer_symbol_form():
    """O01: Check that Product(n + 1/2**k, [k, 0, n-1]).doit() returns a q-Pochhammer symbol representation instead of incorrect sum expression"""
    from sympy import Product, simplify, S
    from sympy.abc import n, k
    p = Product(n + 1 / 2**k, (k, 0, n-1)).doit()
    # Observe the structure - should contain q_pochhammer or similar special function, not sum of powers
    return str(p)

def probe_02_n_equals_2_value():
    """O02: Check that Product(n + 1/2**k, [k, 0, n-1]).subs(n, 2) equals 15/2"""
    from sympy import Product, Rational
    from sympy.abc import n, k
    p = Product(n + 1 / 2**k, (k, 0, n-1))
    result = p.subs(n, 2).doit()
    return str(result)

def probe_03_constant_product_preserved():
    """PRESERVE: Check that constant product behavior is unchanged: Product(5, (k, 1, n)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(5, (k, 1, n)).doit()
    return str(p)

def probe_04_polynomial_product_preserved():
    """PRESERVE: Check that polynomial product behavior is unchanged: Product(k, (k, 1, n)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(k, (k, 1, n)).doit()
    return str(p)

def probe_05_rising_factorial_preserved():
    """PRESERVE: Check that rising factorial product behavior is unchanged: Product(k+1, (k, 0, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(k+1, (k, 0, n-1)).doit()
    return str(p)

def probe_06_empty_product_preserved():
    """PRESERVE: Check that empty product behavior is unchanged: Product(k, (k, n, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(k, (k, n, n-1)).doit()
    return str(p)

def probe_07_general_exponential_form():
    """O05: Check general case c + d * b**(-k): Product(3 + 2*(1/5)**k, (k, 0, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(3 + 2*(1/5)**k, (k, 0, n-1)).doit()
    return str(p)

def probe_08_general_exponential_positive_k():
    """O05: Check general case c + d * b**k: Product(2 + 3*2**k, (k, 0, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(2 + 3*2**k, (k, 0, n-1)).doit()
    return str(p)

def probe_09_symbolic_upper_limit_handling():
    """O01 [A vs B vs C vs D]: Check behavior with symbolic upper limit: Product(n + 1/2**k, (k, 0, m)).doit() where m is symbolic"""
    from sympy import Product, S
    from sympy.abc import n, k, m
    p = Product(n + 1/2**k, (k, 0, m)).doit()
    return str(p)

def probe_10_numeric_evaluation_consistency():
    """O02 [A vs B vs C vs D]: Check numeric evaluation consistency: Product(n + 1/2**k, (k, 0, n-1)).subs(n, 3).doit()"""
    from sympy import Product, S, Rational
    from sympy.abc import n, k
    p = Product(n + 1/2**k, (k, 0, n-1))
    result = p.subs(n, 3).doit()
    return str(result)

def probe_11_fractional_term_handling():
    """O05 [A vs C vs D]: Check fractional term: Product(1/2 + 1/3**k, (k, 0, n-1)).doit()"""
    from sympy import Product, S, Rational
    from sympy.abc import k, n
    p = Product(Rational(1,2) + Rational(1,3)**k, (k, 0, n-1)).doit()
    return str(p)

def probe_12_add_term_with_multiple_parts():
    """O03 [A vs B vs C vs D]: Check Add term with multiple parts: Product(k + 1/2**k, (k, 0, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(k + 1/2**k, (k, 0, n-1)).doit()
    return str(p)

def probe_13_doit_interface_preserved():
    """O04: Check doit() interface preservation: Product(2*k, (k, 1, n)).doit(deep=True)"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(2*k, (k, 1, n))
    result = p.doit(deep=True)
    return str(result)

def probe_14_doit_interface_preserved_shallow():
    """O04: Check doit() interface preservation with shallow: Product(2*k, (k, 1, n)).doit(deep=False)"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(2*k, (k, 1, n))
    result = p.doit(deep=False)
    return str(result)

def probe_15_complex_add_term():
    """O03 [A vs B vs C vs D]: Check complex Add term that should remain unevaluated: Product(k**2 + k + 1, (k, 1, n)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(k**2 + k + 1, (k, 1, n)).doit()
    return str(p)

def probe_16_negative_upper_limit():
    """O03 [A vs B vs C vs D]: Check negative upper limit handling: Product(n + 1/2**k, (k, 0, -1)).doit()"""
    from sympy import Product, S
    from sympy.abc import n, k
    p = Product(n + 1/2**k, (k, 0, -1)).doit()
    return str(p)

def probe_17_zero_upper_limit():
    """O03 [A vs B vs C vs D]: Check zero upper limit: Product(n + 1/2**k, (k, 0, 0)).doit()"""
    from sympy import Product, S
    from sympy.abc import n, k
    p = Product(n + 1/2**k, (k, 0, 0)).doit()
    return str(p)

def probe_18_mixed_terms():
    """O05 [C vs D]: Check mixed terms: Product(2 + 3*2**(-k) + k, (k, 0, n-1)).doit()"""
    from sympy import Product, S
    from sympy.abc import k, n
    p = Product(2 + 3*2**(-k) + k, (k, 0, n-1)).doit()
    return str(p)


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
