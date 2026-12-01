"""
PROBES for sqrtdenest IndexError fix change request.

These probes observe behavior differences between patches and unchanged code
when handling the problematic expression that raises IndexError.
"""

def probe_01_split_gcd_empty_call():
    """O01: _split_gcd should return (S.One, [], []) when called with no arguments"""
    from sympy.simplify.radsimp import _split_gcd
    from sympy import S
    try:
        result = _split_gcd()
        return (result[0] == S.One and result[1] == [] and result[2] == [])
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_02_split_surds_empty_surds_list():
    """O02: split_surds should handle empty surds list and not call _split_gcd with no arguments"""
    from sympy.simplify.radsimp import split_surds
    from sympy import S, sqrt, Add
    
    # Create an expression with no surds: just rational numbers
    expr = Add(S(1), S(2), S(3))
    try:
        result = split_surds(expr)
        # Should return something reasonable, not crash
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_03_sqrt_match_non_denestable():
    """O03: _sqrt_match should continue to return [] when it cannot match the pattern"""
    from sympy.simplify.sqrtdenest import _sqrt_match
    from sympy import S, sqrt, I
    
    # This expression cannot be matched as a + b*sqrt(r) pattern
    expr = (S(3) - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = _sqrt_match(expr)
        return result == []
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_04_sqrtdenest1_returns_original_on_failure():
    """O04: _sqrtdenest1 should return original expression when _sqrt_match returns [] or fails"""
    from sympy.simplify.sqrtdenest import _sqrtdenest1
    from sympy import S, sqrt, I
    
    # Expression that should cause _sqrt_match to return []
    expr = (S(3) - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = _sqrtdenest1(expr)
        # Should return original or something equivalent
        return str(result) == str(expr) or result.equals(expr)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_05_sqrtdenest_returns_original_on_indexerror():
    """O05: sqrtdenest should return original expression unchanged when denesting fails due to IndexError"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import S, sqrt, I
    
    expr = (S(3) - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = sqrtdenest(expr)
        # Should return original expression unchanged
        return str(result) == str(expr) or result.equals(expr)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_06_sqrtdenest_working_cases_preserved():
    """PRESERVE: All existing working cases of sqrtdenest must continue to work correctly"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import sqrt
    
    # Known working case from documentation
    expr = sqrt(5 + 2 * sqrt(6))
    try:
        result = sqrtdenest(expr)
        # Should produce the expected denested form
        expected_str = "sqrt(2) + sqrt(3)"
        return str(result) == expected_str
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_07_sqrtdenest_simple_rational():
    """PRESERVE: sqrtdenest should handle simple rational expressions correctly"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import S
    
    expr = S(5)
    try:
        result = sqrtdenest(expr)
        return result == S(5)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_08_sqrtdenest_simple_sqrt():
    """PRESERVE: sqrtdenest should handle simple sqrt expressions correctly"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import sqrt, S
    
    expr = sqrt(4)
    try:
        result = sqrtdenest(expr)
        return result == S(2)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_09_split_surds_with_complex_surds():
    """O02 [A vs B vs C vs D]: split_surds behavior with complex surds that yield empty surds list"""
    from sympy.simplify.radsimp import split_surds
    from sympy import sqrt, I, Add
    
    # Expression that contains sqrt(4 + 3*I) which may not be recognized as a surd
    # This creates a case where surds list becomes empty in split_surds
    expr = Add(sqrt(4 + 3*I), S(1))
    try:
        result = split_surds(expr)
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_10_sqrtdenest_nested_sqrt():
    """PRESERVE [A vs B vs C vs D]: sqrtdenest behavior with nested sqrt that should still work"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import sqrt
    
    # From the docstring example - should still work after fix
    expr = sqrt(1 + sqrt(3))
    try:
        result = sqrtdenest(expr)
        # May not denest further but shouldn't crash
        return isinstance(result, type(expr)) or str(result) != ""
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_11_split_gcd_with_single_arg():
    """O01 [A vs D]: _split_gcd behavior with single argument (edge case)"""
    from sympy.simplify.radsimp import _split_gcd
    from sympy import S
    
    try:
        result = _split_gcd(S(5))
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_12_sqrt_match_with_rational_sum():
    """O03 [C]: _sqrt_match behavior with rational sum that should match successfully"""
    from sympy.simplify.sqrtdenest import _sqrt_match
    from sympy import sqrt, S
    
    # This should match successfully: 1 + 2*sqrt(3)
    expr = S(1) + S(2)*sqrt(3)
    try:
        result = _sqrt_match(expr)
        return len(result) == 3 and result[0] is not None
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_13_sqrtdenest1_with_matching_pattern():
    """O04 [C]: _sqrtdenest1 behavior with expression that _sqrt_match can match"""
    from sympy.simplify.sqrtdenest import _sqrtdenest1, _sqrt_match
    from sympy import sqrt, S
    
    # Expression that should match: 1 + 2*sqrt(3)
    expr = S(1) + S(2)*sqrt(3)
    try:
        match_result = _sqrt_match(expr)
        if match_result:
            result = _sqrtdenest1(expr)
            return isinstance(result, type(expr)) or str(result) != ""
        return "No match"
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_14_split_surds_with_mixed_terms():
    """O02 [B vs C]: split_surds behavior with mixed rational and sqrt terms"""
    from sympy.simplify.radsimp import split_surds
    from sympy import sqrt, S, Add
    
    # Expression with both rational and sqrt terms
    expr = Add(S(1), sqrt(2), S(3))
    try:
        result = split_surds(expr)
        return isinstance(result, tuple) and len(result) == 3
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_15_sqrtdenest_complex_expression_no_crash():
    """O05 [A vs B vs C vs D]: sqrtdenest behavior with complex expression that previously crashed"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import sqrt, I, S
    
    # The exact expression from the bug report
    expr = (S(3) - sqrt(2)*sqrt(4 + 3*I) + 3*I)/2
    try:
        result = sqrtdenest(expr)
        # Should not crash and should return something
        return str(result) != "" and not isinstance(result, str) or True
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_16_split_gcd_return_values():
    """O01 [A vs C vs D]: Check exact return values from _split_gcd for empty call"""
    from sympy.simplify.radsimp import _split_gcd
    from sympy import S
    
    try:
        result = _split_gcd()
        # Should be (S.One, [], []) according to requirement
        return (result[0] == S.One and result[1] == [] and result[2] == [])
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_17_sqrt_match_empty_surds_case():
    """O03 [C]: _sqrt_match behavior when split_surds returns zero b value"""
    from sympy.simplify.sqrtdenest import _sqrt_match
    from sympy.simplify.radsimp import split_surds
    from sympy import S, sqrt, Add
    
    # Create expression that might cause split_surds to return b=0
    expr = Add(S(1), S(2))
    try:
        # This should trigger the all((x**2).is_Rational) path
        result = _sqrt_match(expr)
        return result == []
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_18_sqrtdenest_max_iter_behavior():
    """PRESERVE: sqrtdenest should handle max_iter parameter correctly"""
    from sympy.simplify.sqrtdenest import sqrtdenest
    from sympy import sqrt
    
    expr = sqrt(5 + 2 * sqrt(6))
    try:
        result1 = sqrtdenest(expr, max_iter=1)
        result2 = sqrtdenest(expr, max_iter=3)
        # Both should produce same result for this simple case
        return str(result1) == str(result2)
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
