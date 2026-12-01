import decimal
from django.core.exceptions import ValidationError
from django.db.models.fields import DecimalField


def probe_b1g0_01_dict_input():
    """O01: to_python with dict value should raise ValidationError, not TypeError"""
    field = DecimalField()
    try:
        field.to_python({'key': 'value'})
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code, 'message': str(e)}
    except TypeError as e:
        return {'type': 'TypeError', 'message': str(e)}


def probe_b1g0_02_invalid_decimal_string():
    """O02: to_python with invalid decimal string should raise ValidationError with code 'invalid'"""
    field = DecimalField()
    try:
        field.to_python('abc')
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code, 'message': str(e)}
    except Exception as e:
        return {'type': type(e).__name__, 'message': str(e)}


def probe_b1g0_03_valid_decimal_string():
    """O03: to_python with valid decimal string should return Decimal instance"""
    field = DecimalField()
    result = field.to_python('123.45')
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_04_none_value():
    """O04: to_python with None should return None"""
    field = DecimalField()
    result = field.to_python(None)
    return result


def probe_b1g0_05_float_value():
    """O05: to_python with float should use create_decimal_from_float (but we can't observe the method call directly, so check result type and value)"""
    field = DecimalField()
    result = field.to_python(123.45)
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_06_empty_string():
    """PRESERVE: to_python with empty string should return None (existing behavior)"""
    field = DecimalField()
    result = field.to_python('')
    return result


def probe_b1g0_07_whitespace_string():
    """PRESERVE: to_python with whitespace string should be handled by strip logic (existing behavior)"""
    field = DecimalField()
    result = field.to_python('  123.45  ')
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_08_zero_string():
    """PRESERVE: to_python with '0' should return Decimal('0') (existing behavior)"""
    field = DecimalField()
    result = field.to_python('0')
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_09_list_input():
    """O01 [A vs C vs D]: to_python with list value - patches catching ValueError will treat this differently than those only catching TypeError"""
    field = DecimalField()
    try:
        field.to_python([1, 2, 3])
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except TypeError as e:
        return {'type': 'TypeError'}
    except ValueError as e:
        return {'type': 'ValueError'}


def probe_b1g0_10_set_input():
    """O01 [A vs C vs D]: to_python with set value - similar to list, tests ValueError handling"""
    field = DecimalField()
    try:
        field.to_python({1, 2, 3})
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except TypeError as e:
        return {'type': 'TypeError'}
    except ValueError as e:
        return {'type': 'ValueError'}


def probe_b1g0_11_tuple_input():
    """O01 [A vs C vs D]: to_python with tuple value - similar to list/set"""
    field = DecimalField()
    try:
        field.to_python((1, 2))
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except TypeError as e:
        return {'type': 'TypeError'}
    except ValueError as e:
        return {'type': 'ValueError'}


def probe_b1g0_12_bool_input():
    """O03 [A vs C vs D]: to_python with bool should work (True/False convert to 1/0) - but some patches might break this if they catch too broadly"""
    field = DecimalField()
    result_true = field.to_python(True)
    result_false = field.to_python(False)
    return {
        'true_type': type(result_true).__name__,
        'true_value': str(result_true),
        'false_type': type(result_false).__name__,
        'false_value': str(result_false)
    }


def probe_b1g0_13_complex_input():
    """O01 [A vs C vs D]: to_python with complex number - this raises TypeError in Python, so patches catching TypeError will handle it"""
    field = DecimalField()
    try:
        field.to_python(1+2j)
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except TypeError as e:
        return {'type': 'TypeError'}
    except ValueError as e:
        return {'type': 'ValueError'}


def probe_b1g0_14_bytes_input():
    """O01 [A vs C vs D]: to_python with bytes should be handled - decimal.Decimal accepts bytes, so this should work"""
    field = DecimalField()
    result = field.to_python(b'123.45')
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_15_invalid_bytes_input():
    """O02 [A vs C vs D]: to_python with invalid bytes should raise ValidationError"""
    field = DecimalField()
    try:
        field.to_python(b'abc')
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except Exception as e:
        return {'type': type(e).__name__}


def probe_b1g0_16_custom_context_field():
    """O05 [A vs C vs D]: Test that float handling still works when context is present (though we can't control context easily, we can test the path exists)"""
    # Create a DecimalField and try float input - this exercises the float path
    field = DecimalField()
    # This should go through the float handling path
    result = field.to_python(42.0)
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_b1g0_17_nested_dict_input():
    """O01 [A vs C vs D]: to_python with deeply nested dict to test edge case handling"""
    field = DecimalField()
    try:
        field.to_python({'a': {'b': {'c': 'value'}}})
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except TypeError as e:
        return {'type': 'TypeError'}
    except ValueError as e:
        return {'type': 'ValueError'}


def probe_b1g0_18_none_coercion():
    """PRESERVE: to_python with None should return None even after patches (O04)"""
    field = DecimalField()
    result = field.to_python(None)
    return result is None


def probe_b1g0_19_decimal_instance():
    """O03 [A vs C vs D]: to_python with existing Decimal instance should return it unchanged"""
    field = DecimalField()
    dec = decimal.Decimal('123.45')
    result = field.to_python(dec)
    return {'type': type(result).__name__, 'same_object': result is dec, 'value': str(result)}


def probe_b1g0_20_invalid_operation_subclass():
    """O02 [A vs C vs D]: to_python with value that causes decimal.InvalidOperation (like 'NaN')"""
    field = DecimalField()
    try:
        field.to_python('NaN')
        return None  # Should not reach here
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except Exception as e:
        return {'type': type(e).__name__}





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
