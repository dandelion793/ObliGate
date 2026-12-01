import json
from django.contrib.admin.utils import display_for_field
from django.db import models


def probe_01_json_field_dict_display():
    """O01: display_for_field should call get_prep_value for JSONField to ensure proper JSON formatting instead of str() conversion.
    Test with a simple dict value to observe JSON vs Python representation.
    """
    # Create a mock JSONField instance (using actual Django JSONField class)
    field = models.JSONField()
    value = {"foo": "bar"}
    result = display_for_field(value, field, "-")
    return result


def probe_02_json_field_none_handling():
    """O03: display_for_field should handle JSONField values that are None by returning empty_value_display.
    """
    field = models.JSONField()
    result = display_for_field(None, field, "N/A")
    return result


def probe_03_json_field_nested_dict():
    """O04: Ensure JSONField values are displayed as valid JSON strings with proper quoting.
    Test with nested dict to verify double quotes and proper JSON structure.
    """
    field = models.JSONField()
    value = {"outer": {"inner": "value", "number": 42}, "list": [1, 2, 3]}
    result = display_for_field(value, field, "-")
    return result


def probe_04_json_field_list_value():
    """O01 [A vs B vs C vs D]: Different patches handle list values differently - some may fail or produce invalid JSON.
    """
    field = models.JSONField()
    value = ["a", "b", {"c": "d"}]
    result = display_for_field(value, field, "-")
    return result


def probe_05_json_field_string_value():
    """O01 [B vs C vs D]: String values should be properly quoted in JSON output.
    """
    field = models.JSONField()
    value = "hello world"
    result = display_for_field(value, field, "-")
    return result


def probe_06_json_field_number_value():
    """O01 [A vs B vs C vs D]: Number values should be displayed without quotes in JSON.
    """
    field = models.JSONField()
    value = 42.5
    result = display_for_field(value, field, "-")
    return result


def probe_07_json_field_boolean_value():
    """O01 [A vs B vs C vs D]: Boolean values should be lowercase true/false in JSON.
    """
    field = models.JSONField()
    value = True
    result = display_for_field(value, field, "-")
    return result


def probe_08_json_field_empty_dict():
    """O04: Empty dict should be displayed as {} not {}
    """
    field = models.JSONField()
    value = {}
    result = display_for_field(value, field, "-")
    return result


def probe_09_json_field_special_chars():
    """O04: Values with special characters should be properly escaped in JSON.
    """
    field = models.JSONField()
    value = {"quote": '"', "backslash": "\\", "newline": "\n", "tab": "\t"}
    result = display_for_field(value, field, "-")
    return result


def probe_10_boolean_field_preserve():
    """PRESERVE: display_for_field should preserve existing behavior for BooleanField.
    """
    field = models.BooleanField()
    result_true = display_for_field(True, field, "-")
    result_false = display_for_field(False, field, "-")
    result_none = display_for_field(None, field, "-")
    return {"true": result_true, "false": result_false, "none": result_none}


def probe_11_datetime_field_preserve():
    """PRESERVE: display_for_field should preserve existing behavior for DateTimeField.
    """
    from datetime import datetime
    field = models.DateTimeField()
    # Use a fixed datetime to avoid timezone issues
    dt = datetime(2023, 1, 1, 12, 30, 45)
    result = display_for_field(dt, field, "-")
    return result


def probe_12_file_field_preserve():
    """PRESERVE: display_for_field should preserve existing behavior for FileField.
    """
    # Mock file-like object since we can't create real files in probe
    class MockFile:
        def __init__(self, name):
            self.name = name
            self.url = f"/media/{name}"
    
    field = models.FileField()
    mock_file = MockFile("test.txt")
    result = display_for_field(mock_file, field, "-")
    return result


def probe_13_decimal_field_preserve():
    """PRESERVE: display_for_field should preserve existing behavior for DecimalField.
    """
    from decimal import Decimal
    field = models.DecimalField(decimal_places=2, max_digits=5)
    result = display_for_field(Decimal('123.45'), field, "-")
    return result


def probe_14_integer_field_preserve():
    """PRESERVE: display_for_field should preserve existing behavior for IntegerField.
    """
    field = models.IntegerField()
    result = display_for_field(123, field, "-")
    return result


def probe_15_json_field_encoder_custom():
    """O05: Implementation should use field's get_prep_value method which handles encoder properly.
    Test with custom encoder.
    """
    # Create JSONField with custom encoder
    class CustomEncoder(json.JSONEncoder):
        def encode(self, obj):
            if isinstance(obj, dict) and 'custom' in obj:
                return '{"custom_encoded": true}'
            return super().encode(obj)
    
    field = models.JSONField(encoder=CustomEncoder)
    value = {"custom": True}
    result = display_for_field(value, field, "-")
    return result


def probe_16_json_field_invalid_json_input():
    """O05: Implementation should handle InvalidJSONInput cases properly.
    Since we can't import InvalidJSONInput directly in unchanged code, test with string that would cause issues.
    """
    field = models.JSONField()
    # This simulates what might come from forms - a string that's not valid JSON
    # but the requirement mentions handling InvalidJSONInput, so we test edge case
    value = "invalid json string"
    try:
        result = display_for_field(value, field, "-")
        return {"result": result, "error": None}
    except Exception as e:
        return {"result": None, "error": type(e).__name__}


def probe_17_json_field_null_handling_consistency():
    """O03 [A vs B vs C vs D]: All patches should handle None consistently, but implementation details may differ.
    Test that None returns empty_value_display in all cases.
    """
    field = models.JSONField()
    result1 = display_for_field(None, field, "NULL")
    result2 = display_for_field(None, field, "")
    result3 = display_for_field(None, field, "—")
    return [result1, result2, result3]


def probe_18_json_field_unicode():
    """O04: Unicode characters should be properly encoded in JSON output.
    """
    field = models.JSONField()
    value = {"unicode": "café 🌍", "emoji": "🚀"}
    result = display_for_field(value, field, "-")
    return result


def probe_19_json_field_deep_nesting():
    """O01 [A vs B vs C vs D]: Deeply nested structures may expose differences in JSON serialization depth handling.
    """
    field = models.JSONField()
    value = {"level1": {"level2": {"level3": {"level4": "deep"}}}}
    result = display_for_field(value, field, "-")
    return result


def probe_20_json_field_large_number():
    """O04: Large numbers should be represented accurately in JSON output.
    """
    field = models.JSONField()
    value = {"big_int": 12345678901234567890, "big_float": 12345678901234567890.123456789}
    result = display_for_field(value, field, "-")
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
