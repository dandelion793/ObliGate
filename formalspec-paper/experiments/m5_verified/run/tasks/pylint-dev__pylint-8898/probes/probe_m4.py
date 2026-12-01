import re
import sys
import tempfile
import os
from pathlib import Path

def probe_01_bad_name_rgxs_comma_in_regex():
    """O01: bad-name-rgxs option with comma inside regex should not split on comma"""
    # Import inside function to avoid early import errors
    from pylint.config.argument import _regexp_csv_transfomer
    
    # This is the problematic config value that crashes in current code
    # "(foo{1,3})" - the comma inside {1,3} causes splitting into ["(foo{1", "3})"]
    try:
        result = _regexp_csv_transfomer("(foo{1,3})")
        # If successful, return the pattern objects' patterns
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_02_bad_name_rgxs_multiple_patterns():
    """O02: bad-name-rgxs option with multiple valid regex patterns separated by commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("foo,bar,baz")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_03_bad_name_rgxs_empty_string():
    """O03: bad-name-rgxs option with empty string should handle gracefully"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_04_bad_name_rgxs_escaped_comma():
    """O04: bad-name-rgxs option with escaped comma should be treated as literal"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    # Test common escaping approaches that might be used
    try:
        # Try backslash escape (though current code doesn't support this)
        result = _regexp_csv_transfomer(r"foo\,bar")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_05_bad_name_rgxs_bracket_comma():
    """O05: bad-name-rgxs option with comma inside character class"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # [a,b] contains comma but should be one pattern
        result = _regexp_csv_transfomer("[a,b]")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_06_bad_name_rgxs_paren_comma():
    """O06: bad-name-rgxs option with comma inside parentheses (like quantifiers)"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # {1,3} contains comma but should be one pattern
        result = _regexp_csv_transfomer("test{1,3}")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_07_bad_name_rgxs_nested_groups():
    """O07: bad-name-rgxs option with nested groups containing commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Complex pattern with multiple commas in different contexts
        result = _regexp_csv_transfomer("(a{1,2}|b{3,4})")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_08_bad_name_rgxs_single_pattern_no_comma():
    """PRESERVE: bad-name-rgxs option with single pattern without comma should work"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("^[a-z]+$")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_09_bad_name_rgxs_basic_csv():
    """PRESERVE: bad-name-rgxs option with basic CSV (no special regex chars) should work"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("foo,bar,baz")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_10_bad_name_rgxs_invalid_regex():
    """PRESERVE: bad-name-rgxs option with invalid regex should raise appropriate error"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("([a-z]+")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_11_config_file_parsing():
    """O08: Configuration file parsing with bad-name-rgxs containing comma should not crash"""
    # Simulate config file parsing without actually running pylint CLI
    # We'll test the transformer that's called during config parsing
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # This is the exact case from the bug report
        result = _regexp_csv_transfomer("(foo{1,3})")
        return {"success": True, "patterns_count": len(result), "patterns": [p.pattern for p in result]}
    except Exception as e:
        return {"success": False, "error_type": type(e).__name__, "error_message": str(e)}

def probe_12_csv_transformer_behavior():
    """O09: Underlying _csv_transformer behavior with comma-containing strings"""
    # Check how the underlying CSV splitter works
    from pylint.utils import _check_csv
    
    try:
        result = _check_csv("(foo{1,3})")
        return {"csv_split_result": result}
    except Exception as e:
        return {"csv_split_error": f"{type(e).__name__}: {str(e)}"}

def probe_13_regex_transformer_direct():
    """PRESERVE: Direct _regex_transformer should work with comma-containing patterns"""
    from pylint.config.argument import _regex_transformer
    
    try:
        result = _regex_transformer("(foo{1,3})")
        return {"pattern": result.pattern, "compiled": True}
    except Exception as e:
        return {"compiled": False, "error": f"{type(e).__name__}: {str(e)}"}

def probe_14_bad_name_rgxs_whitespace_edges():
    """O10: bad-name-rgxs option with whitespace around commas and braces"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        result = _regexp_csv_transfomer("  (foo{1, 3})  ,  bar  ")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_15_bad_name_rgxs_special_chars():
    """O11: bad-name-rgxs option with various special regex characters containing commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Test multiple patterns with different comma contexts
        result = _regexp_csv_transfomer("(a,b)|[c,d]|{e,f}|^g{1,2}$")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_16_bad_name_rgxs_backslash_comma():
    """O12: bad-name-rgxs option with backslash-escaped comma"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Test if backslash escaping works (should be one pattern)
        result = _regexp_csv_transfomer(r"foo\,bar")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_17_bad_name_rgxs_quotes():
    """O13: bad-name-rgxs option with quoted strings containing commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Test quoted string handling (though current code may not support this)
        result = _regexp_csv_transfomer('"foo,bar",baz')
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_18_bad_name_rgxs_mixed_validity():
    """O14: bad-name-rgxs option with mix of valid and invalid patterns"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # One valid, one invalid pattern
        result = _regexp_csv_transfomer("(foo{1,3}),[invalid")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_19_bad_name_rgxs_unicode():
    """O15: bad-name-rgxs option with unicode characters and commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Unicode pattern with comma
        result = _regexp_csv_transfomer("α{1,3}")
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"

def probe_20_bad_name_rgxs_long_pattern():
    """O16: bad-name-rgxs option with long pattern containing multiple commas"""
    from pylint.config.argument import _regexp_csv_transfomer
    
    try:
        # Long pattern with many commas in different contexts
        long_pattern = "(a{1,2}|b{3,4}|c{5,6}|d{7,8}|e{9,10})"
        result = _regexp_csv_transfomer(long_pattern)
        return [p.pattern for p in result]
    except Exception as e:
        return f"{type(e).__name__}: {str(e)}"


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
