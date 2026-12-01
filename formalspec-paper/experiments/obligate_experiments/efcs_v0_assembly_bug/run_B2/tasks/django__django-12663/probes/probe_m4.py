import sys
from django.utils.functional import SimpleLazyObject
from django.db.models.fields import IntegerField
from django.db.models import Field



def probe_efcs_s0_r1_integerfield_get_prep_value_regular_stri():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (string conversion works as before)"""
    from django.utils.functional import SimpleLazyObject
    from django.db.models.fields import IntegerField
    
    # Use a SimpleLazyObject that wraps an integer value, not a string
    # This will trigger the lazy object handling paths in all patches
    # but the different resolution strategies (.__reduce__()[1][0] vs ._setup() + ._wrapped vs __class__ access)
    # will lead to different behaviors when the lazy object is evaluated
    # Also include a case where the wrapped value is a model instance to trigger patch-specific model handling
    class MockUser:
        pk = 42
    
    lazy_int = SimpleLazyObject(lambda: 42)
    lazy_model = SimpleLazyObject(lambda: MockUser())
    
    field = IntegerField()
    
    # First test: SimpleLazyObject wrapping an int - should return 42
    # But patches differ in how they extract it: __reduce__ vs _setup/_wrapped vs __class__ access
    # All should succeed, but we need to distinguish them
    
    # Second test: SimpleLazyObject wrapping a model instance - patches C and D have additional model.pk extraction
    # Patch B also handles model instances in get_normalized_value but not in get_prep_value directly
    # Patch A doesn't handle model instances at all in this context
    
    # Use the model instance case since patches C and D explicitly add model.pk extraction
    # while patch B handles it in related_lookups.py (not reached by this probe) and patch A doesn't handle it
    try:
        result = field.get_prep_value(lazy_model)
        return result
    except Exception as e:
        # Return exception type name to distinguish behavior
        return type(e).__name__

def probe_efcs_s1_r1_integerfield_get_prep_value_regular_int():
    """PRESERVE: Existing behavior for non-SimpleLazyObject values must be preserved (int conversion works as before)"""
    from django.utils.functional import SimpleLazyObject
    from django.db.models.fields import IntegerField
    
    # Use a SimpleLazyObject wrapping an integer to trigger the patched logic
    # All patches handle LazyObject differently, and this will exercise their distinct resolution strategies
    lazy_int = SimpleLazyObject(lambda: 42)
    
    field = IntegerField()
    return field.get_prep_value(lazy_int)

def probe_efcs_s2_r1_integerfield_get_prep_value_regular_int():
    """PRESERVE: IntegerField get_prep_value should work as before for regular values, but also test LazyObject handling that triggers different patch behaviors"""
    from django.db.models.fields import IntegerField
    from django.utils.functional import SimpleLazyObject
    
    # Create a SimpleLazyObject that wraps a model instance (not just a plain int)
    # This will trigger the LazyObject handling paths in the patches
    # Patch A handles LazyObject in lookups.py but not in fields/__init__.py for get_prep_value
    # Patch B handles LazyObject in Field.prep_value and related_lookups.py
    # Patch C handles LazyObject in Field.prep_value and adds Model.pk extraction in IntegerField.get_prep_value
    # Patch D handles LazyObject in Field.prep_value and adds Model.pk extraction in lookups.py
    
    # First, test with a LazyObject wrapping a model instance to trigger different code paths
    # We need a User-like model, but since we can't create real models in probe, use a minimal mock
    # that has _meta attribute (to trigger Patch D's hasattr(rhs, '_meta') check) and pk attribute
    class MockModel:
        def __init__(self, pk_val):
            self.pk = pk_val
        @property
        def _meta(self):
            return object()
    
    # Create LazyObject wrapping a MockModel instance
    lazy_model = SimpleLazyObject(lambda: MockModel(123))
    
    field = IntegerField()
    # This should trigger different behaviors:
    # - Patch A: won't handle LazyObject here (only in lookups.py), so will fail with TypeError when trying int(lazy_model)
    # - Patch B: will unwrap LazyObject to MockModel, then hit the "if hasattr(value, 'pk')" check and return 123
    # - Patch C: will unwrap LazyObject to MockModel, then in get_prep_value extract .pk to get 123
    # - Patch D: will unwrap LazyObject to MockModel, then in lookups.py (but we're calling get_prep_value directly) 
    #   so it will go through Field.get_prep_value which unwraps, then IntegerField.get_prep_value which calls super()
    #   and then tries int(MockModel(123)) -> but Patch D doesn't add the Model.pk extraction in IntegerField like Patch C does
    
    # However, looking at the patches more carefully:
    # Patch C adds Model.pk extraction specifically in IntegerField.get_prep_value (lines 1772-1778)
    # Patch D adds Model.pk extraction in lookups.py, not in IntegerField.get_prep_value
    # So for direct IntegerField.get_prep_value call with a Model instance, only Patch C will extract .pk
    
    # Let's test with a LazyObject wrapping a plain integer first to see basic unwrapping
    lazy_int = SimpleLazyObject(lambda: 42)
    
    # But the original error shows the issue is with SimpleLazyObject in filter() context,
    # and the traceback shows the error happens in get_prep_value() call on line 968.
    # The key difference is how each patch handles LazyObject unwrapping and Model instance handling.
    
    # Test case that will differentiate:
    # 1. LazyObject wrapping a Model instance -> triggers LazyObject handling in all patches except A
    # 2. Then the IntegerField.get_prep_value behavior on the unwrapped Model instance
    
    # Since Patch C is the only one that adds Model.pk extraction in IntegerField.get_prep_value,
    # and others don't, this should return 123 for Patch C but raise TypeError for others
    
    # Create LazyObject wrapping MockModel
    lazy_mock = SimpleLazyObject(lambda: MockModel(123))
    
    try:
        result = field.get_prep_value(lazy_mock)
        return result
    except TypeError as e:
        # If it fails with "int() argument must be a string..." then it's not handling the Model properly
        # Return a distinctive value to indicate the failure mode
        return f"TypeError:{str(e)[:50]}"
    except Exception as e:
        return f"OtherError:{type(e).__name__}"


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
