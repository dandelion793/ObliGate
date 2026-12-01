import textwrap
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_prepend_whitespace_preserved():
    """O01: prepend_filter should preserve leading whitespace in the prepend option value"""
    from sphinx.directives.code import LiteralIncludeReader
    
    # Mock options with leading whitespace in prepend
    options = {'prepend': '      <plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Simulate lines from included file (without leading whitespace in first line)
    lines = [
        '<groupId>com.github.ekryd.sortpom</groupId>\n',
        '<artifactId>sortpom-maven-plugin</artifactId>\n',
        '<version>2.15.0</version>\n'
    ]
    
    # Apply prepend_filter only
    result_lines = reader.prepend_filter(lines)
    
    # Return the first line to observe leading whitespace preservation
    return result_lines[0].rstrip('\n') if result_lines else None

def probe_02_append_whitespace_preserved():
    """O02: append_filter should preserve leading whitespace in the append option value"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'append': '      </plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = [
        '<groupId>com.github.ekryd.sortpom</groupId>\n',
        '<artifactId>sortpom-maven-plugin</artifactId>\n'
    ]
    
    result_lines = reader.append_filter(lines)
    
    # Return last line to observe leading whitespace preservation
    return result_lines[-1].rstrip('\n') if result_lines else None

def probe_03_dedent_only_on_original_content():
    """O03: dedent_filter should only apply dedent to original included content, not prepend/append content"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    
    # Test dedent_lines function directly with mixed content
    # Original content has indentation, prepend has different indentation
    lines = [
        '      <plugin>\n',
        '        <groupId>com.github.ekryd.sortpom</groupId>\n',
        '        <artifactId>sortpom-maven-plugin</artifactId>\n'
    ]
    
    # Apply dedent with 6 spaces - should only affect original lines, not prepend
    dedented = dedent_lines(lines, 6, location=('test', 1))
    
    # Return first line after dedent to verify it's stripped correctly
    return dedented[0].rstrip('\n') if dedented else None

def probe_04_filter_order_dedent_before_prepend():
    """O04: filter order should be dedent before prepend and append"""
    from sphinx.directives.code import LiteralIncludeReader
    
    # Create reader with both dedent and prepend
    options = {'dedent': 6, 'prepend': '    <plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Simulate lines that need dedenting
    lines = [
        '      <groupId>com.github.ekryd.sortpom</groupId>\n',
        '      <artifactId>sortpom-maven-plugin</artifactId>\n'
    ]
    
    # Manually apply filters in expected order: dedent then prepend
    dedented = reader.dedent_filter(lines)
    result = reader.prepend_filter(dedented)
    
    # Return first line to verify dedent happened before prepend
    return result[0].rstrip('\n') if result else None

def probe_05_no_prepend_append_preserves_dedent():
    """PRESERVE: Existing behavior for literalinclude without prepend/append must be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'dedent': 2}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = [
        '  line1\n',
        '  line2\n',
        '  line3\n'
    ]
    
    result = reader.dedent_filter(lines)
    
    # Return first line to verify dedent works as before
    return result[0].rstrip('\n') if result else None

def probe_06_dedent_only_option_works():
    """PRESERVE: Existing behavior for literalinclude with only dedent option must be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'dedent': 4}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = [
        '    indented line1\n',
        '    indented line2\n'
    ]
    
    result = reader.dedent_filter(lines)
    
    # Return first line to verify dedent-only behavior
    return result[0].rstrip('\n') if result else None

def probe_07_prepend_append_no_dedent():
    """PRESERVE: Existing behavior for literalinclude with prepend/append but no dedent must be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': 'PREFIX', 'append': 'SUFFIX'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    
    # Apply prepend then append
    result = reader.prepend_filter(lines)
    result = reader.append_filter(result)
    
    # Return full result to verify no dedent occurred
    return [line.rstrip('\n') for line in result]

def probe_08_prepend_empty_string():
    """O01: prepend_filter with empty string should preserve it (edge case)"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': ''}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # Should have empty string + newline as first line
    return result[0].rstrip('\n') if result else None

def probe_09_append_empty_string():
    """O02: append_filter with empty string should preserve it (edge case)"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'append': ''}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.append_filter(lines)
    
    # Should have empty string + newline as last line
    return result[-1].rstrip('\n') if result else None

def probe_10_prepend_with_newline():
    """O01: prepend_filter with trailing newline should preserve formatting"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': '  prefix\n'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # First line should be exactly '  prefix' (no extra newline added)
    return result[0].rstrip('\n') if result else None

def probe_11_dedent_warning_on_mismatch():
    """O03: dedent_filter should warn when non-whitespace is stripped (but we just observe behavior)"""
    from sphinx.directives.code import dedent_lines
    
    # This should trigger the warning condition
    lines = ['  a\n', ' b\n']  # mixed indentation
    try:
        result = dedent_lines(lines, 2, location=('test', 1))
        return len(result)
    except Exception as e:
        return str(type(e).__name__)

def probe_12_prepend_multiline():
    """O01: prepend_filter with multiline string should preserve all whitespace"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': '  line1\n  line2'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # Return first two lines to verify multiline prepend
    return [line.rstrip('\n') for line in result[:2]] if len(result) >= 2 else [result[0].rstrip('\n')] if result else []

def probe_13_append_multiline():
    """O02: append_filter with multiline string should preserve all whitespace"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'append': '  lineA\n  lineB'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.append_filter(lines)
    
    # Return last two lines to verify multiline append
    return [line.rstrip('\n') for line in result[-2:]] if len(result) >= 2 else [result[-1].rstrip('\n')] if result else []

def probe_14_dedent_zero():
    """PRESERVE: dedent=0 should work (no dedent)"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'dedent': 0}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['  content\n']
    result = reader.dedent_filter(lines)
    
    # Should be unchanged
    return result[0].rstrip('\n') if result else None

def probe_15_prepend_none():
    """O01: prepend_filter with None should handle gracefully"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # Should be unchanged
    return result[0].rstrip('\n') if result else None

def probe_16_append_none():
    """O02: append_filter with None should handle gracefully"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.append_filter(lines)
    
    # Should be unchanged
    return result[0].rstrip('\n') if result else None

def probe_17_dedent_none():
    """PRESERVE: dedent=None should use textwrap.dedent"""
    from sphinx.directives.code import dedent_lines
    
    lines = ['  line1\n', '  line2\n']
    result = dedent_lines(lines, None, location=('test', 1))
    
    # Should be dedented to minimal common indentation
    return result[0].rstrip('\n') if result else None

def probe_18_prepend_tabs():
    """O01: prepend_filter should preserve tabs in prepend value"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': '\t\t<plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # Return first line with repr to see tabs
    return repr(result[0].rstrip('\n')) if result else None

def probe_19_mixed_whitespace_prepend():
    """O01: prepend_filter with mixed spaces and tabs should preserve exactly"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {'prepend': ' \t <plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['content\n']
    result = reader.prepend_filter(lines)
    
    # Return first line with repr to see exact whitespace
    return repr(result[0].rstrip('\n')) if result else None

def probe_20_no_options_unchanged():
    """PRESERVE: literalinclude with no options should pass through unchanged"""
    from sphinx.directives.code import LiteralIncludeReader
    
    options = {}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    lines = ['line1\n', 'line2\n']
    # No filters applied, so read_file would be used, but we test the identity
    # Since we can't call read() without file, we simulate the base case
    return lines[0].rstrip('\n') if lines else None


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
