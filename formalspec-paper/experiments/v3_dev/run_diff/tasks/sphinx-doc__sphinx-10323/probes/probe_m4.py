def probe_01_prepend_leading_spaces():
    """O01: prepend_filter preserves leading whitespace in prepend value when adding to beginning.
    Tests that literalinclude with :prepend: '    <plugin>' includes the spaces verbatim.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    # Simulate a minimal config
    config = Config({}, {}, {})
    
    # Create reader with prepend containing leading spaces
    options = {'prepend': '    <plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Mock read_file to return content without leading spaces in first line
    original_read_file = reader.read_file
    def mock_read_file(filename, location=None):
        return ['<groupId>com.github.ekryd.sortpom</groupId>\n', 
                '<artifactId>sortpom-maven-plugin</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    # Run read() and capture result
    content, _ = reader.read()
    
    # Observe the first line - should start with '    <plugin>'
    lines = content.split('\n')
    if len(lines) > 0:
        return lines[0].startswith('    <plugin>')
    return False


def probe_02_append_leading_spaces():
    """O02: append_filter preserves leading whitespace in append value when adding to end.
    Tests that literalinclude with :append: '    </plugin>' includes the spaces verbatim.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'append': '    </plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['<groupId>com.github.ekryd.sortpom</groupId>\n', 
                '<artifactId>sortpom-maven-plugin</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    lines = content.split('\n')
    if len(lines) > 1:
        return lines[-1].startswith('    </plugin>')
    return False


def probe_03_dedent_only_original_content():
    """O03: dedent_filter applies only to original included content, not prepend/append content.
    O03 [A vs C]: This probe distinguishes patches that move dedent_filter before prepend/append
    from those that don't - by checking whether dedent affects prepend content.
    """
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    # Test case: dedent=4, prepend has 4 leading spaces, original content has 4 leading spaces
    options = {'dedent': 4, 'prepend': '    <plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        # Original content with 4 leading spaces
        return ['    <groupId>com.github.ekryd.sortpom</groupId>\n', 
                '    <artifactId>sortpom-maven-plugin</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    # Capture the state after each filter by monkey-patching
    filter_results = []
    
    # Store original filters
    original_dedent = reader.dedent_filter
    original_prepend = reader.prepend_filter
    
    def capturing_dedent_filter(lines, location=None):
        result = original_dedent(lines, location)
        filter_results.append(('dedent', [line.rstrip('\n') for line in result]))
        return result
    
    def capturing_prepend_filter(lines, location=None):
        result = original_prepend(lines, location)
        filter_results.append(('prepend', [line.rstrip('\n') for line in result]))
        return result
    
    reader.dedent_filter = capturing_dedent_filter
    reader.prepend_filter = capturing_prepend_filter
    
    reader.read()
    
    # Check if dedent was applied to original content only (before prepend)
    # In correct behavior: dedent sees ['    <g...', '    <a...'] -> ['<g...', '<a...']
    # Then prepend adds '    <plugin>' at start
    # So final first line should be '    <plugin>' (not dedented) and second line '<g...'
    for i, (filter_name, lines) in enumerate(filter_results):
        if filter_name == 'dedent' and len(lines) > 0:
            # First line after dedent should NOT have leading spaces if dedent worked on original
            if lines[0].startswith('    '):
                return 'dedent_applied_to_prepend'
            else:
                return 'dedent_only_on_original'
    
    return 'no_dedent_called'


def probe_04_filter_order_dedent_before_prepend():
    """O04: dedent_filter is applied before prepend_filter and append_filter.
    O04 [A vs C]: This probe detects whether dedent runs before prepend by checking
    the order of operations in the filter chain.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': 2, 'prepend': '  <plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    # Capture the actual filter order by monkey-patching all relevant filters
    call_order = []
    
    original_dedent = reader.dedent_filter
    original_prepend = reader.prepend_filter
    original_append = reader.append_filter
    
    def tracked_dedent(lines, location=None):
        call_order.append('dedent')
        return original_dedent(lines, location)
    
    def tracked_prepend(lines, location=None):
        call_order.append('prepend')
        return original_prepend(lines, location)
    
    def tracked_append(lines, location=None):
        call_order.append('append')
        return original_append(lines, location)
    
    reader.dedent_filter = tracked_dedent
    reader.prepend_filter = tracked_prepend
    reader.append_filter = tracked_append
    
    # Mock file reading
    def mock_read_file(filename, location=None):
        return ['  <groupId>test</groupId>\n']
    
    reader.read_file = mock_read_file
    
    reader.read()
    
    # Check if dedent comes before prepend in the call order
    if 'dedent' in call_order and 'prepend' in call_order:
        dedent_idx = call_order.index('dedent')
        prepend_idx = call_order.index('prepend')
        return dedent_idx < prepend_idx
    return False


def probe_05_no_prepend_append_preserves_dedent():
    """PRESERVE: Existing behavior for literalinclude without prepend/append must be preserved.
    Tests that dedent works as before when no prepend/append is used.
    """
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': 2}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['  line1\n', '  line2\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be dedented to 'line1\nline2\n'
    return content == 'line1\nline2\n'


def probe_06_dedent_only_option_preserves_behavior():
    """PRESERVE: Existing behavior for literalinclude with only dedent option must be preserved.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': 4}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['    indented1\n', '    indented2\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be dedented to 'indented1\nindented2\n'
    return content == 'indented1\nindented2\n'


def probe_07_prepend_append_no_dedent_preserves_behavior():
    """PRESERVE: Existing behavior for literalinclude with prepend/append but no dedent must be preserved.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'prepend': 'PREPEND', 'append': 'APPEND'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['content1\n', 'content2\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be 'PREPEND\ncontent1\ncontent2\nAPPEND\n'
    expected = 'PREPEND\ncontent1\ncontent2\nAPPEND\n'
    return content == expected


def probe_08_prepend_with_dedent_and_spaces():
    """O01/O03/O04: Combined test - prepend with leading spaces + dedent should preserve prepend spaces.
    O01/O03/O04 [A vs C]: Patches that move dedent before prepend will preserve prepend spaces;
    patches that don't will dedent the entire content including prepend.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    # Prepend with 4 spaces, dedent=2, original content has 2 spaces
    options = {'dedent': 2, 'prepend': '    <plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        # Original content with 2 leading spaces
        return ['  <groupId>test</groupId>\n', '  <artifactId>test</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    lines = content.split('\n')
    
    # Correct behavior: first line should be '    <plugin>' (4 spaces preserved), 
    # second line should be '<groupId>test</groupId>' (2 spaces removed from original)
    if len(lines) >= 2:
        first_line_ok = lines[0] == '    <plugin>'
        second_line_ok = lines[1] == '<groupId>test</groupId>'
        return first_line_ok and second_line_ok
    return False


def probe_09_append_with_dedent_and_spaces():
    """O02/O03/O04: Combined test - append with leading spaces + dedent should preserve append spaces.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': 2, 'append': '    </plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['  <groupId>test</groupId>\n', '  <artifactId>test</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    lines = content.split('\n')
    
    # Correct behavior: last non-empty line should be '    </plugin>' (4 spaces preserved),
    # penultimate line should be '<artifactId>test</artifactId>' (2 spaces removed)
    if len(lines) >= 3 and lines[-2] and lines[-1]:
        last_line_ok = lines[-1] == '    </plugin>'
        second_last_ok = lines[-2] == '<artifactId>test</artifactId>'
        return last_line_ok and second_last_ok
    return False


def probe_10_prepend_empty_string():
    """O01: prepend_filter handles empty string correctly (edge case).
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'prepend': ''}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['content\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be 'content\n' (no extra newline from empty prepend)
    return content == 'content\n'


def probe_11_append_empty_string():
    """O02: append_filter handles empty string correctly (edge case).
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'append': ''}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['content\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be 'content\n' (no extra newline from empty append)
    return content == 'content\n'


def probe_12_dedent_none_handling():
    """O03: dedent_filter handles None dedent correctly (edge case).
    """
    from sphinx.directives.code import LiteralIncludeReader, dedent_lines
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': None}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['  line1\n', '  line2\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # With dedent=None, textwrap.dedent should be used, which removes common leading whitespace
    # So '  line1\n  line2\n' becomes 'line1\nline2\n'
    return content == 'line1\nline2\n'


def probe_13_prepend_multiline():
    """O01: prepend_filter preserves leading whitespace in multiline prepend.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'prepend': '    <plugin>\n      <groupId>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['<artifactId>test</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    lines = content.split('\n')
    
    # First two lines should preserve their leading spaces
    if len(lines) >= 3:
        return (lines[0] == '    <plugin>' and 
                lines[1] == '      <groupId>')
    return False


def probe_14_append_multiline():
    """O02: append_filter preserves leading whitespace in multiline append.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'append': '      </groupId>\n    </plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['<artifactId>test</artifactId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    lines = content.split('\n')
    
    # Last two lines should preserve their leading spaces
    if len(lines) >= 3:
        return (lines[-2] == '      </groupId>' and 
                lines[-1] == '    </plugin>')
    return False


def probe_15_dedent_warning_suppression():
    """O03: dedent_filter should not warn about whitespace in prepend/append content.
    This tests that warnings are only generated for original content.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    import logging
    
    # Capture warnings
    captured_warnings = []
    
    class WarningHandler(logging.Handler):
        def emit(self, record):
            captured_warnings.append(record.getMessage())
    
    logger = logging.getLogger('sphinx')
    handler = WarningHandler()
    logger.addHandler(handler)
    
    try:
        config = Config({}, {}, {})
        
        # dedent=2 but prepend has leading spaces that would be stripped if dedent applied to it
        options = {'dedent': 2, 'prepend': '  <plugin>'}
        reader = LiteralIncludeReader('dummy.xml', options, config)
        
        def mock_read_file(filename, location=None):
            # Original content has no leading spaces, so dedent=2 would warn
            return ['line1\n', 'line2\n']
        
        reader.read_file = mock_read_file
        
        reader.read()
        
        # Check if warning was generated (it should be for original content with dedent=2)
        # But we're looking for whether prepend content causes additional warnings
        return len(captured_warnings) == 1  # Only one warning for original content
    finally:
        logger.removeHandler(handler)


def probe_16_prepend_none():
    """O01: prepend_filter handles None prepend correctly.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'prepend': None}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['content\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    return content == 'content\n'


def probe_17_append_none():
    """O02: append_filter handles None append correctly.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'append': None}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['content\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    return content == 'content\n'


def probe_18_dedent_zero():
    """PRESERVE: dedent=0 should work as before (no dedent).
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'dedent': 0}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['  line1\n', '  line2\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # dedent=0 should not remove any spaces
    return content == '  line1\n  line2\n'


def probe_19_prepend_with_newline():
    """O01: prepend_filter handles prepend ending with newline correctly.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'prepend': '    <plugin>\n'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['<groupId>test</groupId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be '    <plugin>\n<groupId>test</groupId>\n'
    return content == '    <plugin>\n<groupId>test</groupId>\n'


def probe_20_append_with_newline():
    """O02: append_filter handles append starting with newline correctly.
    """
    from sphinx.directives.code import LiteralIncludeReader
    from sphinx.config import Config
    
    config = Config({}, {}, {})
    
    options = {'append': '\n    </plugin>'}
    reader = LiteralIncludeReader('dummy.xml', options, config)
    
    def mock_read_file(filename, location=None):
        return ['<groupId>test</groupId>\n']
    
    reader.read_file = mock_read_file
    
    content, _ = reader.read()
    
    # Should be '<groupId>test</groupId>\n\n    </plugin>\n'
    return content == '<groupId>test</groupId>\n\n    </plugin>\n'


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
