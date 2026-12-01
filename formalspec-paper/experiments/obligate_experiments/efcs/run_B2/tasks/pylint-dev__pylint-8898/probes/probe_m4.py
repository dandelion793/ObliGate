import sys as _efcs_sys
_EFCS_UNITS = ['import sys\nimport tempfile\nimport os\nfrom io import StringIO\n\ndef probe_efcs_s0_r1_single_pattern_no_comma():\n    """O03: Preserve behavior for single pattern without commas.\n    PRESERVE: Simple case should work identically across all versions.\n    """\n    from pylint.config.argument import _regexp_csv_transfomer\n    try:\n        result = _regexp_csv_transfomer(\'"^[a-z]+$"\')\n        return len(result)\n    except Exception as e:\n        return f"ERROR: {type(e).__name__}"', 'import sys\nimport tempfile\nimport os\nfrom io import StringIO\n\ndef probe_efcs_s0_r2_single_pattern_no_comma():\n    """O03: Preserve behavior for single pattern without commas.\n    PRESERVE: Simple case should work identically across all versions.\n    """\n    from pylint.config.argument import _regexp_csv_transfomer\n    # Test case with comma inside regex quantifier that should NOT be split\n    # This will trigger the bug in original code and differentiate the patches\n    # Patch A uses csv.reader which handles quoted strings\n    # Patch B changes _splitstrip to use csv.reader globally\n    # Patch C implements custom regex-aware splitting\n    # Patch D uses csv.reader but without quoting handling in the test string\n    # Use unquoted string with comma inside braces to distinguish approaches\n    result = _regexp_csv_transfomer("(foo{1,3})")\n    return len(result)', 'import sys\nimport tempfile\nimport os\nfrom io import StringIO\n\ndef probe_efcs_s1_r1_leading_comma():\n    """O03: Preserve behavior for leading comma.\n    PRESERVE: \',foo,bar\' should produce 2 patterns.\n    But also test comma-in-regex case that exposes the bug: \'(foo{1,3})\'\n    """\n    from pylint.config.argument import _regexp_csv_transfomer\n    # Test the actual failing case from the bug report: regex with comma inside quantifier\n    # This will crash with original code, but patches handle it differently\n    try:\n        result = _regexp_csv_transfomer("(foo{1,3})")\n        # If it succeeds, return the pattern count and whether the compiled pattern contains the comma\n        # Since we only have one pattern, check if it was parsed correctly by testing if it matches expected string\n        # But simpler: just return length, as different patches may produce different numbers\n        # Patch A and D use CSV parsing which would treat "(foo{1,3})" as one field -> 1 pattern\n        # Patch B changes _splitstrip but _regexp_csv_transfomer still uses _csv_transformer (which is unchanged in B\'s diff)\n        # Wait, looking at Patch B: it modifies _splitstrip but _regexp_csv_transfomer uses _csv_transformer, not _splitstrip\n        # So Patch B doesn\'t change _regexp_csv_transfomer\'s behavior - it would still crash on "(foo{1,3})"\n        # But the execution feedback shows Patch B reached lines in utils.py, not argument.py, meaning it didn\'t crash\n        # So Patch B must have changed something that affects _regexp_csv_transfomer indirectly\n        # Let\'s test the exact failing case from the bug report: "(foo{1,3})"\n        # Also test quoted version to distinguish CSV-based approaches\n        return len(result)\n    except Exception as e:\n        # Return the exception type name to distinguish crashes vs success\n        return f"ERROR: {type(e).__name__}"', 'import re\nimport sys\nimport tempfile\nimport os\nfrom pathlib import Path\n\ndef probe_efcs_s2_r1_backslash_comma():\n    """O02: _regexp_csv_transfomer should handle backslash-escaped commas in regex"""\n    from pylint.config.argument import _regexp_csv_transfomer\n    # Test case that exposes differences: a regex with comma inside quantifier {1,3} \n    # which should be treated as one pattern, not split. Also test quoting vs regex-aware parsing.\n    # The original bug case: "(foo{1,3})" - this should parse as ONE pattern, not two.\n    # Patch A and D use CSV parsing with quotes, so they would require quotes to handle commas\n    # Patch B changes _splitstrip to use CSV parsing globally, so it handles quoted input\n    # Patch C uses regex-aware splitting that recognizes {m,n} syntax and doesn\'t split inside quantifiers\n    # So we test both quoted and unquoted versions to distinguish approaches\n    \n    # First, test the unquoted problematic case that should work with regex-aware parsing (Patch C)\n    # but fail with CSV-only approaches unless quoted\n    try:\n        result_unquoted = _regexp_csv_transfomer("(foo{1,3})")\n        unquoted_success = True\n        unquoted_count = len(result_unquoted)\n        unquoted_patterns = [p.pattern for p in result_unquoted]\n    except Exception as e:\n        unquoted_success = False\n        unquoted_count = 0\n        unquoted_patterns = []\n        unquoted_error = type(e).__name__\n    \n    # Second, test the quoted version that CSV-based patches (A, B, D) should handle\n    try:\n        result_quoted = _regexp_csv_transfomer(\'"foo{1,3}",bar\')\n        quoted_success = True\n        quoted_count = len(result_quoted)\n        quoted_patterns = [p.pattern for p in result_quoted]\n    except Exception as e:\n        quoted_success = False\n        quoted_count = 0\n        quoted_patterns = []\n        quoted_error = type(e).__name__\n    \n    # Third, test a case with escaped quotes to distinguish CSV implementations\n    # Patch A has _csv_quote_string that escapes double quotes as ""\n    # Patch D uses csv.reader without explicit quote escaping handling in the transformer\n    try:\n        result_escaped_quotes = _regexp_csv_transfomer(\'"""foo""{1,3}",bar\')\n        escaped_quotes_success = True\n        escaped_quotes_count = len(result_escaped_quotes)\n        escaped_quotes_patterns = [p.pattern for p in result_escaped_quotes]\n    except Exception as e:\n        escaped_quotes_success = False\n        escaped_quotes_count = 0\n        escaped_quotes_patterns = []\n        escaped_quotes_error = type(e).__name__\n    \n    return {\n        "unquoted": {"success": unquoted_success, "count": unquoted_count, "patterns": unquoted_patterns},\n        "quoted": {"success": quoted_success, "count": quoted_count, "patterns": quoted_patterns},\n        "escaped_quotes": {"success": escaped_quotes_success, "count": escaped_quotes_count, "patterns": escaped_quotes_patterns}\n    }']
for _efcs_i, _efcs_u in enumerate(_EFCS_UNITS):
    try:
        exec(compile(_efcs_u, '<unit%d>' % _efcs_i, 'exec'), globals())
    except BaseException as _efcs_e:
        _efcs_sys.stderr.write('unit %d failed: %s\n' % (_efcs_i, type(_efcs_e).__name__))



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
