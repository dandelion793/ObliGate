import tempfile
import os
import sys
from unittest import TestCase

def probe_01_simplelazyobject_int_support():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to the wrapped object's __int__ method"""
    from django.utils.functional import SimpleLazyObject
    
    # Create a lazy object wrapping an integer-like object
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(42))
    return int(lazy_obj)

def probe_02_integerfield_get_prep_value_simplelazyobject():
    """O01: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when get_prep_value() is called"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Create a lazy object wrapping an integer
    lazy_obj = SimpleLazyObject(lambda: 123)
    return field.get_prep_value(lazy_obj)

def probe_03_integerfield_to_python_simplelazyobject():
    """O02: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when to_python() is called"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Create a lazy object wrapping an integer
    lazy_obj = SimpleLazyObject(lambda: 456)
    return field.to_python(lazy_obj)

def probe_04_simplelazyobject_existing_magic_methods_preserved():
    """PRESERVE: SimpleLazyObject should continue to support all existing magic methods (__str__, __bool__, __bytes__, etc.) as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    # Test existing magic methods are preserved
    class StrBoolBytesWrapper:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return f"str_{self.value}"
        def __bool__(self):
            return bool(self.value)
        def __bytes__(self):
            return f"bytes_{self.value}".encode()
    
    lazy_obj = SimpleLazyObject(lambda: StrBoolBytesWrapper(42))
    return {
        'str': str(lazy_obj),
        'bool': bool(lazy_obj),
        'bytes': bytes(lazy_obj),
    }

def probe_05_integerfield_regular_values_preserved():
    """O04: Existing behavior for non-SimpleLazyObject values must be preserved (int() conversion should work as before for regular values)"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    
    # Test regular values still work
    return {
        'int': field.get_prep_value(789),
        'str': field.get_prep_value("123"),
        'float': field.get_prep_value(45.6),
    }

def probe_06_simplelazyobject_nested_subquery_scenario():
    """O01, O02, O03: Using SimpleLazyObject with a nested subquery annotation fails - the core scenario from the change request"""
    # We need to construct a minimal working version of the test case
    # Since we can't create real Django models in a probe without Django setup,
    # we'll focus on the specific error path that occurs in get_prep_value
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    # The error occurs when IntegerField.get_prep_value() is called on a SimpleLazyObject
    # and it tries to call int() on the SimpleLazyObject, which fails because __int__ is not implemented
    field = IntegerField()
    user = SimpleLazyObject(lambda: 123)  # Simulate User object with integer pk
    
    # This should work after the fix, but will raise TypeError before the fix
    return field.get_prep_value(user)

def probe_07_simplelazyobject_int_method_delegation():
    """O03: SimpleLazyObject __int__ should delegate to wrapped object's __int__"""
    from django.utils.functional import SimpleLazyObject
    
    # Test delegation to __int__ method
    class CustomInt:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value * 2
    
    lazy_obj = SimpleLazyObject(lambda: CustomInt(10))
    return int(lazy_obj)

def probe_08_simplelazyobject_non_int_wrapped_object():
    """O03: SimpleLazyObject __int__ should handle cases where wrapped object doesn't have __int__"""
    from django.utils.functional import SimpleLazyObject
    
    # Test behavior when wrapped object doesn't have __int__
    class NoIntObject:
        def __init__(self, value):
            self.value = value
    
    lazy_obj = SimpleLazyObject(lambda: NoIntObject(42))
    try:
        return int(lazy_obj)
    except TypeError as e:
        return str(e)

def probe_09_integerfield_to_python_with_lazy_string():
    """O02: IntegerField to_python should handle SimpleLazyObject wrapping string"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: "789")
    return field.to_python(lazy_obj)

def probe_10_simplelazyobject_bool_delegation():
    """PRESERVE: SimpleLazyObject __bool__ delegation should work"""
    from django.utils.functional import SimpleLazyObject
    
    class BoolWrapper:
        def __init__(self, value):
            self.value = value
        def __bool__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: BoolWrapper(True))
    return bool(lazy_obj)

def probe_11_integerfield_get_prep_value_with_lazy_none():
    """O01: IntegerField get_prep_value should handle SimpleLazyObject wrapping None"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: None)
    try:
        return field.get_prep_value(lazy_obj)
    except Exception as e:
        return type(e).__name__

def probe_12_simplelazyobject_str_delegation():
    """PRESERVE: SimpleLazyObject __str__ delegation should work"""
    from django.utils.functional import SimpleLazyObject
    
    class StrWrapper:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return f"str_{self.value}"
    
    lazy_obj = SimpleLazyObject(lambda: StrWrapper(42))
    return str(lazy_obj)

def probe_13_integerfield_to_python_with_lazy_int():
    """O02: IntegerField to_python should handle SimpleLazyObject wrapping int"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: 999)
    return field.to_python(lazy_obj)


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
