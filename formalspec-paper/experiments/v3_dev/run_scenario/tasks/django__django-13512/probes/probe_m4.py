import json
import tempfile
import os
from unittest import mock

def probe_01_get_prep_value_unicode():
    """
    O01: get_prep_value in django/db/models/fields/json.py should use json.dumps(value, cls=self.encoder, ensure_ascii=False)
    when serializing JSONField values for database storage and admin display to preserve Unicode characters as readable UTF-8.
    """
    # Import inside function to avoid issues with missing modules in unchanged code
    from django.db.models.fields.json import JSONField
    
    # Create a JSONField instance
    field = JSONField()
    
    # Test with Chinese characters
    value = '中国'
    result = field.get_prep_value(value)
    
    # The result should be a UTF-8 string containing the actual characters, not ASCII escapes
    # Since get_prep_value returns a string representation of JSON, we check if it contains the literal characters
    # Note: json.dumps with ensure_ascii=False produces '"中国"', while default produces '"\\u4e2d\\u56fd"'
    return result

def probe_02_prepare_value_unicode():
    """
    O02: prepare_value in django/forms/fields.py should use json.dumps(value, cls=self.encoder, ensure_ascii=False)
    when preparing JSONField values for form rendering to preserve Unicode characters as readable UTF-8.
    """
    # Import inside function
    from django.forms.fields import JSONField as FormJSONField
    
    # Create a JSONField instance
    field = FormJSONField()
    
    # Test with Chinese characters
    value = '中国'
    result = field.prepare_value(value)
    
    # The result should be a UTF-8 string containing the actual characters, not ASCII escapes
    return result

def probe_03_from_db_value_backward_compatibility():
    """
    O03: from_db_value in django/db/models/fields/json.py should continue to work with both ASCII-escaped
    and UTF-8 encoded JSON strings to maintain backward compatibility with existing database content.
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    import json
    
    # Create a JSONField instance
    field = JSONField()
    
    # Test with ASCII-escaped string (old format)
    ascii_escaped = '"\\u4e2d\\u56fd"'
    result1 = field.from_db_value(ascii_escaped, None, None)
    
    # Test with UTF-8 string (new format)
    utf8_string = '"中国"'
    result2 = field.from_db_value(utf8_string, None, None)
    
    # Both should decode to the same Python string '中国'
    return {'ascii_escaped_result': result1, 'utf8_result': result2}

def probe_04_jsonfield_edge_cases():
    """
    O04: The JSONField class should maintain all existing behavior for non-Unicode cases and edge cases
    (None values, invalid JSON, etc.).
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    import json
    
    # Create a JSONField instance
    field = JSONField()
    
    # Test None value
    result_none = field.get_prep_value(None)
    
    # Test empty dict
    result_empty_dict = field.get_prep_value({})
    
    # Test invalid JSON (should raise exception in validation, but get_prep_value should handle it)
    # Note: get_prep_value doesn't validate, so this should work
    result_list = field.get_prep_value([1, 2, 3])
    
    return {
        'none_result': result_none,
        'empty_dict_result': result_empty_dict,
        'list_result': result_list
    }

def probe_05_admin_display_unicode():
    """
    O05: The admin display of JSONField values should show Unicode characters like Chinese characters
    as readable text (e.g., '中国') rather than ASCII escape sequences (e.g., '\\u4e2d\\u56fd').
    """
    # Import inside function
    from django.contrib.admin.utils import display_for_field
    from django.db.models.fields.json import JSONField
    
    # Create a JSONField instance and test value
    field = JSONField()
    value = '中国'
    
    # Simulate admin display - we need to get the string representation that would be shown
    # In Django admin, display_for_field is used, but it delegates to field.value_to_string
    # Since JSONField doesn't override value_to_string, it uses value_from_object which calls get_prep_value
    # But for admin display, the field's __str__ or similar is used - let's test the direct path
    
    # The admin utils display_for_field expects a field and value
    # We'll simulate what happens in admin by calling the field's value_to_string method
    # However, value_to_string requires an object, so we'll create a minimal mock
    
    class MockModel:
        def __init__(self, json_value):
            self._json_value = json_value
        
        def json_field_name(self):
            return self._json_value
    
    # Since we can't easily create a real model instance without Django setup,
    # we'll test the core behavior: what gets_prep_value returns for admin display
    # The admin display ultimately uses the string representation from get_prep_value
    prep_result = field.get_prep_value(value)
    
    # Also test what would be displayed for a simple case
    # In admin, the field value is converted to string, so we check if it contains readable unicode
    return prep_result

def probe_06_json_dumps_default_behavior():
    """
    PRESERVE: json.dumps use ASCII encoding by default when serializing Chinese, as shown in the change request.
    This probe verifies the baseline behavior that the fix must improve upon.
    """
    # This is the baseline behavior described in the change request
    import json
    result = json.dumps('中国')
    return result

def probe_07_get_prep_value_with_encoder():
    """
    O01: get_prep_value should work with custom encoder when ensure_ascii=False is used.
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    import json
    
    # Create a JSONField with a custom encoder
    class CustomEncoder(json.JSONEncoder):
        def encode(self, obj):
            return super().encode(obj)
    
    field = JSONField(encoder=CustomEncoder())
    
    # Test with Chinese characters
    value = '中国'
    result = field.get_prep_value(value)
    
    return result

def probe_08_prepare_value_with_encoder():
    """
    O02: prepare_value should work with custom encoder when ensure_ascii=False is used.
    """
    # Import inside function
    from django.forms.fields import JSONField as FormJSONField
    import json
    
    # Create a JSONField with a custom encoder
    class CustomEncoder(json.JSONEncoder):
        def encode(self, obj):
            return super().encode(obj)
    
    field = FormJSONField(encoder=CustomEncoder())
    
    # Test with Chinese characters
    value = '中国'
    result = field.prepare_value(value)
    
    return result

def probe_09_from_db_value_none_handling():
    """
    O03: from_db_value should handle None correctly (backward compatibility requirement).
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    
    field = JSONField()
    
    # Test None handling
    result = field.from_db_value(None, None, None)
    
    return result

def probe_10_invalid_json_handling():
    """
    O04: JSONField should handle invalid JSON gracefully in from_db_value.
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    
    field = JSONField()
    
    # Test invalid JSON string
    invalid_json = 'invalid json string'
    result = field.from_db_value(invalid_json, None, None)
    
    return result

def probe_11_admin_utils_display():
    """
    O05: Direct test of admin utils display behavior for JSONField values.
    """
    # Import inside function
    try:
        from django.contrib.admin.utils import display_for_field
        from django.db.models.fields.json import JSONField
    except ImportError:
        # If admin utils is not available, return a placeholder
        return "admin_utils_not_available"
    
    # Create field and test value
    field = JSONField()
    value = '中国'
    
    # Try to get display representation
    # display_for_field requires a field instance and value
    try:
        result = display_for_field(value, field, "")
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_get_prep_value_empty_string():
    """
    O04: JSONField should handle empty string correctly.
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    
    field = JSONField()
    
    # Test empty string
    result = field.get_prep_value("")
    
    return result

def probe_13_prepare_value_none():
    """
    O02: prepare_value should handle None correctly.
    """
    # Import inside function
    from django.forms.fields import JSONField as FormJSONField
    
    field = FormJSONField()
    
    # Test None
    result = field.prepare_value(None)
    
    return result

def probe_14_from_db_value_valid_json():
    """
    O03: from_db_value should correctly parse valid JSON strings with Unicode.
    """
    # Import inside function
    from django.db.models.fields.json import JSONField
    import json
    
    field = JSONField()
    
    # Test valid JSON string with Unicode
    valid_json = '{"name": "中国", "value": 42}'
    result = field.from_db_value(valid_json, None, None)
    
    return result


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
