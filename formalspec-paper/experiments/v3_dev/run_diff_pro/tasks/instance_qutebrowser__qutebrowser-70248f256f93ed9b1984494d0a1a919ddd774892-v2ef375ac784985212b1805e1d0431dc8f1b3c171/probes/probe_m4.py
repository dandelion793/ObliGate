def probe_01_parse_duration_empty():
    """O04: parse_duration raises ValueError for empty string"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_02_parse_duration_whitespace():
    """O04: parse_duration raises ValueError for whitespace-only string"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("   ")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_03_parse_duration_digits_only():
    """O03: parse_duration returns int for digit-only string [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("5000")

def probe_04_parse_duration_single_unit_s():
    """O01: parse_duration handles single 's' unit [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("5s")

def probe_05_parse_duration_single_unit_m():
    """O01: parse_duration handles single 'm' unit [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("2m")

def probe_06_parse_duration_single_unit_h():
    """O01: parse_duration handles single 'h' unit [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h")

def probe_07_parse_duration_combined_units():
    """O02: parse_duration handles combined units like '2m30s' [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("2m30s")

def probe_08_parse_duration_decimal_hours():
    """O02: parse_duration handles decimal hours like '1.5h' [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1.5h")

def probe_09_parse_duration_decimal_minutes():
    """O02: parse_duration handles decimal minutes like '0.25m' [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0.25m")

def probe_10_parse_duration_whitespace_between_units():
    """O02: parse_duration handles whitespace between units like '2m 30s' [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("2m 30s")

def probe_11_parse_duration_negative_number():
    """O04: parse_duration raises ValueError for negative number string [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("-5000")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_12_parse_duration_negative_unit():
    """O04: parse_duration raises ValueError for negative unit string [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("-5s")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_13_parse_duration_invalid_chars():
    """O04: parse_duration raises ValueError for invalid characters [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("5x")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_14_later_command_numeric_input():
    """PRESERVE: later command accepts numeric input as milliseconds [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    # This tests the unchanged behavior through the public command interface
    # We simulate what the command dispatcher would do with a numeric string
    from qutebrowser.utils.utils import parse_duration
    try:
        ms = parse_duration("90")
        return ms
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_15_later_command_unit_input():
    """O05: later command accepts unit string input [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        ms = parse_duration("5s")
        return ms
    except Exception as e:
        return f"exception:{type(e).__name__}"

def probe_16_parse_duration_leading_zeros():
    """O03: parse_duration handles leading zeros in digit string [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("005000")

def probe_17_parse_duration_decimal_only():
    """O01: parse_duration handles decimal without unit (should fail) [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("5.5")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_18_parse_duration_mixed_case_units():
    """O01: parse_duration handles mixed case units like '1H30M' [F vs I vs O vs T]"""
    from qutebrowser.utils.utils import parse_duration
    try:
        return parse_duration("1H30M")
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_19_parse_duration_trailing_whitespace():
    """O02: parse_duration handles trailing whitespace [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("5s  ")

def probe_20_parse_duration_multiple_spaces():
    """O02: parse_duration handles multiple spaces between units [A vs B vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs R vs S vs T vs U vs V]"""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("2m   30s")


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
