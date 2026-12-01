"""
Behaviour probes for the solveset/ConditionSet change request.
Each probe observes; it never asserts.
"""


def probe_01_solveset_ncos_n_3sin_n():
    """O01: solveset returns ConditionSet instead of raising NotImplementedError for n*cos(n) - 3*sin(n) in Reals"""
    from sympy import symbols, cos, sin, solveset, S, ConditionSet
    n = symbols('n')
    result = solveset(n * cos(n) - 3 * sin(n), n, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_02_eq_as_set_ncos_n_3sin_n():
    """O02: Eq(n*cos(n) - 3*sin(n), 0).as_set() returns ConditionSet instead of raising NotImplementedError"""
    from sympy import symbols, cos, sin, Eq, ConditionSet
    n = symbols('n')
    result = Eq(n * cos(n) - 3 * sin(n), 0).as_set()
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_03_solve_trig_both_fail():
    """O03: _solve_trig returns ConditionSet when both _solve_trig1 and _solve_trig2 fail"""
    from sympy import symbols, cos, sin, S, ConditionSet
    from sympy.solvers.solveset import _solve_trig
    n = symbols('n')
    result = _solve_trig(n * cos(n) - 3 * sin(n), n, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_04_solve_trig1_intermediate_condset():
    """O04: _solve_trig1 returns ConditionSet when solveset_complex returns ConditionSet for intermediate variable"""
    from sympy import symbols, cos, sin, S, ConditionSet
    from sympy.solvers.solveset import _solve_trig1
    n = symbols('n')
    result = _solve_trig1(n * cos(n) - 3 * sin(n), n, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_05_solve_trig1_rootof():
    """O05: _solve_trig1 returns ConditionSet when intermediate solution contains RootOf"""
    from sympy import symbols, sin, cos, S, ConditionSet
    from sympy.solvers.solveset import _solve_trig1
    x = symbols('x')
    result = _solve_trig1(sin(x) ** 3 + cos(x) - S(1) / 2, x, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_06_solveset_tan_x_minus_x():
    """O01: solveset returns ConditionSet for tan(x) - x (unsolvable trig with var outside trig)"""
    from sympy import symbols, tan, solveset, S, ConditionSet
    x = symbols('x')
    result = solveset(tan(x) - x, x, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_07_solveset_x_cos_x_minus_1():
    """O01: solveset returns ConditionSet for x*cos(x) - 1 (unsolvable trig)"""
    from sympy import symbols, cos, solveset, S, ConditionSet
    x = symbols('x')
    result = solveset(x * cos(x) - 1, x, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_08_solve_trig_x_cos_x_minus_sinx():
    """O03: _solve_trig returns ConditionSet for x*cos(x) - sin(x) (non-constant coefficients)"""
    from sympy import symbols, cos, sin, S, ConditionSet
    from sympy.solvers.solveset import _solve_trig
    x = symbols('x')
    result = _solve_trig(x * cos(x) - sin(x), x, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_09_eq_as_set_x_cos_x():
    """O02: Eq(x*cos(x) - 1, 0).as_set() returns ConditionSet instead of raising NotImplementedError"""
    from sympy import symbols, cos, Eq, ConditionSet
    x = symbols('x')
    result = Eq(x * cos(x) - 1, 0).as_set()
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_10_solveset_unsolvable_complex():
    """O01: solveset for unsolvable trig n*cos(n)-3*sin(n) in Complex domain"""
    from sympy import symbols, cos, sin, solveset, S, ConditionSet
    n = symbols('n')
    result = solveset(n * cos(n) - 3 * sin(n), n, S.Complexes)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return ("other", type(result).__name__, str(result))


def probe_11_preserve_sin_x_reals():
    """PRESERVE: solveset(sin(x), x, S.Reals) still returns ImageSet of solutions"""
    from sympy import symbols, sin, solveset, S
    x = symbols('x')
    result = solveset(sin(x), x, S.Reals)
    return (type(result).__name__,)


def probe_12_preserve_cos_x_half_reals():
    """PRESERVE: solveset(cos(x) - 1/2, x, S.Reals) still returns ImageSet"""
    from sympy import symbols, cos, solveset, S
    x = symbols('x')
    result = solveset(cos(x) - S(1) / 2, x, S.Reals)
    return (type(result).__name__,)


def probe_13_preserve_2sin_3cos_reals():
    """PRESERVE: solveset(2*sin(x) + 3*cos(x), x, S.Reals) still returns solvable result"""
    from sympy import symbols, sin, cos, solveset, S
    x = symbols('x')
    result = solveset(2 * sin(x) + 3 * cos(x), x, S.Reals)
    return (type(result).__name__,)


def probe_14_preserve_inequality_complex():
    """PRESERVE: solveset raises NotImplementedError for inequalities in complex domain (O07)"""
    from sympy import symbols, solveset, S
    x = symbols('x')
    result = solveset(x ** 2 > 4, x, S.Complexes)
    return (type(result).__name__, str(result))


def probe_15_preserve_solve_as_rational_catches_nie():
    """PRESERVE: _solve_as_rational catches NotImplementedError from _solve_as_poly and returns ConditionSet (O08)"""
    from sympy import symbols, S, ConditionSet
    from sympy.solvers.solveset import _solve_as_rational
    x = symbols('x')
    result = _solve_as_rational(x ** 5 - x + 1, x, S.Reals)
    if isinstance(result, ConditionSet):
        return ("ConditionSet", str(result.sym), str(result.condition), str(result.base_set))
    return (type(result).__name__,)


def probe_16_preserve_eq_sin_x_as_set():
    """PRESERVE: Eq(sin(x), 0).as_set() still returns correct result for solvable trig"""
    from sympy import symbols, sin, Eq
    x = symbols('x')
    result = Eq(sin(x), 0).as_set()
    return (type(result).__name__,)


def probe_17_preserve_sin_x_complex():
    """PRESERVE: solveset(sin(x), x, S.Complexes) still returns correct result"""
    from sympy import symbols, sin, solveset, S
    x = symbols('x')
    result = solveset(sin(x), x, S.Complexes)
    return (type(result).__name__,)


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
