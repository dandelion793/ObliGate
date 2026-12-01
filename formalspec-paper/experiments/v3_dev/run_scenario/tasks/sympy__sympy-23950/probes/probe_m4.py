import sys
from io import StringIO
from contextlib import redirect_stderr, redirect_stdout

def probe_01_contains_as_set_returns_set():
    """O01: as_set method in sympy/sets/contains.py should return a proper Set object (not a BooleanFunction) when called on a Contains instance"""
    from sympy import S, Contains
    from sympy.sets.contains import Contains as ContainsClass
    c = ContainsClass(S.Symbol('x'), S.Reals)
    result = c.as_set()
    return type(result).__name__

def probe_02_contains_as_set_has_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Reals)
    s = c.as_set()
    # Check if as_relational exists and can be called
    try:
        rel = s.as_relational(x)
        return type(rel).__name__
    except AttributeError:
        return "no_as_relational"
    except Exception:
        return "other_error"

def probe_03_contains_reals_as_set_returns_reals():
    """O03: For Contains(x, Reals), as_set() should return Reals (the set itself), not Contains(x, Reals)"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Reals)
    result = c.as_set()
    return type(result).__name__ == "Reals"

def probe_04_contains_integers_as_set_returns_integers():
    """O04: For Contains(x, S.Integers), as_set() should return S.Integers"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Integers)
    result = c.as_set()
    return type(result).__name__ == "Integers"

def probe_05_piecewise_contains_no_attribute_error():
    """O05: The behavior must preserve existing functionality for other Boolean expressions like Eq, And, Or which already have working as_set implementations - tested via Piecewise with Contains"""
    from sympy import S, Contains, Piecewise, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    # This should not raise AttributeError: 'Contains' object has no attribute 'as_relational'
    try:
        # Try to create the Piecewise that was failing in the change request
        result = Piecewise((6, ContainsClass(x, S.Reals)), (7, True))
        # If we get here without exception, check if it's a Piecewise instance
        return type(result).__name__ == "Piecewise"
    except AttributeError as e:
        if "'Contains' object has no attribute 'as_relational'" in str(e):
            return "attribute_error_present"
        else:
            return f"other_attribute_error_{type(e).__name__}"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"

def probe_06_contains_as_set_no_notimplementederror():
    """O06: The Contains.as_set() method should not raise NotImplementedError but should return the appropriate set object"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Reals)
    try:
        result = c.as_set()
        # Check if it's a Set instance
        from sympy.sets.sets import Set
        return isinstance(result, Set)
    except NotImplementedError:
        return False
    except Exception:
        return "other_exception"

def probe_07_contains_as_set_returns_set_instance():
    """PRESERVE: For Contains(x, Reals), as_set() should return a Set object, not a BooleanFunction"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    from sympy.sets.sets import Set
    from sympy.logic.boolalg import BooleanFunction
    x = Symbol('x')
    c = ContainsClass(x, S.Reals)
    result = c.as_set()
    return isinstance(result, Set) and not isinstance(result, BooleanFunction)

def probe_08_eq_as_set_still_works():
    """PRESERVE: The behavior must preserve existing functionality for other Boolean expressions like Eq, And, Or which already have working as_set implementations"""
    from sympy import Eq, S, Symbol
    x = Symbol('x')
    eq = Eq(x, 1)
    try:
        result = eq.as_set()
        from sympy.sets.sets import Set
        return isinstance(result, Set)
    except Exception:
        return "eq_as_set_failed"

def probe_09_and_as_set_still_works():
    """PRESERVE: The behavior must preserve existing functionality for other Boolean expressions like Eq, And, Or which already have working as_set implementations"""
    from sympy import And, S, Symbol
    x = Symbol('x')
    y = Symbol('y')
    and_expr = And(x > 0, y < 1)
    try:
        result = and_expr.as_set()
        from sympy.sets.sets import Set
        return isinstance(result, Set)
    except Exception:
        return "and_as_set_failed"

def probe_10_or_as_set_still_works():
    """PRESERVE: The behavior must preserve existing functionality for other Boolean expressions like Eq, And, Or which already have working as_set implementations"""
    from sympy import Or, S, Symbol
    x = Symbol('x')
    y = Symbol('y')
    or_expr = Or(x > 0, y < 1)
    try:
        result = or_expr.as_set()
        from sympy.sets.sets import Set
        return isinstance(result, Set)
    except Exception:
        return "or_as_set_failed"

def probe_11_contains_reals_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument - specific test with Reals"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Reals)
    s = c.as_set()
    try:
        rel = s.as_relational(x)
        # Should return a relational expression
        from sympy.core.relational import Relational
        return isinstance(rel, Relational)
    except Exception:
        return "as_relational_failed"

def probe_12_contains_integers_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument - specific test with Integers"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c = ContainsClass(x, S.Integers)
    s = c.as_set()
    try:
        rel = s.as_relational(x)
        # Should return a relational expression
        from sympy.core.relational import Relational
        return isinstance(rel, Relational)
    except Exception:
        return "as_relational_failed_integers"

def probe_13_contains_as_set_returns_correct_set():
    """O03/O04: For Contains(x, Reals) and Contains(x, S.Integers), as_set() should return the appropriate set"""
    from sympy import S, Contains, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    c1 = ContainsClass(x, S.Reals)
    c2 = ContainsClass(x, S.Integers)
    s1 = c1.as_set()
    s2 = c2.as_set()
    return (type(s1).__name__, type(s2).__name__)

def probe_14_piecewise_with_contains_works():
    """O05: Piecewise with Contains should work without AttributeError"""
    from sympy import S, Contains, Piecewise, Symbol
    from sympy.sets.contains import Contains as ContainsClass
    x = Symbol('x')
    try:
        # This is the exact example from the change request that was failing
        result = Piecewise((6, ContainsClass(x, S.Reals)), (7, True))
        # If we get here, the Piecewise was created successfully
        # Check if it has the expected structure
        return len(result.args) == 2
    except AttributeError as e:
        if "'Contains' object has no attribute 'as_relational'" in str(e):
            return "contains_as_relational_missing"
        return f"attribute_error_{str(e)[:50]}"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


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
