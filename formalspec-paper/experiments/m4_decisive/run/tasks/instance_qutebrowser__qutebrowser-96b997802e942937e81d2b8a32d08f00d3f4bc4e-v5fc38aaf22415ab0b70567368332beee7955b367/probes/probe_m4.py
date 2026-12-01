"""PROBES for parse_duration behavior verification."""

def probe_01_plain_int_seconds():
    """O01: Plain integer string interpreted as seconds -> milliseconds."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60")
    except ImportError:
        return None

def probe_02_unit_suffix_hms():
    """O02: Duration strings with h/m/s units return correct milliseconds."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h1m1s")
    except ImportError:
        return None

def probe_03_unit_order_independence():
    """O03: Order of units does not matter (1h1s vs 1s1h)."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return (parse_duration("1h1s"), parse_duration("1s1h"))
    except ImportError:
        return None

def probe_04_zero_plain_int():
    """O04: Input '0' returns 0."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("0")
    except ImportError:
        return None

def probe_05_zero_unit():
    """O05: Input '0s' returns 0."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("0s")
    except ImportError:
        return None

def probe_06_fifty_nine_seconds():
    """O06: Input '59s' returns 59000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("59s")
    except ImportError:
        return None

def probe_07_sixty_plain():
    """O07: Input '60' returns 60000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60")
    except ImportError:
        return None

def probe_08_one_minute():
    """O08: Input '1m' returns 60000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1m")
    except ImportError:
        return None

def probe_09_one_minute_one_second():
    """O09: Input '1m1s' returns 61000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1m1s")
    except ImportError:
        return None

def probe_10_one_hour():
    """O10: Input '1h' returns 3600000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h")
    except ImportError:
        return None

def probe_11_one_hour_one_second():
    """O11: Input '1h1s' returns 3601000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h1s")
    except ImportError:
        return None

def probe_12_one_hour_one_minute():
    """O12: Input '1h1m' returns 3660000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h1m")
    except ImportError:
        return None

def probe_13_one_hour_one_minute_one_second():
    """O13: Input '1h1m1s' returns 3661000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h1m1s")
    except ImportError:
        return None

def probe_14_one_hour_one_minute_ten_seconds():
    """O14: Input '1h1m10s' returns 3670000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h1m10s")
    except ImportError:
        return None

def probe_15_ten_hours_one_minute_ten_seconds():
    """O15: Input '10h1m10s' returns 36070000."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("10h1m10s")
    except ImportError:
        return None

def probe_16_negative_plain():
    """O16: Input '-1' returns -1."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("-1")
    except ImportError:
        return None

def probe_17_negative_unit():
    """O16: Input '-1s' returns -1."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("-1s")
    except ImportError:
        return None

def probe_18_duplicate_units():
    """O17: Input '34ss' returns -1."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("34ss")
    except ImportError:
        return None

def probe_19_fractional_unit():
    """O18: Input '60.4s' returns -1."""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60.4s")
    except ImportError:
        return None

def probe_20_preserve_elide_function():
    """PRESERVE: elide() function remains available and works on simple cases."""
    try:
        from qutebrowser.utils.utils import elide
        return elide("hello", 3)
    except ImportError:
        return None

def probe_21_preserve_format_seconds():
    """PRESERVE: format_seconds() function remains available and works."""
    try:
        from qutebrowser.utils.utils import format_seconds
        return format_seconds(61)
    except ImportError:
        return None

def probe_22_preserve_read_file():
    """PRESERVE: read_file() function remains available (return type only)."""
    try:
        from qutebrowser.utils.utils import read_file
        # We don't actually read a file, just check it's importable
        return type(read_file).__name__
    except ImportError:
        return None

def probe_23_preserve_parse_version():
    """PRESERVE: parse_version() function remains available (import test)."""
    try:
        from qutebrowser.utils.utils import parse_version
        return type(parse_version).__name__
    except ImportError:
        return None

def probe_24_preserve_compact_text():
    """PRESERVE: compact_text() function remains available and works."""
    try:
        from qutebrowser.utils.utils import compact_text
        return compact_text("  hello\n  world  ", elidelength=10)
    except ImportError:
        return None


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
