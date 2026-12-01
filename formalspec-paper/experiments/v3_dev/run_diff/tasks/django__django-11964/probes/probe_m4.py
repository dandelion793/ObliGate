def probe_01_text_choices_str():
    """O01: TextChoices enum members should return their value when str() is called.
    O01 [A vs C]: Patch A/D add __str__ to Choices base class, while C modifies field conversion logic.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return str(MyChoice.FIRST)

def probe_02_integer_choices_str():
    """O03: IntegerChoices enum members should return their value when str() is called.
    O03 [A vs C]: Patch A/D add __str__ to Choices base class (affects IntegerChoices too), while C modifies field conversion.
    """
    from django.db.models.enums import IntegerChoices
    class MyIntChoice(IntegerChoices):
        FIRST = 1, "First choice"
    return str(MyIntChoice.FIRST)

def probe_03_text_choices_value_type():
    """O02: TextChoices enum members should have proper __str__ behavior returning the value.
    O02 [A vs C]: Patch A/D implement __str__ on Choices, while C handles conversion in field.to_python.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return type(str(MyChoice.FIRST))

def probe_04_integer_choices_value_type():
    """O03: IntegerChoices enum members should have proper __str__ behavior returning the value.
    O03 [A vs C]: Same as above - IntegerChoices inherits from Choices so gets same __str__.
    """
    from django.db.models.enums import IntegerChoices
    class MyIntChoice(IntegerChoices):
        FIRST = 42, "First choice"
    return type(str(MyIntChoice.FIRST))

def probe_05_field_access_created_instance():
    """O05: Field accessors should return enum value's string representation, not enum member's default str.
    O05 [A vs C]: Patch A/D fix enum __str__, while C fixes field.to_python and DeferredAttribute.__set__.
    This tests field access on a freshly created instance (not retrieved from DB).
    """
    from django.db import models
    from django.db.models.enums import TextChoices
    
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    
    class MyModel(models.Model):
        my_field = models.CharField(max_length=10, choices=MyChoice.choices)
    
    # Simulate creation without DB interaction - just field assignment
    instance = MyModel()
    instance.my_field = MyChoice.FIRST
    return str(instance.my_field)

def probe_06_field_access_retrieved_instance():
    """O05: Field accessors should return enum value's string representation for retrieved instances.
    O05 [A vs C]: Both patches affect this but through different mechanisms - enum __str__ vs field conversion.
    """
    from django.db import models
    from django.db.models.enums import TextChoices
    
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    
    class MyModel(models.Model):
        my_field = models.CharField(max_length=10, choices=MyChoice.choices)
    
    # Simulate retrieved instance (field value comes from DB as string, then assigned)
    instance = MyModel()
    # In real DB retrieval, value would be string "first", but we test the enum path
    instance.my_field = MyChoice.FIRST
    return str(instance.my_field)

def probe_07_non_enum_choices_preserve():
    """PRESERVE: Regular tuples/lists of choices should continue to work as before.
    PRESERVE [A vs C]: All patches should preserve non-enum choice behavior.
    """
    from django.db import models
    
    class MyModel(models.Model):
        # Regular tuple choices, not TextChoices
        my_field = models.CharField(max_length=10, choices=[("first", "First"), ("second", "Second")])
    
    instance = MyModel()
    instance.my_field = "first"
    return str(instance.my_field)

def probe_08_text_choices_comparison():
    """O01: TextChoices enum members should compare correctly with their string values.
    O01 [A vs C]: Different implementations may affect equality comparison behavior.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return (MyChoice.FIRST == "first", str(MyChoice.FIRST) == "first")

def probe_09_integer_choices_comparison():
    """O03: IntegerChoices enum members should compare correctly with their int values.
    O03 [A vs C]: Different implementations may affect equality comparison behavior.
    """
    from django.db.models.enums import IntegerChoices
    class MyIntChoice(IntegerChoices):
        FIRST = 1, "First choice"
    return (MyIntChoice.FIRST == 1, str(MyIntChoice.FIRST) == "1")

def probe_10_text_choices_repr():
    """O02: TextChoices enum members should maintain proper repr behavior while fixing str.
    O02 [A vs C]: Patch A/D only override __str__, not __repr__, so repr should remain unchanged.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return repr(MyChoice.FIRST)

def probe_11_integer_choices_repr():
    """O03: IntegerChoices enum members should maintain proper repr behavior while fixing str.
    O03 [A vs C]: Same as above - only __str__ is overridden, not __repr__.
    """
    from django.db.models.enums import IntegerChoices
    class MyIntChoice(IntegerChoices):
        FIRST = 42, "First choice"
    return repr(MyIntChoice.FIRST)

def probe_12_field_to_python_enum():
    """O05: Field.to_python should handle enum values correctly.
    O05 [C]: Patch C explicitly adds enum handling in to_python, while A/D rely on __str__.
    This tests the field conversion path directly.
    """
    from django.db import models
    from django.db.models.enums import TextChoices
    
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    
    field = models.CharField(max_length=10, choices=MyChoice.choices)
    # Test to_python with enum value
    result = field.to_python(MyChoice.FIRST)
    return (type(result), result if isinstance(result, str) else str(result))

def probe_13_field_to_python_string():
    """PRESERVE: Field.to_python should still work with regular strings.
    PRESERVE [A vs C]: Both patches should preserve existing string handling.
    """
    from django.db import models
    field = models.CharField(max_length=10)
    result = field.to_python("test")
    return result

def probe_14_deferred_attribute_set():
    """O05: DeferredAttribute.__set__ should convert enum values properly.
    O05 [C]: Patch C adds __set__ method to DeferredAttribute that calls to_python.
    Patch A/D don't modify DeferredAttribute.
    """
    from django.db.models.query_utils import DeferredAttribute
    from django.db.models.fields import CharField
    from django.db.models.enums import TextChoices
    
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    
    field = CharField(max_length=10, choices=MyChoice.choices)
    descriptor = DeferredAttribute(field, "my_field")
    
    # Create a mock instance to test descriptor behavior
    class MockInstance:
        def __init__(self):
            self.__dict__ = {}
    
    instance = MockInstance()
    # This will trigger __set__ if patch C is applied
    try:
        descriptor.__set__(instance, MyChoice.FIRST)
        # Check what was stored
        return instance.__dict__.get("my_field", None)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_choices_meta_contains():
    """O02: ChoicesMeta.__contains__ should work correctly with enum values.
    O02 [A vs C]: Different implementations may affect containment behavior.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
        SECOND = "second", "Second choice"
    
    # Test containment with enum member
    contains_enum = MyChoice.FIRST in MyChoice
    # Test containment with value
    contains_value = "first" in MyChoice
    return (contains_enum, contains_value)

def probe_16_text_choices_labels():
    """O02: TextChoices labels property should work correctly.
    O02 [A vs C]: Should be unaffected by __str__ changes, but good to verify.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
        SECOND = "second", "Second choice"
    return list(MyChoice.labels)

def probe_17_integer_choices_values():
    """O03: IntegerChoices values property should work correctly.
    O03 [A vs C]: Should be unaffected by __str__ changes.
    """
    from django.db.models.enums import IntegerChoices
    class MyIntChoice(IntegerChoices):
        FIRST = 1, "First choice"
        SECOND = 2, "Second choice"
    return list(MyIntChoice.values)

def probe_18_empty_choices():
    """PRESERVE: Empty choices should be handled correctly.
    PRESERVE [A vs C]: Both patches should preserve empty choice handling.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        __empty__ = ("", "Nothing")
        FIRST = "first", "First choice"
    return list(MyChoice.choices)

def probe_19_text_choices_name_access():
    """O02: TextChoices name access should be preserved.
    O02 [A vs C]: __str__ override shouldn't affect name attribute access.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return MyChoice.FIRST.name

def probe_20_text_choices_value_access():
    """O02: TextChoices value access should be preserved.
    O02 [A vs C]: __str__ override shouldn't affect value attribute access.
    """
    from django.db.models.enums import TextChoices
    class MyChoice(TextChoices):
        FIRST = "first", "First choice"
    return MyChoice.FIRST.value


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
