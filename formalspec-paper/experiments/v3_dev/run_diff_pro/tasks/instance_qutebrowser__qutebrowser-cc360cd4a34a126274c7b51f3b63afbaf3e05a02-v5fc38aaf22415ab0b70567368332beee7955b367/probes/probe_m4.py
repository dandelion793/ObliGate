def probe_01_plain_digits():
    """O01: Plain integer strings are parsed as milliseconds.
    Returns the result of parsing a plain digit string.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("123")

def probe_02_fractional_seconds():
    """O05, O06: Fractional values with units and whitespace handling.
    O05 [A vs D vs R]: A uses complex reconstruction logic, D uses named groups with optional whitespace, R allows fractional but has different validation.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0.5s")

def probe_03_negative_seconds():
    """O03, O08: Negative values should raise ValueError with 'Invalid duration' in message.
    O03 [A vs B vs D vs I vs K vs R]: A raises for negative, B returns -1, D raises, I raises, K raises, R raises.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("-1s")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_04_whitespace_components():
    """O06: Whitespace between components is allowed and ignored.
    O06 [A vs D vs F vs L vs O vs R vs V]: A normalizes whitespace early, D uses flexible regex, F has complex patterns, L uses simple space removal, O uses space removal, R removes spaces, V handles whitespace.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h 1s")

def probe_05_mixed_order():
    """O02, O04: Components can appear in any order and missing ones default to 0.
    O02 [A vs D vs H vs L vs O vs R]: A processes matches in order but reconstructs, D uses named groups, H extracts separately, L extracts separately, O extracts separately, R extracts separately.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1s1h")

def probe_06_empty_string():
    """O03: Empty string should raise ValueError with 'Invalid duration'.
    O03 [D vs R vs V]: D raises, R raises, V raises; unchanged code returns -1.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_07_duplicate_unit():
    """O03, O04: Duplicate units (e.g., "1h1h") should raise ValueError.
    O03 [K vs R vs V]: K tracks seen units, R counts duplicates, V doesn't explicitly check.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("1h1h")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_08_only_digits_no_unit():
    """O01: Plain digits without unit should be interpreted as milliseconds.
    O01 [A vs B vs D vs H vs L vs O vs R vs V]: A returns int, B returns *1000, D returns int, H returns *1000, L returns *1000, O returns int, R returns int, V returns int.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("42")

def probe_09_invalid_chars():
    """O03: String with invalid characters should raise ValueError.
    O03 [A vs D vs R vs V]: A validates via reconstruction, D uses fullmatch, R validates character set, V uses lookahead.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("1x2y")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_10_multiple_components_no_whitespace():
    """O02, O06: Multiple components without whitespace (e.g., "1h1m1s").
    O02 [A vs D vs H vs L vs O vs R]: A finds all matches, D uses full pattern, H extracts separately, L extracts separately, O extracts separately, R extracts separately.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h1m1s")

def probe_11_partial_components():
    """O04: Missing components default to 0 (e.g., "1h" should be 3600000ms).
    O04 [A vs D vs H vs L vs O vs R]: All should handle missing components, but implementation differs.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h")

def probe_12_trailing_whitespace():
    """O06: Trailing whitespace should be handled correctly.
    O06 [D vs F vs O vs R vs V]: D strips, F strips, O strips, R replaces, V replaces.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h  ")

def probe_13_leading_whitespace():
    """O06: Leading whitespace should be handled correctly.
    O06 [D vs F vs O vs R vs V]: D strips, F strips, O strips, R replaces, V replaces.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration(" 1h")

def probe_14_fractional_hours():
    """O05: Fractional hours should be converted correctly (e.g., "0.5h" = 1800000ms).
    O05 [A vs D vs F vs I vs R vs V]: A supports fractional, D supports, F supports, I supports, R supports, V supports.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0.5h")

def probe_15_mixed_fractional():
    """O05, O06: Mixed fractional values with whitespace (e.g., "0.5h 30.5s").
    O05 [A vs D vs F vs I vs R vs V]: A reconstructs, D uses named groups, F has complex patterns, I supports, R supports, V supports.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0.5h 30.5s")

def probe_16_no_unit_number():
    """PRESERVE: Plain number without unit should not be treated as seconds (per requirement O01: milliseconds).
    Unchanged code treats plain numbers as seconds, but new behavior treats as milliseconds.
    This probe verifies current behavior relative to requirements.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1000")

def probe_17_zero_value():
    """PRESERVE: Zero should be handled consistently.
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0")

def probe_18_single_unit():
    """PRESERVE: Single unit should work (e.g., "5m").
    """
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("5m")

def probe_19_invalid_fractional():
    """O03: Invalid fractional format (e.g., "1.2.3s") should raise ValueError.
    O03 [A vs D vs R vs V]: A's reconstruction fails, D's pattern fails, R's pattern fails, V's pattern fails.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        parse_duration("1.2.3s")
        return "no_exception"
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f"other_exception:{type(e).__name__}"

def probe_20_uppercase_units():
    """O05: Uppercase units should be handled (if implemented, though not required).
    Not required by spec, but some patches (T, V) add case insensitivity.
    """
    from qutebrowser.utils.utils import parse_duration
    try:
        return parse_duration("1H")
    except Exception as e:
        return f"exception:{type(e).__name__}"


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
