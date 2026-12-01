import tempfile
import os
from decimal import Decimal

def probe_01_decimal_1e200_decimalpos2():
    """O01: format in django/utils/numberformat.py should return '0.00' when called with Decimal('1e-200'), '.', and decimal_pos=2 (instead of '1.00e-200')"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=2)

def probe_02_decimal_1e9_decimalpos8():
    """O02: format in django/utils/numberformat.py should return '0.00000000' when called with Decimal('1e-9'), '.', and decimal_pos=8"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-9'), '.', decimal_pos=8)

def probe_03_decimal_9e19_decimalpos2():
    """O03: format in django/utils/numberformat.py should return '0.00' when called with Decimal('9e-19'), '.', and decimal_pos=2"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('9e-19'), '.', decimal_pos=2)

def probe_04_decimal_none_decimalpos():
    """PRESERVE: format in django/utils/numberformat.py should preserve existing behavior for all cases where decimal_pos is None"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=None)

def probe_05_int_input():
    """PRESERVE: format in django/utils/numberformat.py should preserve existing behavior for non-Decimal numbers (int, float, strings)"""
    from django.utils.numberformat import format as nformat
    return nformat(42, '.', decimal_pos=2)

def probe_06_float_input():
    """PRESERVE: format in django/utils/numberformat.py should preserve existing behavior for non-Decimal numbers (int, float, strings)"""
    from django.utils.numberformat import format as nformat
    return nformat(3.14159, '.', decimal_pos=2)

def probe_07_string_input():
    """PRESERVE: format in django/utils/numberformat.py should preserve existing behavior for non-Decimal numbers (int, float, strings)"""
    from django.utils.numberformat import format as nformat
    return nformat('123.456', '.', decimal_pos=2)

def probe_08_large_number_no_decimalpos():
    """PRESERVE: format in django/utils/numberformat.py should preserve existing behavior for cases where exponential notation is appropriate (e.g., when decimal_pos is None and the number is very small/large)"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=None)

def probe_09_large_number_with_decimalpos():
    """O01: format in django/utils/numberformat.py should return '0.00' when called with Decimal('1e-200'), '.', and decimal_pos=2 (instead of '1.00e-200') - variant with different separator"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), ',', decimal_pos=2)

def probe_10_medium_small_decimal():
    """O02: format in django/utils/numberformat.py should return '0.00000000' when called with Decimal('1e-9'), '.', and decimal_pos=8 - variant with comma separator"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-9'), ',', decimal_pos=8)

def probe_11_edge_case_9e19_comma():
    """O03: format in django/utils/numberformat.py should return '0.00' when called with Decimal('9e-19'), '.', and decimal_pos=2 - variant with comma separator"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('9e-19'), ',', decimal_pos=2)

def probe_12_decimal_1e199_decimalpos2():
    """PRESERVE: The change request shows that Decimal('1e-199') already returns '0.00', so this preserves that behavior"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-199'), '.', decimal_pos=2)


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
