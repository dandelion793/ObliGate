import decimal
from django.core.exceptions import ValidationError
from django.db.models.fields import DecimalField


def probe_01_dict_type_error_vs_validationerror():
    """O01: to_python should raise ValidationError with code 'invalid' and message '“%(value)s” value must be a decimal number.' when called with a dictionary value, instead of raising TypeError [A vs B vs C vs D vs unchanged]: observe exception type and attributes"""
    field = DecimalField()
    try:
        field.to_python({'key': 'value'})
    except Exception as e:
        return {
            'type': type(e).__name__,
            'args': str(e),
            'code': getattr(e, 'code', None),
            'message': getattr(e, 'message', None) if hasattr(e, 'message') else None,
        }
    return None


def probe_02_none_handling():
    """O04: to_python should continue to handle None values by returning None [all patches preserve]: observe return value for None"""
    field = DecimalField()
    return field.to_python(None)


def probe_03_valid_decimal_string():
    """O03: to_python should continue to return the converted decimal.Decimal instance for valid inputs [all patches preserve]: observe return value for '1.23'"""
    field = DecimalField()
    result = field.to_python('1.23')
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_04_float_handling():
    """O05: to_python should continue to handle float values by using self.context.create_decimal_from_float(value) [all patches preserve]: observe return value for 1.23"""
    field = DecimalField()
    result = field.to_python(1.23)
    return {'type': type(result).__name__, 'value': str(result) if hasattr(result, '__str__') else repr(result)}


def probe_05_invalid_string():
    """O02: to_python should continue to raise ValidationError with code 'invalid' and same message when called with other invalid values that cause decimal.InvalidOperation [A vs B vs C vs D vs unchanged]: observe exception for 'abc'"""
    field = DecimalField()
    try:
        field.to_python('abc')
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
            'message': str(e) if hasattr(e, '__str__') else repr(e),
        }
    return None


def probe_06_empty_string():
    """PRESERVE: to_python should handle empty string as empty value and return None [all patches preserve]: observe return value for ''"""
    field = DecimalField()
    return field.to_python('')


def probe_07_whitespace_string():
    """PRESERVE: to_python should handle whitespace-only string as empty value and return None [all patches preserve]: observe return value for '   '"""
    field = DecimalField()
    return field.to_python('   ')


def probe_08_zero_string():
    """O03: to_python should return Decimal('0') for '0' [all patches preserve]: observe return value"""
    field = DecimalField()
    result = field.to_python('0')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_09_negative_decimal_string():
    """O03: to_python should return Decimal('-42.5') for '-42.5' [all patches preserve]: observe return value"""
    field = DecimalField()
    result = field.to_python('-42.5')
    return {'type': type(result).__name__, 'value': str(result)}


def probe_10_list_value():
    """O01 [A vs B vs C vs D vs unchanged]: observe exception for list input - different exception handling may catch this"""
    field = DecimalField()
    try:
        field.to_python([1, 2, 3])
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_11_tuple_value():
    """O01 [A vs B vs C vs D vs unchanged]: observe exception for tuple input"""
    field = DecimalField()
    try:
        field.to_python((1, 2))
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_12_set_value():
    """O01 [A vs B vs C vs D vs unchanged]: observe exception for set input"""
    field = DecimalField()
    try:
        field.to_python({1, 2})
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_13_bool_value():
    """O03 [A vs B vs C vs D vs unchanged]: observe behavior for boolean - True/False are convertible to Decimal but may be handled differently"""
    field = DecimalField()
    try:
        result_true = field.to_python(True)
        result_false = field.to_python(False)
        return {
            'true_type': type(result_true).__name__,
            'true_value': str(result_true),
            'false_type': type(result_false).__name__,
            'false_value': str(result_false),
        }
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }


def probe_14_none_context():
    """PRESERVE: to_python should handle None context gracefully [all patches preserve]: observe behavior when context is None (if possible through normal usage)"""
    # Create field and test with None context - but we need to see how context is used
    # Since context is not directly exposed, we test with normal field which has default context
    field = DecimalField()
    # The context is internal, so we just verify normal operation still works
    try:
        result = field.to_python('1.0')
        return {'success': True, 'value': str(result)}
    except Exception as e:
        return {'success': False, 'error': type(e).__name__}


def probe_15_decimal_instance():
    """O03 [all patches preserve]: observe behavior when passing Decimal instance directly"""
    field = DecimalField()
    d = decimal.Decimal('3.14')
    result = field.to_python(d)
    return {'type': type(result).__name__, 'value': str(result), 'same_object': result is d}


def probe_16_invalid_float():
    """O02 [A vs B vs C vs D vs unchanged]: observe exception for float that cannot be converted, like NaN"""
    import math
    field = DecimalField()
    try:
        field.to_python(float('nan'))
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_17_inf_float():
    """O02 [A vs B vs C vs D vs unchanged]: observe exception for float infinity"""
    import math
    field = DecimalField()
    try:
        field.to_python(float('inf'))
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_18_custom_error_message():
    """O01 [A vs B vs C vs D vs unchanged]: verify error message format contains expected placeholder"""
    field = DecimalField()
    try:
        field.to_python({'a': 1})
    except ValidationError as e:
        return {
            'message': str(e),
            'contains_placeholder': '%(value)s' in str(e),
        }
    except Exception as e:
        return {'other_exception': type(e).__name__}


def probe_19_nested_dict():
    """O01 [A vs B vs C vs D vs unchanged]: observe exception for deeply nested dict"""
    field = DecimalField()
    try:
        field.to_python({'a': {'b': {'c': 1}}})
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


def probe_20_complex_number():
    """O01 [A vs B vs C vs D vs unchanged]: observe exception for complex number"""
    field = DecimalField()
    try:
        field.to_python(1+2j)
    except Exception as e:
        return {
            'type': type(e).__name__,
            'code': getattr(e, 'code', None),
        }
    return None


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
