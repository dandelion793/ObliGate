def probe_01_mod_integer_reduction():
    """O03: Mod(3*i, 2) should reduce to Mod(i, 2) when i is integer"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    # Return the string representation to observe structural equality
    return str(result)


def probe_02_mod_integer_reduction_with_specific_value():
    """O03: Mod(3*i, 2) should reduce to Mod(i, 2) and evaluate correctly for concrete integer values"""
    from sympy import Mod, Symbol, Integer
    i = Symbol('i', integer=True)
    # Substitute i=5 to get concrete value: Mod(15,2) should be 1, and Mod(5,2) should also be 1
    mod3i = Mod(3*i, 2).subs(i, Integer(5))
    modi = Mod(i, 2).subs(i, Integer(5))
    return (int(mod3i), int(modi))


def probe_03_mod_non_integer_symbol():
    """PRESERVE: Mod(3*x, 2) with non-integer x should remain unevaluated as Mod(3*x, 2)"""
    from sympy import Mod, Symbol
    x = Symbol('x')
    result = Mod(3*x, 2)
    return str(result)


def probe_04_mod_integer_coefficient_simplification():
    """O03: Mod(6*i, 2) should reduce to 0 since 6*i is always even when i is integer"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(6*i, 2)
    return str(result)


def probe_05_mod_negative_integer_symbol():
    """O03: Mod(3*i, 2) should reduce to Mod(i, 2) for negative integer values of i"""
    from sympy import Mod, Symbol, Integer
    i = Symbol('i', integer=True)
    # Test with i=-1: Mod(-3,2) = 1, Mod(-1,2) = 1
    mod3i = Mod(3*i, 2).subs(i, Integer(-1))
    modi = Mod(i, 2).subs(i, Integer(-1))
    return (int(mod3i), int(modi))


def probe_06_mod_with_different_divisor():
    """PRESERVE: Mod(3*i, 3) should reduce to 0 (not affected by this change)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(3*i, 3)
    return str(result)


def probe_07_mod_sympify_string():
    """O03: sympify('3*k%2') should produce Mod(k, 2) after the change"""
    from sympy import sympify, Symbol
    k = Symbol('k', integer=True)
    # We need to test the string parsing behavior
    # Since we can't easily capture the internal state, we'll use a workaround:
    # Create the expression via % operator which calls __mod__
    expr = (3*k) % 2
    return str(expr)


def probe_08_mod_multiple_terms():
    """PRESERVE: Mod(3*i + 2, 2) should simplify to Mod(3*i, 2) + 0 = Mod(3*i, 2) then to Mod(i, 2)"""
    from sympy import Mod, Symbol, Add
    i = Symbol('i', integer=True)
    result = Mod(3*i + 2, 2)
    return str(result)


def probe_09_mod_nested_mod():
    """PRESERVE: Nested Mod expressions like Mod(Mod(3*i, 4), 2) should behave consistently"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(Mod(3*i, 4), 2)
    return str(result)


def probe_10_mod_with_rational_coefficient():
    """PRESERVE: Mod((3/2)*i, 2) with rational coefficient should not be simplified (i not necessarily integer in denominator context)"""
    from sympy import Mod, Symbol, Rational
    i = Symbol('i', integer=True)
    result = Mod(Rational(3, 2)*i, 2)
    return str(result)


def probe_11_mod_zero_divisor_error():
    """PRESERVE: Mod(3*i, 0) should raise ZeroDivisionError"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    try:
        result = Mod(3*i, 0)
        return "no_error"
    except ZeroDivisionError:
        return "zerodivisionerror"
    except Exception as e:
        return type(e).__name__


def probe_12_mod_large_coefficient():
    """O03: Mod(15*i, 5) should reduce to 0, but Mod(15*i, 2) should reduce to Mod(i, 2)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    mod15i_5 = Mod(15*i, 5)
    mod15i_2 = Mod(15*i, 2)
    return (str(mod15i_5), str(mod15i_2))


def probe_13_mod_with_assumptions_explicit():
    """O03: Mod(3*i, 2) with explicitly declared integer assumption should reduce"""
    from sympy import Mod, Symbol
    i = Symbol('i')
    # Explicitly set integer property
    i = i.as_real_imag()[0]  # This doesn't work, so use assumptions system properly
    # Instead, create symbol with integer=True from start (already done in other probes)
    # So this tests the same as probe_01 but with different creation method
    i2 = Symbol('i2', integer=True)
    result = Mod(3*i2, 2)
    return str(result)


def probe_14_mod_complex_expression():
    """O03: Mod(3*(i+1), 2) should reduce to Mod(i+1, 2)"""
    from sympy import Mod, Symbol, Add
    i = Symbol('i', integer=True)
    result = Mod(3*(i+1), 2)
    return str(result)


def probe_15_mod_evaluation_flag():
    """PRESERVE: Mod(3*i, 2, evaluate=False) should remain unevaluated as Mod(3*i, 2)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2, evaluate=False)
    return str(result)


def probe_16_mod_with_positive_assumption():
    """O03: Mod(3*i, 2) with positive integer i should reduce to Mod(i, 2)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True, positive=True)
    result = Mod(3*i, 2)
    return str(result)


def probe_17_mod_simplify_method():
    """O03: Mod(3*i, 2).simplify() should return Mod(i, 2)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2).simplify()
    return str(result)


def probe_18_mod_doit_method():
    """O03: Mod(3*i, 2).doit() should return Mod(i, 2)"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2).doit()
    return str(result)


def probe_19_mod_numerical_evaluation():
    """O03: Mod(3*i, 2).subs(i, 7) should equal Mod(i, 2).subs(i, 7) both giving 1"""
    from sympy import Mod, Symbol, Integer
    i = Symbol('i', integer=True)
    mod3i_val = Mod(3*i, 2).subs(i, Integer(7))
    modi_val = Mod(i, 2).subs(i, Integer(7))
    return (int(mod3i_val), int(modi_val))


def probe_20_mod_with_different_modulus():
    """O03: Mod(5*i, 2) should reduce to Mod(i, 2) since gcd(5,2)=1, but the pattern is coefficient coprime to modulus"""
    from sympy import Mod, Symbol
    i = Symbol('i', integer=True)
    result = Mod(5*i, 2)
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
