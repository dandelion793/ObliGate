"""PROBES for parse_duration behavior change request."""

def probe_01_plain_digits():
    """O01: Input string consists only of digits should be interpreted as milliseconds."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("123")

def probe_02_plain_zero():
    """O01: Plain zero should be interpreted as 0 milliseconds."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0")

def probe_03_plain_negative():
    """O03: Plain negative digits should raise ValueError (not return -1)."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("-42")

def probe_04_single_unit_s():
    """O02, O04, O05, O07: Single second unit with integer value."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("5s")

def probe_05_single_unit_m():
    """O02, O04, O05, O07: Single minute unit."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("2m")

def probe_06_single_unit_h():
    """O02, O04, O05, O07: Single hour unit."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h")

def probe_07_fractional_seconds():
    """O02, O05, O07: Fractional seconds should be parsed correctly."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("0.5s")

def probe_08_fractional_minutes():
    """O02, O05, O07: Fractional minutes should be parsed correctly."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1.5m")

def probe_09_mixed_components():
    """O02, O04, O05, O06, O07: Multiple components with whitespace."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h 30m 15s")

def probe_10_mixed_with_whitespace():
    """O06: Whitespace between components should be ignored."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("  2h   5s  ")

def probe_11_missing_components():
    """O04: Missing hours and minutes in '15s' should default to 0."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("15s")

def probe_12_invalid_format_no_unit():
    """O03: String with digits but no valid unit should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("123x")

def probe_13_invalid_format_junk():
    """O03: Completely invalid string should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("abc")

def probe_14_invalid_format_empty():
    """O03: Empty string should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("")

def probe_15_invalid_format_whitespace_only():
    """O03: Whitespace-only string should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("   ")

def probe_16_negative_unit():
    """O03, O08: Negative duration unit should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("-1s")

def probe_17_mixed_signs():
    """O03: Mixed signs in components should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h -30m")

def probe_18_two_units_same_type():
    """O03: Duplicate units should raise ValueError."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1h 2h")

def probe_19_leading_plus():
    """O03: Leading plus sign should be invalid (not accepted as number)."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("+123")

def probe_20_trailing_whitespace():
    """O06: Trailing whitespace should be handled gracefully."""
    from qutebrowser.utils.utils import parse_duration
    return parse_duration("1s  ")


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
