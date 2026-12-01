import tempfile
import os
from io import StringIO
from unittest.mock import patch, MagicMock

def probe_01_prepend_whitespace_preserved():
    """PRESERVE: prepend string with leading whitespace is inserted as-is without trimming"""
    from sphinx.directives.code import LiteralIncludeReader
    
    # Simulate reading a file with indented content
    lines = [
        '        <groupId>com.github.ekryd.sortpom</groupId>\n',
        '        <artifactId>sortpom-maven-plugin</artifactId>\n',
        '        <version>2.15.0</version>\n'
    ]
    
    # Mock config and options
    config = MagicMock()
    options = {'prepend': '      <plugin>'}
    
    reader = LiteralIncludeReader('dummy.xml', options, config)
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    # Check that prepend is inserted with original whitespace
    return result_lines[0] if result_lines else None

def probe_02_dedent_applies_to_prepend():
    """O03: dedent option should NOT affect prepend/append content (current behavior is buggy)"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    
    # Simulate lines with varying indentation
    lines = [
        '        <groupId>com.github.ekryd.sortpom</groupId>\n',
        '        <artifactId>sortpom-maven-plugin</artifactId>\n',
        '        <version>2.15.0</version>\n'
    ]
    
    # Add prepend first
    options = {'prepend': '      <plugin>', 'dedent': 6}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Apply prepend filter
    lines_with_prepend = reader.prepend_filter(lines, location=('test.rst', 1))
    
    # Then apply dedent filter - this is where the bug occurs
    # We want to observe whether dedent affects the prepend line
    dedented_lines = dedent_lines(lines_with_prepend, 6, location=('test.rst', 1))
    
    return dedented_lines[0] if dedented_lines else None

def probe_03_prepend_no_trailing_newline():
    """O03: prepend string without trailing newline should get one added automatically"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': 'header'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_04_prepend_with_trailing_newline():
    """O03: prepend string with trailing newline should not get extra newline"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': 'header\n'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_05_append_whitespace_preserved():
    """PRESERVE: append string with leading whitespace is inserted as-is without trimming"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'append': '      </plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.append_filter(lines, location=('test.rst', 1))
    
    return result_lines[-1] if result_lines else None

def probe_06_empty_prepend():
    """O03: empty prepend string should result in empty line insertion"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': ''}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_07_prepend_none():
    """O03: None prepend should not insert anything"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': None}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return len(result_lines)

def probe_08_dedent_only_on_content():
    """O03: dedent should only be applied to the literal include content, not prepend/append"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    
    # Content that needs dedent
    lines = [
        '        <plugin>\n',
        '          <groupId>com.github.ekryd.sortpom</groupId>\n',
        '        </plugin>\n'
    ]
    
    # Prepend that should NOT be dedented
    options = {'prepend': '      <plugin>', 'dedent': 6}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Apply prepend first
    lines_with_prepend = reader.prepend_filter(lines, location=('test.rst', 1))
    
    # Then apply dedent - we want to see if prepend line gets dedented
    dedented_lines = dedent_lines(lines_with_prepend, 6, location=('test.rst', 1))
    
    # Return both the prepend line and first content line after dedent
    return {
        'prepend_line': dedented_lines[0] if dedented_lines else None,
        'content_line': dedented_lines[1] if len(dedented_lines) > 1 else None
    }

def probe_09_prepend_multiline():
    """O03: multiline prepend should preserve all whitespace and newlines"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '  line1\n    line2'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[:2] if len(result_lines) >= 2 else result_lines

def probe_10_prepend_tabs():
    """O03: prepend with tab characters should preserve them"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '\t\t<plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_11_dedent_warning_on_prepend():
    """O03: dedent warning should NOT be triggered by prepend content"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    from sphinx.locale import __
    import logging
    
    # Capture warnings
    with patch('sphinx.directives.code.logger') as mock_logger:
        lines = ['  content']
        options = {'prepend': '    header', 'dedent': 2}
        config = MagicMock()
        reader = LiteralIncludeReader('dummy.txt', options, config)
        
        # Apply prepend
        lines_with_prepend = reader.prepend_filter(lines, location=('test.rst', 1))
        
        # Apply dedent - this should warn about the content line but NOT the prepend line
        dedent_lines(lines_with_prepend, 2, location=('test.rst', 1))
        
        # Check if warning was called
        warning_calls = [call for call in mock_logger.warning.call_args_list 
                        if 'non-whitespace stripped by dedent' in str(call)]
        
        return len(warning_calls)

def probe_12_prepend_dedent_interaction():
    """O03: When dedent is used with prepend, the prepend line should remain at original indentation level"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    
    # Simulate the exact scenario from the bug report
    lines = [
        '        <groupId>com.github.ekryd.sortpom</groupId>\n',
        '        <artifactId>sortpom-maven-plugin</artifactId>\n',
        '        <version>2.15.0</version>\n',
        '        <configuration>\n',
        '          <verifyFailOn>strict</verifyFailOn>\n',
        '        </configuration>\n',
        '      </plugin>\n'
    ]
    
    options = {'prepend': '      <plugin>', 'dedent': 6}
    config = MagicMock()
    reader = LiteralIncludeReader('pom.xml', options, config)
    
    # Apply filters in order: prepend then dedent
    lines_with_prepend = reader.prepend_filter(lines, location=('index.rst', 1))
    dedented_lines = dedent_lines(lines_with_prepend, 6, location=('index.rst', 1))
    
    # Return the first two lines to see the indentation relationship
    return [line.rstrip('\n') for line in dedented_lines[:2]] if dedented_lines else []

def probe_13_prepend_empty_string_edge():
    """O03: prepend with empty string should not cause IndexError or other errors"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = []
    options = {'prepend': ''}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines

def probe_14_prepend_whitespace_only():
    """O03: prepend with only whitespace should be preserved exactly"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '     '}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_15_dedent_zero():
    """O03: dedent=0 should not modify any lines including prepend"""
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    
    lines = ['  content']
    options = {'prepend': '    header', 'dedent': 0}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.txt', options, config)
    
    lines_with_prepend = reader.prepend_filter(lines, location=('test.rst', 1))
    dedented_lines = dedent_lines(lines_with_prepend, 0, location=('test.rst', 1))
    
    return dedented_lines[0] if dedented_lines else None

def probe_16_prepend_unicode_whitespace():
    """O03: prepend with unicode whitespace (non-breaking space) should be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    # Unicode non-breaking space U+00A0
    options = {'prepend': '\u00A0\u00A0<plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_17_prepend_carriage_return():
    """O03: prepend with carriage return should be handled correctly"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '\r    <plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_18_prepend_mixed_line_endings():
    """O03: prepend with mixed line endings should preserve them"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '  <plugin>\r\n    <groupId>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_19_prepend_special_chars():
    """O03: prepend with special XML characters should be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': '  <!-- comment -->'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return result_lines[0] if result_lines else None

def probe_20_prepend_long_indent():
    """O03: prepend with very long indentation should be preserved"""
    from sphinx.directives.code import LiteralIncludeReader
    
    lines = ['content']
    options = {'prepend': ' ' * 50 + '<plugin>'}
    config = MagicMock()
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    result_lines = reader.prepend_filter(lines, location=('test.rst', 1))
    
    return len(result_lines[0]) if result_lines else None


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
