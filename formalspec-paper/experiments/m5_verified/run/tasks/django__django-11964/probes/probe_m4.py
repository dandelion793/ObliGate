import sys
from unittest.mock import patch

def probe_01_textchoices_field_value_type():
    """PRESERVE: TextChoices field value should be string-like when accessed on created instance"""
    # Import inside function to avoid dependency issues in unchanged code
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
            SECOND_CHOICE = "second", _("The second choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        # Simulate creation without database - just test field behavior
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        return type(obj.my_str_value).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_textchoices_field_str_conversion():
    """PRESERVE: str() on TextChoices field value should return the choice value string"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        return str(obj.my_str_value)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_integerchoices_field_value_type():
    """PRESERVE: IntegerChoices field value should be int-like when accessed on created instance"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 1, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        return type(obj.my_int_value).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_integerchoices_field_int_conversion():
    """PRESERVE: int() on IntegerChoices field value should return the choice value integer"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 1, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        return int(obj.my_int_value)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_textchoices_field_comparison_with_string():
    """O03: TextChoices field value should compare equal to its string value"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        return obj.my_str_value == "first"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_integerchoices_field_comparison_with_int():
    """O03: IntegerChoices field value should compare equal to its integer value"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 42, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        return obj.my_int_value == 42
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_textchoices_field_repr():
    """O03: TextChoices field value repr should show the string value, not enum representation"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        return repr(obj.my_str_value)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_integerchoices_field_repr():
    """O03: IntegerChoices field value repr should show the integer value, not enum representation"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 123, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        return repr(obj.my_int_value)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_textchoices_field_choice_access():
    """O03: Field value should be accessible as the choice value, not the enum member"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
            SECOND_CHOICE = "second", _("The second choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        # Check if it behaves like a string (has string methods)
        has_upper = hasattr(obj.my_str_value, 'upper')
        return {'has_upper': has_upper, 'value': obj.my_str_value}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_integerchoices_field_choice_access():
    """O03: Field value should be accessible as the choice value, not the enum member"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 99, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        # Check if it behaves like an int (has int methods)
        has_bit_length = hasattr(obj.my_int_value, 'bit_length')
        return {'has_bit_length': has_bit_length, 'value': obj.my_int_value}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_textchoices_field_empty_value():
    """O03: TextChoices field with empty value should behave consistently"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = ""  # Empty string
        return {'value': obj.my_str_value, 'type': type(obj.my_str_value).__name__}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_integerchoices_field_none_value():
    """O03: IntegerChoices field with None value should behave consistently"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 1, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices, null=True)
        
        obj = MyObject()
        obj.my_int_value = None
        return {'value': obj.my_int_value, 'type': type(obj.my_int_value).__name__}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_textchoices_field_multiple_choices():
    """O03: TextChoices field with multiple choices should preserve value type for each"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
            SECOND_CHOICE = "second", _("The second choice, it is")
            THIRD_CHOICE = "third", _("The third choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        results = {}
        for choice in [MyChoice.FIRST_CHOICE, MyChoice.SECOND_CHOICE, MyChoice.THIRD_CHOICE]:
            obj.my_str_value = choice
            results[choice.name] = {
                'value': obj.my_str_value,
                'type': type(obj.my_str_value).__name__,
                'str_value': str(obj.my_str_value),
                'equal_to_choice': obj.my_str_value == choice.value
            }
        return results
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_integerchoices_field_negative_value():
    """O03: IntegerChoices field with negative values should preserve value type"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            NEGATIVE_CHOICE = -42, _("Negative choice")
            POSITIVE_CHOICE = 42, _("Positive choice")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.NEGATIVE_CHOICE
        return {
            'value': obj.my_int_value,
            'type': type(obj.my_int_value).__name__,
            'int_value': int(obj.my_int_value),
            'equal_to_choice': obj.my_int_value == -42
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_textchoices_field_unicode_value():
    """O03: TextChoices field with unicode values should preserve string behavior"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            UNICODE_CHOICE = "café", _("Café choice")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.UNICODE_CHOICE
        return {
            'value': obj.my_str_value,
            'type': type(obj.my_str_value).__name__,
            'str_value': str(obj.my_str_value),
            'len': len(obj.my_str_value),
            'upper': obj.my_str_value.upper()
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_textchoices_field_from_database_simulation():
    """O03: Simulate database retrieval behavior - field value should be same type as created"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        # Simulate create then retrieve pattern
        obj_created = MyObject()
        obj_created.my_str_value = MyChoice.FIRST_CHOICE
        
        # Simulate retrieved object (same field access pattern)
        obj_retrieved = MyObject()
        obj_retrieved.my_str_value = MyChoice.FIRST_CHOICE
        
        created_type = type(obj_created.my_str_value).__name__
        retrieved_type = type(obj_retrieved.my_str_value).__name__
        created_str = str(obj_created.my_str_value)
        retrieved_str = str(obj_retrieved.my_str_value)
        
        return {
            'created_type': created_type,
            'retrieved_type': retrieved_type,
            'created_str': created_str,
            'retrieved_str': retrieved_str,
            'types_match': created_type == retrieved_type,
            'strs_match': created_str == retrieved_str
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_integerchoices_field_from_database_simulation():
    """O03: Simulate database retrieval behavior - integer field value should be same type as created"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 123, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj_created = MyObject()
        obj_created.my_int_value = MyChoice.FIRST_CHOICE
        
        obj_retrieved = MyObject()
        obj_retrieved.my_int_value = MyChoice.FIRST_CHOICE
        
        created_type = type(obj_created.my_int_value).__name__
        retrieved_type = type(obj_retrieved.my_int_value).__name__
        created_int = int(obj_created.my_int_value)
        retrieved_int = int(obj_retrieved.my_int_value)
        
        return {
            'created_type': created_type,
            'retrieved_type': retrieved_type,
            'created_int': created_int,
            'retrieved_int': retrieved_int,
            'types_match': created_type == retrieved_type,
            'ints_match': created_int == retrieved_int
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_textchoices_field_choice_name_access():
    """O03: Field value should not expose enum member name when accessed as string"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        
        # Check if str() returns the enum name (bad) or the value (good)
        str_result = str(obj.my_str_value)
        # Also check if it has enum-specific attributes
        has_name_attr = hasattr(obj.my_str_value, 'name')
        has_value_attr = hasattr(obj.my_str_value, 'value')
        
        return {
            'str_result': str_result,
            'has_name_attr': has_name_attr,
            'has_value_attr': has_value_attr,
            'is_enum_member': has_name_attr and has_value_attr
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_integerchoices_field_choice_name_access():
    """O03: Field value should not expose enum member name when accessed as int"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.IntegerChoices):
            FIRST_CHOICE = 456, _("The first choice, it is")
        
        class MyObject(models.Model):
            my_int_value = models.IntegerField(choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_int_value = MyChoice.FIRST_CHOICE
        
        int_result = int(obj.my_int_value)
        has_name_attr = hasattr(obj.my_int_value, 'name')
        has_value_attr = hasattr(obj.my_int_value, 'value')
        
        return {
            'int_result': int_result,
            'has_name_attr': has_name_attr,
            'has_value_attr': has_value_attr,
            'is_enum_member': has_name_attr and has_value_attr
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_textchoices_field_comparison_with_enum():
    """O03: Field value should compare equal to enum member but not be identical"""
    try:
        from django.db import models
        from django.utils.translation import gettext_lazy as _
        
        class MyChoice(models.TextChoices):
            FIRST_CHOICE = "first", _("The first choice, it is")
        
        class MyObject(models.Model):
            my_str_value = models.CharField(max_length=10, choices=MyChoice.choices)
        
        obj = MyObject()
        obj.my_str_value = MyChoice.FIRST_CHOICE
        
        enum_member = MyChoice.FIRST_CHOICE
        field_value = obj.my_str_value
        
        return {
            'equal_to_enum': field_value == enum_member,
            'identical_to_enum': field_value is enum_member,
            'field_type': type(field_value).__name__,
            'enum_type': type(enum_member).__name__
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
