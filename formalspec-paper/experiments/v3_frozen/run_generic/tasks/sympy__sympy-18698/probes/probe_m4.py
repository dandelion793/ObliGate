import sympy
from sympy.abc import x
from sympy import Poly


def probe_01_grouped_multiplicity_same_degree():
    """O01: sqf_list groups factors with same multiplicity into single factor"""
    # Input: (x**2 + 1) * (x - 1)**2 * (x - 2)**3 * (x - 3)**3
    # Expected: should group (x-2)**3 * (x-3)**3 -> (x**2 - 5*x + 6, 3)
    from sympy.polys.polytools import sqf_list
    expr = (x**2 + 1) * (x - 1)**2 * (x - 2)**3 * (x - 3)**3
    result = sqf_list(expr)
    return result


def probe_02_distinct_multiplicities_unchanged():
    """O02: sqf_list preserves distinct multiplicity behavior for x**5 - 2*x**4 - 2*x**3 + 4*x**2 + x - 2"""
    from sympy.polys.polytools import sqf_list
    expr = x**5 - 2*x**4 - 2*x**3 + 4*x**2 + x - 2
    result = sqf_list(expr)
    return result


def probe_03_docstring_example_unchanged():
    """O03: sqf_list preserves docstring example: 2*x**5 + 16*x**4 + 50*x**3 + 76*x**2 + 56*x + 16"""
    from sympy.polys.polytools import sqf_list
    expr = 2*x**5 + 16*x**4 + 50*x**3 + 76*x**2 + 56*x + 16
    result = sqf_list(expr)
    return result


def probe_04_return_format_consistency():
    """O04: sqf_list returns tuple (coeff, factors) where factors is list of (factor, multiplicity)"""
    from sympy.polys.polytools import sqf_list
    expr = x**2 - 1
    result = sqf_list(expr)
    return (type(result), len(result), type(result[0]), type(result[1]), 
            [type(f) for f in result[1]] if result[1] else [])


def probe_05_same_multiplicity_sorting_determinism():
    """O05: sqf_list produces deterministic ordering for factors with same multiplicity"""
    from sympy.polys.polytools import sqf_list
    # Use expression with multiple linear factors at same multiplicity: (x-1)**2*(x-2)**2*(x-3)**2
    expr = (x-1)**2 * (x-2)**2 * (x-3)**2
    result = sqf_list(expr)
    # Return the string representations of factors to observe ordering
    factors_str = [(str(factor), mult) for factor, mult in result[1]]
    return factors_str


def probe_06_mixed_multiplicities_preserved():
    """PRESERVE: sqf_list handles mixed multiplicities correctly (1,2,3) without grouping across multiplicities"""
    from sympy.polys.polytools import sqf_list
    # (x-1)**1 * (x-2)**2 * (x-3)**3 - should NOT group across different multiplicities
    expr = (x-1) * (x-2)**2 * (x-3)**3
    result = sqf_list(expr)
    return result


def probe_07_constant_polynomial():
    """PRESERVE: sqf_list handles constant polynomial correctly"""
    from sympy.polys.polytools import sqf_list
    expr = 5
    result = sqf_list(expr)
    return result


def probe_08_linear_polynomial():
    """PRESERVE: sqf_list handles linear polynomial correctly"""
    from sympy.polys.polytools import sqf_list
    expr = x + 1
    result = sqf_list(expr)
    return result


def probe_09_quadratic_irreducible():
    """PRESERVE: sqf_list handles irreducible quadratic correctly"""
    from sympy.polys.polytools import sqf_list
    expr = x**2 + 1
    result = sqf_list(expr)
    return result


def probe_10_cubic_with_multiple_roots():
    """O01: sqf_list groups repeated linear factors in cubic: (x-1)**3"""
    from sympy.polys.polytools import sqf_list
    expr = (x-1)**3
    result = sqf_list(expr)
    return result


def probe_11_product_of_two_cubics_same_multiplicity():
    """O01: sqf_list groups two cubics with same multiplicity: (x-1)**3 * (x-2)**3"""
    from sympy.polys.polytools import sqf_list
    expr = (x-1)**3 * (x-2)**3
    result = sqf_list(expr)
    return result


def probe_12_quartic_with_two_double_factors():
    """O01: sqf_list groups two quadratics with same multiplicity: (x-1)**2 * (x-2)**2"""
    from sympy.polys.polytools import sqf_list
    expr = (x-1)**2 * (x-2)**2
    result = sqf_list(expr)
    return result


def probe_13_monic_polynomial_with_rational_coefficients():
    """PRESERVE: sqf_list handles monic polynomial with rational coefficients"""
    from sympy.polys.polytools import sqf_list
    expr = x**3 - 3*x**2 + 3*x - 1  # (x-1)**3
    result = sqf_list(expr)
    return result


def probe_14_non_monic_polynomial_with_integer_coefficients():
    """PRESERVE: sqf_list handles non-monic polynomial with integer coefficients"""
    from sympy.polys.polytools import sqf_list
    expr = 4*x**2 - 4*x + 1  # (2*x-1)**2
    result = sqf_list(expr)
    return result


def probe_15_polynomial_with_complex_roots():
    """PRESERVE: sqf_list handles polynomial with complex roots (over QQ)"""
    from sympy.polys.polytools import sqf_list
    expr = (x**2 + 1) * (x - 1)
    result = sqf_list(expr)
    return result


def probe_16_high_degree_polynomial_with_multiple_groupings():
    """O01: sqf_list groups multiple sets of same-multiplicity factors"""
    from sympy.polys.polytools import sqf_list
    # (x-1)**2 * (x-2)**2 * (x-3)**3 * (x-4)**3 * (x-5)**4 * (x-6)**4
    expr = (x-1)**2 * (x-2)**2 * (x-3)**3 * (x-4)**3 * (x-5)**4 * (x-6)**4
    result = sqf_list(expr)
    return result


def probe_17_empty_factorization_case():
    """PRESERVE: sqf_list handles zero polynomial (edge case)"""
    from sympy.polys.polytools import sqf_list
    expr = 0
    try:
        result = sqf_list(expr)
        return result
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_18_polynomial_with_symbolic_coefficient():
    """PRESERVE: sqf_list handles polynomial with symbolic coefficient"""
    from sympy import symbols
    from sympy.polys.polytools import sqf_list
    a = symbols('a')
    expr = a * (x-1)**2
    try:
        result = sqf_list(expr)
        return result
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_19_multivariate_polynomial():
    """PRESERVE: sqf_list handles multivariate polynomial (should work or raise expected error)"""
    from sympy.abc import y
    from sympy.polys.polytools import sqf_list
    expr = (x-1)**2 * (y-1)**2
    try:
        result = sqf_list(expr)
        return result
    except Exception as e:
        return f"Exception: {type(e).__name__}"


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
