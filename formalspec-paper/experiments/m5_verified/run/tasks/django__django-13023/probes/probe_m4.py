def probe_01_decimalfield_to_python_dict():
    """O03: DecimalField.to_python() raises ValidationError on dict values (not TypeError)"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python({'key': 'value'})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_02_decimalfield_to_python_none():
    """PRESERVE: DecimalField.to_python() returns None for None input"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    result = field.to_python(None)
    return result


def probe_03_decimalfield_to_python_empty_string():
    """PRESERVE: DecimalField.to_python() returns None for empty string"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    result = field.to_python('')
    return result


def probe_04_decimalfield_to_python_whitespace_string():
    """PRESERVE: DecimalField.to_python() returns None for whitespace-only string"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    result = field.to_python('   ')
    return result


def probe_05_decimalfield_to_python_valid_number_string():
    """PRESERVE: DecimalField.to_python() returns Decimal for valid number string"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    result = field.to_python('123.45')
    return str(result) if result is not None else None


def probe_06_decimalfield_to_python_invalid_string():
    """PRESERVE: DecimalField.to_python() raises ValidationError for invalid string"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python('abc')
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_07_decimalfield_to_python_list():
    """O03: DecimalField.to_python() raises ValidationError on list values (not TypeError)"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python([1, 2, 3])
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_08_decimalfield_to_python_tuple():
    """O03: DecimalField.to_python() raises ValidationError on tuple values (not TypeError)"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python((1, 2))
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_09_decimalfield_to_python_set():
    """O03: DecimalField.to_python() raises ValidationError on set values (not TypeError)"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python({1, 2})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_10_decimalfield_to_python_bool():
    """PRESERVE: DecimalField.to_python() converts bool to Decimal"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    result = field.to_python(True)
    return str(result) if result is not None else None


def probe_11_decimalfield_to_python_int():
    """PRESERVE: DecimalField.to_python() converts int to Decimal"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    result = field.to_python(42)
    return str(result) if result is not None else None


def probe_12_decimalfield_to_python_float():
    """PRESERVE: DecimalField.to_python() converts float to Decimal"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    result = field.to_python(3.14)
    return str(result) if result is not None else None


def probe_13_decimalfield_to_python_decimal():
    """PRESERVE: DecimalField.to_python() returns same Decimal instance"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    d = D('123.45')
    result = field.to_python(d)
    return str(result) if result is not None else None


def probe_14_decimalfield_to_python_nested_dict():
    """O03: DecimalField.to_python() raises ValidationError on nested dict values"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python({'a': {'b': 'c'}})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_15_decimalfield_to_python_empty_dict():
    """O03: DecimalField.to_python() raises ValidationError on empty dict"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python({})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_16_decimalfield_to_python_dict_with_numeric_keys():
    """O03: DecimalField.to_python() raises ValidationError on dict with numeric keys"""
    from django.forms.fields import DecimalField
    field = DecimalField()
    try:
        field.to_python({1: 'value', 2.5: 'other'})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_17_decimalfield_to_python_dict_with_decimal_values():
    """O03: DecimalField.to_python() raises ValidationError on dict with decimal values"""
    from django.forms.fields import DecimalField
    from decimal import Decimal as D
    field = DecimalField()
    try:
        field.to_python({'key': D('123.45')})
        return None  # No exception raised
    except Exception as e:
        return type(e).__name__


def probe_18_decimalfield_to_python_none_localized():
    """PRESERVE: DecimalField.to_python() with localize=True handles None"""
    from django.forms.fields import DecimalField
    field = DecimalField(localize=True)
    result = field.to_python(None)
    return result


def probe_19_decimalfield_to_python_empty_values_list():
    """PRESERVE: DecimalField.to_python() handles all empty_values consistently"""
    from django.forms.fields import DecimalField
    from django.core import validators
    field = DecimalField()
    results = []
    for empty_val in validators.EMPTY_VALUES:
        try:
            result = field.to_python(empty_val)
            results.append((type(empty_val).__name__, result))
        except Exception as e:
            results.append((type(empty_val).__name__, type(e).__name__))
    return results


def probe_20_decimalfield_to_python_custom_empty_values():
    """PRESERVE: DecimalField.to_python() respects custom empty_values"""
    from django.forms.fields import DecimalField
    # Create field with custom empty_values to test behavior preservation
    field = DecimalField()
    # Check that the field's empty_values attribute exists and is used
    return hasattr(field, 'empty_values') and isinstance(field.empty_values, list)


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
