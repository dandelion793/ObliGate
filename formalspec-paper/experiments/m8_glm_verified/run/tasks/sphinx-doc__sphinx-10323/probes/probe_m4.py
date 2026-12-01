"""Behaviour probes for the literalinclude prepend/append whitespace change."""

import inspect
import logging
import os
import tempfile


class _FakeConfig:
    """Minimal config stand-in for LiteralIncludeReader."""
    source_encoding = 'utf-8'


def _create_tempfile(content):
    """Create a temporary file with the given content and return its path."""
    fd, path = tempfile.mkstemp(suffix='.txt')
    with os.fdopen(fd, 'w', encoding='utf-8') as f:
        f.write(content)
    return path


def _capture_warnings():
    """Set up warning capture for the sphinx.directives.code logger."""
    warnings = []

    class ListHandler(logging.Handler):
        def emit(self, record):
            warnings.append(record.getMessage())

    handler = ListHandler()
    code_logger = logging.getLogger('sphinx.directives.code')
    code_logger.addHandler(handler)
    code_logger.setLevel(logging.WARNING)
    return warnings, handler, code_logger


def probe_01_dedent_prepend_order():
    """O01: dedent_filter applied before prepend_filter - dedent should not affect prepended content."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "        <groupId>test</groupId>\n        <version>1.0</version>\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'dedent': 4, 'prepend': '      </plugin>'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_02_dedent_append_order():
    """O01: dedent_filter applied before append_filter - dedent should not affect appended content."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "        <groupId>test</groupId>\n        <version>1.0</version>\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'dedent': 4, 'append': '      </plugin>'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_03_prepend_filter_ws():
    """O02: prepend_filter should preserve leading whitespace in the prepend value."""
    from sphinx.directives.code import LiteralIncludeReader

    options = {'prepend': '      </plugin>'}
    reader = LiteralIncludeReader('/nonexistent', options, _FakeConfig())

    lines = ['<groupId>test</groupId>\n']
    result = reader.prepend_filter(lines)
    return result


def probe_04_append_filter_ws():
    """O03: append_filter should preserve leading whitespace in the append value."""
    from sphinx.directives.code import LiteralIncludeReader

    options = {'append': '      </plugin>'}
    reader = LiteralIncludeReader('/nonexistent', options, _FakeConfig())

    lines = ['<groupId>test</groupId>\n']
    result = reader.append_filter(lines)
    return result


def probe_05_prepend_dedent_warning():
    """O04: No warning should be emitted when prepend has less whitespace than dedent."""
    from sphinx.directives.code import LiteralIncludeReader

    warnings, handler, code_logger = _capture_warnings()

    try:
        content = "        <groupId>test</groupId>\n"
        tmpfile = _create_tempfile(content)

        try:
            options = {'dedent': 4, 'prepend': '  hello'}
            reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
            result, nlines = reader.read()
            return {'result': result, 'warnings': warnings}
        finally:
            os.unlink(tmpfile)
    finally:
        code_logger.removeHandler(handler)


def probe_06_append_dedent_warning():
    """O04: No warning should be emitted when append has less whitespace than dedent."""
    from sphinx.directives.code import LiteralIncludeReader

    warnings, handler, code_logger = _capture_warnings()

    try:
        content = "        <groupId>test</groupId>\n"
        tmpfile = _create_tempfile(content)

        try:
            options = {'dedent': 4, 'append': '  hello'}
            reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
            result, nlines = reader.read()
            return {'result': result, 'warnings': warnings}
        finally:
            os.unlink(tmpfile)
    finally:
        code_logger.removeHandler(handler)


def probe_07_prepend_no_ws():
    """PRESERVE: prepend without leading whitespace should work correctly."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "hello\nworld\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'prepend': '// start'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_08_append_no_ws():
    """PRESERVE: append without leading whitespace should work correctly."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "hello\nworld\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'append': '// end'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_09_dedent_file_only():
    """PRESERVE: dedent without prepend/append should correctly dedent file content."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "    hello\n      world\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'dedent': 2}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_10_dedent_lines_int():
    """PRESERVE: dedent_lines with int dedent strips the specified number of characters."""
    from sphinx.directives.code import dedent_lines

    lines = ['    hello\n', '      world\n']
    result = dedent_lines(lines, 2)
    return result


def probe_11_filter_order():
    """O07: Filter processing order in LiteralIncludeReader.read()."""
    from sphinx.directives.code import LiteralIncludeReader

    source = inspect.getsource(LiteralIncludeReader.read)

    filters_start = source.find('filters = [')
    if filters_start < 0:
        return 'filters list not found'

    filters_end = source.find(']', filters_start)
    filters_text = source[filters_start:filters_end + 1]

    filter_names = ['pyobject_filter', 'start_filter', 'end_filter',
                    'lines_filter', 'dedent_filter', 'prepend_filter', 'append_filter']

    found = []
    for name in filter_names:
        idx = filters_text.find(name)
        if idx >= 0:
            found.append((name, idx))

    found.sort(key=lambda x: x[1])
    return [name for name, _ in found]


def probe_12_prepend_option_spec():
    """O08: option_spec for prepend should use a validator that preserves leading whitespace."""
    from sphinx.directives.code import LiteralInclude

    validator = LiteralInclude.option_spec.get('prepend')
    name = getattr(validator, '__name__', None) or getattr(validator, '__qualname__', None)
    if name is None:
        return str(validator)
    return name


def probe_13_append_option_spec():
    """O08: option_spec for append should use a validator that preserves leading whitespace."""
    from sphinx.directives.code import LiteralInclude

    validator = LiteralInclude.option_spec.get('append')
    name = getattr(validator, '__name__', None) or getattr(validator, '__qualname__', None)
    if name is None:
        return str(validator)
    return name


def probe_14_prepend_validator_ws():
    """O08: prepend validator should preserve leading whitespace in the option value."""
    from sphinx.directives.code import LiteralInclude

    validator = LiteralInclude.option_spec.get('prepend')
    result = validator('      </plugin>')
    return result


def probe_15_append_validator_ws():
    """O08: append validator should preserve leading whitespace in the option value."""
    from sphinx.directives.code import LiteralInclude

    validator = LiteralInclude.option_spec.get('append')
    result = validator('      </plugin>')
    return result


def probe_16_start_filter():
    """PRESERVE: start_filter with start-at should include the matching line."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "line1\nline2\nline3\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'start-at': 'line2'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


def probe_17_prepend_no_ws_dedent_warning():
    """O04: Warning behaviour when prepend has zero whitespace and dedent is specified."""
    from sphinx.directives.code import LiteralIncludeReader

    warnings, handler, code_logger = _capture_warnings()

    try:
        content = "        <groupId>test</groupId>\n"
        tmpfile = _create_tempfile(content)

        try:
            options = {'dedent': 4, 'prepend': 'hello'}
            reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
            result, nlines = reader.read()
            return {'result': result, 'warnings': warnings}
        finally:
            os.unlink(tmpfile)
    finally:
        code_logger.removeHandler(handler)


def probe_18_prepend_append_dedent_combined():
    """O01: Combined prepend + append + dedent shows filter order effect on both."""
    from sphinx.directives.code import LiteralIncludeReader

    content = "        <groupId>test</groupId>\n        <version>1.0</version>\n"
    tmpfile = _create_tempfile(content)

    try:
        options = {'dedent': 4, 'prepend': '      <plugin>', 'append': '      </plugin>'}
        reader = LiteralIncludeReader(tmpfile, options, _FakeConfig())
        result, nlines = reader.read()
        return result
    finally:
        os.unlink(tmpfile)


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
