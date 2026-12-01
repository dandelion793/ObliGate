import json
from django.db.models.fields.json import JSONField
from django.forms.fields import JSONField as FormJSONField
from django.contrib.admin.utils import display_for_field


def probe_01_get_prep_value_unicode():
    """O01: get_prep_value should serialize Unicode strings as UTF-8, not ASCII escapes"""
    field = JSONField()
    result = field.get_prep_value('中国')
    return result


def probe_02_get_prep_value_none():
    """O04: get_prep_value should handle None values unchanged"""
    field = JSONField()
    result = field.get_prep_value(None)
    return result


def probe_03_get_prep_value_dict():
    """O04: get_prep_value should handle dict with Unicode keys/values"""
    field = JSONField()
    result = field.get_prep_value({'name': '中国', 'city': '北京'})
    return result


def probe_04_get_prep_value_nested():
    """O04: get_prep_value should handle nested Unicode structures"""
    field = JSONField()
    result = field.get_prep_value({'users': [{'id': 1, 'name': '张三'}, {'id': 2, 'name': '李四'}]})
    return result


def probe_05_prepare_value_unicode():
    """O02: prepare_value should serialize Unicode strings as UTF-8, not ASCII escapes"""
    field = FormJSONField()
    result = field.prepare_value('中国')
    return result


def probe_06_prepare_value_none():
    """O04: prepare_value should handle None values unchanged"""
    field = FormJSONField()
    result = field.prepare_value(None)
    return result


def probe_07_prepare_value_list():
    """O04: prepare_value should handle list with Unicode strings"""
    field = FormJSONField()
    result = field.prepare_value(['中国', '日本', '韩国'])
    return result


def probe_08_from_db_value_ascii_escaped():
    """O03: from_db_value should handle ASCII-escaped JSON strings (backward compatibility)"""
    field = JSONField()
    # Simulate legacy database value with ASCII escapes
    ascii_escaped = '"\\u4e2d\\u56fd"'
    result = field.from_db_value(ascii_escaped, None, None)
    return result


def probe_09_from_db_value_utf8():
    """O03: from_db_value should handle UTF-8 encoded JSON strings"""
    field = JSONField()
    # Simulate new database value with UTF-8
    utf8_encoded = '"中国"'
    result = field.from_db_value(utf8_encoded, None, None)
    return result


def probe_10_from_db_value_mixed():
    """O03: from_db_value should handle mixed content (ASCII escapes + UTF-8)"""
    field = JSONField()
    # Mixed: dict with both escaped and direct Unicode
    mixed_json = '{"name": "\\u4e2d\\u56fd", "city": "北京"}'
    result = field.from_db_value(mixed_json, None, None)
    return result


def probe_11_admin_display_unicode():
    """O05: admin display should show Unicode characters as readable text"""
    # Since display_for_field requires a field instance and value, we simulate
    # the behavior by checking what would be displayed for a Unicode string
    # We can't call display_for_field directly without a real field instance,
    # so we test the underlying serialization behavior that affects admin display
    field = JSONField()
    prep_result = field.get_prep_value('中国')
    # Admin display uses the prepared value in some contexts, but also may use
    # the raw value. The key is that the admin should not show \u escapes.
    # We check that get_prep_value produces UTF-8 string, not escaped
    return prep_result


def probe_12_admin_display_ascii_escaped():
    """PRESERVE: admin display should still work with existing ASCII-escaped data"""
    field = JSONField()
    # Legacy data stored as ASCII escapes should still be readable in admin
    # even if displayed as escapes - the requirement is about new behavior,
    # but backward compatibility must be preserved
    ascii_escaped = '"\\u4e2d\\u56fd"'
    result = field.from_db_value(ascii_escaped, None, None)
    return result


def probe_13_get_prep_value_invalid_json():
    """O04: get_prep_value should raise appropriate error for invalid JSON"""
    field = JSONField()
    try:
        field.get_prep_value(lambda x: x)  # Non-serializable
        return "no_error"
    except (TypeError, ValueError):
        return "error_raised"
    except Exception as e:
        return f"unexpected_error_{type(e).__name__}"


def probe_14_prepare_value_invalid_json():
    """O04: prepare_value should raise appropriate error for invalid JSON"""
    field = FormJSONField()
    try:
        field.prepare_value(lambda x: x)  # Non-serializable
        return "no_error"
    except (TypeError, ValueError):
        return "error_raised"
    except Exception as e:
        return f"unexpected_error_{type(e).__name__}"


def probe_15_from_db_value_none():
    """O04: from_db_value should handle None input unchanged"""
    field = JSONField()
    result = field.from_db_value(None, None, None)
    return result


def probe_16_from_db_value_invalid_json_string():
    """O04: from_db_value should handle invalid JSON string by returning it unchanged"""
    field = JSONField()
    invalid_json = "not valid json"
    result = field.from_db_value(invalid_json, None, None)
    return result


def probe_17_get_prep_value_empty_string():
    """O04: get_prep_value should handle empty string"""
    field = JSONField()
    result = field.get_prep_value('')
    return result


def probe_18_prepare_value_empty_string():
    """O04: prepare_value should handle empty string"""
    field = FormJSONField()
    result = field.prepare_value('')
    return result


def probe_19_get_prep_value_boolean():
    """O04: get_prep_value should handle boolean values correctly"""
    field = JSONField()
    result_true = field.get_prep_value(True)
    result_false = field.get_prep_value(False)
    return {"true": result_true, "false": result_false}


def probe_20_prepare_value_boolean():
    """O04: prepare_value should handle boolean values correctly"""
    field = FormJSONField()
    result_true = field.prepare_value(True)
    result_false = field.prepare_value(False)
    return {"true": result_true, "false": result_false}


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
