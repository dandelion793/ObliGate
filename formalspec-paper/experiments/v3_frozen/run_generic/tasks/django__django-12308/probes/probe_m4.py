import json
from unittest.mock import Mock, patch

def probe_01_jsonfield_display_calls_get_prep_value():
    """O01: display_for_field should call get_prep_value method of JSONField instances when displaying readonly JSONField values"""
    # Import inside function as required
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    # Create a mock JSONField that has get_prep_value method
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(return_value='{"foo": "bar"}')
    
    # Call display_for_field with a JSONField value
    result = display_for_field({"foo": "bar"}, json_field, "-")
    
    # Observe whether get_prep_value was called
    return {"get_prep_value_called": json_field.get_prep_value.called, "call_count": json_field.get_prep_value.call_count}

def probe_02_jsonfield_none_handling():
    """O03: display_for_field should handle JSONField values that are None by returning the empty_value_display parameter value"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(return_value=None)
    
    result = display_for_field(None, json_field, "EMPTY")
    return result

def probe_03_jsonfield_valid_json_formatting():
    """O04: The fix should ensure JSONField values are displayed as valid JSON strings (e.g., {'foo': 'bar'} should be displayed as {"foo": "bar"} with proper quoting)"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    # Mock JSONField that returns properly formatted JSON string from get_prep_value
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(return_value='{"foo": "bar", "nested": {"key": "value"}}')
    
    result = display_for_field({"foo": "bar", "nested": {"key": "value"}}, json_field, "-")
    return result

def probe_04_jsonfield_invalidjsoninput_handling():
    """O05: The implementation should use the field's get_prep_value method to prepare JSONField values for display, which will properly handle InvalidJSONInput cases"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    # Mock JSONField that handles InvalidJSONInput case in get_prep_value
    json_field = Mock(spec=models.JSONField)
    # Simulate InvalidJSONInput case - get_prep_value returns a string representation
    json_field.get_prep_value = Mock(return_value='{"invalid": "json"}')
    
    result = display_for_field("invalid_json_input", json_field, "-")
    return result

def probe_05_booleanfield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for BooleanField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    bool_field = Mock(spec=models.BooleanField)
    bool_field.flatchoices = None
    
    result = display_for_field(True, bool_field, "-")
    return result

def probe_06_datetimefield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for DateTimeField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    from datetime import datetime
    
    dt_field = Mock(spec=models.DateTimeField)
    dt_field.flatchoices = None
    
    test_dt = datetime(2023, 1, 1, 12, 0, 0)
    result = display_for_field(test_dt, dt_field, "-")
    return result

def probe_07_datefield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for DateField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    from datetime import date
    
    date_field = Mock(spec=models.DateField)
    date_field.flatchoices = None
    
    test_date = date(2023, 1, 1)
    result = display_for_field(test_date, date_field, "-")
    return result

def probe_08_timefield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for TimeField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    from datetime import time
    
    time_field = Mock(spec=models.TimeField)
    time_field.flatchoices = None
    
    test_time = time(12, 0, 0)
    result = display_for_field(test_time, time_field, "-")
    return result

def probe_09_decimalfield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for DecimalField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    from decimal import Decimal
    
    decimal_field = Mock(spec=models.DecimalField)
    decimal_field.flatchoices = None
    decimal_field.decimal_places = 2
    
    result = display_for_field(Decimal('123.456'), decimal_field, "-")
    return result

def probe_10_integerfield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for IntegerField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    int_field = Mock(spec=models.IntegerField)
    int_field.flatchoices = None
    
    result = display_for_field(42, int_field, "-")
    return result

def probe_11_floatfield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for FloatField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    float_field = Mock(spec=models.FloatField)
    float_field.flatchoices = None
    
    result = display_for_field(3.14159, float_field, "-")
    return result

def probe_12_filefield_preserves_behavior():
    """PRESERVE: display_for_field should preserve existing behavior for FileField"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    from django.core.files.base import ContentFile
    
    file_field = Mock(spec=models.FileField)
    file_field.flatchoices = None
    
    # Mock a file object with url attribute
    mock_file = Mock()
    mock_file.url = "/media/test.txt"
    
    result = display_for_field(mock_file, file_field, "-")
    return result

def probe_13_empty_dict_jsonfield():
    """O01/O04: display_for_field with empty dict JSONField value"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(return_value='{}')
    
    result = display_for_field({}, json_field, "-")
    return result

def probe_14_nested_jsonfield():
    """O01/O04: display_for_field with deeply nested JSONField value"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    nested_data = {"a": 1, "b": {"c": 2, "d": {"e": 3}}}
    json_field.get_prep_value = Mock(return_value=json.dumps(nested_data))
    
    result = display_for_field(nested_data, json_field, "-")
    return result

def probe_15_jsonfield_with_special_chars():
    """O04: display_for_field with JSONField containing special characters that need proper escaping"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    special_data = {"quote": '"', "backslash": "\\", "newline": "\n", "tab": "\t"}
    json_field.get_prep_value = Mock(return_value=json.dumps(special_data))
    
    result = display_for_field(special_data, json_field, "-")
    return result

def probe_16_jsonfield_unicode_handling():
    """O04: display_for_field with JSONField containing Unicode characters"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    unicode_data = {"greeting": "Hello, 世界", "emoji": "👍"}
    json_field.get_prep_value = Mock(return_value=json.dumps(unicode_data, ensure_ascii=False))
    
    result = display_for_field(unicode_data, json_field, "-")
    return result

def probe_17_jsonfield_list_value():
    """O01/O04: display_for_field with JSONField containing list value"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    list_data = [1, "two", {"three": 3}]
    json_field.get_prep_value = Mock(return_value=json.dumps(list_data))
    
    result = display_for_field(list_data, json_field, "-")
    return result

def probe_18_jsonfield_get_prep_value_exception():
    """O05: display_for_field behavior when get_prep_value raises an exception"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(side_effect=Exception("get_prep_value failed"))
    
    try:
        result = display_for_field({"test": "data"}, json_field, "-")
        return {"result": result, "exception_occurred": False}
    except Exception as e:
        return {"exception_type": type(e).__name__, "exception_message": str(e), "exception_occurred": True}

def probe_19_jsonfield_empty_string_value():
    """O01/O03: display_for_field with empty string JSONField value"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    json_field.get_prep_value = Mock(return_value='""')
    
    result = display_for_field("", json_field, "-")
    return result

def probe_20_jsonfield_numeric_values():
    """O04: display_for_field with JSONField containing numeric values to verify proper JSON formatting"""
    from django.contrib.admin.utils import display_for_field
    from django.db import models
    
    json_field = Mock(spec=models.JSONField)
    numeric_data = {"int": 42, "float": 3.14, "negative": -123, "zero": 0}
    json_field.get_prep_value = Mock(return_value=json.dumps(numeric_data))
    
    result = display_for_field(numeric_data, json_field, "-")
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
