import sys
import warnings
from io import StringIO

def probe_01_bytes_param_setup_show():
    """PRESERVE: setup-show with bytes parameter should not crash without -bb"""
    # Simulate the scenario without BytesWarning as error
    # We'll capture what would be written to terminal writer
    from _pytest.setuponly import _show_fixture_action
    from _pytest.fixtures import FixtureDef
    from unittest.mock import Mock
    
    # Create minimal fixturedef with bytes param
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output by replacing tw.write with StringIO
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    # This should not raise BytesWarning when -bb is not active
    # But we need to observe the behavior in normal mode
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_02_bytes_param_setup_show_with_bb():
    """O03: setup-show with bytes parameter should not trigger BytesWarning when using -bb"""
    # Test the exact scenario from the bug report
    # We need to simulate -bb mode where str() on bytes raises BytesWarning
    from _pytest.setuponly import _show_fixture_action
    from _pytest.fixtures import FixtureDef
    from unittest.mock import Mock
    
    # Create fixturedef with bytes param
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    # Temporarily enable bytes warning as error
    original_warn = warnings.warn
    warnings.warn = lambda msg, category=None, *args, **kwargs: (
        None if category != BytesWarning else exec('raise BytesWarning(msg)')
    )
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        warnings.warn = original_warn
        return output_buffer.getvalue()
    except BytesWarning as e:
        warnings.warn = original_warn
        return f"BYTESWARNING: {str(e)}"
    except Exception as e:
        warnings.warn = original_warn
        return f"OTHER_ERROR: {type(e).__name__}: {str(e)}"

def probe_03_saferepr_available():
    """PRESERVE: saferepr function should be available and importable"""
    try:
        from _pytest._io.saferepr import saferepr
        return type(saferepr).__name__
    except ImportError as e:
        return f"IMPORT_ERROR: {str(e)}"

def probe_04_saferepr_bytes():
    """O03: saferepr should handle bytes objects safely without BytesWarning"""
    try:
        from _pytest._io.saferepr import saferepr
        result = saferepr(b'Hello World')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_05_saferepr_none():
    """PRESERVE: saferepr should handle None safely"""
    try:
        from _pytest._io.saferepr import saferepr
        result = saferepr(None)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_06_saferepr_empty_bytes():
    """O03: saferepr should handle empty bytes safely"""
    try:
        from _pytest._io.saferepr import saferepr
        result = saferepr(b'')
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_07_saferepr_nested_bytes():
    """O03: saferepr should handle nested structures containing bytes"""
    try:
        from _pytest._io.saferepr import saferepr
        result = saferepr([b'hello', {'key': b'value'}, (1, b'two')])
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_08_setup_show_hook_calls():
    """PRESERVE: pytest_fixture_setup hook should be called for setup-show"""
    # Check that the hook exists and has expected signature
    from _pytest.setuponly import pytest_fixture_setup
    import inspect
    sig = inspect.signature(pytest_fixture_setup)
    return str(sig)

def probe_09_fixturedef_cached_param_attr():
    """PRESERVE: fixturedef should have cached_param attribute when set"""
    from _pytest.fixtures import FixtureDef
    from unittest.mock import Mock
    
    fixturedef = FixtureDef(
        Mock(), "", "test", Mock(), "function", [], False, False
    )
    fixturedef.cached_param = b'bytes'
    return hasattr(fixturedef, 'cached_param')

def probe_10_setup_show_with_string_param():
    """PRESERVE: setup-show with string parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = "Hello World"
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_11_setup_show_without_cached_param():
    """PRESERVE: setup-show should skip cached_param display when not present"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    # No cached_param attribute
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_12_setup_show_with_unicode_param():
    """PRESERVE: setup-show with unicode parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = "Héllo Wörld"
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_13_setup_show_with_int_param():
    """PRESERVE: setup-show with int parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = 42
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_14_setup_show_with_list_param():
    """PRESERVE: setup-show with list parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = [1, 2, 3]
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_15_setup_show_with_dict_param():
    """PRESERVE: setup-show with dict parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = {"key": "value"}
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_16_setup_show_with_none_param():
    """PRESERVE: setup-show with None parameter should work normally"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = None
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_17_setup_show_with_custom_object():
    """PRESERVE: setup-show with custom object should use repr safely"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    class CustomObj:
        def __repr__(self):
            return "CustomObj()"
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = CustomObj()
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_18_setup_show_with_exception_repr():
    """PRESERVE: setup-show with object that raises in repr should handle gracefully"""
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock
    
    class BadReprObj:
        def __repr__(self):
            raise ValueError("repr failed")
    
    fixturedef = Mock()
    fixturedef.scopenum = 0
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = BadReprObj()
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    output_buffer = StringIO()
    def mock_write(text):
        output_buffer.write(text)
    tw.write = mock_write
    tw.line = lambda: output_buffer.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        return output_buffer.getvalue()
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_19_setup_show_with_maxsize_saferepr():
    """O03: saferepr with maxsize should handle bytes safely"""
    try:
        from _pytest._io.saferepr import saferepr
        result = saferepr(b'Hello World', maxsize=50)
        return result
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"

def probe_20_setup_show_with_long_bytes():
    """O03: saferepr should handle long bytes without BytesWarning"""
    try:
        from _pytest._io.saferepr import saferepr
        long_bytes = b'x' * 1000
        result = saferepr(long_bytes)
        return len(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {str(e)}"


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
