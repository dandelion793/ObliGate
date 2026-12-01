def probe_01_eq_sympify_error():
    """O01: __eq__ in sympy/core/basic.py should return NotImplemented instead of False at line 316 when _sympify(other) raises SympifyError"""
    from sympy.core.basic import Basic
    from sympy.core.sympify import SympifyError
    # Create a Basic instance
    b = Basic()
    # Try to compare with something that cannot be sympified (e.g., a list)
    try:
        result = b.__eq__([1, 2, 3])
        return result
    except SympifyError:
        # If SympifyError is raised during __eq__, that's not the expected behavior
        # but we observe what happens
        return "SympifyError_raised"
    except Exception as e:
        return type(e).__name__


def probe_02_eq_type_mismatch():
    """O02: __eq__ in sympy/core/basic.py should return NotImplemented instead of False at line 319 when type(self) != type(other) after _sympify succeeds but types differ"""
    from sympy.core.basic import Basic
    from sympy import Integer
    # Create a Basic instance and an Integer (different types)
    b = Basic()
    i = Integer(5)
    # This should trigger the type mismatch path after successful sympify
    result = b.__eq__(i)
    return result


def probe_03_ne_preserves_behavior():
    """PRESERVE: __ne__ in sympy/core/basic.py should preserve existing behavior by returning not self.__eq__(other)"""
    from sympy.core.basic import Basic
    # Create two different Basic instances
    b1 = Basic()
    b2 = Basic()
    # Check that __ne__ returns the logical negation of __eq__
    eq_result = b1.__eq__(b2)
    ne_result = b1.__ne__(b2)
    return (eq_result, ne_result)


def probe_04_lt_sympify_error():
    """O04: __lt__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    # Create an Expr instance (we need a concrete subclass; use Integer as it inherits from Expr)
    from sympy import Integer
    e = Integer(5)
    # Try to compare with something that cannot be sympified
    try:
        result = e.__lt__([1, 2, 3])
        return result
    except TypeError as te:
        if "Invalid comparison" in str(te):
            return "TypeError_raised"
        else:
            return f"OtherTypeError: {str(te)}"
    except Exception as e:
        return type(e).__name__


def probe_05_le_sympify_error():
    """O04: __le__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy import Integer
    e = Integer(5)
    try:
        result = e.__le__([1, 2, 3])
        return result
    except TypeError as te:
        if "Invalid comparison" in str(te):
            return "TypeError_raised"
        else:
            return f"OtherTypeError: {str(te)}"
    except Exception as e:
        return type(e).__name__


def probe_06_gt_sympify_error():
    """O04: __gt__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy import Integer
    e = Integer(5)
    try:
        result = e.__gt__([1, 2, 3])
        return result
    except TypeError as te:
        if "Invalid comparison" in str(te):
            return "TypeError_raised"
        else:
            return f"OtherTypeError: {str(te)}"
    except Exception as e:
        return type(e).__name__


def probe_07_ge_sympify_error():
    """O04: __ge__ in sympy/core/expr.py should return NotImplemented instead of raising TypeError when _sympify(other) fails"""
    from sympy.core.expr import Expr
    from sympy import Integer
    e = Integer(5)
    try:
        result = e.__ge__([1, 2, 3])
        return result
    except TypeError as te:
        if "Invalid comparison" in str(te):
            return "TypeError_raised"
        else:
            return f"OtherTypeError: {str(te)}"
    except Exception as e:
        return type(e).__name__


def probe_08_eq_same_type_success():
    """PRESERVE: All rich comparison methods should maintain backward compatibility for cases where they currently succeed (e.g., when _sympify succeeds and comparisons are valid)"""
    from sympy.core.basic import Basic
    # Create two identical Basic instances
    b1 = Basic()
    b2 = Basic()
    # They should be equal
    result = b1.__eq__(b2)
    return result


def probe_09_eq_different_type_success():
    """PRESERVE: __eq__ should still return False for different types when _sympify succeeds and types differ (but before the change, this was handled by the type check)"""
    from sympy.core.basic import Basic
    from sympy import Symbol
    # Basic and Symbol are different types, but Symbol can be sympified
    b = Basic()
    s = Symbol('x')
    # This should go through the type check path and return False (or NotImplemented after change)
    result = b.__eq__(s)
    return result


def probe_10_eq_reflected_delegation():
    """O06: The change should preserve the existing behavior that NotImplemented is returned for unsupported types rather than False, enabling proper delegation to reflected methods on other objects"""
    from sympy.core.basic import Basic
    # Create a Basic instance
    b = Basic()
    # We'll create a simple custom class that implements __eq__ to test delegation
    class CustomClass:
        def __eq__(self, other):
            return "custom_eq_called"
    custom = CustomClass()
    # Before the change: b.__eq__(custom) returns False, so custom.__eq__(b) is not called
    # After the change: b.__eq__(custom) returns NotImplemented, so Python calls custom.__eq__(b)
    # We can't directly observe the delegation, but we can check what b.__eq__(custom) returns
    try:
        result = b.__eq__(custom)
        return result
    except Exception as e:
        return type(e).__name__


def probe_11_eq_pow_special_case():
    """PRESERVE: __eq__ should handle the Pow special case correctly (issue 6100)"""
    from sympy import Pow, Symbol, Integer
    from sympy.core.basic import Basic
    # Test the Pow special case: a**1.0 == a
    x = Symbol('x')
    p = Pow(x, Integer(1))
    # Compare with x (same as p.base)
    result = p.__eq__(x)
    return result


def probe_12_eq_none_input():
    """O01/O02: __eq__ behavior with None input (edge case for SympifyError and type checking)"""
    from sympy.core.basic import Basic
    b = Basic()
    try:
        result = b.__eq__(None)
        return result
    except Exception as e:
        return type(e).__name__


def probe_13_lt_valid_comparison():
    """PRESERVE: __lt__ should work for valid comparisons (e.g., Integer < Integer)"""
    from sympy import Integer
    a = Integer(3)
    b = Integer(5)
    try:
        result = a.__lt__(b)
        return result
    except Exception as e:
        return type(e).__name__


def probe_14_eq_string_input():
    """O01: __eq__ with string that cannot be sympified"""
    from sympy.core.basic import Basic
    b = Basic()
    try:
        result = b.__eq__("invalid_string")
        return result
    except Exception as e:
        return type(e).__name__


def probe_15_eq_custom_object_no_sympify():
    """O01: __eq__ with custom object that raises SympifyError"""
    from sympy.core.basic import Basic
    from sympy.core.sympify import SympifyError
    class BadObject:
        pass
    b = Basic()
    # SympifyError will be raised when trying to sympify BadObject
    try:
        result = b.__eq__(BadObject())
        return result
    except SympifyError:
        return "SympifyError_caught_in_probe"
    except Exception as e:
        return type(e).__name__


def probe_16_ne_with_notimplemented():
    """O03: __ne__ should work correctly when __eq__ returns NotImplemented"""
    from sympy.core.basic import Basic
    # Create two Basic instances of different types to trigger NotImplemented in __eq__
    b1 = Basic()
    # We need another type that's not Basic - use a simple object
    class OtherType:
        pass
    other = OtherType()
    # First get __eq__ result
    eq_result = b1.__eq__(other)
    # Then __ne__ should be not eq_result
    ne_result = b1.__ne__(other)
    return (eq_result, ne_result)


def probe_17_ge_valid_comparison():
    """PRESERVE: __ge__ should work for valid comparisons"""
    from sympy import Integer
    a = Integer(5)
    b = Integer(3)
    try:
        result = a.__ge__(b)
        return result
    except Exception as e:
        return type(e).__name__


def probe_18_eq_self():
    """PRESERVE: __eq__ should return True when comparing with self"""
    from sympy.core.basic import Basic
    b = Basic()
    result = b.__eq__(b)
    return result


def probe_19_lt_complex_unsupported():
    """O04: __lt__ with complex number that triggers the complex check (not SympifyError)"""
    from sympy import Integer, I
    e = Integer(5)
    # Complex numbers are not supported in ordering comparisons
    try:
        result = e.__lt__(I)
        return result
    except TypeError as te:
        if "Invalid comparison of complex" in str(te):
            return "ComplexTypeError"
        else:
            return f"OtherTypeError: {str(te)}"
    except Exception as e:
        return type(e).__name__


def probe_20_eq_nan():
    """PRESERVE: __eq__ behavior with NaN (should not crash, and should follow current logic)"""
    from sympy import nan
    from sympy.core.basic import Basic
    b = Basic()
    try:
        result = b.__eq__(nan)
        return result
    except Exception as e:
        return type(e).__name__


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
