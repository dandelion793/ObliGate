import decimal
from django.core.exceptions import ValidationError
from django.db.models.fields import DecimalField


def probe_01_dict_input():
    """O01: to_python method should raise ValidationError with code 'invalid' and message '“%(value)s” value must be a decimal number.' when called with a dictionary value, instead of raising TypeError"""
    field = DecimalField()
    try:
        field.to_python({'key': 'value'})
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except Exception as e:
        return type(e).__name__


def probe_02_none_input():
    """O04: to_python method should continue to handle None values by returning None"""
    field = DecimalField()
    result = field.to_python(None)
    return result


def probe_03_string_valid_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python("123.45")
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_04_int_valid_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python(123)
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_05_float_valid_input():
    """O05: to_python method should continue to handle float values by using self.context.create_decimal_from_float(value)"""
    field = DecimalField()
    result = field.to_python(123.45)
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_06_invalid_string_input():
    """O02: to_python method should continue to raise ValidationError with code 'invalid' and the same message when called with other invalid values that cause decimal.InvalidOperation"""
    field = DecimalField()
    try:
        field.to_python("abc")
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except Exception as e:
        return type(e).__name__


def probe_07_empty_string_input():
    """O04: to_python method should continue to handle empty string values by returning None (as part of empty_values)"""
    field = DecimalField()
    result = field.to_python("")
    return result


def probe_08_whitespace_string_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs (after stripping)"""
    field = DecimalField()
    result = field.to_python("  42.5  ")
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_09_list_input():
    """PRESERVE: to_python should raise ValidationError (not TypeError) for list input, consistent with dict behavior change"""
    field = DecimalField()
    try:
        field.to_python([1, 2, 3])
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except Exception as e:
        return type(e).__name__


def probe_10_tuple_input():
    """PRESERVE: to_python should raise ValidationError (not TypeError) for tuple input, consistent with dict behavior change"""
    field = DecimalField()
    try:
        field.to_python((1, 2))
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except Exception as e:
        return type(e).__name__


def probe_11_set_input():
    """PRESERVE: to_python should raise ValidationError (not TypeError) for set input, consistent with dict behavior change"""
    field = DecimalField()
    try:
        field.to_python({1, 2})
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except Exception as e:
        return type(e).__name__


def probe_12_bool_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs (bool is convertible)"""
    field = DecimalField()
    result = field.to_python(True)
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_13_zero_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python("0")
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_14_negative_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python("-42.5")
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_15_large_number_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python("12345678901234567890.12345678901234567890")
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_16_decimal_instance_input():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs (already a Decimal)"""
    field = DecimalField()
    d = decimal.Decimal('123.45')
    result = field.to_python(d)
    return str(result) if isinstance(result, decimal.Decimal) else type(result).__name__


def probe_17_invalid_decimal_operation():
    """O02: to_python method should continue to raise ValidationError with code 'invalid' for decimal.InvalidOperation cases"""
    field = DecimalField()
    try:
        # This creates an invalid decimal operation (division by zero in context)
        field.to_python("1E1000000")  # May cause overflow/invalid operation
        return None  # Should not reach here
    except ValidationError as e:
        return {'code': e.code, 'message': str(e.message), 'params': e.params}
    except decimal.InvalidOperation:
        return 'decimal.InvalidOperation'
    except Exception as e:
        return type(e).__name__


def probe_18_custom_error_message_format():
    """O01: to_python should use the exact message format '“%(value)s” value must be a decimal number.'"""
    field = DecimalField()
    try:
        field.to_python({'a': 1})
        return None
    except ValidationError as e:
        return str(e.message)


def probe_19_none_after_localize():
    """O04: to_python should handle None correctly even when localize=True"""
    field = DecimalField(localize=True)
    result = field.to_python(None)
    return result


def probe_20_empty_values_behavior():
    """PRESERVE: to_python should handle all empty_values consistently (None, '', [], {}, etc.)"""
    field = DecimalField()
    empty_values = [None, '', [], {}, ()]
    results = []
    for val in empty_values:
        try:
            result = field.to_python(val)
            results.append(('success', result))
        except Exception as e:
            results.append(('error', type(e).__name__))
    return results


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
