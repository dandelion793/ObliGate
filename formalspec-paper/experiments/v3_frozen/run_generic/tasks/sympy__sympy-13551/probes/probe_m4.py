from sympy import Product, simplify, symbols, S, Rational
from sympy.abc import n, k


def probe_01_n_plus_halfk_doit_result():
    """O01: _eval_product should return q-Pochhammer symbol representation instead of incorrect sum"""
    p = Product(n + 1 / 2**k, (k, 0, n-1)).doit()
    # Observe the structure - should not be a sum of two terms like 2**(n*(-n+1)/2) + n**n
    # Should contain q-Pochhammer or similar special function representation
    return str(p)


def probe_02_n_plus_halfk_subs_n2_value():
    """O02: Product(n + 1/2**k, [k, 0, n-1]).subs(n, 2) should be 15/2"""
    p = Product(n + 1 / 2**k, (k, 0, n-1))
    result = p.subs(n, 2)
    # This evaluates the product directly for n=2: (2+1)*(2+1/2) = 3*2.5 = 7.5 = 15/2
    return result


def probe_03_constant_product_preserved():
    """PRESERVE: Existing behavior for constant terms must be preserved"""
    # Product of constant 5 from k=1 to 3 should be 5^3 = 125
    p = Product(5, (k, 1, 3)).doit()
    return p


def probe_04_polynomial_product_preserved():
    """PRESERVE: Existing behavior for polynomial terms must be preserved"""
    # Product of k from k=1 to 4 should be 4! = 24
    p = Product(k, (k, 1, 4)).doit()
    return p


def probe_05_rising_factorial_preserved():
    """PRESERVE: Existing behavior for cases handled by current _eval_product logic"""
    # Product of (k+1) from k=0 to n-1 should be n!
    p = Product(k + 1, (k, 0, n-1)).doit()
    # Substitute n=3 to get concrete value: 3! = 6
    return p.subs(n, 3)


def probe_06_empty_product_preserved():
    """PRESERVE: Empty product behavior must be preserved"""
    # Product from k=n to n-1 is empty, should be 1
    p = Product(n + 1 / 2**k, (k, n, n-1)).doit()
    return p


def probe_07_general_c_plus_d_bk_case():
    """O05: Fix should handle general case c + d * b**k with symbolic limits"""
    a, b, c, d = symbols('a b c d')
    p = Product(c + d * b**k, (k, 0, n-1)).doit()
    return str(p)


def probe_08_general_c_plus_d_b_minus_k_case():
    """O05: Fix should handle general case c + d * b**(-k) with symbolic limits"""
    a, b, c, d = symbols('a b c d')
    p = Product(c + d * b**(-k), (k, 0, n-1)).doit()
    return str(p)


def probe_09_specific_n_plus_2_power_minus_k():
    """O01/O05: Specific case n + 2**(-k) should be handled correctly"""
    p = Product(n + 2**(-k), (k, 0, n-1)).doit()
    return str(p)


def probe_10_numeric_evaluation_consistency():
    """O02: Verify numeric evaluation consistency for n=2"""
    # Direct computation: (2 + 2**0) * (2 + 2**(-1)) = (2+1)*(2+0.5) = 3*2.5 = 7.5
    direct = (2 + 1) * (2 + Rational(1, 2))
    p = Product(n + 1 / 2**k, (k, 0, n-1))
    symbolic_result = p.subs(n, 2).doit()
    return {'direct': direct, 'symbolic': symbolic_result}


def probe_11_doit_interface_stability():
    """O04: doit() method interface and behavior must be maintained for all cases except problematic pattern"""
    # Test doit() on a simple case that should work unchanged
    p = Product(k**2, (k, 1, 3))
    result = p.doit()
    return result


def probe_12_add_term_handling():
    """O03: Existing behavior for Add terms must be preserved"""
    # Product of (k + 2) from k=1 to 3: (1+2)*(2+2)*(3+2) = 3*4*5 = 60
    p = Product(k + 2, (k, 1, 3)).doit()
    return p


def probe_13_mixed_terms_handling():
    """O03: Existing behavior for mixed term types must be preserved"""
    # Product of k * (k+1) from k=1 to 3: (1*2)*(2*3)*(3*4) = 2*6*12 = 144
    p = Product(k * (k + 1), (k, 1, 3)).doit()
    return p


def probe_14_negative_limit_handling():
    """O03: Existing behavior for negative limits must be preserved"""
    # Product from k=5 to 1 (reversed) should be 1/(product from k=2 to 4)
    # Product k from k=2 to 4 is 2*3*4 = 24, so result should be 1/24
    p = Product(k, (k, 5, 1)).doit()
    return p


def probe_15_q_pochhammer_presence():
    """O01: Result should contain q-Pochhammer symbol representation"""
    p = Product(n + 1 / 2**k, (k, 0, n-1)).doit()
    # Check if result contains expected q-Pochhammer pattern
    result_str = str(p)
    return {'has_q_pochhammer': 'qPochhammer' in result_str or 'QPochhammer' in result_str or 'pochhammer' in result_str.lower()}


def probe_16_simplify_after_doit():
    """O01: Simplified result should be meaningful, not the incorrect algebraic sum"""
    p = Product(n + 1 / 2**k, (k, 0, n-1)).doit()
    simplified = simplify(p)
    return str(simplified)


def probe_17_symbolic_n_substitution():
    """O02: Substitution of symbolic n should yield correct expression"""
    p = Product(n + 1 / 2**k, (k, 0, n-1))
    # The expression before substitution should be unevaluated or properly structured
    return str(p)


def probe_18_complex_base_case():
    """O05: Handle case with complex base like n + 3**(-k)"""
    p = Product(n + 3**(-k), (k, 0, n-1)).doit()
    return str(p)


def probe_19_fractional_coefficient_case():
    """O05: Handle case with fractional coefficient like n + Rational(1,3)**k"""
    from sympy import Rational
    p = Product(n + Rational(1, 3)**k, (k, 0, n-1)).doit()
    return str(p)


def probe_20_large_n_numeric_check():
    """O02: Verify numeric correctness for another value, n=3"""
    # For n=3: (3+1)*(3+0.5)*(3+0.25) = 4*3.5*3.25 = 45.5 = 91/2
    direct = 4 * Rational(7, 2) * Rational(13, 4)
    p = Product(n + 1 / 2**k, (k, 0, n-1))
    symbolic_result = p.subs(n, 3).doit()
    return {'direct': direct, 'symbolic': symbolic_result}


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
