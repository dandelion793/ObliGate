def probe_01_contains_as_set_returns_contains():
    """PRESERVE: Contains.as_set() currently raises NotImplementedError"""
    from sympy.sets.contains import Contains
    from sympy import S
    try:
        result = Contains(S(1), S.Reals).as_set()
        return type(result).__name__
    except NotImplementedError:
        return "NotImplementedError"
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_02_contains_as_set_direct_call():
    """PRESERVE: Direct call to as_set on Contains instance should not return a set"""
    from sympy.sets.contains import Contains
    from sympy import S
    c = Contains(S(1), S.Reals)
    try:
        result = c.as_set()
        return {"type": type(result).__name__, "has_as_relational": hasattr(result, "as_relational")}
    except Exception as e:
        return {"exception": type(e).__name__}


def probe_03_piecewise_contains_in_condition():
    """O03: Piecewise with Contains condition should not crash in eval due to missing as_relational"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        # This should trigger the AttributeError in unchanged code
        p = Piecewise((6, Contains(x, S.Reals)), (7, True))
        return "success"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "AttributeError_as_relational_missing"
        else:
            return f"AttributeError_other: {str(e)}"
    except Exception as e:
        return f"OtherException: {type(e).__name__}"


def probe_04_contains_eval_returns_boolean():
    """PRESERVE: Contains.eval() should return boolean for concrete cases"""
    from sympy.sets.contains import Contains
    from sympy import S
    try:
        result = Contains(2, S.Integers).eval(2, S.Integers)
        return {"type": type(result).__name__, "value": bool(result) if result is not None else None}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_05_contains_symbolic_eval():
    """PRESERVE: Contains.eval() should return Contains instance for symbolic cases"""
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        result = Contains(x, S.Reals).eval(x, S.Reals)
        return {"type": type(result).__name__, "is_contains": isinstance(result, Contains)}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_06_piecewise_contains_with_true_condition():
    """O03: Piecewise with Contains condition should handle as_set() properly to avoid AttributeError"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        # This triggers the problematic code path in Piecewise.eval()
        # where c.as_set().as_relational(x) is called
        p = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # If fixed, this should not raise AttributeError
        return "no_attribute_error"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "as_relational_missing"
        else:
            return f"attribute_error_other: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_07_contains_as_set_on_concrete_instance():
    """O03: Contains.as_set() should return a proper Set object, not Contains"""
    from sympy.sets.contains import Contains
    from sympy import S
    c = Contains(1, S.Reals)
    try:
        result = c.as_set()
        return {"type": type(result).__name__, "is_set": hasattr(result, "is_Set")}
    except NotImplementedError:
        return "not_implemented"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_08_contains_as_set_on_symbolic_instance():
    """O03: Contains.as_set() on symbolic case should return appropriate set representation"""
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        result = c.as_set()
        return {"type": type(result).__name__, "is_set": hasattr(result, "is_Set")}
    except NotImplementedError:
        return "not_implemented"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_09_piecewise_contains_nested():
    """O03: Piecewise with nested Contains should not crash in evaluation"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        # More complex case with nested structure
        p = Piecewise((6, Contains(x, S.Reals)), (7, Contains(x, S.Integers)))
        return "nested_no_crash"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "nested_as_relational_missing"
        else:
            return f"nested_attribute_error_other: {str(e)}"
    except Exception as e:
        return f"nested_other_exception: {type(e).__name__}"


def probe_10_contains_contains_method():
    """PRESERVE: Set.contains() should return Contains for symbolic cases"""
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        result = S.Reals.contains(x)
        return {"type": type(result).__name__, "is_contains": isinstance(result, type(S.Reals.contains(1)))}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_11_contains_boolean_evaluation():
    """PRESERVE: Contains should evaluate to boolean when possible"""
    from sympy.sets.contains import Contains
    from sympy import S
    try:
        result = Contains(2, S.Integers)
        # Should evaluate to True
        return {"evaluated": bool(result), "type": type(result).__name__}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_12_piecewise_contains_true_branch():
    """O03: Piecewise with Contains condition should work when the condition is true"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        # Test with condition that evaluates to True
        p = Piecewise((6, Contains(2, S.Integers)), (7, True))
        return {"type": type(p).__name__, "args_count": len(p.args)}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_13_contains_as_set_signature():
    """O03: Contains.as_set() should have correct signature and behavior"""
    from sympy.sets.contains import Contains
    from sympy import S
    try:
        # Check if method exists and what it returns
        c = Contains(S(1), S.Reals)
        method = getattr(c, 'as_set', None)
        if method is None:
            return "no_as_set_method"
        try:
            result = method()
            return {"has_method": True, "result_type": type(result).__name__}
        except NotImplementedError:
            return {"has_method": True, "not_implemented": True}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_14_piecewise_contains_false_condition():
    """O03: Piecewise with Contains condition that evaluates to False should handle gracefully"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S
    try:
        # Contains(-2, Naturals) evaluates to False
        p = Piecewise((6, Contains(-2, S.Naturals)), (7, True))
        return {"type": type(p).__name__, "first_expr": p.args[0][0] if p.args else None}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_15_contains_as_set_docstring():
    """PRESERVE: Contains.as_set() docstring should indicate intended behavior"""
    from sympy.sets.contains import Contains
    try:
        doc = Contains.as_set.__doc__
        return {"has_doc": bool(doc), "doc_length": len(doc) if doc else 0}
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_16_piecewise_contains_multiple_conditions():
    """O03: Piecewise with multiple Contains conditions should not crash"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        p = Piecewise(
            (1, Contains(x, S.Reals)),
            (2, Contains(x, S.Integers)),
            (3, True)
        )
        return "multiple_conditions_handled"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "multiple_as_relational_missing"
        else:
            return f"multiple_attribute_error_other: {str(e)}"
    except Exception as e:
        return f"multiple_other_exception: {type(e).__name__}"


def probe_17_contains_as_set_return_value():
    """O03: Contains.as_set() should return a Set instance, not a BooleanFunction"""
    from sympy.sets.contains import Contains
    from sympy import S
    c = Contains(1, S.Reals)
    try:
        result = c.as_set()
        return {
            "type": type(result).__name__,
            "is_boolean_function": issubclass(type(result), type(Contains(1, S.Reals))),
            "is_set": hasattr(result, "is_Set") and result.is_Set is True
        }
    except NotImplementedError:
        return "not_implemented"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_18_piecewise_contains_with_simplify():
    """O03: Piecewise with Contains should work with simplify methods"""
    from sympy.functions.elementary.piecewise import Piecewise
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    try:
        p = Piecewise((6, Contains(x, S.Reals)), (7, True))
        # Try to access _eval_simplify or similar
        if hasattr(p, '_eval_simplify'):
            return "has_simplify_method"
        else:
            return "no_simplify_method"
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_19_contains_contains_property():
    """PRESERVE: Contains has expected properties like args and binary_symbols"""
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        return {
            "args_length": len(c.args),
            "has_binary_symbols": hasattr(c, "binary_symbols"),
            "binary_symbols_type": type(c.binary_symbols).__name__
        }
    except Exception as e:
        return f"Exception: {type(e).__name__}"


def probe_20_piecewise_contains_direct_as_set_call():
    """O03: Direct call to as_set on Contains within Piecewise context should be safe"""
    from sympy.sets.contains import Contains
    from sympy import S, Symbol
    x = Symbol('x')
    c = Contains(x, S.Reals)
    try:
        # This is what Piecewise.eval() tries to do
        set_result = c.as_set()
        if hasattr(set_result, 'as_relational'):
            relational = set_result.as_relational(x)
            return {"as_relational_success": True, "relational_type": type(relational).__name__}
        else:
            return {"as_relational_missing": True, "set_type": type(set_result).__name__}
    except NotImplementedError:
        return "as_set_not_implemented"
    except AttributeError as e:
        if "as_relational" in str(e):
            return "as_relational_attribute_error"
        else:
            return f"attribute_error_other: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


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
