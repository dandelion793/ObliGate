import re
import sys
import tempfile
import os
from pathlib import Path

def probe_01_comma_in_regex_crash():
    """O02: _regexp_csv_transfomer should handle regex patterns containing commas (like '(foo{1,3})') as single patterns rather than splitting them at commas"""
    # Import inside function to avoid issues with missing modules in some patches
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(foo{1,3})")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_02_simple_csv_no_comma():
    """O03: _regexp_csv_transfomer should preserve existing behavior for regex patterns without commas (e.g., 'foo,bar' should still be parsed as two separate patterns)"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo,bar")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_03_empty_string():
    """PRESERVE: _regexp_csv_transfomer should handle empty string input gracefully"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_04_single_pattern_no_comma():
    """PRESERVE: _regexp_csv_transfomer should handle single pattern without commas correctly"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("^[a-z]+$")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_05_multiple_patterns_with_commas():
    """O01: _regexp_csv_transfomer should parse comma-separated regular expressions correctly without splitting on commas that are part of regex syntax"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # This should be parsed as 3 separate patterns: "a", "(foo{1,3})", "b"
        result = _regexp_csv_transfomer("a,(foo{1,3}),b")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_06_nested_parentheses_comma():
    """O02: _regexp_csv_transfomer should handle complex regex with nested parentheses and commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Pattern with multiple commas inside regex: (a{1,2},b{3,4})
        result = _regexp_csv_transfomer("(a{1,2},b{3,4})")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_07_bracket_comma():
    """O02: _regexp_csv_transfomer should handle regex with character classes containing commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Pattern with comma inside character class: [a,b,c]
        result = _regexp_csv_transfomer("[a,b,c]")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_08_escape_comma():
    """O05: The bad-name-rgxs option configuration should accept any valid regular expression string without requiring comma escaping"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Pattern with escaped comma: \,
        result = _regexp_csv_transfomer(r"a\,b")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_09_mixed_valid_invalid():
    """O04: _regexp_csv_transfomer should not break existing functionality for other comma-separated options that don't contain regex syntax"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Mix of simple patterns and complex ones: "foo,bar,(baz{1,2})"
        result = _regexp_csv_transfomer("foo,bar,(baz{1,2})")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_10_backslash_comma():
    """O02: _regexp_csv_transfomer should handle backslash-escaped commas in regex"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Pattern with literal backslash-comma sequence
        result = _regexp_csv_transfomer(r"\\,")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_11_unicode_comma():
    """PRESERVE: _regexp_csv_transfomer should handle unicode characters correctly"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Simple unicode pattern
        result = _regexp_csv_transfomer("café")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_12_invalid_regex():
    """O01: _regexp_csv_transfomer should properly report invalid regex syntax (not split-related errors)"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Invalid regex that should fail regardless of comma handling
        result = _regexp_csv_transfomer("(foo")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_13_long_comma_sequence():
    """O02: _regexp_csv_transfomer should handle regex with many commas in quantifiers"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Complex regex with multiple comma-containing quantifiers
        result = _regexp_csv_transfomer("(a{1,10}|b{5,15}|c{2,8})")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_14_config_file_simulation():
    """O05: Simulate config file parsing scenario with bad-name-rgxs option"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # This is the exact failing case from the bug report
        result = _regexp_csv_transfomer("(foo{1,3})")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_15_multiple_complex_patterns():
    """O01: Test multiple complex patterns with various comma usages"""
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # Multiple patterns with different comma contexts
        result = _regexp_csv_transfomer("^[a-z]+$,([0-9]{1,3},[0-9]{1,3}),[a-z,0-9]+")
        return {"success": True, "count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}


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
