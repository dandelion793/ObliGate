import sys
from io import StringIO

def probe_01_simplelazyobject_creation():
    """PRESERVE: SimpleLazyObject can be created with a callable without immediate evaluation"""
    from django.utils.functional import SimpleLazyObject
    called = False
    def test_func():
        nonlocal called
        called = True
        return 42
    lazy_obj = SimpleLazyObject(test_func)
    # Check it's not evaluated yet
    return {'type': type(lazy_obj).__name__, 'evaluated': called, 'repr_contains_func': 'test_func' in repr(lazy_obj)}

def probe_02_simplelazyobject_access():
    """PRESERVE: SimpleLazyObject evaluates on attribute access"""
    from django.utils.functional import SimpleLazyObject
    called = False
    def test_func():
        nonlocal called
        called = True
        return 42
    lazy_obj = SimpleLazyObject(test_func)
    value = lazy_obj
    return {'type': type(value).__name__, 'value': value, 'evaluated': called}

def probe_03_simplelazyobject_str():
    """PRESERVE: SimpleLazyObject supports string conversion"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return "hello"
    lazy_obj = SimpleLazyObject(test_func)
    return {'str_result': str(lazy_obj), 'type': type(lazy_obj).__name__}

def probe_04_simplelazyobject_int():
    """PRESERVE: SimpleLazyObject supports int conversion when wrapped value is int"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return 123
    lazy_obj = SimpleLazyObject(test_func)
    return {'int_result': int(lazy_obj), 'type': type(lazy_obj).__name__}

def probe_05_subquery_annotation_with_lazy():
    """O03: Using SimpleLazyObject in filter() with nested subquery annotation should not raise TypeError"""
    # This probe attempts the exact scenario from the bug report
    # We'll construct minimal models and simulate the failing path
    # Since we can't create real Django models in isolation, we focus on the core failure point
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    
    # Simulate the field that would call get_prep_value on SimpleLazyObject
    field = Field()
    
    # Create a SimpleLazyObject that returns an integer (like a User pk)
    lazy_user = SimpleLazyObject(lambda: 1)
    
    # Try to call get_prep_value - this is where the TypeError occurs in the stack trace
    try:
        result = field.get_prep_value(lazy_user)
        return {'success': True, 'result': result, 'type': type(result).__name__}
    except TypeError as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}

def probe_06_field_get_prep_value_with_lazy():
    """O03: Field.get_prep_value should handle SimpleLazyObject by forcing evaluation"""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    
    field = Field()
    lazy_obj = SimpleLazyObject(lambda: 42)
    
    # Test the specific path that fails: get_prep_value calls int() on SimpleLazyObject
    try:
        # This mimics what happens in the traceback: self.lhs.output_field.get_prep_value(self.rhs)
        # where self.rhs is the SimpleLazyObject
        result = field.get_prep_value(lazy_obj)
        return {'result': result, 'type': type(result).__name__, 'success': True}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}

def probe_07_simplelazyobject_equality():
    """PRESERVE: SimpleLazyObject supports equality comparison"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return 42
    lazy_obj = SimpleLazyObject(test_func)
    return {'equal_to_42': lazy_obj == 42, 'equal_to_self': lazy_obj == lazy_obj}

def probe_08_simplelazyobject_hash():
    """PRESERVE: SimpleLazyObject supports hashing after evaluation"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return "test"
    lazy_obj = SimpleLazyObject(test_func)
    # Force evaluation first
    _ = hash(lazy_obj)
    return {'hashable': True, 'hash_type': type(hash(lazy_obj)).__name__}

def probe_09_simplelazyobject_bool():
    """PRESERVE: SimpleLazyObject supports boolean conversion"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return True
    lazy_obj = SimpleLazyObject(test_func)
    return {'bool_result': bool(lazy_obj), 'type': type(lazy_obj).__name__}

def probe_10_simplelazyobject_copy():
    """PRESERVE: SimpleLazyObject supports copying"""
    import copy
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return [1, 2, 3]
    lazy_obj = SimpleLazyObject(test_func)
    copied = copy.copy(lazy_obj)
    return {'copied_type': type(copied).__name__, 'original_evaluated': lazy_obj._wrapped is not None}

def probe_11_simplelazyobject_deepcopy():
    """PRESERVE: SimpleLazyObject supports deep copying"""
    import copy
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return [1, 2, 3]
    lazy_obj = SimpleLazyObject(test_func)
    deep_copied = copy.deepcopy(lazy_obj)
    return {'deep_copied_type': type(deep_copied).__name__, 'original_evaluated': lazy_obj._wrapped is not None}

def probe_12_simplelazyobject_repr():
    """PRESERVE: SimpleLazyObject has meaningful repr before and after evaluation"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return "evaluated"
    lazy_obj = SimpleLazyObject(test_func)
    before_repr = repr(lazy_obj)
    # Force evaluation
    _ = str(lazy_obj)
    after_repr = repr(lazy_obj)
    return {
        'before_repr': before_repr,
        'after_repr': after_repr,
        'before_contains_func': 'test_func' in before_repr,
        'after_contains_value': 'evaluated' in after_repr
    }

def probe_13_simplelazyobject_getattr():
    """PRESERVE: SimpleLazyObject delegates getattr to wrapped object"""
    from django.utils.functional import SimpleLazyObject
    class TestObj:
        attr = "test_value"
    def test_func():
        return TestObj()
    lazy_obj = SimpleLazyObject(test_func)
    return {'getattr_result': getattr(lazy_obj, 'attr', 'not_found'), 'has_attr': hasattr(lazy_obj, 'attr')}

def probe_14_field_get_prep_value_with_none():
    """O03: Field.get_prep_value should handle None gracefully (edge case)"""
    from django.db.models.fields import Field
    field = Field()
    try:
        result = field.get_prep_value(None)
        return {'result': result, 'success': True}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}

def probe_15_simplelazyobject_with_string():
    """O03: SimpleLazyObject containing string should work with field preparation"""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    field = Field()
    lazy_str = SimpleLazyObject(lambda: "test")
    try:
        result = field.get_prep_value(lazy_str)
        return {'result': result, 'success': True, 'type': type(result).__name__}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}

def probe_16_simplelazyobject_with_float():
    """O03: SimpleLazyObject containing float should work with field preparation"""
    from django.db.models.fields import Field
    from django.utils.functional import SimpleLazyObject
    field = Field()
    lazy_float = SimpleLazyObject(lambda: 3.14)
    try:
        result = field.get_prep_value(lazy_float)
        return {'result': result, 'success': True, 'type': type(result).__name__}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_message': str(e)}

def probe_17_simplelazyobject_nested_access():
    """PRESERVE: SimpleLazyObject supports nested attribute access"""
    from django.utils.functional import SimpleLazyObject
    class NestedObj:
        def __init__(self):
            self.inner = type('Inner', (), {'value': 42})()
    def test_func():
        return NestedObj()
    lazy_obj = SimpleLazyObject(test_func)
    return {'nested_value': lazy_obj.inner.value, 'type': type(lazy_obj).__name__}

def probe_18_simplelazyobject_len():
    """PRESERVE: SimpleLazyObject supports len() when wrapped object supports it"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return [1, 2, 3]
    lazy_obj = SimpleLazyObject(test_func)
    return {'len_result': len(lazy_obj), 'type': type(lazy_obj).__name__}

def probe_19_simplelazyobject_iter():
    """PRESERVE: SimpleLazyObject supports iteration when wrapped object supports it"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return [1, 2, 3]
    lazy_obj = SimpleLazyObject(test_func)
    return {'iter_list': list(lazy_obj), 'type': type(lazy_obj).__name__}

def probe_20_simplelazyobject_contains():
    """PRESERVE: SimpleLazyObject supports 'in' operator when wrapped object supports it"""
    from django.utils.functional import SimpleLazyObject
    def test_func():
        return [1, 2, 3]
    lazy_obj = SimpleLazyObject(test_func)
    return {'contains_2': 2 in lazy_obj, 'type': type(lazy_obj).__name__}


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
