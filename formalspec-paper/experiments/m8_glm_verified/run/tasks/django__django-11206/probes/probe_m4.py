from decimal import Decimal


def probe_01_exact_requirement():
    """O01: format(Decimal('1e-200'), '.', decimal_pos=2) should return '0.00' not '1.00e-200'"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=2)


def probe_02_general_small_decimal():
    """O02: Very small Decimal exceeding 200-digit threshold with decimal_pos should return zero string"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-300'), '.', decimal_pos=5)


def probe_03_boundary_exact_equal():
    """O02: Boundary where abs(exponent)-len(digits) exactly equals decimal_pos, should return zero string"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-201'), '.', decimal_pos=200)


def probe_04_multi_digit_coefficient():
    """O02: Multi-digit coefficient Decimal too small to represent with given decimal_pos"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('123e-250'), '.', decimal_pos=3)


def probe_05_decimal_pos_zero():
    """O02: decimal_pos=0 with extremely small Decimal exceeding threshold, should return '0'"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=0)


def probe_06_negative_small_decimal():
    """O03: Negative extremely small Decimal should preserve sign, returning '-0.00'"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('-1e-200'), '.', decimal_pos=2)


def probe_07_negative_general_small():
    """O03: Negative small Decimal with different magnitude, should return '-0.000'"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('-5e-250'), '.', decimal_pos=3)


def probe_08_large_positive_exponent():
    """O04: Large positive exponent Decimal exceeding threshold should still use scientific notation"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('9e9999'), '.', decimal_pos=3)


def probe_09_no_decimal_pos_threshold():
    """O05: Decimal exceeding 200-digit threshold with decimal_pos=None should still use scientific notation"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('9e-999'), '.')


def probe_10_below_threshold_rounds_zero():
    """O06: Decimal below 200-digit threshold that rounds to zero with given decimal_pos"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-9'), '.', decimal_pos=8)


def probe_11_below_threshold_representable():
    """O06: Decimal below 200-digit threshold that is representable with given decimal_pos"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-8'), '.', decimal_pos=8)


def probe_12_int_input():
    """O07: int input must preserve existing behavior"""
    from django.utils.numberformat import format as nformat
    return nformat(1234, '.', decimal_pos=2)


def probe_13_float_input():
    """O07: float input must preserve existing behavior"""
    from django.utils.numberformat import format as nformat
    return nformat(0.001, '.', decimal_pos=2)


def probe_14_str_input():
    """O07: str input must preserve existing behavior"""
    from django.utils.numberformat import format as nformat
    return nformat('0.001', '.', decimal_pos=2)


def probe_15_large_with_decimal_pos():
    """O08: Large Decimal exceeding threshold with decimal_pos but representable should still use scientific notation"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e201'), '.', decimal_pos=2)


def probe_16_threshold_representable():
    """PRESERVE: Decimal exceeding 200-digit threshold but representable with decimal_pos (abs_exp - len_digits < decimal_pos) should still use scientific notation"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-200'), '.', decimal_pos=200)


def probe_17_negative_large_positive():
    """PRESERVE: Negative large positive exponent Decimal should still use scientific notation"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('-9e9999'), '.', decimal_pos=3)


def probe_18_below_threshold_already_works():
    """PRESERVE: Decimal just below 200-digit threshold already formats correctly as '0.00'"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('1e-199'), '.', decimal_pos=2)


def probe_19_regular_decimal():
    """PRESERVE: Regular Decimal without threshold issues preserves existing behavior"""
    from django.utils.numberformat import format as nformat
    return nformat(Decimal('123.456'), '.', decimal_pos=2)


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
