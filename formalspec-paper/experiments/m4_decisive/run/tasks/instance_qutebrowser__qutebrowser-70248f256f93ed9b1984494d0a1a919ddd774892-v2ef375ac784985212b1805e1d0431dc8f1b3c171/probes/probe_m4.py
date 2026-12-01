"""PROBES for the :later command units change request."""

import sys
import io
from typing import Any, Optional

def probe_01_parse_duration_basic_seconds():
    """O01: parse_duration accepts '5s' and returns 5000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('5s')
    except ImportError:
        return None

def probe_02_parse_duration_basic_minutes():
    """O01: parse_duration accepts '2m' and returns 120000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('2m')
    except ImportError:
        return None

def probe_03_parse_duration_basic_hours():
    """O01: parse_duration accepts '1h' and returns 3600000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('1h')
    except ImportError:
        return None

def probe_04_parse_duration_mixed_units():
    """O02: parse_duration accepts '2m15s' and returns 135000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('2m15s')
    except ImportError:
        return None

def probe_05_parse_duration_decimal_hours():
    """O02: parse_duration accepts '1.5h' and returns 5400000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('1.5h')
    except ImportError:
        return None

def probe_06_parse_duration_decimal_minutes():
    """O02: parse_duration accepts '0.25m' and returns 15000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('0.25m')
    except ImportError:
        return None

def probe_07_parse_duration_whitespace_allowed():
    """O02: parse_duration accepts '1h 30m' and returns 5400000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('1h 30m')
    except ImportError:
        return None

def probe_08_parse_duration_numeric_only():
    """O03: parse_duration accepts '5000' and returns 5000 (milliseconds)"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('5000')
    except ImportError:
        return None

def probe_09_parse_duration_empty_string():
    """O04: parse_duration raises ValueError for empty string"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('')
        return None
    except ValueError:
        return 'ValueError'
    except ImportError:
        return None

def probe_10_parse_duration_whitespace_only():
    """O04: parse_duration raises ValueError for whitespace-only string"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('   ')
        return None
    except ValueError:
        return 'ValueError'
    except ImportError:
        return None

def probe_11_parse_duration_negative_value():
    """O04: parse_duration raises ValueError for negative input"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('-5s')
        return None
    except ValueError:
        return 'ValueError'
    except ImportError:
        return None

def probe_12_parse_duration_no_units():
    """O04: parse_duration raises ValueError for digit string with no units but non-numeric chars"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('5000ms')  # 'ms' not supported per requirements
        return None
    except ValueError:
        return 'ValueError'
    except ImportError:
        return None

def probe_13_parse_duration_invalid_unit():
    """O04: parse_duration raises ValueError for invalid unit like '5x'"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('5x')
        return None
    except ValueError:
        return 'ValueError'
    except ImportError:
        return None

def probe_14_parse_duration_zero_seconds():
    """O01/O02: parse_duration accepts '0s' and returns 0"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('0s')
    except ImportError:
        return None

def probe_15_parse_duration_mixed_decimal():
    """O02: parse_duration accepts '1h 30.5m' and returns 5430000"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('1h 30.5m')
    except ImportError:
        return None

def probe_16_later_command_accepts_units():
    """O05: :later command accepts duration string with units (via CLI parsing)"""
    # We can't directly invoke the :later command without full app context,
    # but we can check if the command registration exists and has expected signature
    try:
        from qutebrowser.browser.commands import CommandDispatcher
        # Check if the later command is registered and what its argument type is
        # Since we can't easily inspect cmdutils.register decorators at runtime,
        # we'll try to import the command module and look for the function
        import qutebrowser.browser.commands as cmds
        # If parse_duration exists, the command likely uses it
        from qutebrowser.utils.utils import parse_duration
        return True
    except ImportError:
        return False

def probe_17_later_command_numeric_backward_compatibility():
    """O06: :later command treats numeric-only input as milliseconds (backward compatibility)"""
    try:
        from qutebrowser.utils.utils import parse_duration
        # This tests the same behavior as O03 but in context of later command expectations
        # Since we can't run the command, we verify parse_duration handles it
        result = parse_duration('90')
        return result == 90
    except ImportError:
        return None

def probe_18_parse_duration_edge_case_zero():
    """PRESERVE: parse_duration (if exists) handles '0' as 0 milliseconds"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('0')
    except ImportError:
        return None

def probe_19_parse_duration_edge_case_large_number():
    """PRESERVE: parse_duration (if exists) handles large numeric string correctly"""
    try:
        from qutebrowser.utils.utils import parse_duration
        return parse_duration('999999999')
    except ImportError:
        return None

def probe_20_parse_duration_edge_case_decimal_only():
    """PRESERVE: parse_duration (if exists) handles decimal without unit as error"""
    try:
        from qutebrowser.utils.utils import parse_duration
        parse_duration('5.5')
        return 'no_error'
    except ValueError:
        return 'ValueError'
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
