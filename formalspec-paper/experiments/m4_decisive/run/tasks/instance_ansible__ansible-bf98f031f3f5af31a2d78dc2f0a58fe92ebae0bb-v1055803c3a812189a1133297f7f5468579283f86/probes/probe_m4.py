import sys
from collections import OrderedDict, defaultdict, namedtuple
from datetime import datetime, date
from decimal import Decimal

def probe_01_remove_values_string_replacement():
    """O01: remove_values replaces occurrences of no_log_strings in values with '********', without altering keys"""
    try:
        from lib.ansible.module_utils.basic import remove_values
        from lib.ansible.module_utils._text import to_native
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    data = {"password": "my_secret_password", "url": "https://user:pass@host.com"}
    no_log_strings = ["password", "pass"]
    result = remove_values(data, no_log_strings)
    return {
        "password_value": result.get("password"),
        "url_value": result.get("url"),
        "keys_unchanged": list(result.keys()) == ["password", "url"]
    }

def probe_02_remove_values_scalar_preservation():
    """O02: remove_values preserves scalars (numbers, booleans, None, dates) unchanged"""
    try:
        from lib.ansible.module_utils.basic import remove_values
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    data = {
        "int_val": 42,
        "float_val": 3.14,
        "bool_val": True,
        "none_val": None,
        "date_val": date(2020, 1, 1),
        "datetime_val": datetime(2020, 1, 1, 12, 0),
        "str_val": "normal string"
    }
    no_log_strings = ["secret"]
    result = remove_values(data, no_log_strings)
    return {
        "int_val": result["int_val"],
        "float_val": result["float_val"],
        "bool_val": result["bool_val"],
        "none_val": result["none_val"],
        "date_val": str(result["date_val"]) if hasattr(result["date_val"], "isoformat") else result["date_val"],
        "datetime_val": str(result["datetime_val"]) if hasattr(result["datetime_val"], "isoformat") else result["datetime_val"],
        "str_val": result["str_val"]
    }

def probe_03_sanitize_keys_mapping_only():
    """O03: sanitize_keys only processes mappings; non-mappings returned unchanged"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    test_cases = [
        "string",
        42,
        3.14,
        True,
        None,
        [1, 2, 3],
        (1, 2, 3),
        {1, 2, 3},
        date(2020, 1, 1),
        datetime(2020, 1, 1, 12, 0)
    ]
    
    results = []
    for case in test_cases:
        try:
            result = sanitize_keys(case, ["password"])
            results.append({"input_type": type(case).__name__, "result": result, "same_object": case is result})
        except Exception as e:
            results.append({"input_type": type(case).__name__, "error": str(e)})
    
    return {"results": results}

def probe_04_sanitize_keys_class_preservation():
    """O04: sanitize_keys preserves original container class unless sensitive substring matches"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    # Test with OrderedDict and dict
    od = OrderedDict([("password", "secret"), ("normal", "value")])
    d = {"password": "secret", "normal": "value"}
    
    no_log_strings = ["password"]
    
    try:
        od_result = sanitize_keys(od, no_log_strings)
        d_result = sanitize_keys(d, no_log_strings)
        return {
            "ordered_dict_type": type(od_result).__name__,
            "dict_type": type(d_result).__name__,
            "ordered_dict_keys": list(od_result.keys()),
            "dict_keys": list(d_result.keys())
        }
    except Exception as e:
        return {"error": str(e)}

def probe_05_sanitize_keys_recursive_nested():
    """O05: sanitize_keys applies redaction recursively to every mapping at any level"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    nested_data = {
        "level1": {
            "password": "secret1",
            "nested": {
                "api_key": "secret2",
                "inner": {
                    "token": "secret3"
                }
            }
        },
        "list_of_dicts": [
            {"pwd": "secret4"},
            {"credentials": "secret5"}
        ],
        "set_of_mappings": [{"auth": "secret6"}]
    }
    
    no_log_strings = ["password", "pwd", "api_key", "token", "credentials", "auth"]
    
    try:
        result = sanitize_keys(nested_data, no_log_strings)
        return {
            "level1_password_key": list(result["level1"].keys())[0] if result["level1"] else None,
            "nested_api_key_key": list(result["level1"]["nested"].keys())[0] if result["level1"]["nested"] else None,
            "inner_token_key": list(result["level1"]["nested"]["inner"].keys())[0] if result["level1"]["nested"]["inner"] else None,
            "list_first_pwd_key": list(result["list_of_dicts"][0].keys())[0] if result["list_of_dicts"] else None,
            "set_first_auth_key": list(result["set_of_mappings"][0].keys())[0] if result["set_of_mappings"] else None
        }
    except Exception as e:
        return {"error": str(e)}

def probe_06_sanitize_keys_ignore_keys_exact_match():
    """O06: ignore_keys preserves exact key names even if they contain sensitive substrings"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {
        "password": "secret1",
        "changed": "secret2",
        "rc": "secret3",
        "msg": "secret4",
        "password_changed": "secret5"
    }
    
    no_log_strings = ["password", "changed", "rc", "msg"]
    ignore_keys = frozenset(["changed", "rc", "msg"])
    
    try:
        result = sanitize_keys(data, no_log_strings, ignore_keys)
        return {
            "password_key": list(result.keys())[0] if "password" in result else None,
            "changed_key": list(result.keys())[1] if len(result) > 1 else None,
            "rc_key": list(result.keys())[2] if len(result) > 2 else None,
            "msg_key": list(result.keys())[3] if len(result) > 3 else None,
            "password_changed_key": list(result.keys())[4] if len(result) > 4 else None,
            "all_keys": list(result.keys())
        }
    except Exception as e:
        return {"error": str(e)}

def probe_07_uri_module_sanitize_keys_invocation():
    """O07: uri module invokes sanitize_keys on response dict when no_log_values present, using NO_MODIFY_KEYS"""
    try:
        from lib.ansible.modules.uri import NO_MODIFY_KEYS
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError as e:
        # Check if NO_MODIFY_KEYS exists in uri.py
        try:
            import lib.ansible.modules.uri as uri_module
            NO_MODIFY_KEYS = getattr(uri_module, 'NO_MODIFY_KEYS', None)
            if NO_MODIFY_KEYS is None:
                return {"error": "NO_MODIFY_KEYS_not_found"}
        except:
            return {"error": "NO_MODIFY_KEYS_import_error"}
    
    # Simulate uri module behavior: check if NO_MODIFY_KEYS contains expected keys
    expected_keys = {"msg", "exception", "warnings", "deprecations", "failed", "skipped", "changed", "rc", "stdout", "stderr", "elapsed", "path", "location", "content_type"}
    
    if isinstance(NO_MODIFY_KEYS, (frozenset, set)):
        found_keys = set(NO_MODIFY_KEYS) & expected_keys
        missing_keys = expected_keys - set(NO_MODIFY_KEYS)
        return {
            "NO_MODIFY_KEYS_type": type(NO_MODIFY_KEYS).__name__,
            "found_keys_count": len(found_keys),
            "missing_keys": list(missing_keys),
            "has_all_expected": len(missing_keys) == 0
        }
    else:
        return {"error": "NO_MODIFY_KEYS_not_frozenset"}

def probe_08_asterisk_replacement_exact():
    """O08: Both functions replace with exactly eight asterisks ('********')"""
    try:
        from lib.ansible.module_utils.basic import remove_values, sanitize_keys
    except ImportError:
        return {"error": "functions_not_found"}
    
    # Test remove_values
    data1 = {"password": "my_password"}
    no_log1 = ["password"]
    result1 = remove_values(data1, no_log1)
    
    # Test sanitize_keys
    data2 = {"password_field": "value"}
    no_log2 = ["password"]
    result2 = sanitize_keys(data2, no_log2)
    
    return {
        "remove_values_replacement": result1["password"] if "password" in result1 else None,
        "sanitize_keys_replacement": list(result2.keys())[0] if result2 else None,
        "remove_values_length": len(result1["password"]) if "password" in result1 else 0,
        "sanitize_keys_length": len(list(result2.keys())[0]) if result2 else 0
    }

def probe_09_to_native_conversion():
    """O09: Functions accept any iterable of text/binary values and convert via to_native"""
    try:
        from lib.ansible.module_utils.basic import remove_values, sanitize_keys
        from lib.ansible.module_utils._text import to_native
    except ImportError:
        return {"error": "functions_or_to_native_not_found"}
    
    # Test with bytes and unicode mixed
    try:
        data = {"password": b"binary_secret", "token": u"unicode_secret"}
        no_log_strings = [b"password", u"token"]
        
        # Try remove_values first
        result1 = remove_values(data, no_log_strings)
        
        # Try sanitize_keys
        data2 = {b"password_key": "value", u"token_key": "value"}
        result2 = sanitize_keys(data2, no_log_strings)
        
        return {
            "remove_values_bytes_handled": isinstance(result1.get("password"), str) or result1.get("password") == "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER",
            "sanitize_keys_bytes_handled": len(result2) > 0 if result2 else False,
            "no_log_strings_converted": True
        }
    except Exception as e:
        return {"error": str(e), "traceback": str(sys.exc_info()[2])}

def probe_10_exact_match_replacement():
    """O10: When key exactly matches no_log_strings entry, replace with VALUE_SPECIFIED_IN_NO_LOG_PARAMETER"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {
        "password": "secret1",
        "api_key": "secret2",
        "normal_key": "value"
    }
    
    no_log_strings = ["password", "api_key"]
    
    try:
        result = sanitize_keys(data, no_log_strings)
        keys = list(result.keys())
        # Check if exact matches were replaced with sentinel
        sentinel_found = any("VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(k) for k in keys)
        return {
            "password_replaced": "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(keys[0]) if keys else False,
            "api_key_replaced": "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(keys[1]) if len(keys) > 1 else False,
            "all_keys": keys
        }
    except Exception as e:
        return {"error": str(e)}

def probe_11_sanitize_keys_ansible_prefix_ignored():
    """PRESERVE: Keys beginning with '_ansible' are preserved unchanged"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {
        "_ansible_verbose_always": "value",
        "_ansible_no_log": "value",
        "password": "secret",
        "normal": "value"
    }
    
    no_log_strings = ["password"]
    
    try:
        result = sanitize_keys(data, no_log_strings)
        return {
            "_ansible_verbose_always_unchanged": "_ansible_verbose_always" in result,
            "_ansible_no_log_unchanged": "_ansible_no_log" in result,
            "password_redacted": "password" not in result or "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(list(result.keys())[0]),
            "all_keys": list(result.keys())
        }
    except Exception as e:
        return {"error": str(e)}

def probe_12_remove_values_empty_no_log():
    """PRESERVE: remove_values with empty no_log_strings returns original structure unchanged"""
    try:
        from lib.ansible.module_utils.basic import remove_values
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    data = {"password": "secret", "normal": "value", "list": [1, 2, 3]}
    no_log_strings = []
    
    try:
        result = remove_values(data, no_log_strings)
        return {
            "password_unchanged": result.get("password") == "secret",
            "normal_unchanged": result.get("normal") == "value",
            "list_unchanged": result.get("list") == [1, 2, 3],
            "same_structure": type(result) == type(data)
        }
    except Exception as e:
        return {"error": str(e)}

def probe_13_sanitize_keys_empty_no_log():
    """PRESERVE: sanitize_keys with empty no_log_strings returns original structure unchanged"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {"password": "secret", "normal": "value", "nested": {"api_key": "secret"}}
    no_log_strings = []
    
    try:
        result = sanitize_keys(data, no_log_strings)
        return {
            "password_unchanged": "password" in result,
            "normal_unchanged": "normal" in result,
            "nested_unchanged": "nested" in result and "api_key" in result["nested"],
            "same_structure": type(result) == type(data)
        }
    except Exception as e:
        return {"error": str(e)}

def probe_14_remove_values_nested_containers():
    """O02: remove_values handles nested structures of arbitrary depth without recursion limits"""
    try:
        from lib.ansible.module_utils.basic import remove_values
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    # Deeply nested structure: dict -> list -> dict -> tuple -> dict
    deep_data = {
        "level1": [
            {"level2": ("level3", {"password": "deep_secret"})}
        ]
    }
    
    no_log_strings = ["password"]
    
    try:
        result = remove_values(deep_data, no_log_strings)
        # Navigate to the deep value
        deep_value = result["level1"][0]["level2"][1]["password"]
        return {
            "deep_replacement": deep_value,
            "structure_preserved": isinstance(result, dict) and isinstance(result["level1"], list)
        }
    except Exception as e:
        return {"error": str(e)}

def probe_15_sanitize_keys_ignore_keys_frozenset():
    """O06: ignore_keys must be frozenset (as specified in signature)"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {"password": "secret", "changed": "value"}
    no_log_strings = ["password"]
    
    # Test with frozenset (should work)
    ignore_frozen = frozenset(["changed"])
    
    try:
        result_frozen = sanitize_keys(data, no_log_strings, ignore_frozen)
        # Test with regular set (should also work per Python duck-typing, but signature specifies frozenset)
        ignore_set = {"changed"}
        result_set = sanitize_keys(data, no_log_strings, ignore_set)
        
        return {
            "frozenset_works": "changed" in result_frozen,
            "set_works": "changed" in result_set,
            "frozenset_keys": list(result_frozen.keys()),
            "set_keys": list(result_set.keys())
        }
    except Exception as e:
        return {"error": str(e)}

def probe_16_remove_values_binary_input():
    """O09: remove_values handles binary input in no_log_strings"""
    try:
        from lib.ansible.module_utils.basic import remove_values
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    data = {"password": b"binary_password"}
    no_log_strings = [b"password"]
    
    try:
        result = remove_values(data, no_log_strings)
        return {
            "binary_replaced": result.get("password") == b"********",
            "type_preserved": isinstance(result.get("password"), bytes)
        }
    except Exception as e:
        return {"error": str(e)}

def probe_17_sanitize_keys_unicode_keys():
    """PRESERVE: sanitize_keys handles unicode keys correctly"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    # Unicode keys
    data = {
        u"pässwörd": "secret",
        u"normal": "value"
    }
    
    no_log_strings = [u"pässwörd"]
    
    try:
        result = sanitize_keys(data, no_log_strings)
        keys = list(result.keys())
        return {
            "unicode_key_processed": len(keys) > 0,
            "key_types": [type(k).__name__ for k in keys],
            "all_keys": [str(k) for k in keys]
        }
    except Exception as e:
        return {"error": str(e)}

def probe_18_remove_values_none_value():
    """O02: remove_values preserves None values unchanged"""
    try:
        from lib.ansible.module_utils.basic import remove_values
    except ImportError:
        return {"error": "remove_values_not_found"}
    
    data = {"password": None, "normal": "value"}
    no_log_strings = ["password"]
    
    try:
        result = remove_values(data, no_log_strings)
        return {
            "none_preserved": result.get("password") is None,
            "normal_unchanged": result.get("normal") == "value"
        }
    except Exception as e:
        return {"error": str(e)}

def probe_19_sanitize_keys_non_mapping_containers():
    """O04: sanitize_keys leaves non-mapping containers (lists, tuples, sets) unmodified but processes their mapping elements"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = [
        {"password": "secret1"},
        ("normal", "value"),
        {"api_key": "secret2"}
    ]
    
    no_log_strings = ["password", "api_key"]
    
    try:
        result = sanitize_keys(data, no_log_strings)
        return {
            "list_type_preserved": isinstance(result, list),
            "first_dict_processed": "password" not in result[0] or "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(list(result[0].keys())[0]),
            "second_tuple_unchanged": isinstance(result[1], tuple),
            "third_dict_processed": "api_key" not in result[2] or "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER" in str(list(result[2].keys())[0]),
            "length_unchanged": len(result) == 3
        }
    except Exception as e:
        return {"error": str(e)}

def probe_20_sanitize_keys_case_insensitive_matching():
    """PRESERVE: sanitize_keys behavior regarding case sensitivity (not specified, so preserve current)"""
    try:
        from lib.ansible.module_utils.basic import sanitize_keys
    except ImportError:
        return {"error": "sanitize_keys_not_found"}
    
    data = {"Password": "secret", "PASSWORD": "secret2", "password": "secret3"}
    no_log_strings = ["password"]
    
    try:
        result = sanitize_keys(data, no_log_strings)
        keys = list(result.keys())
        return {
            "case_sensitive_behavior": keys,
            "original_keys_count": len(data),
            "result_keys_count": len(keys)
        }
    except Exception as e:
        return {"error": str(e)}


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
