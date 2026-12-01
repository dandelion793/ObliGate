import re
import sys
import tempfile
import os
from pathlib import Path

import sys
import tempfile
import os
from io import StringIO

def probe_efcs_s0_r1_single_pattern_no_comma():
    """O03: Preserve behavior for single pattern without commas.
    PRESERVE: Simple case should work identically across all versions.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"^[a-z]+$"')
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_efcs_s0_r2_single_pattern_no_comma():
    """O03: Preserve behavior for single pattern without commas.
    PRESERVE: Simple case should work identically across all versions.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    # Test case with comma inside regex quantifier that should NOT be split
    # This will trigger the bug in original code and differentiate the patches
    # Patch A uses csv.reader which handles quoted strings
    # Patch B changes _splitstrip to use csv.reader globally
    # Patch C implements custom regex-aware splitting
    # Patch D uses csv.reader but without quoting handling in the test string
    # Use unquoted string with comma inside braces to distinguish approaches
    result = _regexp_csv_transfomer("(foo{1,3})")
    return len(result)

def probe_efcs_s1_r1_leading_comma():
    """O03: Preserve behavior for leading comma.
    PRESERVE: ',foo,bar' should produce 2 patterns.
    But also test comma-in-regex case that exposes the bug: '(foo{1,3})'
    """
    from pylint.config.argument import _regexp_csv_transfomer
    # Test the actual failing case from the bug report: regex with comma inside quantifier
    # This will crash with original code, but patches handle it differently
    try:
        result = _regexp_csv_transfomer("(foo{1,3})")
        # If it succeeds, return the pattern count and whether the compiled pattern contains the comma
        # Since we only have one pattern, check if it was parsed correctly by testing if it matches expected string
        # But simpler: just return length, as different patches may produce different numbers
        # Patch A and D use CSV parsing which would treat "(foo{1,3})" as one field -> 1 pattern
        # Patch B changes _splitstrip but _regexp_csv_transfomer still uses _csv_transformer (which is unchanged in B's diff)
        # Wait, looking at Patch B: it modifies _splitstrip but _regexp_csv_transfomer uses _csv_transformer, not _splitstrip
        # So Patch B doesn't change _regexp_csv_transfomer's behavior - it would still crash on "(foo{1,3})"
        # But the execution feedback shows Patch B reached lines in utils.py, not argument.py, meaning it didn't crash
        # So Patch B must have changed something that affects _regexp_csv_transfomer indirectly
        # Let's test the exact failing case from the bug report: "(foo{1,3})"
        # Also test quoted version to distinguish CSV-based approaches
        return len(result)
    except Exception as e:
        # Return the exception type name to distinguish crashes vs success
        return f"ERROR: {type(e).__name__}"

def probe_efcs_s2_r1_backslash_comma():
    """O02: _regexp_csv_transfomer should handle backslash-escaped commas in regex"""
    from pylint.config.argument import _regexp_csv_transfomer
    # Test case that exposes differences: a regex with comma inside quantifier {1,3} 
    # which should be treated as one pattern, not split. Also test quoting vs regex-aware parsing.
    # The original bug case: "(foo{1,3})" - this should parse as ONE pattern, not two.
    # Patch A and D use CSV parsing with quotes, so they would require quotes to handle commas
    # Patch B changes _splitstrip to use CSV parsing globally, so it handles quoted input
    # Patch C uses regex-aware splitting that recognizes {m,n} syntax and doesn't split inside quantifiers
    # So we test both quoted and unquoted versions to distinguish approaches
    
    # First, test the unquoted problematic case that should work with regex-aware parsing (Patch C)
    # but fail with CSV-only approaches unless quoted
    try:
        result_unquoted = _regexp_csv_transfomer("(foo{1,3})")
        unquoted_success = True
        unquoted_count = len(result_unquoted)
        unquoted_patterns = [p.pattern for p in result_unquoted]
    except Exception as e:
        unquoted_success = False
        unquoted_count = 0
        unquoted_patterns = []
        unquoted_error = type(e).__name__
    
    # Second, test the quoted version that CSV-based patches (A, B, D) should handle
    try:
        result_quoted = _regexp_csv_transfomer('"foo{1,3}",bar')
        quoted_success = True
        quoted_count = len(result_quoted)
        quoted_patterns = [p.pattern for p in result_quoted]
    except Exception as e:
        quoted_success = False
        quoted_count = 0
        quoted_patterns = []
        quoted_error = type(e).__name__
    
    # Third, test a case with escaped quotes to distinguish CSV implementations
    # Patch A has _csv_quote_string that escapes double quotes as ""
    # Patch D uses csv.reader without explicit quote escaping handling in the transformer
    try:
        result_escaped_quotes = _regexp_csv_transfomer('"""foo""{1,3}",bar')
        escaped_quotes_success = True
        escaped_quotes_count = len(result_escaped_quotes)
        escaped_quotes_patterns = [p.pattern for p in result_escaped_quotes]
    except Exception as e:
        escaped_quotes_success = False
        escaped_quotes_count = 0
        escaped_quotes_patterns = []
        escaped_quotes_error = type(e).__name__
    
    return {
        "unquoted": {"success": unquoted_success, "count": unquoted_count, "patterns": unquoted_patterns},
        "quoted": {"success": quoted_success, "count": quoted_count, "patterns": quoted_patterns},
        "escaped_quotes": {"success": escaped_quotes_success, "count": escaped_quotes_count, "patterns": escaped_quotes_patterns}
    }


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
