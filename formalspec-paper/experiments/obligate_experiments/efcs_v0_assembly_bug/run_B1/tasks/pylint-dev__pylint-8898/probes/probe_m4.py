import io
import sys
import tempfile
import os
from pathlib import Path

def probe_b1g0_01_basic_csv_split():
    """O03: _csv_transformer should still split 'foo,bar' into two patterns.
    O04: Other comma-separated options without regex syntax should work unchanged.
    """
    from pylint.config.argument import _csv_transformer
    return _csv_transformer("foo,bar")

def probe_b1g0_02_regex_with_comma():
    """O02: '(foo{1,3})' should be parsed as a single pattern, not split at commas.
    O05: bad-name-rgxs should accept any valid regex without requiring escaping.
    """
    from pylint.config.argument import _regex_transformer
    # This is the problematic pattern from the bug report
    return _regex_transformer("(foo{1,3})").pattern

def probe_b1g0_03_regexp_csv_transformer_simple():
    """O03: 'foo,bar' should still be parsed as two separate patterns.
    PRESERVE: Existing behavior for simple cases must be maintained.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    patterns = _regexp_csv_transfomer("foo,bar")
    return [p.pattern for p in patterns]

def probe_b1g0_04_regexp_csv_transformer_complex():
    """O02: '(foo{1,3})' should be parsed as one pattern, not split.
    O03 [A vs B vs C vs D]: Different patches handle this differently.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    patterns = _regexp_csv_transfomer("(foo{1,3})")
    return [p.pattern for p in patterns]

def probe_b1g0_05_regexp_csv_transformer_mixed():
    """O02 [A vs B vs C vs D]: '(foo{1,3}),bar' should be parsed as two patterns.
    O03: Simple patterns like 'bar' should still work.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    patterns = _regexp_csv_transfomer("(foo{1,3}),bar")
    return [p.pattern for p in patterns]

def probe_b1g0_06_regexp_csv_transformer_quoted():
    """O05 [A vs D]: '"(foo{1,3})",bar' should be parsed as two patterns with first quoted.
    O02: The quoted pattern should be recognized as a single unit.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer('"foo{1,3}",bar')
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_07_regexp_csv_transformer_nested_braces():
    """O02 [C]: '(a{1,2}{3,4})' should be parsed as one pattern (nested braces).
    O03: Should not break on complex regex syntax.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("(a{1,2}{3,4})")
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_08_regexp_csv_transformer_char_class():
    """O02 [C]: '[a,b,c]' should be parsed as one pattern (comma in char class).
    O03: Should handle regex special characters correctly.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("[a,b,c]")
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_09_regexp_csv_transformer_escaped_comma():
    """O05 [C]: 'foo\\,bar' should be parsed as one pattern (escaped comma).
    O02: Escaped commas should not be treated as separators.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("foo\\,bar")
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_10_regexp_csv_transformer_empty():
    """PRESERVE: Empty string should be handled gracefully.
    O03: Should not crash on empty input.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("")
        return len(patterns)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_11_regexp_csv_transformer_whitespace():
    """PRESERVE: Whitespace around commas should be stripped.
    O03: 'foo , bar' should be parsed as two patterns with no whitespace.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    patterns = _regexp_csv_transfomer("foo , bar")
    return [p.pattern for p in patterns]

def probe_b1g0_12_regexp_csv_transformer_invalid_regex():
    """O02: Invalid regex should still raise appropriate error, not split incorrectly.
    O05: Error handling should be preserved for invalid patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        _regexp_csv_transfomer("(foo{1,3}")
        return "NO_ERROR"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_13_config_parsing_basic():
    """PRESERVE: Basic config parsing should work without crashing.
    O04: Other comma-separated options should work unchanged.
    """
    from pylint.config.utils import _splitstrip
    return _splitstrip("foo,bar,baz")

def probe_b1g0_14_config_parsing_quoted():
    """O05 [B]: '"foo,bar",baz' should be parsed as ['foo,bar', 'baz'].
    O04: _splitstrip should handle quoted fields properly.
    """
    from pylint.config.utils import _splitstrip
    try:
        return _splitstrip('"foo,bar",baz')
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_15_config_parsing_nested_quotes():
    """O05 [B]: '"foo""bar",baz' should handle escaped quotes correctly.
    O04: RFC 4180 compliance for quoted fields.
    """
    from pylint.config.utils import _splitstrip
    try:
        return _splitstrip('"foo""bar",baz')
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_16_regexp_csv_transformer_multiple_patterns():
    """O03: 'foo,bar,baz' should be parsed as three separate patterns.
    PRESERVE: Multi-pattern case should work as before.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    patterns = _regexp_csv_transfomer("foo,bar,baz")
    return [p.pattern for p in patterns]

def probe_b1g0_17_regexp_csv_transformer_backslash_in_class():
    """O02 [C]: '[a\\,b]' should be parsed as one pattern (escaped comma in char class).
    O03: Complex regex edge cases should be handled.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("[a\\,b]")
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_18_regexp_csv_transformer_curly_in_parens():
    """O02 [C]: '(a{1,2}){3,4}' should be parsed as one pattern (curly in parens).
    O03: Nested quantifiers should not break parsing.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        patterns = _regexp_csv_transfomer("(a{1,2}){3,4}")
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_19_regexp_csv_transformer_malformed():
    """O02: Malformed regex with unbalanced braces should fail appropriately.
    O05: Error messages should be preserved, not masked by parsing errors.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        _regexp_csv_transfomer("(foo{1,3}")
        return "NO_ERROR"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_b1g0_20_regexp_csv_transformer_long_pattern():
    """O02 [C]: Complex pattern with multiple special chars should be handled.
    O03: Performance and correctness on realistic regex patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        pattern = r"(?P<name>[a-zA-Z_][a-zA-Z0-9_]*){1,3}\.(?P<attr>[a-zA-Z_][a-zA-Z0-9_]*)"
        patterns = _regexp_csv_transfomer(pattern)
        return [p.pattern for p in patterns]
    except Exception as e:
        return f"ERROR: {type(e).__name__}"




import sys
import tempfile
import os
from io import StringIO

def probe_b1g1_01_comma_in_quantifier():
    """O02: Handle regex pattern containing comma in quantifier like '(foo{1,3})' as single pattern.
    This tests the core bug case from the issue description.
    """
    # Simulate configuration parsing with bad-name-rgxs = "(foo{1,3})"
    # We'll use the _regexp_csv_transfomer directly since it's the key function
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(foo{1,3})")
        # Should produce exactly one compiled pattern
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_02_simple_comma_separated():
    """O03: Preserve existing behavior for simple comma-separated patterns like 'foo,bar'.
    Should still parse as two separate patterns.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo,bar")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_03_empty_string():
    """PRESERVE: Empty string should be handled gracefully (no crash, empty list).
    This is existing behavior that must be preserved.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_04_whitespace_handling():
    """PRESERVE: Whitespace around commas and patterns should be stripped.
    Existing behavior must be preserved.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("  foo  ,  bar  ,  baz  ")
        return [p.pattern for p in result]
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_05_nested_braces():
    """O02 [A vs C vs D]: Pattern with nested braces like '(a{1,2}{3,4})' should be treated as single pattern.
    Different patches may handle nested quantifiers differently.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(a{1,2}{3,4})")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_06_character_class_comma():
    """O02 [C]: Pattern with comma inside character class like '[a,b,c]' should be single pattern.
    Patch C specifically handles character classes, others may not.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("[a,b,c]")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_07_escaped_comma():
    """O05 [A vs D]: Pattern with escaped comma like 'foo\\,bar' should be single pattern.
    Patches A and D use CSV parsing which handles escaped quotes, but not backslash escapes.
    This tests edge case behavior.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo\\,bar")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_08_quoted_pattern():
    """O05 [A vs D]: Quoted pattern like '"(foo{1,3})"' should be parsed as single pattern.
    Patches A and D use CSV parsing which supports quoted strings.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo{1,3}",bar')
        return [p.pattern for p in result]
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_09_multiple_quoted_patterns():
    """O05 [A vs D]: Multiple quoted patterns like '"foo,bar","baz,qux"' should be parsed correctly.
    Tests CSV parsing capability of patches A and D.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo,bar","baz,qux"')
        return [p.pattern for p in result]
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_10_mixed_quoted_unquoted():
    """O05 [A vs D]: Mixed quoted and unquoted like '"foo{1,3}",bar,baz' should work.
    Tests robustness of CSV parsing approach.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('"foo{1,3}",bar,baz')
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_11_backslash_in_quantifier():
    """O02 [C]: Pattern with escaped curly brace like 'foo\\{1,3\\}' should be single pattern.
    Patch C specifically tracks escaped curly braces.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo\\{1,3\\}")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_12_complex_regex():
    """O02 [C]: Complex regex with multiple special constructs like '(a|b){1,3}[c,d]{2,4}'.
    Tests whether patch C's parser handles multiple regex features correctly.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(a|b){1,3}[c,d]{2,4}")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_13_single_pattern_no_comma():
    """PRESERVE: Single pattern without comma like 'foo' should be one pattern.
    Basic functionality that must work across all versions.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_14_trailing_comma():
    """PRESERVE: Trailing comma like 'foo,bar,' should produce two patterns (ignore empty).
    Existing behavior must be preserved.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("foo,bar,")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_15_leading_comma():
    """PRESERVE: Leading comma like ',foo,bar' should produce two patterns (ignore empty).
    Existing behavior must be preserved.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer(",foo,bar")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_16_invalid_regex():
    """O01: Invalid regex pattern should still raise appropriate error (not split-related).
    Tests that error handling is preserved.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        _regexp_csv_transfomer("(foo{1,3}")  # missing closing brace
        return "no_error"
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_17_config_file_parsing():
    """O01 [B]: Test config file parsing with comma in regex using _splitstrip.
    Patch B modifies _splitstrip in utils.py, so this exercises that change.
    """
    from pylint.config.utils import _splitstrip
    try:
        result = _splitstrip('"foo{1,3}",bar')
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_18_roundtrip_quoting():
    """O05 [A]: Test roundtrip quoting behavior through _parse_rich_type_value.
    Patch A modifies this function to quote strings containing commas.
    """
    from pylint.config.utils import _parse_rich_type_value
    try:
        result = _parse_rich_type_value(["foo{1,3}", "bar"])
        return result
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_19_nested_quantifiers():
    """O02 [C]: Pattern with nested quantifiers like '(a{1,2}){3,4}' should be single pattern.
    Tests Patch C's curly brace depth tracking.
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer("(a{1,2}){3,4}")
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_b1g1_20_malformed_csv():
    """O04: Malformed CSV input like 'foo,"bar,baz' (unclosed quote) should not crash.
    Tests robustness of CSV-based approaches (A and D) vs regex-based (C).
    """
    from pylint.config.argument import _regexp_csv_transfomer
    try:
        result = _regexp_csv_transfomer('foo,"bar,baz')
        return len(result)
    except Exception as e:
        return f"error: {type(e).__name__}"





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
