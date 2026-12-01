import re
import sys
from unittest.mock import patch, MagicMock

def probe_01_trailing_text():
    """O01: human_to_bytes rejects input with trailing text after valid number+unit"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("10 BBQ sticks please")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_02_unit_prefix_match():
    """O01: human_to_bytes rejects input where unit contains 'byte' but is invalid (e.g., 'EBOOK')"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 EBOOK please")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_03_partial_unit_match():
    """O01: human_to_bytes rejects input with partial unit match like 'prettybytes'"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("3 prettybytes")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_04_comma_in_number():
    """O02: human_to_bytes rejects number containing comma as digit separator"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("12,000 MB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_05_zero_width_space():
    """O02: human_to_bytes rejects number containing zero-width space (U+200B)"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1\u200b000 MB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_06_non_ascii_digit():
    """O02: human_to_bytes rejects Myanmar digit (U+1794)"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("8\u1794B")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_07_ogham_number():
    """O02: human_to_bytes rejects Ogham digit (U+16D9)"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("᭔ MB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_08_invalid_unit_case():
    """O03: human_to_bytes rejects invalid unit case combinations not in mapping"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 Kb")  # lowercase b in Kb should be invalid for bytes mode
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_09_valid_unit_abbreviation():
    """O03: human_to_bytes accepts valid unit abbreviation (e.g., 'MB')"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 MB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_10_valid_full_word_unit():
    """O03: human_to_bytes accepts valid full-word unit (e.g., 'megabyte')"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 megabyte")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_11_non_ascii_number_error_message():
    """O04: human_to_bytes raises ValueError with 'can't interpret following string' for non-ASCII digits"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        human_to_bytes("᭔ MB")
    except ValueError as e:
        msg = str(e)
        if "can't interpret following string" in msg:
            return "contains_expected_message"
        else:
            return "missing_expected_message:" + msg
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_12_invalid_unit_error_message():
    """O05: human_to_bytes raises ValueError with 'Value is not a valid string' for invalid units"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        human_to_bytes("1 BBQ")
    except ValueError as e:
        msg = str(e)
        if "Value is not a valid string" in msg:
            return "contains_expected_message"
        else:
            return "missing_expected_message:" + msg
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_13_leading_trailing_whitespace():
    """O06: human_to_bytes accepts standard whitespace around number and unit"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("  1024   KB  ")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_14_empty_input():
    """PRESERVE: human_to_bytes handles empty string consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_15_none_input():
    """PRESERVE: human_to_bytes handles None input consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes(None)
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_16_numeric_input():
    """PRESERVE: human_to_bytes handles plain numeric input consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes(1024)
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_17_valid_bits_input():
    """PRESERVE: human_to_bytes handles valid bits input (isbits=True) consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 Mb", isbits=True)
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_18_invalid_bits_unit():
    """PRESERVE: human_to_bytes rejects invalid bits unit consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1 MB", isbits=True)
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_19_default_unit():
    """PRESERVE: human_to_bytes handles default_unit parameter consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1024", default_unit="KB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)

def probe_20_float_input():
    """PRESERVE: human_to_bytes handles float string input consistently"""
    try:
        from ansible.module_utils.common.text.formatters import human_to_bytes
        return human_to_bytes("1.5 MB")
    except Exception as e:
        return type(e).__name__ + ":" + str(e)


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
