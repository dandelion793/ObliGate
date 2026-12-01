import sys
import tempfile
import os
from io import StringIO

def probe_01_comma_in_quantifier():
    """O02: _regexp_csv_transfomer should handle regex patterns containing commas (like '(foo{1,3})') as single patterns rather than splitting them at commas.
    This tests the exact failing case from the bug report.
    """
    # Import inside function to avoid issues with missing modules in some patches
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(foo{1,3})")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_simple_comma_separated():
    """O03: _regexp_csv_transfomer should preserve existing behavior for regex patterns without commas (e.g., 'foo,bar' should still be parsed as two separate patterns).
    PRESERVE: This is existing behavior that must not break.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo,bar")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_empty_string():
    """O03: Preserve behavior for empty string input.
    PRESERVE: Empty string should produce empty list or appropriate error.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_whitespace_only():
    """O03: Preserve behavior for whitespace-only input.
    PRESERVE: Should handle gracefully.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("   ")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_multiple_patterns_with_commas():
    """O02 [A vs B vs C vs D]: Different patches handle multiple patterns with internal commas differently.
    Test: '"(foo{1,3})",bar,baz{2,4}' - should produce 3 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo{1,3}",bar,baz{2,4}')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_quoted_pattern_only():
    """O05: The bad-name-rgxs option should accept any valid regular expression string without requiring comma escaping.
    Test quoted pattern only: '"(foo{1,3})"' - should produce 1 pattern.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo{1,3}"')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_nested_braces():
    """O02 [C vs others]: Patch C has custom regex parsing logic for nested braces.
    Test: 'a{1,2},b{3,4},c{5,6}' - should produce 3 patterns, not 1.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('a{1,2},b{3,4},c{5,6}')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_character_class_comma():
    """O02 [C vs others]: Patch C handles character classes specially.
    Test: '[a,b,c],d{1,2}' - should produce 2 patterns, not 4.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('[a,b,c],d{1,2}')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_escaped_comma():
    """O05 [D vs others]: Patch D supports CSV quoting, but what about escaped commas?
    Test: 'foo\\,bar,baz' - should produce 2 patterns if escaped comma is handled, 3 if not.
    Note: Most patches don't handle backslash escaping, so this may fail consistently.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('foo\\,bar,baz')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_mixed_quoting():
    """O02 [A vs D vs B]: Different CSV handling approaches.
    Test: '"foo{1,3}","bar{2,5}",baz' - should produce 3 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo{1,3}","bar{2,5}",baz')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_backslash_in_quantifier():
    """O02 [C vs others]: Patch C handles escaped curly braces specially.
    Test: 'foo\\{1,3\\},bar' - should produce 2 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('foo\\{1,3\\},bar')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_complex_regex():
    """O02 [C vs others]: Complex regex with multiple special constructs.
    Test: '(a|b){1,3},[x,y,z]{2,4},c\\d+' - should produce 3 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('(a|b){1,3},[x,y,z]{2,4},c\\d+')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_single_pattern_no_comma():
    """O03: Preserve behavior for single pattern without commas.
    PRESERVE: Simple case should work identically across all versions.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("^[a-z]+$")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_trailing_comma():
    """O03: Preserve behavior for trailing comma.
    PRESERVE: 'foo,bar,' should produce 2 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo,bar,")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_leading_comma():
    """O03: Preserve behavior for leading comma.
    PRESERVE: ',foo,bar' should produce 2 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer(",foo,bar")
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_invalid_regex():
    """O01: _regexp_csv_transfomer should parse comma-separated regular expressions correctly without splitting on commas that are part of regex syntax.
    Test invalid regex to see if error handling is consistent.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(foo{1,3}")
        return "INVALID_REGEX"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_double_quoted_with_comma():
    """O05 [A vs D]: Different quoting implementations.
    Test: '"foo,bar",baz' - should produce 2 patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo,bar",baz')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_escaped_quotes():
    """O05 [A vs D]: How do different patches handle escaped quotes in CSV?
    Test: '"foo""bar",baz' - should produce 2 patterns (RFC 4180 style).
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo""bar",baz')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_multiple_rows_csv():
    """O01 [B vs others]: Patch B modifies _splitstrip to use csv.reader, which might affect other code paths.
    This tests the _splitstrip function directly since it's used elsewhere.
    """
    # Import _splitstrip from utils, which Patch B modifies
    try:
        from pylint.config.utils import _splitstrip
        result = _splitstrip('"foo{1,3}",bar')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_round_trip_quoting():
    """O05 [A vs B vs D]: Different quoting approaches for round-trip preservation.
    Test if the same string can be parsed and then re-serialized consistently.
    Since we can't easily test serialization here, test parsing consistency.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        # This should work with CSV-aware patches
        result = _regexp_csv_transfomer('"a{1,2}", "b{3,4}", c{5,6}')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
