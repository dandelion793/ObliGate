import json
from django.db import models
from django.forms import fields
from django.contrib.admin import utils


def probe_01_get_prep_value_unicode():
    """O01: get_prep_value in django/db/models/fields/json.py should use ensure_ascii=False for Unicode chars.
    Tests the JSONField's get_prep_value method directly with Chinese characters."""
    # Import JSONField dynamically to avoid dependency issues
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value('中国')
    return result


def probe_02_prepare_value_unicode():
    """O02: prepare_value in django/forms/fields.py should use ensure_ascii=False for Unicode chars.
    Tests the JSONField's prepare_value method directly with Chinese characters."""
    # Import JSONField from forms module
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    result = field.prepare_value('中国')
    return result


def probe_03_from_db_value_ascii_compatibility():
    """O03: from_db_value should work with both ASCII-escaped and UTF-8 encoded JSON strings.
    Tests backward compatibility with ASCII-escaped input."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    # Test with ASCII-escaped string (old behavior)
    ascii_input = '"\\u4e2d\\u56fd"'
    result_ascii = field.from_db_value(ascii_input, None, None)
    # Test with UTF-8 string (new behavior)
    utf8_input = '"中国"'
    result_utf8 = field.from_db_value(utf8_input, None, None)
    return {'ascii_result': result_ascii, 'utf8_result': result_utf8}


def probe_04_jsonfield_edge_cases():
    """O04: JSONField should maintain existing behavior for non-Unicode cases and edge cases.
    Tests None, empty dict, invalid JSON, and nested structures."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    results = {}
    results['none'] = field.get_prep_value(None)
    results['empty_dict'] = field.get_prep_value({})
    results['invalid_json'] = None
    try:
        # This should raise an exception but we want to observe the behavior
        field.get_prep_value(lambda x: x)  # Invalid type
    except Exception as e:
        results['invalid_type_error'] = type(e).__name__
    results['nested'] = field.get_prep_value({'a': '中国', 'b': [1, 2, '测试']})
    return results


def probe_05_admin_display_unicode():
    """O05: admin display of JSONField values should show Unicode characters as readable text.
    Tests display_for_field function with JSONField and Chinese characters."""
    # Create a mock field instance
    from django.db.models.fields.json import JSONField
    field = JSONField()
    value = '中国'
    try:
        result = utils.display_for_field(value, field, '')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_06_prepare_value_none():
    """PRESERVE: prepare_value should handle None values correctly without crashing.
    Tests that None is passed through unchanged (not serialized)."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    result = field.prepare_value(None)
    return result


def probe_07_get_prep_value_none():
    """PRESERVE: get_prep_value should handle None values correctly without crashing.
    Tests that None is passed through unchanged (not serialized)."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value(None)
    return result


def probe_08_prepare_value_invalid_json():
    """PRESERVE: prepare_value should handle invalid JSON inputs gracefully.
    Tests with a non-serializable object."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    try:
        result = field.prepare_value(lambda x: x)  # Function is not JSON serializable
        return f"SUCCESS: {result}"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_09_from_db_value_none():
    """PRESERVE: from_db_value should handle None values correctly.
    Tests that None is returned as-is."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.from_db_value(None, None, None)
    return result


def probe_10_admin_display_none():
    """PRESERVE: admin display should handle None values correctly.
    Tests display_for_field with None value."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    try:
        result = utils.display_for_field(None, field, 'N/A')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_11_prepare_value_sort_keys_consistency():
    """O02 [B vs others]: has_changed uses sort_keys=True with ensure_ascii=False.
    Tests whether the has_changed comparison is consistent when ensure_ascii=False is used in both sides."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    # These should be considered equal regardless of ensure_ascii setting
    initial = {'name': '中国', 'count': 1}
    data = {'count': 1, 'name': '中国'}  # Same keys, different order
    try:
        # Simulate has_changed logic
        initial_dump = json.dumps(initial, sort_keys=True, cls=field.encoder, ensure_ascii=False)
        data_dump = json.dumps(data, sort_keys=True, cls=field.encoder, ensure_ascii=False)
        return {'initial_dump': initial_dump, 'data_dump': data_dump, 'equal': initial_dump == data_dump}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_12_admin_display_ascii_vs_utf8():
    """O05 [B vs others]: admin display handles both ASCII-escaped and UTF-8 inputs.
    Tests display_for_field with both input types to see which patch preserves backward compatibility."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    # Test ASCII-escaped input
    ascii_input = '{"city": "\\u4e2d\\u56fd"}'
    # Test UTF-8 input
    utf8_input = '{"city": "中国"}'
    try:
        ascii_result = utils.display_for_field(ascii_input, field, '')
        utf8_result = utils.display_for_field(utf8_input, field, '')
        return {'ascii_result': ascii_result, 'utf8_result': utf8_result}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_13_get_prep_value_nested_unicode():
    """O01 [A vs B vs C vs D]: get_prep_value with nested Unicode structures.
    Tests complex nested data with multiple Unicode strings."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    nested_data = {
        'users': [
            {'name': '张三', 'email': 'zhang@example.com'},
            {'name': '李四', 'email': 'li@example.com'}
        ],
        'metadata': {'language': '中文', 'region': '亚洲'}
    }
    result = field.get_prep_value(nested_data)
    return result


def probe_14_prepare_value_nested_unicode():
    """O02 [A vs B vs C vs D]: prepare_value with nested Unicode structures.
    Tests complex nested data with multiple Unicode strings."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    nested_data = {
        'users': [
            {'name': '张三', 'email': 'zhang@example.com'},
            {'name': '李四', 'email': 'li@example.com'}
        ],
        'metadata': {'language': '中文', 'region': '亚洲'}
    }
    result = field.prepare_value(nested_data)
    return result


def probe_15_from_db_value_mixed_encoding():
    """O03 [B vs others]: from_db_value with mixed encoding in same JSON.
    Tests JSON containing both ASCII-escaped and UTF-8 strings."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    # This JSON contains both escaped and unescaped Unicode
    mixed_input = '{"escaped": "\\u4e2d\\u56fd", "utf8": "中国", "ascii": "hello"}'
    try:
        result = field.from_db_value(mixed_input, None, None)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_16_admin_display_nested_unicode():
    """O05 [B vs others]: admin display with nested Unicode structures.
    Tests display_for_field with complex nested Unicode data."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    nested_data = {
        'users': [
            {'name': '张三', 'email': 'zhang@example.com'},
            {'name': '李四', 'email': 'li@example.com'}
        ],
        'metadata': {'language': '中文', 'region': '亚洲'}
    }
    try:
        result = utils.display_for_field(nested_data, field, '')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_17_prepare_value_empty_string():
    """PRESERVE: prepare_value should handle empty string correctly.
    Tests edge case of empty string input."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    result = field.prepare_value('')
    return result


def probe_18_get_prep_value_empty_string():
    """PRESERVE: get_prep_value should handle empty string correctly.
    Tests edge case of empty string input."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value('')
    return result


def probe_19_admin_display_invalid_json():
    """O05 [B vs others]: admin display should handle invalid JSON gracefully.
    Tests display_for_field with malformed JSON string."""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    invalid_json = '{"city": "中国", "population":}'
    try:
        result = utils.display_for_field(invalid_json, field, 'INVALID')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_20_prepare_value_special_chars():
    """O02 [A vs B vs C vs D]: prepare_value with special Unicode characters.
    Tests emoji and other Unicode characters beyond basic CJK."""
    from django.forms.fields import JSONField as FormJSONField
    field = FormJSONField()
    special_data = {'emoji': '🚀🌍', 'symbols': '©®™', 'math': '∑∫√'}
    result = field.prepare_value(special_data)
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
