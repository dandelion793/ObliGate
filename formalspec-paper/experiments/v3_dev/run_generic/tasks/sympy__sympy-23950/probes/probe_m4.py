def probe_01_contains_as_set_returns_set():
    """O01: Contains.as_set() returns a proper Set object (not a BooleanFunction)"""
    from sympy import S, Contains
    c = Contains(S.Symbol('x'), S.Reals)
    result = c.as_set()
    return type(result).__name__


def probe_02_contains_as_set_has_as_relational():
    """O02: The returned Set object has an as_relational method that can be called with a symbol argument"""
    from sympy import S, Contains, Symbol
    c = Contains(Symbol('x'), S.Reals)
    s = c.as_set()
    # Check if as_relational exists and is callable
    has_method = hasattr(s, 'as_relational') and callable(getattr(s, 'as_relational'))
    return has_method


def probe_03_contains_reals_as_set_returns_reals():
    """O03: For Contains(x, Reals), as_set() returns Reals (the set itself)"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Return the class name to distinguish Reals from Contains
    return type(result).__name__


def probe_04_contains_integers_as_set_returns_integers():
    """O04: For Contains(x, S.Integers), as_set() returns S.Integers"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Integers)
    result = c.as_set()
    return type(result).__name__


def probe_05_contains_naturals_as_set_returns_naturals():
    """O04: For Contains(x, S.Naturals), as_set() returns S.Naturals"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Naturals)
    result = c.as_set()
    return type(result).__name__


def probe_06_contains_emptyset_as_set_returns_emptyset():
    """O04: For Contains(x, S.EmptySet), as_set() returns S.EmptySet"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.EmptySet)
    result = c.as_set()
    return type(result).__name__


def probe_07_contains_as_set_no_notimplementederror():
    """O06: Contains.as_set() does not raise NotImplementedError but returns appropriate set"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        # If we get here, no NotImplementedError was raised
        return type(result).__name__
    except NotImplementedError:
        return "NotImplementedError"


def probe_08_piecewise_contains_works():
    """O02: Piecewise with Contains condition works when as_set().as_relational is called"""
    from sympy import S, Contains, Piecewise, Symbol
    x = Symbol('x')
    # This should not raise AttributeError after fix
    try:
        p = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # If we get here without exception, the chain worked
        return "success"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "AttributeError_as_relational"
        return f"AttributeError_{type(e).__name__}"
    except Exception as e:
        return f"OtherException_{type(e).__name__}"


def probe_09_eq_as_set_preserves_behavior():
    """PRESERVE: Eq.as_set() still works as before (not changed by this request)"""
    from sympy import Eq, S, Symbol
    x = Symbol('x')
    eq = Eq(x, 1)
    try:
        result = eq.as_set()
        return type(result).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"


def probe_10_and_as_set_preserves_behavior():
    """PRESERVE: And.as_set() still works as before (not changed by this request)"""
    from sympy import And, S, Symbol, Lt, Gt
    x = Symbol('x')
    cond = And(Lt(x, 1), Gt(x, 0))
    try:
        result = cond.as_set()
        return type(result).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"


def probe_11_or_as_set_preserves_behavior():
    """PRESERVE: Or.as_set() still works as before (not changed by this request)"""
    from sympy import Or, S, Symbol, Lt, Gt
    x = Symbol('x')
    cond = Or(Lt(x, 0), Gt(x, 1))
    try:
        result = cond.as_set()
        return type(result).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"


def probe_12_contains_symbol_arg_validation():
    """O01: Contains.as_set() handles symbol arguments correctly (edge case)"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    y = Symbol('y')
    c = Contains(y, S.Reals)
    result = c.as_set()
    return type(result).__name__


def probe_13_contains_complex_number_set():
    """O04: For Contains(x, S.Complexes), as_set() returns S.Complexes"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Complexes)
    result = c.as_set()
    return type(result).__name__


def probe_14_contains_finite_set():
    """O04: For Contains(x, FiniteSet(1,2,3)), as_set() returns the FiniteSet"""
    from sympy import Contains, Symbol, FiniteSet
    x = Symbol('x')
    fs = FiniteSet(1, 2, 3)
    c = Contains(x, fs)
    result = c.as_set()
    return type(result).__name__


def probe_15_contains_interval():
    """O04: For Contains(x, Interval(0,1)), as_set() returns the Interval"""
    from sympy import Contains, Symbol, Interval
    x = Symbol('x')
    i = Interval(0, 1)
    c = Contains(x, i)
    result = c.as_set()
    return type(result).__name__


def probe_16_contains_as_set_returns_same_object():
    """O03/O04: For Contains(x, S.Reals), as_set() returns the exact same Reals object"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    result = c.as_set()
    # Check identity, not just equality
    return result is S.Reals


def probe_17_contains_as_set_returns_same_integers_object():
    """O04: For Contains(x, S.Integers), as_set() returns the exact same Integers object"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Integers)
    result = c.as_set()
    return result is S.Integers


def probe_18_contains_with_eval_false():
    """O01: Contains.as_set() works even when eval=False is used in construction"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    # Contains with evaluate=False should still have working as_set
    c = Contains(x, S.Reals, evaluate=False)
    result = c.as_set()
    return type(result).__name__


def probe_19_contains_nested_boolean():
    """O05: Contains inside And/Or still works with existing as_set implementations"""
    from sympy import And, Contains, S, Symbol
    x = Symbol('x')
    # This tests interaction between Contains and other boolean types
    try:
        cond = And(Contains(x, S.Reals), x > 0)
        result = cond.as_set()
        return type(result).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"


def probe_20_contains_as_relational_call():
    """O02: The returned Set's as_relational method can be called with a symbol argument"""
    from sympy import S, Contains, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    s = c.as_set()
    try:
        # Try to call as_relational with x
        relational = s.as_relational(x)
        return type(relational).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"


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
