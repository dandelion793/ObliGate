import sys
from collections import OrderedDict, defaultdict, deque
from datetime import datetime, date
from ansible.module_utils.basic import remove_values
from ansible.module_utils._text import to_native, to_bytes, to_text

def probe_01_remove_values_string_no_change():
    """O01: remove_values must replace every occurrence of any string in no_log_strings found in values with '********', without altering key names.
    O08: Must replace with exactly eight asterisks.
    PRESERVE: Non-dict inputs unchanged."""
    # Test with simple string value - should be redacted
    result = remove_values("password123", ["password"])
    return result

def probe_02_remove_values_dict_keys_unchanged():
    """O01: remove_values must not alter key names in dictionaries.
    O02: Must preserve outer class and scalar values.
    O08: Must use exactly eight asterisks."""
    # Input dict with sensitive key and value - only value should change
    data = {"password_field": "my_secret_password"}
    result = remove_values(data, ["password"])
    return result

def probe_03_remove_values_nested_dict_keys_unchanged():
    """O02: remove_values must process arbitrarily deep structures without error.
    O01: Keys must remain unchanged while values are redacted."""
    data = {"outer": {"password_key": "secret_value"}}
    result = remove_values(data, ["secret"])
    return result

def probe_04_remove_values_scalars_unchanged():
    """O02: remove_values must preserve scalar values (numbers, booleans, dates, None) unchanged."""
    # Test various scalars that should pass through unchanged
    test_cases = [42, 3.14, True, False, None, datetime(2020, 1, 1), date(2020, 1, 1)]
    results = []
    for case in test_cases:
        try:
            result = remove_values(case, ["password"])
            results.append(result)
        except Exception as e:
            results.append(str(type(e).__name__))
    return results

def probe_05_remove_values_list_preserves_type():
    """O02: remove_values must return new object whose outer class matches received argument."""
    data = ["password1", "normal", "password2"]
    result = remove_values(data, ["password"])
    return {"type": type(result).__name__, "value": result}

def probe_06_remove_values_tuple_preserves_type():
    """O02: remove_values must preserve outer class for tuples."""
    data = ("password1", "normal", "password2")
    result = remove_values(data, ["password"])
    return {"type": type(result).__name__, "value": result}

def probe_07_remove_values_ordered_dict_preserves_type():
    """O02: remove_values must preserve outer class for OrderedDict."""
    from collections import OrderedDict
    data = OrderedDict([("password_key", "secret"), ("normal_key", "value")])
    result = remove_values(data, ["password", "secret"])
    return {"type": type(result).__name__, "keys": list(result.keys())}

def probe_08_remove_values_binary_strings():
    """O09: remove_values must accept binary values in no_log_strings and convert via to_native."""
    # Test with bytes in no_log_strings
    data = {"key": b"mypassword123"}
    result = remove_values(data, [b"password"])
    return result

def probe_09_remove_values_mixed_encoding():
    """O09: remove_values must handle mixed text/binary no_log_strings."""
    data = {"key": "mypassword123"}
    result = remove_values(data, ["password", b"secret"])
    return result

def probe_10_remove_values_empty_no_log():
    """Edge case: empty no_log_strings iterable."""
    data = {"password": "secret"}
    result = remove_values(data, [])
    return result

def probe_11_remove_values_none_input():
    """Edge case: None as input."""
    result = remove_values(None, ["password"])
    return result

def probe_12_remove_values_unicode_edge_case():
    """O08: Must replace with exactly eight asterisks even with unicode."""
    data = {"key": "pässwörd123"}
    result = remove_values(data, ["pässwörd"])
    return result

def probe_13_sanitize_keys_not_implemented():
    """PRESERVE: sanitize_keys function does not exist in unchanged code - should raise AttributeError."""
    try:
        from ansible.module_utils.basic import sanitize_keys
        return "exists"
    except ImportError:
        return "import_error"
    except AttributeError:
        return "attr_error"

def probe_14_no_modify_keys_constant():
    """PRESERVE: NO_MODIFY_KEYS constant does not exist in unchanged code."""
    try:
        from ansible.module_utils.basic import NO_MODIFY_KEYS
        return "exists"
    except ImportError:
        return "import_error"
    except AttributeError:
        return "attr_error"

def probe_15_value_specified_in_no_log_parameter():
    """PRESERVE: VALUE_SPECIFIED_IN_NO_LOG_PARAMETER constant does not exist in unchanged code."""
    try:
        from ansible.module_utils.basic import VALUE_SPECIFIED_IN_NO_LOG_PARAMETER
        return "exists"
    except ImportError:
        return "import_error"
    except AttributeError:
        return "attr_error"

def probe_16_remove_values_recursive_depth():
    """O02: remove_values must handle nested structures of arbitrary depth without exceeding recursion limits.
    Test with deeply nested structure."""
    # Build a 5-level deep nested dict
    data = {"a": {"b": {"c": {"d": {"e": "password123"}}}}}
    result = remove_values(data, ["password"])
    return result

def probe_17_remove_values_set_input():
    """O02: remove_values must handle set inputs."""
    data = {"password1", "normal", "password2"}
    result = remove_values(data, ["password"])
    return {"type": type(result).__name__, "value": sorted(list(result)) if hasattr(result, '__iter__') and not isinstance(result, str) else result}

def probe_18_remove_values_frozenset_input():
    """O02: remove_values must handle frozenset inputs."""
    from collections import Mapping
    data = frozenset(["password1", "normal", "password2"])
    result = remove_values(data, ["password"])
    return {"type": type(result).__name__, "value": sorted(list(result)) if hasattr(result, '__iter__') and not isinstance(result, str) else result}

def probe_19_remove_values_datetime_isoformat():
    """O02: remove_values must handle datetime objects by converting to isoformat string."""
    dt = datetime(2020, 1, 1, 12, 30, 45)
    result = remove_values(dt, ["2020"])
    return result

def probe_20_remove_values_to_native_conversion():
    """O09: remove_values must convert no_log_strings to native strings via to_native."""
    # Test with different string types
    data = {"key": "password123"}
    # This will test whether the implementation properly handles conversion
    # Using a custom string-like object would be complex, so test with known conversions
    result = remove_values(data, ["password"])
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
