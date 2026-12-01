"""PROBES for sqf_list consistency change request."""

def probe_01_multiplicity_grouping():
    """O01: sqf_list should group (x-2)**3 * (x-3)**3 into single factor with multiplicity 3.
    Tests the main example from the change request.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x**2 + 1) * (x - 1)**2 * (x - 2)**3 * (x - 3)**3
    result = sqf_list(expr)
    return result

def probe_02_distinct_multiplicities():
    """O02: sqf_list should preserve existing behavior for distinct multiplicities.
    Tests the second example from the change request.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = x**5 - 2*x**4 - 2*x**3 + 4*x**2 + x - 2
    result = sqf_list(expr)
    return result

def probe_03_docstring_example():
    """O03: sqf_list should preserve docstring example behavior.
    Tests the documented example: 2*x**5 + 16*x**4 + 50*x**3 + 76*x**2 + 56*x + 16
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = 2*x**5 + 16*x**4 + 50*x**3 + 76*x**2 + 56*x + 16
    result = sqf_list(expr)
    return result

def probe_04_return_format():
    """O04: sqf_list should maintain same return format: (coeff, factors) tuple.
    Verifies structure and types of return value.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x - 1)**2 * (x - 2)**3
    result = sqf_list(expr)
    return (type(result), len(result), type(result[0]), type(result[1]))

def probe_05_deterministic_ordering():
    """O05: Sorting order for same-multiplicity factors should be deterministic.
    Tests ordering consistency by checking factor order in result.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    # This expression has two linear factors with same multiplicity (1)
    expr = (x - 1) * (x - 2) * (x**2 + 1)
    result = sqf_list(expr)
    return result

def probe_06_single_factor():
    """PRESERVE: sqf_list should work correctly with single factor.
    Tests edge case of single linear factor.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = x - 5
    result = sqf_list(expr)
    return result

def probe_07_constant_polynomial():
    """PRESERVE: sqf_list should handle constant polynomials correctly.
    Tests behavior with constant input.
    """
    from sympy import sqf_list
    result = sqf_list(42)
    return result

def probe_08_quadratic_irreducible():
    """PRESERVE: sqf_list should handle irreducible quadratics correctly.
    Tests behavior with x**2 + 1 which cannot be factored over rationals.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = x**2 + 1
    result = sqf_list(expr)
    return result

def probe_09_mixed_multiplicities():
    """O01 [B vs C vs D]: Different patches handle mixed multiplicities differently.
    Tests expression with multiplicities 1, 2, and 3 to see grouping behavior.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x - 1) * (x - 2)**2 * (x - 3)**3 * (x - 4)**3
    result = sqf_list(expr)
    return result

def probe_10_nested_factors():
    """O01 [B vs C vs D]: Different patches handle nested factor structures differently.
    Tests expression with quadratic factors having same multiplicity.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x**2 + x + 1)**2 * (x**2 - x + 1)**2 * (x - 1)
    result = sqf_list(expr)
    return result

def probe_11_zero_multiplicity():
    """O04 [B vs C vs D]: Different patches may handle zero multiplicity cases differently.
    Tests edge case where some factors might have zero multiplicity (though unlikely in practice).
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    # This should not produce zero multiplicities, but tests robustness
    expr = (x - 1)**1 * (x - 2)**1
    result = sqf_list(expr)
    return result

def probe_12_complex_expression():
    """O01 [B vs C vs D]: Different patches handle complex expressions with multiple same multiplicities.
    Tests expression with three factors of multiplicity 2.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x - 1)**2 * (x - 2)**2 * (x - 3)**2 * (x**2 + 1)
    result = sqf_list(expr)
    return result

def probe_13_empty_factors():
    """PRESERVE: sqf_list should handle empty or trivial cases correctly.
    Tests behavior with x (which is just x^1).
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = x
    result = sqf_list(expr)
    return result

def probe_14_negative_coefficient():
    """O03 [B vs C vs D]: Different patches may handle negative leading coefficients differently.
    Tests the docstring example with negative coefficient.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = -2*x**5 - 16*x**4 - 50*x**3 - 76*x**2 - 56*x - 16
    result = sqf_list(expr)
    return result

def probe_15_rational_coefficients():
    """O04 [B vs C vs D]: Different patches may handle rational coefficients differently.
    Tests expression with rational coefficients.
    """
    from sympy import symbols, Rational, sqf_list
    x = symbols('x')
    expr = Rational(1, 2) * (x - 1)**2 * (x - 2)**3
    result = sqf_list(expr)
    return result

def probe_16_high_multiplicity():
    """O01 [B vs C vs D]: Different patches may handle high multiplicities differently.
    Tests expression with multiplicity 4 to see if grouping occurs.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = (x - 1)**4 * (x - 2)**4 * (x - 3)
    result = sqf_list(expr)
    return result

def probe_17_monomial():
    """PRESERVE: sqf_list should handle monomials correctly.
    Tests behavior with simple monomial x**5.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    expr = x**5
    result = sqf_list(expr)
    return result

def probe_18_multiple_variables():
    """O04 [B vs C vs D]: Different patches may handle multivariate polynomials differently.
    Tests behavior with two variables (though sqf_list is primarily univariate).
    """
    from sympy import symbols, sqf_list
    x, y = symbols('x y')
    # This creates a polynomial in x with y as parameter
    expr = (x - y)**2 * (x - 1)**2
    result = sqf_list(expr)
    return result

def probe_19_square_free_part():
    """PRESERVE: sqf_list should be consistent with sqf_part behavior.
    Tests that sqf_part works on the same expression.
    """
    from sympy import symbols, sqf_part
    x = symbols('x')
    expr = (x - 1)**2 * (x - 2)**3
    result = sqf_part(expr)
    return result

def probe_20_factorization_consistency():
    """O01 [B vs C vs D]: Different patches may produce different factor groupings.
    Tests whether factors with same multiplicity are grouped or kept separate.
    """
    from sympy import symbols, sqf_list
    x = symbols('x')
    # Expression with two distinct linear factors both with multiplicity 3
    expr = (x - 1)**3 * (x - 2)**3
    result = sqf_list(expr)
    return result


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
