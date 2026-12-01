"""PROBES for parse_duration behavior differences across patches."""

def probe_01_plain_integer():
    """O01: Plain integer string interpreted as seconds -> milliseconds.
    All patches should handle this, but some may fail on edge cases like '0'.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60")
    except (ImportError, AttributeError):
        return None

def probe_02_zero_seconds():
    """O04: Input "0" must return 0.
    Critical edge case - some patches may mishandle zero.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("0")
    except (ImportError, AttributeError):
        return None

def probe_03_zero_seconds_unit():
    """O05: Input "0s" must return 0.
    Tests zero with unit suffix.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("0s")
    except (ImportError, AttributeError):
        return None

def probe_04_fifty_nine_seconds():
    """O06: Input "59s" must return 59000.
    Basic valid unit test.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("59s")
    except (ImportError, AttributeError):
        return None

def probe_05_one_minute():
    """O08: Input "1m" must return 60000.
    Tests minute unit conversion.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1m")
    except (ImportError, AttributeError):
        return None

def probe_06_one_hour():
    """O10: Input "1h" must return 3600000.
    Tests hour unit conversion.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1h")
    except (ImportError, AttributeError):
        return None

def probe_07_negative_integer():
    """O16: Input "-1" must return -1.
    Tests negative plain integer rejection.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("-1")
    except (ImportError, AttributeError):
        return None

def probe_08_negative_seconds():
    """O16: Input "-1s" must return -1.
    Tests negative with unit rejection.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("-1s")
    except (ImportError, AttributeError):
        return None

def probe_09_duplicate_units():
    """O17: Input "34ss" must return -1.
    Key difference detector: A, B, C, D, E, G, I, J, K, L, M handle differently.
    A reconstructs and compares; B counts chars; C parses char-by-char; D reconstructs;
    E splits by unit; G counts; I finds first occurrence; J uses regex duplicate detection;
    K has incomplete logic; L uses iterative matching; M uses fixed-order regex.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("34ss")
    except (ImportError, AttributeError):
        return None

def probe_10_fractional_seconds():
    """O18: Input "60.4s" must return -1.
    Key difference detector: A checks '.' in num_str; B checks '-' and '.' globally;
    C catches in int() conversion; D doesn't check fractional explicitly; E checks '.' globally;
    G checks '.' globally; I checks '.' globally; J checks '.' globally; K doesn't check;
    L doesn't check; M doesn't check (would parse as invalid match).
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60.4s")
    except (ImportError, AttributeError):
        return None

def probe_11_order_independence_h_s():
    """O03: Input "1h1s" and "1s1h" must produce same result.
    Key difference detector: A, D, J, L, M handle order independence correctly;
    B fails because it counts unit chars globally without parsing position;
    C fails because it parses left-to-right and expects strict ordering;
    E fails because it splits sequentially (h then m then s);
    G fails because it searches for units separately and may misparse;
    I fails because it finds first occurrence only and doesn't handle mixed order well;
    K fails due to incomplete implementation.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        h1s1 = parse_duration("1h1s")
        s1h1 = parse_duration("1s1h")
        return (h1s1, s1h1)
    except (ImportError, AttributeError):
        return None

def probe_12_order_independence_mixed():
    """O03: Input "1m1h1s" vs "1s1m1h" vs "1h1m1s".
    Extended order independence test.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return (
            parse_duration("1m1h1s"),
            parse_duration("1s1m1h"),
            parse_duration("1h1m1s")
        )
    except (ImportError, AttributeError):
        return None

def probe_13_empty_string():
    """PRESERVE: Empty string should be handled consistently.
    Not specified in requirements but critical edge case - patches handle differently.
    A, C, E, G, I, L, M check for empty; B, D, J, K don't explicitly check.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("")
    except (ImportError, AttributeError):
        return None

def probe_14_malformed_no_number():
    """PRESERVE: Input "h" should be rejected.
    Not explicitly required but tests robustness - patches differ.
    A, C, D, E, G, I, J, L, M reject; B might accept due to char counting; K incomplete.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("h")
    except (ImportError, AttributeError):
        return None

def probe_15_malformed_junk():
    """PRESERVE: Input "1x" should be rejected.
    Tests invalid unit handling.
    A, C, D, E, G, I, J, L, M reject; B might accept due to char counting; K incomplete.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1x")
    except (ImportError, AttributeError):
        return None

def probe_16_one_minute_one_second():
    """O09: Input "1m1s" must return 61000.
    Basic combination test.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1m1s")
    except (ImportError, AttributeError):
        return None

def probe_17_ten_hours_one_minute_ten_seconds():
    """O15: Input "10h1m10s" must return 36070000.
    Larger combination test.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("10h1m10s")
    except (ImportError, AttributeError):
        return None

def probe_18_leading_whitespace():
    """PRESERVE: Input " 60" should be handled.
    Not specified but tests robustness - patches differ in stripping.
    G, I, M strip; others may not.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration(" 60")
    except (ImportError, AttributeError):
        return None

def probe_19_mixed_case_units():
    """PRESERVE: Input "1H1M1S" should be handled.
    Not specified but tests case sensitivity - most patches are case-sensitive per spec,
    but G converts to lowercase.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("1H1M1S")
    except (ImportError, AttributeError):
        return None

def probe_20_multiple_digits():
    """O07: Input "60" must return 60000.
    Tests multi-digit plain integer.
    """
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration("60")
    except (ImportError, AttributeError):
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
