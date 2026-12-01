def probe_01_decimal_1e200_dot_2():
    """O01: format(Decimal('1e-200'), '.', decimal_pos=2) should return '0.00'"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=2)


def probe_02_decimal_1e9_dot_8():
    """O02: format(Decimal('1e-9'), '.', decimal_pos=8) should return '0.00000000'"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-9'), '.', decimal_pos=8)


def probe_03_decimal_9e19_dot_2():
    """O03: format(Decimal('9e-19'), '.', decimal_pos=2) should return '0.00'"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('9e-19'), '.', decimal_pos=2)


def probe_04_decimal_none_decimal_pos():
    """O04: preserve behavior when decimal_pos is None for Decimal inputs"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=None)


def probe_05_int_no_decimal_pos():
    """O05: preserve behavior for int when decimal_pos is None"""
    from django.utils.numberformat import format
    return format(123, '.', decimal_pos=None)


def probe_06_float_no_decimal_pos():
    """O05: preserve behavior for float when decimal_pos is None"""
    from django.utils.numberformat import format
    return format(1.23e-200, '.', decimal_pos=None)


def probe_07_string_no_decimal_pos():
    """O05: preserve behavior for string when decimal_pos is None"""
    from django.utils.numberformat import format
    return format('1.23e-200', '.', decimal_pos=None)


def probe_08_decimal_large_exponent_none_decimal_pos():
    """O06: preserve exponential notation when decimal_pos is None and number is very small"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-250'), '.', decimal_pos=None)


def probe_09_decimal_large_exponent_with_decimal_pos():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-250') with decimal_pos=2"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-250'), '.', decimal_pos=2)


def probe_10_decimal_1e10_dot_2():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-10') with decimal_pos=2 (boundary near cutoff)"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-10'), '.', decimal_pos=2)


def probe_11_decimal_negative_sign_1e200_dot_2():
    """O01 [A vs B vs C vs D]: behavior divergence on negative Decimal('-1e-200') with decimal_pos=2"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('-1e-200'), '.', decimal_pos=2)


def probe_12_decimal_1e199_dot_2():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-199') with decimal_pos=2 (just below 200-digit cutoff)"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-199'), '.', decimal_pos=2)


def probe_13_decimal_1e200_dot_0():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with decimal_pos=0"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=0)


def probe_14_decimal_1e200_dot_5():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with decimal_pos=5"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=5)


def probe_15_decimal_1e201_dot_2():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-201') with decimal_pos=2 (beyond cutoff)"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-201'), '.', decimal_pos=2)


def probe_16_decimal_1e200_comma_2():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with comma separator"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), ',', decimal_pos=2)


def probe_17_decimal_1e200_dot_2_grouping():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with grouping enabled"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=2, grouping=3, thousand_sep=',')


def probe_18_decimal_1e200_dot_2_force_grouping():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with force_grouping=True"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=2, force_grouping=True)


def probe_19_decimal_1e200_dot_2_use_l10n_false():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with use_l10n=False"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=2, use_l10n=False)


def probe_20_decimal_1e200_dot_2_thousand_sep():
    """O01 [A vs B vs C vs D]: behavior divergence on Decimal('1e-200') with non-empty thousand_sep"""
    from decimal import Decimal
    from django.utils.numberformat import format
    return format(Decimal('1e-200'), '.', decimal_pos=2, thousand_sep=',')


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
