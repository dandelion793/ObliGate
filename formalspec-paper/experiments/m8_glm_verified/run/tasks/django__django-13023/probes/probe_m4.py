def probe_01_dict_empty():
    """O01: DecimalField.to_python() raises ValidationError on empty dict value."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python({}))

def probe_02_dict_nonempty():
    """O01: DecimalField.to_python() raises ValidationError on non-empty dict value."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python({'a': 1}))

def probe_03_dict_nested():
    """O01: DecimalField.to_python() raises ValidationError on nested dict value."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python({'a': {'b': 1}}))

def probe_04_invalid_string():
    """O02: DecimalField.to_python() raises ValidationError for non-numeric strings."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python("not a number"))

def probe_05_invalid_string_empty():
    """O02: DecimalField.to_python() raises ValidationError for empty strings."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(""))

def probe_06_string_with_spaces():
    """O02: DecimalField.to_python() raises ValidationError for strings with spaces."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(" 10 "))

def probe_07_none_value():
    """O03: DecimalField.to_python() returns None when value is None."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return field.to_python(None)

def probe_08_float_value():
    """O04: DecimalField.to_python() returns Decimal from float."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(1.5))

def probe_09_float_zero():
    """O04: DecimalField.to_python() returns Decimal from float zero."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(0.0))

def probe_10_float_negative():
    """O04: DecimalField.to_python() returns Decimal from negative float."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(-2.5))

def probe_11_integer_value():
    """O05: DecimalField.to_python() returns Decimal from integer."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(10))

def probe_12_string_value():
    """O05: DecimalField.to_python() returns Decimal from numeric string."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python("10.5"))

def probe_13_negative_integer():
    """O05: DecimalField.to_python() returns Decimal from negative integer."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(-5))

def probe_14_negative_string():
    """O05: DecimalField.to_python() returns Decimal from negative numeric string."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python("-5.5"))

def probe_15_large_integer():
    """O05: DecimalField.to_python() returns Decimal from large integer."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(10**20))

def probe_16_preserve_list_value():
    """PRESERVE: DecimalField.to_python() raises TypeError on list values."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python([1, 2]))

def probe_17_preserve_decimal_value():
    """PRESERVE: DecimalField.to_python() returns Decimal from Decimal input."""
    from django.db.models.fields import DecimalField
    import decimal
    field = DecimalField()
    return str(field.to_python(decimal.Decimal("1.5")))

def probe_18_preserve_bool_value():
    """PRESERVE: DecimalField.to_python() returns Decimal from boolean input."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python(True))

def probe_19_preserve_tuple_value():
    """PRESERVE: DecimalField.to_python() raises TypeError on tuple values."""
    from django.db.models.fields import DecimalField
    field = DecimalField()
    return str(field.to_python((1, 2)))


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
