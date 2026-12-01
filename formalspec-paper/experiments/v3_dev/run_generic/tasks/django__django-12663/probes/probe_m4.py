import sys
from django.utils.functional import SimpleLazyObject
from django.db.models.fields import IntegerField
from django.db.models import Field


def probe_01_simplelazyobject_int_support():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to the wrapped object's __int__ method"""
    lazy_obj = SimpleLazyObject(lambda: 42)
    return int(lazy_obj)


def probe_02_simplelazyobject_int_support_none():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to the wrapped object's __int__ method (None case)"""
    lazy_obj = SimpleLazyObject(lambda: None)
    try:
        return int(lazy_obj)
    except TypeError as e:
        return str(type(e).__name__)


def probe_03_simplelazyobject_int_support_string():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to the wrapped object's __int__ method (string case)"""
    lazy_obj = SimpleLazyObject(lambda: "123")
    return int(lazy_obj)


def probe_04_simplelazyobject_int_support_float():
    """O03: SimpleLazyObject should support __int__ magic method to delegate to the wrapped object's __int__ method (float case)"""
    lazy_obj = SimpleLazyObject(lambda: 42.5)
    return int(lazy_obj)


def probe_05_integerfield_get_prep_value_simplelazyobject():
    """O01: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when get_prep_value() is called"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: 123)
    return field.get_prep_value(lazy_obj)


def probe_06_integerfield_get_prep_value_simplelazyobject_string():
    """O01: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when get_prep_value() is called (string case)"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: "456")
    return field.get_prep_value(lazy_obj)


def probe_07_integerfield_get_prep_value_simplelazyobject_float():
    """O01: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when get_prep_value() is called (float case)"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: 789.5)
    return field.get_prep_value(lazy_obj)


def probe_08_integerfield_get_prep_value_regular_int():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (int conversion works as before)"""
    field = IntegerField()
    return field.get_prep_value(999)


def probe_09_integerfield_get_prep_value_regular_string():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (string conversion works as before)"""
    field = IntegerField()
    return field.get_prep_value("1000")


def probe_10_integerfield_to_python_simplelazyobject():
    """O02: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when to_python() is called"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: 2000)
    return field.to_python(lazy_obj)


def probe_11_integerfield_to_python_simplelazyobject_string():
    """O02: IntegerField should handle SimpleLazyObject values by calling int() on the wrapped object when to_python() is called (string case)"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: "2001")
    return field.to_python(lazy_obj)


def probe_12_integerfield_to_python_regular_int():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (int conversion works as before)"""
    field = IntegerField()
    return field.to_python(3000)


def probe_13_integerfield_to_python_regular_string():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (string conversion works as before)"""
    field = IntegerField()
    return field.to_python("3001")


def probe_14_simplelazyobject_existing_magic_methods():
    """O05: SimpleLazyObject should continue to support all existing magic methods (__str__, __bool__, __bytes__, etc.)"""
    lazy_obj = SimpleLazyObject(lambda: 42)
    return {
        'str': str(lazy_obj),
        'bool': bool(lazy_obj),
        'repr': repr(lazy_obj),
    }


def probe_15_simplelazyobject_existing_magic_methods_zero():
    """O05: SimpleLazyObject should continue to support all existing magic methods with zero value"""
    lazy_obj = SimpleLazyObject(lambda: 0)
    return {
        'str': str(lazy_obj),
        'bool': bool(lazy_obj),
        'repr': repr(lazy_obj),
    }


def probe_16_integerfield_get_prep_value_none():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (None handling)"""
    field = IntegerField()
    return field.get_prep_value(None)


def probe_17_integerfield_to_python_none():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (None handling)"""
    field = IntegerField()
    return field.to_python(None)


def probe_18_simplelazyobject_int_support_exception():
    """O03: SimpleLazyObject should support __int__ magic method and raise appropriate exception when wrapped object doesn't support int()"""
    lazy_obj = SimpleLazyObject(lambda: "not a number")
    try:
        return int(lazy_obj)
    except ValueError as e:
        return f"ValueError: {str(e)[:20]}"


def probe_19_integerfield_get_prep_value_simplelazyobject_exception():
    """O01: IntegerField should handle SimpleLazyObject values and propagate exceptions from int() call"""
    field = IntegerField()
    lazy_obj = SimpleLazyObject(lambda: "invalid")
    try:
        return field.get_prep_value(lazy_obj)
    except ValueError as e:
        return f"ValueError: {str(e)[:20]}"


def probe_20_simplelazyobject_int_support_nested():
    """O03: SimpleLazyObject should support __int__ magic method with nested lazy objects"""
    inner = SimpleLazyObject(lambda: 123)
    outer = SimpleLazyObject(lambda: inner)
    return int(outer)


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
