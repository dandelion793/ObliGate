def probe_01_small_decimal_zero_decimal_pos():
    """PRESERVE: format with decimal_pos=0 should truncate, not round"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1.99'), '.', decimal_pos=0)

def probe_02_small_decimal_negative_number():
    """PRESERVE: negative small decimals should preserve sign"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('-1e-199'), '.', decimal_pos=2)

def probe_03_small_decimal_boundary_199():
    """O03: 1e-199 with decimal_pos=2 should return '0.00' (below cutoff)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-199'), '.', decimal_pos=2)

def probe_04_small_decimal_boundary_200():
    """O03: 1e-200 with decimal_pos=2 should return '0.00' (at cutoff boundary)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=2)

def probe_05_small_decimal_boundary_201():
    """O03: 1e-201 with decimal_pos=2 should return '0.00' (above cutoff)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-201'), '.', decimal_pos=2)

def probe_06_small_decimal_high_precision():
    """O03: 1e-205 with decimal_pos=5 should return '0.00000'"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-205'), '.', decimal_pos=5)

def probe_07_small_decimal_exact_precision():
    """O03: 1e-3 with decimal_pos=3 should return '0.001' (not exponential)"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-3'), '.', decimal_pos=3)

def probe_08_small_decimal_zero_precision():
    """O03: 1e-10 with decimal_pos=0 should return '0'"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-10'), '.', decimal_pos=0)

def probe_09_small_decimal_mixed_signs():
    """O03: -1e-202 with decimal_pos=3 should return '-0.000'"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('-1e-202'), '.', decimal_pos=3)

def probe_10_small_decimal_edge_case_1():
    """O03: 9.999e-200 with decimal_pos=2 should return '0.00'"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('9.999e-200'), '.', decimal_pos=2)

def probe_11_small_decimal_edge_case_2():
    """O03: 1e-199 with decimal_pos=199 should return '0.' + '0'*199"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    result = nformat(Decimal('1e-199'), '.', decimal_pos=199)
    return result.startswith('0.') and len(result) == 201

def probe_12_small_decimal_no_decimal_pos():
    """PRESERVE: without decimal_pos, small numbers may use exponential notation"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.')

def probe_13_small_decimal_integer_input():
    """PRESERVE: integer inputs should not be affected by small decimal logic"""
    from django.utils.numberformat import format as nformat
    return nformat(42, '.', decimal_pos=2)

def probe_14_small_decimal_string_input():
    """PRESERVE: string inputs should behave consistently with Decimal inputs"""
    from django.utils.numberformat import format as nformat
    return nformat('1e-200', '.', decimal_pos=2)

def probe_15_small_decimal_zero_value():
    """PRESERVE: zero should always format as '0.00' with decimal_pos=2"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('0'), '.', decimal_pos=2)

def probe_16_small_decimal_large_exponent():
    """O03: 1e-1000 with decimal_pos=1 should return '0.0'"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-1000'), '.', decimal_pos=1)

def probe_17_small_decimal_custom_separator():
    """O03: 1e-205 with custom separator and decimal_pos=3 should use that separator"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    result = nformat(Decimal('1e-205'), ',', decimal_pos=3)
    return result.startswith('0,') and len(result) == 5

def probe_18_small_decimal_grouping_disabled():
    """PRESERVE: grouping should not affect small decimal formatting"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=2, grouping=3)

def probe_19_small_decimal_force_grouping():
    """PRESERVE: force_grouping should not change small decimal behavior"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    return nformat(Decimal('1e-200'), '.', decimal_pos=2, force_grouping=True)

def probe_20_small_decimal_thousand_separator():
    """PRESERVE: thousand_sep should not appear in small decimal results"""
    from django.utils.numberformat import format as nformat
    from decimal import Decimal
    result = nformat(Decimal('1e-200'), '.', decimal_pos=2, thousand_sep=',')
    return ',' not in result or result == '0.00'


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
