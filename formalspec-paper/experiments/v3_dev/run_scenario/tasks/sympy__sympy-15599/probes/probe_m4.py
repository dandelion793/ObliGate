import tempfile
import os
from sympy import Symbol, Mod
from sympy.core.sympify import sympify


def probe_01_mod_3i_2_returns_mod_i_2():
    """O01: `eval` method in `sympy/core/mod.py` should return `Mod(i, 2)` when called with arguments `(3*i, 2)` where `i` is a symbol with `integer=True` attribute"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    return result


def probe_02_mod_4i_4_returns_0():
    """O02: `eval` method in `sympy/core/mod.py` should preserve existing behavior for `Mod(4*i, 4)` returning `0`"""
    i = Symbol('i', integer=True)
    result = Mod(4*i, 4)
    return result


def probe_03_mod_3ix_2iy_returns_i_mod_3x_2y():
    """O03: `eval` method in `sympy/core/mod.py` should preserve existing behavior for `(3*i*x) % (2*i*y)` returning `i*Mod(3*x, 2*y)`"""
    i = Symbol('i', integer=True)
    x = Symbol('x')
    y = Symbol('y')
    result = (3*i*x) % (2*i*y)
    return result


def probe_04_mod_5_3_returns_2():
    """O04: `eval` method in `sympy/core/mod.py` should preserve existing behavior for all other `Mod` cases including numeric cases like `Mod(5, 3) == 2`"""
    result = Mod(5, 3)
    return result


def probe_05_mod_3k_2_via_sympify():
    """O01: Earlier `sympify(3*k%2)` returned `Mod(3*k,2)`, now should return `Mod(k,2)`"""
    k = Symbol('k', integer=True)
    # Use string input as shown in the change request
    result = sympify('3*k%2')
    return result


def probe_06_mod_3i_2_equality_check():
    """O05: The test `test_Mod` in `sympy/core/tests/test_arit.py` should include `assert Mod(3*i, 2) == Mod(i, 2)` where `i = Symbol('i', integer=True)`"""
    i = Symbol('i', integer=True)
    left = Mod(3*i, 2)
    right = Mod(i, 2)
    # Return boolean result of equality check as observable behavior
    return left == right


def probe_07_mod_3i_2_simplified_form():
    """O01: `Mod(3*i, 2)` should reduce to `Mod(i, 2)` as reported in the StackOverflow post"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    # Return the str representation to observe simplification
    return str(result)


def probe_08_mod_3i_2_is_instance_of_Mod():
    """PRESERVE: `Mod(3*i, 2)` must remain an instance of Mod class"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    return isinstance(result, type(Mod(1, 2)))


def probe_09_mod_3i_2_args():
    """PRESERVE: `Mod(3*i, 2)` must have correct args structure"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    if hasattr(result, 'args'):
        return tuple(str(arg) for arg in result.args)
    return None


def probe_10_mod_3i_2_with_different_symbol():
    """O01: Variant using k instead of i, as shown in the change request examples"""
    k = Symbol('k', integer=True)
    result = Mod(3*k, 2)
    return result


def probe_11_mod_3i_2_numeric_substitution():
    """PRESERVE: Numeric substitution should work correctly before and after"""
    i = Symbol('i', integer=True)
    expr = Mod(3*i, 2)
    # Substitute i=1
    result = expr.subs(i, 1)
    return result


def probe_12_mod_3i_2_numeric_substitution_2():
    """PRESERVE: Numeric substitution should work correctly before and after"""
    i = Symbol('i', integer=True)
    expr = Mod(3*i, 2)
    # Substitute i=2
    result = expr.subs(i, 2)
    return result


def probe_13_mod_3i_2_is_not_zero():
    """PRESERVE: `Mod(3*i, 2)` should not simplify to 0 in general"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    return result != 0


def probe_14_mod_3i_2_is_not_one():
    """PRESERVE: `Mod(3*i, 2)` should not simplify to 1 in general"""
    i = Symbol('i', integer=True)
    result = Mod(3*i, 2)
    return result != 1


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
