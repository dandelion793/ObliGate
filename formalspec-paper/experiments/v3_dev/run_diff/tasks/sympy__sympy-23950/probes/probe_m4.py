def probe_01_returns_set_object():
    """O01: Contains.as_set() should return a proper Set object (not a BooleanFunction)
    O01 [A vs C vs D]: Patch A/B define _eval_as_set (not as_set), so unchanged code and Patch C/D will return set; A/B will raise AttributeError"""
    from sympy import Contains, S
    from sympy.core import Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        # Check if it's a Set instance (not BooleanFunction)
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'type': type(result).__name__, 'is_set': is_set, 'is_boolean': hasattr(result, 'is_Boolean')}
    except AttributeError:
        return {'error': 'AttributeError', 'has_as_set': hasattr(c, 'as_set')}


def probe_02_has_as_relational():
    """O02: The returned Set object should have an as_relational method that can be called with a symbol argument
    O02 [A vs C vs D]: Patch A/B don't implement as_set, so call fails; C/D implement as_set returning set which should have as_relational"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        s = c.as_set()
        # Check if as_relational exists and is callable
        has_method = hasattr(s, 'as_relational') and callable(getattr(s, 'as_relational'))
        if has_method:
            try:
                rel = s.as_relational(x)
                return {'has_as_relational': True, 'relational_type': type(rel).__name__}
            except Exception as e:
                return {'has_as_relational': True, 'relational_error': type(e).__name__}
        else:
            return {'has_as_relational': False}
    except AttributeError:
        return {'error': 'AttributeError', 'method_missing': 'as_set'}


def probe_03_reals_as_set():
    """O03: For Contains(x, Reals), as_set() should return Reals (the set itself)
    O03 [A vs C vs D]: Patch A/B don't implement as_set so fail; C/D should return S.Reals exactly"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        # Compare identity with S.Reals
        is_reals = result is S.Reals
        return {'is_reals': is_reals, 'type': type(result).__name__}
    except AttributeError:
        return {'error': 'AttributeError'}


def probe_04_integers_as_set():
    """O04: For Contains(x, S.Integers), as_set() should return S.Integers
    O04 [A vs C vs D]: Same pattern as O03 but for Integers"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Integers)
    try:
        result = c.as_set()
        is_integers = result is S.Integers
        return {'is_integers': is_integers, 'type': type(result).__name__}
    except AttributeError:
        return {'error': 'AttributeError'}


def probe_05_preserve_eq_as_set():
    """PRESERVE: Eq.as_set() should continue to work (existing functionality)
    PRESERVE [all patches]: This tests that other Boolean expressions like Eq are unaffected"""
    from sympy import Eq, S, Symbol
    x = Symbol('x')
    eq = Eq(x, 1)
    try:
        result = eq.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'works': True, 'is_set': is_set, 'type': type(result).__name__}
    except Exception as e:
        return {'works': False, 'error': type(e).__name__}


def probe_06_preserve_and_as_set():
    """PRESERVE: And.as_set() should continue to work (existing functionality)
    PRESERVE [all patches]: Tests And expression behavior remains unchanged"""
    from sympy import And, S, Symbol
    x = Symbol('x')
    and_expr = And(x > 0, x < 1)
    try:
        result = and_expr.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'works': True, 'is_set': is_set, 'type': type(result).__name__}
    except Exception as e:
        return {'works': False, 'error': type(e).__name__}


def probe_07_preserve_or_as_set():
    """PRESERVE: Or.as_set() should continue to work (existing functionality)
    PRESERVE [all patches]: Tests Or expression behavior remains unchanged"""
    from sympy import Or, S, Symbol
    x = Symbol('x')
    or_expr = Or(x < 0, x > 1)
    try:
        result = or_expr.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'works': True, 'is_set': is_set, 'type': type(result).__name__}
    except Exception as e:
        return {'works': False, 'error': type(e).__name__}


def probe_08_no_notimplementederror():
    """O06: Contains.as_set() should not raise NotImplementedError but should return appropriate set
    O06 [A vs C vs D]: Unchanged code raises NotImplementedError; Patch C/D replace it; Patch A/B add _eval_as_set but not as_set"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        return {'raised_notimpl': False, 'result_type': type(result).__name__}
    except NotImplementedError:
        return {'raised_notimpl': True}
    except AttributeError:
        return {'raised_notimpl': False, 'raised_attr': True}


def probe_09_piecewise_integration():
    """O01/O02/O03/O04/O06: Test the original failing case from the issue
    O09 [A vs C vs D]: The Piecewise construction that failed should now work with C/D patches"""
    from sympy import Piecewise, Contains, S, Symbol
    x = Symbol('x')
    try:
        # This should not raise AttributeError about as_relational anymore
        pw = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # If it succeeds, check if we can get the condition's set representation
        cond = pw.args[0].cond
        set_rep = cond.as_set()
        from sympy.sets.sets import Set
        return {'success': True, 'set_type': type(set_rep).__name__, 'is_set': isinstance(set_rep, Set)}
    except AttributeError as e:
        if 'as_relational' in str(e):
            return {'success': False, 'as_relational_error': True}
        else:
            return {'success': False, 'other_attr_error': str(e)}
    except NotImplementedError:
        return {'success': False, 'not_implemented': True}
    except Exception as e:
        return {'success': False, 'other_error': type(e).__name__}


def probe_10_contains_args_access():
    """O03/O04: Verify that as_set returns the second argument (the set) from Contains args
    O10 [A vs C vs D]: All patches that implement as_set should return self.args[1]"""
    from sympy import Contains, S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        # Get the set argument directly
        set_arg = c.args[1]
        same_identity = result is set_arg
        return {'same_identity': same_identity, 'result_is_arg1': result is c.args[1]}
    except AttributeError:
        return {'error': 'AttributeError'}


def probe_11_nested_contains():
    """O01/O06: Test Contains inside nested boolean expressions
    O11 [A vs C vs D]: Complex containment scenarios should work with proper as_set implementation"""
    from sympy import Contains, And, S, Symbol
    x = Symbol('x')
    # Contains inside And
    expr = And(Contains(x, S.Reals), x > 0)
    try:
        result = expr.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'works': True, 'is_set': is_set, 'type': type(result).__name__}
    except NotImplementedError:
        return {'works': False, 'not_implemented': True}
    except AttributeError:
        return {'works': False, 'attr_error': True}
    except Exception as e:
        return {'works': False, 'other_error': type(e).__name__}


def probe_12_empty_set_handling():
    """O01/O06: Test Contains with EmptySet - edge case
    O12 [A vs C vs D]: Should handle empty sets gracefully"""
    from sympy import Contains, S, Symbol, EmptySet
    x = Symbol('x')
    c = Contains(x, EmptySet)
    try:
        result = c.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        return {'works': True, 'is_set': is_set, 'type': type(result).__name__}
    except NotImplementedError:
        return {'works': False, 'not_implemented': True}
    except AttributeError:
        return {'works': False, 'attr_error': True}
    except Exception as e:
        return {'works': False, 'other_error': type(e).__name__}


def probe_13_symbolic_set():
    """O03/O04: Test with symbolic set parameter (not just S.Reals/S.Integers)
    O13 [A vs C vs D]: Should work with any Set instance"""
    from sympy import Contains, Symbol, Interval
    x = Symbol('x')
    interval = Interval(0, 1)
    c = Contains(x, interval)
    try:
        result = c.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        same_identity = result is interval
        return {'works': True, 'is_set': is_set, 'same_identity': same_identity}
    except NotImplementedError:
        return {'works': False, 'not_implemented': True}
    except AttributeError:
        return {'works': False, 'attr_error': True}
    except Exception as e:
        return {'works': False, 'other_error': type(e).__name__}


def probe_14_eval_method_interaction():
    """O01/O06: Test interaction with Contains.eval() which may return non-Contains
    O14 [A vs C vs D]: as_set should be callable even when eval returns boolean"""
    from sympy import Contains, S, Symbol, Integer
    # This should evaluate to True/False, not Contains
    c = Contains(Integer(2), S.Integers)
    try:
        # c is now S.true or S.false, not Contains
        if hasattr(c, 'as_set'):
            result = c.as_set()
            return {'has_as_set': True, 'result_type': type(result).__name__}
        else:
            return {'has_as_set': False, 'type': type(c).__name__}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_15_complex_condition():
    """O01/O06: Test Contains with complex set like Union
    O15 [A vs C vs D]: Should handle Union of sets"""
    from sympy import Contains, S, Symbol, Union, Interval
    x = Symbol('x')
    union_set = Union(Interval(0, 1), Interval(2, 3))
    c = Contains(x, union_set)
    try:
        result = c.as_set()
        from sympy.sets.sets import Set
        is_set = isinstance(result, Set)
        same_identity = result is union_set
        return {'works': True, 'is_set': is_set, 'same_identity': same_identity}
    except NotImplementedError:
        return {'works': False, 'not_implemented': True}
    except AttributeError:
        return {'works': False, 'attr_error': True}
    except Exception as e:
        return {'works': False, 'other_error': type(e).__name__}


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
