"""PROBES for the is_zero complex integer fix change request."""

def probe_01_complex_add_zero_issue():
    """O01: Check the problematic expression from the issue report.
    Returns the is_zero value for -2*I + (1 + I)**2"""
    from sympy import I, simplify
    e = -2*I + (1 + I)**2
    return e.is_zero

def probe_02_simplified_complex_zero():
    """O02: Check that simplified version returns True.
    Returns the is_zero value for simplify(-2*I + (1 + I)**2)"""
    from sympy import I, simplify
    e = -2*I + (1 + I)**2
    return simplify(e).is_zero

def probe_03_real_add_zero():
    """PRESERVE: Real addition that should remain unchanged.
    Returns is_zero for 1 + (-1)"""
    from sympy import Integer
    e = Integer(1) + Integer(-1)
    return e.is_zero

def probe_04_simple_imaginary_zero():
    """PRESERVE: Simple imaginary zero case that should remain unchanged.
    Returns is_zero for I + (-I)"""
    from sympy import I
    e = I + (-I)
    return e.is_zero

def probe_05_nonzero_real_add():
    """PRESERVE: Non-zero real addition that should remain unchanged.
    Returns is_zero for 1 + 2"""
    from sympy import Integer
    e = Integer(1) + Integer(2)
    return e.is_zero

def probe_06_complex_mixed_terms():
    """O04: Complex addition with mixed real and imaginary parts that cannot be determined.
    Returns is_zero for 1 + I"""
    from sympy import I
    e = 1 + I
    return e.is_zero

def probe_07_complex_add_with_zero_real_part():
    """O04: Complex addition where real part sums to zero but imaginary part is non-trivial.
    Returns is_zero for (1 + I) + (-1 + 2*I)"""
    from sympy import I
    e = (1 + I) + (-1 + 2*I)
    return e.is_zero

def probe_08_complex_add_with_zero_imaginary_part():
    """O04: Complex addition where imaginary part sums to zero but real part is non-trivial.
    Returns is_zero for (1 + I) + (2 - I)"""
    from sympy import I
    e = (1 + I) + (2 - I)
    return e.is_zero

def probe_09_complex_add_multiple_terms():
    """O01 [A vs C vs D]: Complex addition with multiple terms including zero components.
    Returns is_zero for I + (-I) + 0"""
    from sympy import I, Integer, S
    e = I + (-I) + Integer(0)
    return e.is_zero

def probe_10_complex_add_nested():
    """O01 [A vs C]: Nested complex addition that should not incorrectly return False.
    Returns is_zero for (1 + I)**2 + (-2*I)"""
    from sympy import I
    e = (1 + I)**2 + (-2*I)
    return e.is_zero

def probe_11_complex_add_simplify_equivalent():
    """O02 [A vs C]: Expression that simplifies to zero but requires simplification.
    Returns is_zero for (2*I) + (1 + I)**2 + (-2 - 2*I)"""
    from sympy import I, simplify
    e = (2*I) + (1 + I)**2 + (-2 - 2*I)
    return e.is_zero

def probe_12_complex_add_simplify_equivalent_result():
    """O02 [A vs C]: The simplified result of the above expression.
    Returns is_zero for simplify((2*I) + (1 + I)**2 + (-2 - 2*I))"""
    from sympy import I, simplify
    e = (2*I) + (1 + I)**2 + (-2 - 2*I)
    return simplify(e).is_zero

def probe_13_complex_add_pure_imaginary():
    """O03 [A vs C]: Pure imaginary addition that should be handled correctly.
    Returns is_zero for 3*I + (-3*I)"""
    from sympy import I
    e = 3*I + (-3*I)
    return e.is_zero

def probe_14_complex_add_mixed_real_imaginary():
    """O05 [A vs C]: Expression that is actually zero but current code returns False.
    Returns is_zero for (1 + 2*I) + (-1 - 2*I)"""
    from sympy import I
    e = (1 + 2*I) + (-1 - 2*I)
    return e.is_zero

def probe_15_complex_add_with_rational():
    """O03 [A vs D]: Complex addition involving rationals that should preserve correct behavior.
    Returns is_zero for Rational(1,2) + I + Rational(-1,2) + (-I)"""
    from sympy import I, Rational
    e = Rational(1,2) + I + Rational(-1,2) + (-I)
    return e.is_zero

def probe_16_complex_add_with_symbol():
    """O03 [A vs C]: Complex addition with symbol that should return None (cannot determine).
    Returns is_zero for x + I + (-x) + (-I) where x is symbolic"""
    from sympy import I, Symbol
    x = Symbol('x')
    e = x + I + (-x) + (-I)
    return e.is_zero

def probe_17_complex_add_zero_with_constant():
    """O01 [B vs C]: Complex addition with constant zero term.
    Returns is_zero for 0 + (-2*I) + (1 + I)**2"""
    from sympy import I, Integer, S
    e = Integer(0) + (-2*I) + (1 + I)**2
    return e.is_zero

def probe_18_complex_add_multiple_imaginary():
    """O04 [A vs D]: Multiple imaginary terms that need proper handling.
    Returns is_zero for I + 2*I + (-3*I)"""
    from sympy import I
    e = I + 2*I + (-3*I)
    return e.is_zero

def probe_19_complex_add_with_zero_component():
    """O03 [A vs C]: Complex addition with explicit zero component.
    Returns is_zero for (1 + I)**2 + (-2*I) + 0"""
    from sympy import I, Integer, S
    e = (1 + I)**2 + (-2*I) + Integer(0)
    return e.is_zero

def probe_20_complex_add_simplify_needed():
    """O05 [A vs C]: Expression that is zero but requires simplification to detect.
    Returns is_zero for (1 + I)**3 + (-2 - 2*I)"""
    from sympy import I, simplify
    e = (1 + I)**3 + (-2 - 2*I)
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
