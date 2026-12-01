def probe_01_split_gcd_empty_args():
    """O01: _split_gcd in sympy/simplify/radsimp.py should return (S.One, [], []) when called with no arguments"""
    from sympy import S
    from sympy.simplify.radsimp import _split_gcd
    try:
        result = _split_gcd()
        return (result[0] == S.One and result[1] == [] and result[2] == [])
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_02_split_surds_empty_surds():
    """O02: split_surds in sympy/simplify/radsimp.py should handle empty surds list and not call _split_gcd with no arguments"""
    from sympy.simplify.radsimp import split_surds
    try:
        # Test with empty list - should not raise IndexError
        result = split_surds([])
        return isinstance(result, tuple) and len(result) == 3
    except IndexError as e:
        return f"IndexError: {str(e)}"
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_03_sqrt_match_non_match():
    """O03: _sqrt_match in sympy/simplify/sqrtdenest.py should continue to return [] when it cannot match the pattern a + b*sqrt(r)"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import _sqrt_match
    # Test with simple rational - should not match pattern
    result = _sqrt_match(S(5))
    return result == []


def probe_04_sqrt_match_complex_non_match():
    """O03: _sqrt_match should return [] for complex expressions that don't match the pattern"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import _sqrt_match
    # Expression that contains sqrt but doesn't fit a + b*sqrt(r) pattern
    expr = sqrt(2)*sqrt(4 + 3*I) + 3*I
    result = _sqrt_match(expr)
    return result == []


def probe_05_sqrtdenest1_no_match_returns_original():
    """O04: _sqrtdenest1 should return the original expression unchanged when _sqrt_match returns []"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import _sqrtdenest1
    # Use expression that will cause _sqrt_match to return []
    expr = sqrt(2)*sqrt(4 + 3*I) + 3*I
    result = _sqrtdenest1(expr)
    return result == expr


def probe_06_sqrtdenest1_fallback_returns_original():
    """O04: _sqrtdenest1 should return original expression when other denesting steps fail"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import _sqrtdenest1
    # Complex expression that should fail denesting but not crash
    expr = (3 - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    result = _sqrtdenest1(expr)
    return result == expr


def probe_07_sqrtdenest_exception_handling():
    """O05: sqrtdenest should return the original expression unchanged when denesting fails due to exceptions like IndexError"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    expr = (3 - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = sqrtdenest(expr)
        # Check if result equals original expression (unchanged)
        return result == expr
    except IndexError:
        return "IndexError_raised"
    except Exception as e:
        return f"Other_Exception: {type(e).__name__}"


def probe_08_sqrtdenest_simple_success():
    """PRESERVE: sqrtdenest must continue to work correctly for simple cases"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Classic working case
    expr = sqrt(5 + 2 * sqrt(6))
    result = sqrtdenest(expr)
    # Should be simplified to sqrt(2) + sqrt(3) or equivalent
    return str(result)


def probe_09_sqrtdenest_rational_success():
    """PRESERVE: sqrtdenest must continue to work correctly for rational cases"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Another working case
    expr = sqrt(9 + 4*sqrt(2))
    result = sqrtdenest(expr)
    return str(result)


def probe_10_sqrtdenest_nested_success():
    """PRESERVE: sqrtdenest must continue to work correctly for nested cases"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Nested sqrt case
    expr = sqrt(1 + sqrt(2))
    result = sqrtdenest(expr)
    return str(result)


def probe_11_sqrtdenest_addition_success():
    """PRESERVE: sqrtdenest must continue to work correctly for addition cases"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Addition case
    expr = sqrt(2) + sqrt(3)
    result = sqrtdenest(expr)
    return result == expr


def probe_12_sqrtdenest_max_iter():
    """PRESERVE: sqrtdenest with max_iter parameter must work correctly"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    expr = sqrt(5 + 2 * sqrt(6))
    result = sqrtdenest(expr, max_iter=1)
    return str(result)


def probe_13_split_surds_single_sqrt():
    """O02: split_surds should handle single sqrt correctly (not empty case)"""
    from sympy import sqrt, S
    from sympy.simplify.radsimp import split_surds
    try:
        # Single sqrt should work
        result = split_surds([sqrt(2)])
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_14_split_surds_multiple_sqrt():
    """O02: split_surds should handle multiple sqrt correctly"""
    from sympy import sqrt, S
    from sympy.simplify.radsimp import split_surds
    try:
        # Multiple sqrts
        result = split_surds([sqrt(2), sqrt(8)])
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_15_sqrt_match_simple_match():
    """O03: _sqrt_match should work correctly for simple matching cases"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import _sqrt_match
    # Simple a + b*sqrt(r) case
    expr = 1 + 2*sqrt(3)
    result = _sqrt_match(expr)
    return len(result) == 3 and result[0] == 1 and result[1] == 2 and result[2] == 3


def probe_16_sqrtdenest_complex_original_return():
    """O05: sqrtdenest should return original expression for complex case that previously crashed"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    expr = (3 - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = sqrtdenest(expr)
        # Check structural equality - should be same expression
        return str(result) == str(expr)
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_17_sqrtdenest_zero_depth():
    """PRESERVE: sqrtdenest should handle zero-depth expressions correctly"""
    from sympy import S, sqrt
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Rational number
    expr = S(5)
    result = sqrtdenest(expr)
    return result == expr


def probe_18_sqrtdenest_negative_base():
    """PRESERVE: sqrtdenest should handle negative bases correctly"""
    from sympy import sqrt, S
    from sympy.simplify.sqrtdenest import sqrtdenest
    # Negative base under sqrt
    expr = sqrt(-4)
    result = sqrtdenest(expr)
    return str(result)


def probe_19_sqrtdenest_mixed_terms():
    """O04: _sqrtdenest1 should handle mixed terms and return original when failing"""
    from sympy import sqrt, I, S
    from sympy.simplify.sqrtdenest import _sqrtdenest1
    # Mixed real and imaginary terms
    expr = 1 + sqrt(2) + I*sqrt(3)
    result = _sqrtdenest1(expr)
    return result == expr


def probe_20_split_gcd_single_arg():
    """O01: _split_gcd should handle single argument correctly"""
    from sympy import S, sqrt
    from sympy.simplify.radsimp import _split_gcd
    try:
        # Single argument case
        result = _split_gcd(sqrt(2))
        return isinstance(result, tuple) and len(result) == 3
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
