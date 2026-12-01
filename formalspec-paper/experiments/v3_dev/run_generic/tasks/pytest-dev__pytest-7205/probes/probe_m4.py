import sys
import io
from unittest.mock import Mock, patch

def probe_01_bytes_param_setupshow():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting when writing the cached parameter value to the terminal writer, to avoid BytesWarning when fixture parameters are bytes."""
    # Simulate the setup where fixturedef has cached_param = b'Hello World'
    # and _show_fixture_action is called with msg="SETUP"
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with bytes cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_02_string_param_setupshow():
    """PRESERVE: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with string cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = "Hello World"
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_03_int_param_setupshow():
    """PRESERVE: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with int cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "count"
    fixturedef.cached_param = 42
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_04_bool_param_setupshow():
    """PRESERVE: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with bool cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "flag"
    fixturedef.cached_param = True
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_05_none_param_setupshow():
    """PRESERVE: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with None cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "optional"
    fixturedef.cached_param = None
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_06_list_param_setupshow():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with list cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "items"
    fixturedef.cached_param = [1, 2, 3]
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_07_dict_param_setupshow():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with dict cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "config"
    fixturedef.cached_param = {"key": "value", "num": 42}
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_08_nested_bytes_param_setupshow():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting when writing the cached parameter value to the terminal writer, to avoid BytesWarning when fixture parameters are bytes."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with nested bytes cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = [b'hello', b'world']
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_09_empty_bytes_param_setupshow():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting when writing the cached parameter value to the terminal writer, to avoid BytesWarning when fixture parameters are bytes."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with empty bytes cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b''
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_10_unicode_bytes_param_setupshow():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting when writing the cached parameter value to the terminal writer, to avoid BytesWarning when fixture parameters are bytes."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with unicode bytes cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'\xc3\xa9\xc3\xa0'  # utf-8 encoded éà
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_11_import_saferepr():
    """O03: src/_pytest/setuponly.py should import saferepr from _pytest._io.saferepr to enable safe representation of fixture parameters."""
    # Try to import saferepr in the context where setuponly would use it
    try:
        from _pytest._io.saferepr import saferepr
        return type(saferepr).__name__
    except ImportError:
        return "ImportError"

def probe_12_pytest_fixture_setup_hook():
    """O04: The pytest_fixture_setup hook in src/_pytest/setuponly.py should continue to work correctly with all existing fixture parameter types after the change."""
    # Test that the hook can be imported and is callable
    try:
        from _pytest.setuponly import pytest_fixture_setup
        return callable(pytest_fixture_setup)
    except ImportError:
        return "ImportError"

def probe_13_teardown_with_bytes_param():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting when writing the cached parameter value to the terminal writer, to avoid BytesWarning when fixture parameters are bytes."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with bytes cached_param for TEARDOWN
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function with TEARDOWN
    _show_fixture_action(fixturedef, "TEARDOWN")
    
    return captured_output.getvalue()

def probe_14_no_cached_param_setupshow():
    """PRESERVE: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef without cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_15_fixture_with_deps_setupshow():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with dependencies
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = "Hello World"
    fixturedef.argnames = ["request", "other_fixture"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_16_module_scope_fixture():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with module scope
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "module"
    fixturedef.argname = "config"
    fixturedef.cached_param = {"mode": "test"}
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_17_class_scope_fixture():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with class scope
    fixturedef = Mock()
    fixturedef.scopenum = 3
    fixturedef.scope = "class"
    fixturedef.argname = "session_data"
    fixturedef.cached_param = [1, 2, 3, 4]
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_18_tuple_param_setupshow():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with tuple cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "coords"
    fixturedef.cached_param = (10.5, 20.3)
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_19_set_param_setupshow():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with set cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "unique_items"
    fixturedef.cached_param = {1, 2, 3}
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()

def probe_20_complex_nested_param():
    """O02: _show_fixture_action should preserve existing behavior for all non-bytes parameter types (strings, numbers, booleans, etc.) when displaying fixture parameters."""
    from _pytest.setuponly import _show_fixture_action
    
    # Create mock fixturedef with complex nested cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "complex_data"
    fixturedef.cached_param = {"list": [1, b'bytes'], "dict": {"key": "value"}, "tuple": (True, False)}
    fixturedef.argnames = ["request"]
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    config.option.setupshow = True
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Capture output
    captured_output = io.StringIO()
    tw.write = lambda s: captured_output.write(s)
    tw.line = lambda: captured_output.write("\n")
    tw.flush = lambda: None
    
    # Mock capturemanager
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Call the function
    _show_fixture_action(fixturedef, "SETUP")
    
    return captured_output.getvalue()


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
