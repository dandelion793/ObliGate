"""PROBES for is_zero fix on complex integer expressions in Add."""

def probe_01_complex_add_zero_uncertain():
    """O01: is_zero returns None for -2*I + (1 + I)**2 instead of False"""
    from sympy import I, simplify
    e = -2*I + (1 + I)**2
    return e.is_zero

def probe_02_simplified_complex_add_zero_true():
    """O02: simplify(e).is_zero returns True for the problematic expression"""
    from sympy import I, simplify
    e = -2*I + (1 + I)**2
    return simplify(e).is_zero

def probe_03_real_add_zero_true():
    """PRESERVE: is_zero correctly returns True for real zero expressions like 0 + 0"""
    from sympy import Integer, Add
    e = Add(Integer(0), Integer(0))
    return e.is_zero

def probe_04_real_add_nonzero_false():
    """PRESERVE: is_zero correctly returns False for real non-zero Add like 1 + 2"""
    from sympy import Integer, Add
    e = Add(Integer(1), Integer(2))
    return e.is_zero

def probe_05_simple_complex_zero_true():
    """PRESERVE: is_zero correctly returns True for simple complex zero like I - I"""
    from sympy import I, Add
    e = Add(I, -I)
    return e.is_zero

def probe_06_simple_complex_nonzero_false():
    """PRESERVE: is_zero correctly returns False for simple complex non-zero like I + 1"""
    from sympy import I, Integer, Add
    e = Add(I, Integer(1))
    return e.is_zero

def probe_07_complex_add_zero_with_rational():
    """O04: is_zero behavior for Add with complex and rational components: (1/2 + I/2)*2 - 1 - I"""
    from sympy import I, Rational, Add, Mul
    # This expands to 1 + I - 1 - I = 0 but may be ambiguous before simplification
    e = Add(Mul(Rational(1,2) + I*Rational(1,2), Integer(2)), Integer(-1), -I)
    return e.is_zero

def probe_08_complex_add_zero_with_symbol():
    """O05: is_zero never returns False for actually-zero expressions; test with symbol that cancels"""
    from sympy import I, Symbol, Add
    x = Symbol('x')
    # x - x + I - I is identically zero
    e = Add(x, -x, I, -I)
    return e.is_zero

def probe_09_complex_add_uncertain_mixed():
    """O01: is_zero returns None for mixed real/imaginary where cancellation isn't obvious: 1 + I + (-1) + (-I)"""
    from sympy import I, Integer, Add
    e = Add(Integer(1), I, Integer(-1), -I)
    return e.is_zero

def probe_10_complex_add_definite_nonzero():
    """O05: is_zero correctly returns False for definitely non-zero complex Add: 1 + I"""
    from sympy import I, Integer, Add
    e = Add(Integer(1), I)
    return e.is_zero

def probe_11_complex_add_zero_nested():
    """O04: is_zero behavior for nested Add: Add(Add(-2*I, (1 + I)**2))"""
    from sympy import I, Add
    inner = Add(-2*I, (1 + I)**2)
    e = Add(inner)
    return e.is_zero

def probe_12_complex_add_zero_with_power():
    """O01: is_zero returns None for Add containing powers that simplify to zero: I**2 + 1"""
    from sympy import I, Integer, Add
    e = Add(I**2, Integer(1))  # i^2 + 1 = -1 + 1 = 0
    return e.is_zero

def probe_13_complex_add_zero_with_mul():
    """O04: is_zero behavior for Add containing Mul that simplifies to zero: I*(1 - I) + (-1 - I)"""
    from sympy import I, Integer, Add, Mul
    # I*(1 - I) = I - I^2 = I + 1, then + (-1 - I) = 0
    e = Add(Mul(I, Add(Integer(1), -I)), Add(Integer(-1), -I))
    return e.is_zero

def probe_14_complex_add_zero_simplify_dependent():
    """O02: is_zero after simplify must be True for expressions that simplify to zero"""
    from sympy import I, simplify, Add
    e = Add(-2*I, (1 + I)**2)
    simplified = simplify(e)
    return simplified.is_zero

def probe_15_complex_add_zero_multiple_terms():
    """O01: is_zero returns None for multi-term complex Add that sums to zero: 1 + I + (-1) + (-I) + 0"""
    from sympy import I, Integer, Add, S
    e = Add(Integer(1), I, Integer(-1), -I, S.Zero)
    return e.is_zero

def probe_16_complex_add_zero_with_float():
    """PRESERVE: is_zero behavior with floats in complex context (should not regress)"""
    from sympy import I, Float, Add
    # 0.0 + 0.0*I is zero
    e = Add(Float(0.0), Mul(Float(0.0), I))
    return e.is_zero

def probe_17_complex_add_definite_zero():
    """O05: is_zero correctly returns True for obviously zero complex Add: 0 + 0*I"""
    from sympy import I, Integer, Add, S
    e = Add(S.Zero, Mul(S.Zero, I))
    return e.is_zero

def probe_18_complex_add_uncertain_large():
    """O01: is_zero returns None for complex Add with many terms that cancel only after simplification"""
    from sympy import I, Integer, Add
    # (1+I)^2 - 2*I - 1 = (1+2I-1) - 2I - 1 = 2I - 2I -1 = -1? Wait no: (1+I)^2 = 1 + 2I + I^2 = 1 + 2I -1 = 2I, so 2I - 2I = 0
    e = Add((1 + I)**2, Integer(-2)*I, Integer(0))
    return e.is_zero

def probe_19_complex_add_zero_with_rational_im():
    """O04: is_zero behavior for Add with rational imaginary parts: I/2 + I/2 + (-I)"""
    from sympy import I, Rational, Add
    e = Add(Mul(Rational(1,2), I), Mul(Rational(1,2), I), -I)
    return e.is_zero

def probe_20_complex_add_zero_symbolic_coeff():
    """O05: is_zero never returns False for symbolically zero Add: a - a + b - b"""
    from sympy import Symbol, Add
    a, b = Symbol('a'), Symbol('b')
    e = Add(a, -a, b, -b)
    return e.is_zero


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
