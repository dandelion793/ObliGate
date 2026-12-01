import decimal
from django.core.exceptions import ValidationError
from django.db.models.fields import DecimalField


def probe_01_dict_value_raises_validation_error():
    """O01: to_python method should raise ValidationError with code 'invalid' and message '“%(value)s” value must be a decimal number.' when called with a dictionary value, instead of raising TypeError"""
    field = DecimalField()
    try:
        field.to_python({'key': 'value'})
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code, 'message': str(e.message)}
    except TypeError:
        return {'type': 'TypeError'}
    except Exception as e:
        return {'type': type(e).__name__}


def probe_02_invalid_decimal_raises_validation_error():
    """O02: to_python method should continue to raise ValidationError with code 'invalid' and the same message when called with other invalid values that cause decimal.InvalidOperation"""
    field = DecimalField()
    try:
        field.to_python('invalid')
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code, 'message': str(e.message)}
    except Exception as e:
        return {'type': type(e).__name__}


def probe_03_valid_decimal_returns_decimal_instance():
    """O03: to_python method should continue to return the converted decimal.Decimal instance for valid inputs"""
    field = DecimalField()
    result = field.to_python('123.45')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_04_none_returns_none():
    """O04: to_python method should continue to handle None values by returning None"""
    field = DecimalField()
    result = field.to_python(None)
    return result


def probe_05_float_handling():
    """O05: to_python method should continue to handle float values by using self.context.create_decimal_from_float(value)"""
    # Since we can't easily test the internal context behavior without Django setup,
    # we test that float input is accepted and produces a Decimal (not TypeError)
    field = DecimalField()
    result = field.to_python(123.45)
    return {'type': type(result).__name__, 'value': str(result)}


def probe_06_empty_string_returns_none():
    """PRESERVE: to_python should handle empty string as empty value and return None"""
    field = DecimalField()
    result = field.to_python('')
    return result


def probe_07_whitespace_string():
    """PRESERVE: to_python should handle whitespace-only string as empty value and return None"""
    field = DecimalField()
    result = field.to_python('   ')
    return result


def probe_08_zero_string_returns_decimal():
    """PRESERVE: to_python should handle '0' string and return Decimal('0')"""
    field = DecimalField()
    result = field.to_python('0')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_09_negative_decimal_string():
    """PRESERVE: to_python should handle negative decimal string and return Decimal"""
    field = DecimalField()
    result = field.to_python('-123.45')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_10_integer_string():
    """PRESERVE: to_python should handle integer string and return Decimal"""
    field = DecimalField()
    result = field.to_python('42')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_11_list_value():
    """PRESERVE: to_python should raise ValidationError for list (similar to dict case)"""
    field = DecimalField()
    try:
        field.to_python([1, 2, 3])
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except Exception as e:
        return {'type': type(e).__name__}


def probe_12_tuple_value():
    """PRESERVE: to_python should raise ValidationError for tuple (similar to dict case)"""
    field = DecimalField()
    try:
        field.to_python((1, 2))
    except ValidationError as e:
        return {'type': 'ValidationError', 'code': e.code}
    except Exception as e:
        return {'type': type(e).__name__}


def probe_13_set_value():
    """PRESERVE: to_python should raise ValidationError for set (similar to dict case)"""
    field = DecimalField()
    try:
        field.to_python({1, 2})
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
