def probe_01_decimal_extreme_small_with_decimal_pos():
    """O01: format should return '0.00' when called with Decimal('1e-200'), '.', and decimal_pos=2"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=2)

def probe_02_decimal_medium_small_with_decimal_pos():
    """O02: format should return '0.00000000' when called with Decimal('1e-9'), '.', and decimal_pos=8"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-9'), '.', decimal_pos=8)

def probe_03_decimal_boundary_with_decimal_pos():
    """O03: format should return '0.00' when called with Decimal('9e-19'), '.', and decimal_pos=2"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('9e-19'), '.', decimal_pos=2)

def probe_04_decimal_none_decimal_pos_preserves():
    """PRESERVE: format preserves existing behavior when decimal_pos is None for very small Decimal"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=None)

def probe_05_decimal_none_large_decimal_preserves():
    """PRESERVE: format preserves existing behavior when decimal_pos is None for large Decimal"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e200'), '.', decimal_pos=None)

def probe_06_int_input_preserves():
    """PRESERVE: format preserves existing behavior for int input"""
    from django.utils.numberformat import format as nformat
    return nformat(123, '.', decimal_pos=2)

def probe_07_float_input_preserves():
    """PRESERVE: format preserves existing behavior for float input"""
    from django.utils.numberformat import format as nformat
    return nformat(123.456, '.', decimal_pos=2)

def probe_08_string_input_preserves():
    """PRESERVE: format preserves existing behavior for string input"""
    from django.utils.numberformat import format as nformat
    return nformat('123.456', '.', decimal_pos=2)

def probe_09_decimal_zero_decimal_pos():
    """O01/O02/O03: format with decimal_pos=0 for extreme small Decimal"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=0)

def probe_10_decimal_negative_exponent_edge():
    """O01/O02/O03: format with Decimal('1e-199') and decimal_pos=2 (boundary near cutoff)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-199'), '.', decimal_pos=2)

def probe_11_decimal_exact_precision_match():
    """O02: format with Decimal('1e-8') and decimal_pos=8 (exactly representable)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-8'), '.', decimal_pos=8)

def probe_12_decimal_large_but_finite():
    """PRESERVE: format preserves exponential notation when appropriate (large magnitude, no decimal_pos)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e100'), '.', decimal_pos=None)

def probe_13_decimal_small_with_grouping():
    """O01: format with Decimal('1e-200'), '.', decimal_pos=2, and grouping=3"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=2, grouping=3)

def probe_14_decimal_zero_value():
    """O01/O02/O03: format with Decimal('0') and various decimal_pos"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('0'), '.', decimal_pos=5)

def probe_15_decimal_negative_small():
    """O01: format with negative Decimal('-1e-200') and decimal_pos=2"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('-1e-200'), '.', decimal_pos=2)

def probe_16_decimal_pos_none_with_thousand_sep():
    """PRESERVE: format with decimal_pos=None, thousand_sep=',', and small Decimal"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-10'), '.', decimal_pos=None, thousand_sep=',')

def probe_17_decimal_pos_1_with_extreme_small():
    """O01: format with Decimal('1e-200') and decimal_pos=1"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=1)

def probe_18_decimal_pos_10_with_medium_small():
    """O02: format with Decimal('1e-9') and decimal_pos=10"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-9'), '.', decimal_pos=10)

def probe_19_decimal_pos_none_with_float_like_string():
    """PRESERVE: format with string '1e-50' and decimal_pos=None"""
    from django.utils.numberformat import format as nformat
    return nformat('1e-50', '.', decimal_pos=None)

def probe_20_decimal_pos_3_with_boundary_value():
    """O03: format with Decimal('9.99e-4') and decimal_pos=3 (should be '0.001')"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('9.99e-4'), '.', decimal_pos=3)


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
