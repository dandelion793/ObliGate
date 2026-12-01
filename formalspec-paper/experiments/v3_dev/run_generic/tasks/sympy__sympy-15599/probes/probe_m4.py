from sympy import Symbol, Mod
from sympy.core.mod import Mod as ModClass


def probe_01_mod_3i_2_integer_symbol():
    """O01: eval method in sympy/core/mod.py should return Mod(i, 2) when called with arguments (3*i, 2) where i is a symbol with integer=True attribute"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    # Return string representation to observe structural equality
    return str(result)


def probe_02_mod_4i_4_integer_symbol():
    """O02: eval method in sympy/core/mod.py should preserve existing behavior for Mod(4*i, 4) returning 0"""
    i = Symbol('i', integer=True)
    result = Mod(4*i, 4)
    return str(result)


def probe_03_mod_3ix_2iy_integer_symbols():
    """O03: eval method in sympy/core/mod.py should preserve existing behavior for (3*i*x) % (2*i*y) returning i*Mod(3*x, 2*y)"""
    i, x, y = Symbol('i', integer=True), Symbol('x'), Symbol('y')
    result = (3*i*x) % (2*i*y)
    return str(result)


def probe_04_mod_numeric_case():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for all other Mod cases including numeric cases like Mod(5, 3) == 2"""
    result = Mod(5, 3)
    return int(result)


def probe_05_mod_negative_dividend():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for negative dividend cases"""
    result = Mod(-5, 3)
    return int(result)


def probe_06_mod_negative_divisor():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for negative divisor cases"""
    result = Mod(5, -3)
    return int(result)


def probe_07_mod_zero_dividend():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for zero dividend"""
    result = Mod(0, 7)
    return int(result)


def probe_08_mod_same_operands():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for same operands"""
    result = Mod(7, 7)
    return int(result)


def probe_09_mod_one_divisor():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for divisor=1"""
    result = Mod(123, 1)
    return int(result)


def probe_10_mod_even_integer():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for even integer cases with divisor=2"""
    i = Symbol('i', integer=True, even=True)
    result = Mod(i, 2)
    return str(result)


def probe_11_mod_odd_integer():
    """O04: eval method in sympy/core/mod.py should preserve existing behavior for odd integer cases with divisor=2"""
    i = Symbol('i', integer=True, odd=True)
    result = Mod(i, 2)
    return str(result)


def probe_12_mod_non_integer_symbol():
    """PRESERVE: eval method should not change behavior for non-integer symbols"""
    i = Symbol('i')  # no integer=True
    result = Mod(3*i, 2)
    return str(result)


def probe_13_mod_addition_expression():
    """PRESERVE: eval method should preserve behavior for addition expressions"""
    i = Symbol('i', integer=True)
    result = Mod(3*i + 1, 2)
    return str(result)


def probe_14_mod_multiplication_with_constant():
    """PRESERVE: eval method should preserve behavior for multiplication with constant coefficients"""
    i = Symbol('i', integer=True)
    result = Mod(6*i, 2)
    return str(result)


def probe_15_mod_nested_mod():
    """PRESERVE: eval method should preserve behavior for nested Mod expressions"""
    i = Symbol('i', integer=True)
    result = Mod(Mod(3*i, 4), 2)
    return str(result)


def probe_16_mod_class_direct_eval():
    """O01: Direct call to Mod.eval method with (3*i, 2)"""
    i = Symbol('i', integer=True)
    result = ModClass.eval(3*i, 2)
    return str(result) if result is not None else None


def probe_17_mod_sympify_string():
    """O01: sympify of '3*k%2' should produce Mod(k, 2) when k is integer"""
    from sympy import sympify
    k = Symbol('k', integer=True)
    # We need to create a context where k is known; use manual construction instead
    # Since sympify doesn't take locals in this context, test the pattern directly
    # Instead, test the equivalent expression construction
    result = sympify('3*k%2', locals={'k': k})
    return str(result)


def probe_18_mod_gcd_reduction():
    """O02: Mod with common factor should still reduce correctly for other cases"""
    i = Symbol('i', integer=True)
    result = Mod(6*i, 3)
    return str(result)


def probe_19_mod_large_coefficient():
    """O01: Mod with larger coefficient should reduce correctly"""
    i = Symbol('i', integer=True)
    result = Mod(9*i, 3)
    return str(result)


def probe_20_mod_test_inclusion():
    """O05: The test test_Mod should include assert Mod(3*i, 2) == Mod(i, 2)"""
    # This probe observes whether the test assertion would pass
    # We can't run the test function itself, but we can check the condition
    i = Symbol('i', integer=True)
    left = Mod(3*i, 2)
    right = Mod(i, 2)
    # Return boolean indicating structural equality
    return str(left) == str(right)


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
