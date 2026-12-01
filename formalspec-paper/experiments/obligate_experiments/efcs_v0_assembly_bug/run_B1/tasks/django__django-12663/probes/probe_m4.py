def probe_b1g0_01_simplelazyobject_int_support():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to wrapped object's __int__"""
    from django.utils.functional import SimpleLazyObject
    
    # Create lazy object wrapping an int-like object
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(42))
    return int(lazy_obj)


def probe_b1g0_02_simplelazyobject_str_support():
    """PRESERVE: SimpleLazyObject should continue to support __str__ as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    class StrWrapper:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return f"str-{self.value}"
    
    lazy_obj = SimpleLazyObject(lambda: StrWrapper("test"))
    return str(lazy_obj)


def probe_b1g0_03_simplelazyobject_bool_support():
    """PRESERVE: SimpleLazyObject should continue to support __bool__ as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    class BoolWrapper:
        def __init__(self, value):
            self.value = value
        def __bool__(self):
            return bool(self.value)
    
    lazy_obj_true = SimpleLazyObject(lambda: BoolWrapper(True))
    lazy_obj_false = SimpleLazyObject(lambda: BoolWrapper(False))
    return [bool(lazy_obj_true), bool(lazy_obj_false)]


def probe_b1g0_04_integerfield_get_prep_value_simplelazyobject():
    """O01: IntegerField.get_prep_value should handle SimpleLazyObject by calling int() on wrapped object"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Wrap an int in SimpleLazyObject
    lazy_int = SimpleLazyObject(lambda: 42)
    result = field.get_prep_value(lazy_int)
    
    # Also test with a callable that returns int
    lazy_callable = SimpleLazyObject(lambda: 123)
    result2 = field.get_prep_value(lazy_callable)
    
    return [result, result2]


def probe_b1g0_05_integerfield_get_prep_value_simplelazyobject_none():
    """O01: IntegerField.get_prep_value should handle SimpleLazyObject that wraps None"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Wrap None in SimpleLazyObject
    lazy_none = SimpleLazyObject(lambda: None)
    result = field.get_prep_value(lazy_none)
    
    return result


def probe_b1g0_06_integerfield_to_python_simplelazyobject():
    """O02: IntegerField.to_python should handle SimpleLazyObject by calling int() on wrapped object"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Wrap an int in SimpleLazyObject
    lazy_int = SimpleLazyObject(lambda: 99)
    result = field.to_python(lazy_int)
    
    return result


def probe_b1g0_07_integerfield_to_python_simplelazyobject_string():
    """O01/O02: IntegerField should handle SimpleLazyObject wrapping string that converts to int"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Wrap a string in SimpleLazyObject
    lazy_str = SimpleLazyObject(lambda: "42")
    result = field.get_prep_value(lazy_str)
    
    return result


def probe_b1g0_08_integerfield_get_prep_value_regular_int():
    """PRESERVE: IntegerField.get_prep_value should work as before for regular int values"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    result = field.get_prep_value(42)
    return result


def probe_b1g0_09_integerfield_get_prep_value_regular_string():
    """PRESERVE: IntegerField.get_prep_value should work as before for regular string values"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    result = field.get_prep_value("123")
    return result


def probe_b1g0_10_simplelazyobject_int_with_exception():
    """O03: SimpleLazyObject.__int__ should raise appropriate exception when wrapped object doesn't support __int__"""
    from django.utils.functional import SimpleLazyObject
    
    class NoIntWrapper:
        pass
    
    lazy_no_int = SimpleLazyObject(lambda: NoIntWrapper())
    
    try:
        int(lazy_no_int)
        return "no_exception"
    except (TypeError, AttributeError):
        return "exception_raised"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_b1g0_11_integerfield_get_prep_value_simplelazyobject_model_instance():
    """O01: IntegerField.get_prep_value should handle SimpleLazyObject wrapping model instance with pk"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    from django.contrib.auth.models import User
    
    # We can't create a real User without DB setup, but we can test the pattern
    # Create a mock model-like object with pk attribute
    class MockModel:
        def __init__(self, pk_val):
            self.pk = pk_val
    
    field = IntegerField()
    lazy_model = SimpleLazyObject(lambda: MockModel(42))
    result = field.get_prep_value(lazy_model)
    
    return result


def probe_b1g0_12_simplelazyobject_nested_access():
    """O03: SimpleLazyObject should support nested __int__ access through proxies"""
    from django.utils.functional import SimpleLazyObject
    
    class NestedIntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value * 2
    
    # Create nested lazy objects
    inner = SimpleLazyObject(lambda: NestedIntWrapper(21))
    outer = SimpleLazyObject(lambda: inner)
    
    return int(outer)


def probe_b1g0_13_integerfield_get_prep_value_simplelazyobject_callable():
    """O01: IntegerField.get_prep_value should handle SimpleLazyObject with callable that returns int"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Callable that returns int
    lazy_callable = SimpleLazyObject(lambda: 42)
    result = field.get_prep_value(lazy_callable)
    
    return result


def probe_b1g0_14_simplelazyobject_multiple_calls():
    """PRESERVE: SimpleLazyObject should evaluate only once and cache the result"""
    from django.utils.functional import SimpleLazyObject
    
    call_count = 0
    
    def counting_func():
        nonlocal call_count
        call_count += 1
        return 42
    
    lazy_obj = SimpleLazyObject(counting_func)
    
    # Call int() multiple times
    int1 = int(lazy_obj)
    int2 = int(lazy_obj)
    int3 = int(lazy_obj)
    
    return [int1, int2, int3, call_count]


def probe_b1g0_15_integerfield_get_prep_value_simplelazyobject_zero():
    """O01: IntegerField.get_prep_value should handle SimpleLazyObject wrapping zero"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    lazy_zero = SimpleLazyObject(lambda: 0)
    result = field.get_prep_value(lazy_zero)
    
    return result


def probe_b1g0_16_simplelazyobject_int_with_negative():
    """O03: SimpleLazyObject.__int__ should handle negative numbers correctly"""
    from django.utils.functional import SimpleLazyObject
    
    class NegativeWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_neg = SimpleLazyObject(lambda: NegativeWrapper(-42))
    return int(lazy_neg)


def probe_b1g0_17_integerfield_to_python_simplelazyobject_none():
    """O02: IntegerField.to_python should handle SimpleLazyObject wrapping None"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    lazy_none = SimpleLazyObject(lambda: None)
    result = field.to_python(lazy_none)
    
    return result


def probe_b1g0_18_simplelazyobject_int_with_float_like():
    """O03: SimpleLazyObject.__int__ should handle objects that return float from __int__"""
    from django.utils.functional import SimpleLazyObject
    
    class FloatIntWrapper:
        def __int__(self):
            return 42.5  # This should be converted to int(42.5) = 42
    
    lazy_float = SimpleLazyObject(lambda: FloatIntWrapper())
    
    # Note: int() on a float returns int part, so this tests delegation
    try:
        result = int(lazy_float)
        return result
    except Exception as e:
        return f"exception_{type(e).__name__}"


def probe_b1g0_19_integerfield_get_prep_value_simplelazyobject_exception():
    """O01: IntegerField.get_prep_value should raise appropriate exception when wrapped object can't be converted"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    class BadIntWrapper:
        def __int__(self):
            raise ValueError("cannot convert")
    
    lazy_bad = SimpleLazyObject(lambda: BadIntWrapper())
    
    try:
        field.get_prep_value(lazy_bad)
        return "no_exception"
    except ValueError:
        return "value_error"
    except Exception as e:
        return f"other_exception_{type(e).__name__}"


def probe_b1g0_20_simplelazyobject_bytes_support():
    """PRESERVE: SimpleLazyObject should continue to support __bytes__ as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    class BytesWrapper:
        def __init__(self, value):
            self.value = value
        def __bytes__(self):
            return self.value.encode()
    
    lazy_bytes = SimpleLazyObject(lambda: BytesWrapper("test"))
    return bytes(lazy_bytes)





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
