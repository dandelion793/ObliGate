"""
Behaviour probes for the Contains.as_set() change request.
Each probe observes; it never asserts.
"""


def probe_01_as_set_returns_reals():
    """O01: Contains(x, Reals).as_set() returns Reals, not self or NotImplementedError"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, S.Reals).as_set()
    return str(result)


def probe_02_as_set_not_self():
    """O01: Contains(x, Reals).as_set() does not return the Contains object itself"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    return result is c


def probe_03_as_set_returns_args1():
    """O01: Contains.as_set() returns self.args[1] (the set argument)"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    return result is c.args[1]


def probe_04_as_set_has_as_relational():
    """O02: The result of Contains.as_set() has as_relational method"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, S.Reals).as_set()
    return hasattr(result, 'as_relational')


def probe_05_piecewise_contains_reals():
    """O02: Piecewise with Contains(x, Reals) condition works without AttributeError"""
    from sympy import Symbol, S, Piecewise
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Piecewise((6, Contains(x, S.Reals)), (7, True))
    return str(result)


def probe_06_as_set_integers():
    """O03: Contains(x, S.Integers).as_set() returns S.Integers"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, S.Integers).as_set()
    return str(result)


def probe_07_as_set_interval():
    """O03: Contains(x, Interval(0, 1)).as_set() returns the Interval"""
    from sympy import Symbol, Interval
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, Interval(0, 1)).as_set()
    return str(result)


def probe_08_as_set_finiteset():
    """O03: Contains(x, FiniteSet(1,2,3)).as_set() returns the FiniteSet"""
    from sympy import Symbol, FiniteSet
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, FiniteSet(1, 2, 3)).as_set()
    return str(result)


def probe_09_as_set_naturals():
    """O03: Contains(x, S.Naturals).as_set() returns S.Naturals"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, S.Naturals).as_set()
    return str(result)


def probe_10_contains_eval_true():
    """O04: Contains(Integer(2), S.Integers) evaluates to True"""
    from sympy import Integer, S
    from sympy.sets.contains import Contains
    result = Contains(Integer(2), S.Integers)
    return str(result)


def probe_11_contains_eval_false():
    """O04: Contains(Integer(-2), S.Naturals) evaluates to False"""
    from sympy import Integer, S
    from sympy.sets.contains import Contains
    result = Contains(Integer(-2), S.Naturals)
    return str(result)


def probe_12_contains_symbolic():
    """O04: Contains(x, Reals) remains symbolic when x is untyped"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Contains(x, S.Reals)
    return type(result).__name__


def probe_13_boolean_true_as_set():
    """O05: BooleanTrue.as_set() returns S.UniversalSet"""
    from sympy.logic.boolalg import true
    result = true.as_set()
    return str(result)


def probe_14_boolean_false_as_set():
    """O05: BooleanFalse.as_set() returns S.EmptySet"""
    from sympy.logic.boolalg import false
    result = false.as_set()
    return str(result)


def probe_15_relational_as_set():
    """O05: Relational expression as_set() still works"""
    from sympy import Symbol
    x = Symbol('x', real=True)
    result = (x < 1).as_set()
    return str(result)


def probe_16_contains_is_boolean_function():
    """PRESERVE: Contains is still a subclass of BooleanFunction"""
    from sympy.sets.contains import Contains
    from sympy.logic.boolalg import BooleanFunction
    return issubclass(Contains, BooleanFunction)


def probe_17_contains_non_set_raises():
    """PRESERVE: Contains with non-Set second argument raises TypeError"""
    from sympy import Symbol
    from sympy.sets.contains import Contains
    x = Symbol('x')
    Contains(x, 5)
    return "no TypeError raised"


def probe_18_piecewise_contains_integers():
    """O02: Piecewise with Contains(x, S.Integers) condition works"""
    from sympy import Symbol, S, Piecewise
    from sympy.sets.contains import Contains
    x = Symbol('x')
    result = Piecewise((10, Contains(x, S.Integers)), (20, True))
    return str(result)


def probe_19_contains_in_and():
    """PRESERVE: Contains can be combined with other Booleans in And"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    from sympy.logic.boolalg import And
    x = Symbol('x')
    result = And(Contains(x, S.Reals), x > 0)
    return str(result)


def probe_20_as_set_result_is_set_instance():
    """O02: The result of Contains.as_set() is a Set instance"""
    from sympy import Symbol, S
    from sympy.sets.contains import Contains
    from sympy.sets.sets import Set
    x = Symbol('x')
    result = Contains(x, S.Reals).as_set()
    return isinstance(result, Set)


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
