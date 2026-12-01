def probe_01_simplelazyobject_int_support():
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


def probe_02_simplelazyobject_str_support():
    """PRESERVE: SimpleLazyObject should continue to support __str__ as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    class StrWrapper:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return f"str-{self.value}"
    
    lazy_obj = SimpleLazyObject(lambda: StrWrapper("test"))
    return str(lazy_obj)


def probe_03_simplelazyobject_bool_support():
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


def probe_04_simplelazyobject_bytes_support():
    """PRESERVE: SimpleLazyObject should continue to support __bytes__ as currently implemented"""
    from django.utils.functional import SimpleLazyObject
    
    class BytesWrapper:
        def __init__(self, value):
            self.value = value
        def __bytes__(self):
            return self.value.encode()
    
    lazy_obj = SimpleLazyObject(lambda: BytesWrapper("test"))
    return bytes(lazy_obj)


def probe_05_integerfield_get_prep_value_simplelazyobject():
    """O01: IntegerField should handle SimpleLazyObject in get_prep_value() by calling int() on wrapped object"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Wrap an int-like object
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(123))
    return field.get_prep_value(lazy_obj)


def probe_06_integerfield_get_prep_value_regular_int():
    """PRESERVE: IntegerField get_prep_value should work as before for regular values"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    return field.get_prep_value(42)


def probe_07_integerfield_get_prep_value_none():
    """O01: IntegerField should handle None correctly with SimpleLazyObject changes"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    return field.get_prep_value(None)


def probe_08_integerfield_to_python_simplelazyobject():
    """O02: IntegerField should handle SimpleLazyObject in to_python() by calling int() on wrapped object"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(789))
    return field.to_python(lazy_obj)


def probe_09_integerfield_to_python_regular_string():
    """PRESERVE: IntegerField to_python should work as before for regular string values"""
    from django.db.models.fields import IntegerField
    
    field = IntegerField()
    return field.to_python("42")


def probe_10_integerfield_to_python_model_instance():
    """O02 [B vs C]: Different patches handle Model instances differently in to_python()"""
    # This probes the behavior difference between patches that add model instance handling
    # vs those that don't - but we can only test with what exists in unchanged code
    # We'll create a mock scenario that would trigger the different behaviors
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Create a simple object that looks like a model instance (has pk attribute)
    class MockModel:
        def __init__(self, pk_val):
            self.pk = pk_val
    
    # Test with SimpleLazyObject wrapping a model-like object
    lazy_model = SimpleLazyObject(lambda: MockModel(999))
    
    # The key difference is whether patches convert model instances to pk in to_python()
    # We'll observe what happens when we pass the lazy model to to_python
    try:
        result = field.to_python(lazy_model)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_lookup_with_simplelazyobject():
    """O01 [A vs B vs C vs D]: Different patches handle LazyObject in lookups differently"""
    from django.db.models.lookups import Lookup
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    # Create a simple lookup-like scenario
    # We'll test the get_prep_lookup path which is where patches differ
    
    class MockLHS:
        def __init__(self):
            self.output_field = IntegerField()
    
    lhs = MockLHS()
    
    # Create lazy object wrapping an int
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(555))
    
    # Try to simulate what happens in get_prep_lookup
    # The patches differ in how they handle LazyObject in this path
    try:
        # This will trigger the lookup preparation logic
        # We'll use the IntegerField's get_prep_value directly since that's what patches modify
        prep_result = lhs.output_field.get_prep_value(lazy_obj)
        return prep_result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_simplelazyobject_repr_uninitialized():
    """PRESERVE: SimpleLazyObject __repr__ should work for uninitialized objects"""
    from django.utils.functional import SimpleLazyObject
    
    lazy_obj = SimpleLazyObject(lambda: 42)
    # Force it to be uninitialized by clearing _wrapped
    lazy_obj._wrapped = lazy_obj.__dict__.get('_wrapped', None)  # Ensure it's empty
    # Actually, let's just create a fresh one and check repr before access
    lazy_obj2 = SimpleLazyObject(lambda: 42)
    return repr(lazy_obj2)


def probe_13_integerfield_get_prep_value_simplelazyobject_nested():
    """O01 [C vs D]: Patch C uses __reduce__ while Patch D uses __class__ access to force evaluation"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Create nested lazy object scenario
    class NestedIntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: NestedIntWrapper(12345))
    
    # The key difference is in how patches force evaluation of LazyObject
    # Some use __reduce__()[1][0], others use __class__ access
    # We'll observe the result of get_prep_value which should be 12345 in all cases
    # but the path to get there differs
    return field.get_prep_value(lazy_obj)


def probe_14_simplelazyobject_copy_behavior():
    """PRESERVE: SimpleLazyObject copy behavior should remain unchanged"""
    import copy
    from django.utils.functional import SimpleLazyObject
    
    lazy_obj = SimpleLazyObject(lambda: 42)
    
    # Test copy behavior
    copied = copy.copy(lazy_obj)
    
    # Check if it's still a SimpleLazyObject and what its state is
    return [type(copied).__name__, hasattr(copied, '_wrapped')]


def probe_15_integerfield_get_prep_value_simplelazyobject_error_case():
    """O01: IntegerField get_prep_value should handle SimpleLazyObject that doesn't support __int__"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    # Create lazy object wrapping something without __int__
    class NoIntWrapper:
        def __init__(self, value):
            self.value = value
    
    lazy_obj = SimpleLazyObject(lambda: NoIntWrapper("no-int"))
    
    try:
        result = field.get_prep_value(lazy_obj)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_16_simplelazyobject_deepcopy_behavior():
    """PRESERVE: SimpleLazyObject deepcopy behavior should remain unchanged"""
    import copy
    from django.utils.functional import SimpleLazyObject
    
    lazy_obj = SimpleLazyObject(lambda: 42)
    
    # Test deepcopy behavior
    deep_copied = copy.deepcopy(lazy_obj)
    
    return [type(deep_copied).__name__, hasattr(deep_copied, '_wrapped')]


def probe_17_integerfield_to_python_simplelazyobject_error_case():
    """O02: IntegerField to_python should handle SimpleLazyObject that doesn't support __int__"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    class NoIntWrapper:
        def __init__(self, value):
            self.value = value
    
    lazy_obj = SimpleLazyObject(lambda: NoIntWrapper("no-int"))
    
    try:
        result = field.to_python(lazy_obj)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_18_simplelazyobject_bool_with_none():
    """PRESERVE: SimpleLazyObject __bool__ should handle None correctly"""
    from django.utils.functional import SimpleLazyObject
    
    # Test with None-wrapping lazy object
    lazy_none = SimpleLazyObject(lambda: None)
    
    try:
        result = bool(lazy_none)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_19_integerfield_get_prep_value_simplelazyobject_zero():
    """O01: IntegerField get_prep_value should handle SimpleLazyObject wrapping zero correctly"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    field = IntegerField()
    
    class IntWrapper:
        def __init__(self, value):
            self.value = value
        def __int__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: IntWrapper(0))
    return field.get_prep_value(lazy_obj)


def probe_20_simplelazyobject_str_with_unicode():
    """PRESERVE: SimpleLazyObject __str__ should handle unicode correctly"""
    from django.utils.functional import SimpleLazyObject
    
    class UnicodeWrapper:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return self.value
    
    lazy_obj = SimpleLazyObject(lambda: UnicodeWrapper("café"))
    return str(lazy_obj)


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
