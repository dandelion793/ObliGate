def probe_01_sympify_error_in_eq():
    """O01: __eq__ in sympy/core/basic.py should return NotImplemented instead of False at line 316 when _sympify(other) raises SympifyError"""
    from sympy.core.basic import Basic
    from sympy.core.sympify import SympifyError
    
    # Create a basic instance
    b = Basic()
    
    # Try to compare with something that cannot be sympified
    # Using a lambda that will raise SympifyError when _sympify is called
    class Unsympifiable:
        pass
    
    result = b.__eq__(Unsympifiable())
    return result


def probe_02_type_mismatch_in_eq():
    """O02: __eq__ in sympy/core/basic.py should return NotImplemented instead of False at line 319 when type(self) != type(other) after _sympify succeeds but types differ"""
    from sympy.core.basic import Basic
    from sympy.core.numbers import Integer
    
    # Create basic and integer instances
    b = Basic()
    i = Integer(5)
    
    # They have different types, so this should trigger the type mismatch path
    result = b.__eq__(i)
    return result


def probe_03_ne_preserves_behavior():
    """O03: __ne__ in sympy/core/basic.py should preserve existing behavior by returning not self.__eq__(other)"""
    from sympy.core.basic import Basic
    
    b = Basic()
    
    # Test with same object (should be True for __eq__, so __ne__ should be False)
    result_same = b.__ne__(b)
    
    # Test with unsympifiable object - behavior depends on whether __eq__ returns NotImplemented or False
    class Unsympifiable:
        pass
    
    result_unsympifiable = b.__ne__(Unsympifiable())
    
    return (result_same, result_unsympifiable)


def probe_04_ge_sympify_error():
    """O04: __ge__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy.core.basic import Basic
    
    # Create an Expr instance (we need to use a concrete subclass since Expr is abstract)
    # Use Basic as a proxy since it's the base, but we need something that inherits from Expr
    # Since we can't instantiate Expr directly, let's try with a simple number that inherits from Expr
    try:
        from sympy.core.numbers import Integer
        expr = Integer(5)
        
        class Unsympifiable:
            pass
        
        # This should trigger the _sympify error path in __ge__
        result = expr.__ge__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_05_le_sympify_error():
    """O04: __le__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy.core.numbers import Integer
    
    try:
        expr = Integer(5)
        
        class Unsympifiable:
            pass
        
        result = expr.__le__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_06_gt_sympify_error():
    """O04: __gt__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy.core.numbers import Integer
    
    try:
        expr = Integer(5)
        
        class Unsympifiable:
            pass
        
        result = expr.__gt__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_07_lt_sympify_error():
    """O04: __lt__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy.core.numbers import Integer
    
    try:
        expr = Integer(5)
        
        class Unsympifiable:
            pass
        
        result = expr.__lt__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_08_eq_success_case():
    """O05: All rich comparison methods should maintain backward compatibility for cases where they currently succeed"""
    from sympy.core.basic import Basic
    from sympy.core.numbers import Integer
    
    # Two Basic instances with same hashable content
    b1 = Basic()
    b2 = Basic()
    
    # They should be equal
    result_eq = b1.__eq__(b2)
    
    # Two different types that can be compared (Integer and Basic)
    # But this might not work as expected, so use two Integers
    i1 = Integer(5)
    i2 = Integer(5)
    
    result_int_eq = i1.__eq__(i2)
    
    return (result_eq, result_int_eq)


def probe_09_ne_with_notimplemented():
    """O03 [A vs C vs D]: __ne__ behavior when __eq__ returns NotImplemented"""
    from sympy.core.basic import Basic
    
    b = Basic()
    
    class Unsympifiable:
        pass
    
    # Get __eq__ result first
    eq_result = b.__eq__(Unsympifiable())
    
    # Then get __ne__ result
    ne_result = b.__ne__(Unsympifiable())
    
    return (eq_result, ne_result)


def probe_10_ge_with_notimplemented():
    """O04 [A vs D]: __ge__ behavior when _sympify fails - check if returns NotImplemented vs raises exception"""
    from sympy.core.numbers import Integer
    
    i = Integer(5)
    
    class Unsympifiable:
        pass
    
    try:
        result = i.__ge__(Unsympifiable())
        return ("returned", result)
    except Exception as e:
        return ("raised", type(e).__name__)


def probe_11_comparison_delegation():
    """PRESERVE: Verify that successful comparisons still work (same-type equality)"""
    from sympy.core.basic import Basic
    
    b1 = Basic()
    b2 = Basic()
    
    # Should be True for identical Basic instances
    return b1.__eq__(b2)


def probe_12_comparison_delegation_different_types():
    """PRESERVE: Verify that cross-type comparisons that work still work"""
    from sympy.core.numbers import Integer
    from sympy.core.symbol import Symbol
    
    i = Integer(5)
    s = Symbol('x')
    
    # This should work and return False (different types, no special handling)
    try:
        result = i.__eq__(s)
        return ("success", result)
    except Exception as e:
        return ("failed", type(e).__name__)


def probe_13_expr_comparison_success():
    """PRESERVE: Verify that Expr comparisons with valid numbers still work"""
    from sympy.core.numbers import Integer
    
    i = Integer(5)
    
    # Compare with another integer
    result = i.__ge__(Integer(3))
    return result


def probe_14_basic_ne_identity():
    """PRESERVE: __ne__ with identical objects should return False"""
    from sympy.core.basic import Basic
    
    b = Basic()
    return b.__ne__(b)


def probe_15_basic_eq_none():
    """O01 [A vs B vs C vs D]: __eq__ with None (should trigger SympifyError)"""
    from sympy.core.basic import Basic
    
    b = Basic()
    
    try:
        result = b.__eq__(None)
        return ("returned", result)
    except Exception as e:
        return ("raised", type(e).__name__)


def probe_16_integer_eq_unsympifiable():
    """O01 [B vs C vs D]: Integer.__eq__ with unsympifiable should return NotImplemented"""
    from sympy.core.numbers import Integer
    
    i = Integer(5)
    
    class Unsympifiable:
        pass
    
    try:
        result = i.__eq__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_17_number_symbol_eq_unsympifiable():
    """O01 [B vs C]: NumberSymbol.__eq__ with unsympifiable should return NotImplemented"""
    try:
        from sympy.core.numbers import Pi
        
        class Unsympifiable:
            pass
        
        result = Pi.__eq__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_18_float_comparison_error():
    """O04 [C vs D]: Float.__gt__ with unsympifiable should return NotImplemented"""
    try:
        from sympy.core.numbers import Float
        
        f = Float(3.14)
        
        class Unsympifiable:
            pass
        
        result = f.__gt__(Unsympifiable())
        return result
    except Exception as e:
        return type(e).__name__


def probe_19_relational_delegation():
    """O06: Check if relational operations handle NotImplemented correctly"""
    try:
        from sympy.core.relational import Ge
        from sympy.core.numbers import Integer
        
        # This tests the relational infrastructure that may be modified in Patch D
        # Create a GreaterThan expression
        result = Ge(Integer(5), Integer(3))
        return ("created", str(type(result)))
    except Exception as e:
        return ("failed", type(e).__name__)


def probe_20_basic_eq_self():
    """PRESERVE: __eq__ with self should return True"""
    from sympy.core.basic import Basic
    
    b = Basic()
    return b.__eq__(b)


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
