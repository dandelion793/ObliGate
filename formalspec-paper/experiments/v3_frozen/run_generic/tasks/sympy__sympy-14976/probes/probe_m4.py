import inspect
from sympy import Eq, S, lambdify, nsolve, Float, rf, RisingFactorial
from sympy.abc import x
from sympy.utilities.lambdify import lambdify


def probe_01_mpmath_rational_source():
    """O01: lambdify with mpmath module converts rationals to mpf('...') in source"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    source = inspect.getsource(f)
    return source


def probe_02_mpmath_rational_source_contains_mpf():
    """O01: lambdify with mpmath module produces source containing 'mpf(' for rationals"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and '232/3' not in source


def probe_03_mpmath_rational_source_exact_fraction():
    """O04: lambdify with mpmath module contains mpf('232/3') not 232/3"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(\'232/3\')' in source or 'mpf("232/3")' in source


def probe_04_math_module_rational_source():
    """O02: lambdify with math module preserves rational as plain Python fraction"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'math')
    source = inspect.getsource(f)
    return '232/3' in source and 'mpf(' not in source


def probe_05_numpy_module_rational_source():
    """O02: lambdify with numpy module preserves rational as plain Python fraction"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    try:
        f = lambdify(x, eqn.lhs - eqn.rhs, 'numpy')
        source = inspect.getsource(f)
        return '232/3' in source and 'mpf(' not in source
    except ImportError:
        return 'numpy_not_available'


def probe_06_sympy_module_rational_source():
    """O02: lambdify with sympy module preserves rational as plain Python fraction"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'sympy')
    source = inspect.getsource(f)
    return '232/3' in source and 'mpf(' not in source


def probe_07_mpmath_integer_source():
    """O02: lambdify with mpmath module preserves integers as plain numbers"""
    f = lambdify(x, x + 42, 'mpmath')
    source = inspect.getsource(f)
    return '42' in source and 'mpf(' not in source


def probe_08_mpmath_float_source():
    """O02: lambdify with mpmath module preserves floats as plain numbers"""
    f = lambdify(x, x + 3.14, 'mpmath')
    source = inspect.getsource(f)
    return '3.14' in source and 'mpf(' not in source


def probe_09_mpmath_rising_factorial_preserved():
    """O03: lambdify with mpmath module preserves RisingFactorial in source"""
    f = lambdify(x, rf(18, x), 'mpmath')
    source = inspect.getsource(f)
    return 'RisingFactorial' in source or 'rf(' in source


def probe_10_mpmath_falling_factorial_preserved():
    """O03: lambdify with mpmath module preserves FallingFactorial in source"""
    from sympy.functions.combinatorial.factorials import ff
    f = lambdify(x, ff(18, x), 'mpmath')
    source = inspect.getsource(f)
    return 'FallingFactorial' in source or 'ff(' in source


def probe_11_mpmath_complex_rational():
    """O01: lambdify with mpmath handles complex rationals (e.g., 1/3 + I/2)"""
    from sympy import I
    expr = S(1)/3 + I*S(1)/2
    f = lambdify(x, expr, 'mpmath')  # x unused but required
    source = inspect.getsource(f)
    return 'mpf(' in source and ('1/3' in source or '1/2' in source)


def probe_12_mpmath_nested_rational():
    """O01: lambdify with mpmath handles nested rationals like S(1)/3 + S(2)/5"""
    expr = S(1)/3 + S(2)/5
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and ('1/3' in source or '2/5' in source)


def probe_13_preserve_mpmath_nsolve_precision():
    """PRESERVE: nsolve with mpmath lambdify maintains high precision when rationals are converted"""
    eqn = Eq(rf(18, x), 77 + S(1)/3)
    f = lambdify(x, eqn.lhs - eqn.rhs, 'mpmath')
    # We can't run nsolve here without full setup, but we verify the function is callable
    # and returns a number-like object when called with a value
    try:
        result = f(Float('1.5', 64))
        return type(result).__name__
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_14_preserve_mpmath_rising_factorial_evaluation():
    """PRESERVE: RisingFactorial evaluates correctly with mpmath backend"""
    f = lambdify(x, rf(18, x), 'mpmath')
    try:
        # Test with integer input
        result = f(2)
        return str(type(result)) if hasattr(result, '__class__') else 'no_result'
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_15_preserve_mpmath_no_rational_conversion_for_ints():
    """PRESERVE: integers remain unconverted in mpmath lambdify"""
    f = lambdify(x, x + 100, 'mpmath')
    source = inspect.getsource(f)
    return '100' in source and 'mpf(' not in source


def probe_16_mpmath_zero_rational():
    """O01: lambdify with mpmath handles zero rational S(0)/1"""
    expr = S(0)/1
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and '0' in source


def probe_17_mpmath_negative_rational():
    """O01: lambdify with mpmath handles negative rationals like -S(1)/3"""
    expr = -S(1)/3
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and '-1/3' in source


def probe_18_mpmath_large_rational():
    """O01: lambdify with mpmath handles large rationals like S(123456789)/987654321"""
    expr = S(123456789)/987654321
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and '123456789' in source and '987654321' in source


def probe_19_mpmath_rational_in_addition():
    """O01: lambdify with mpmath converts rationals in additive expressions"""
    expr = x + S(1)/2 + S(3)/4
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return source.count('mpf(') == 2


def probe_20_mpmath_rational_in_multiplication():
    """O01: lambdify with mpmath converts rationals in multiplicative expressions"""
    expr = S(1)/2 * x
    f = lambdify(x, expr, 'mpmath')
    source = inspect.getsource(f)
    return 'mpf(' in source and '1/2' in source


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
