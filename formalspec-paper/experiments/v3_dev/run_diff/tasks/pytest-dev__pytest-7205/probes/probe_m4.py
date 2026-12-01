import sys
import io
from contextlib import redirect_stdout, redirect_stderr

def probe_01_bytes_param():
    """O01: _show_fixture_action should use saferepr for bytes parameter to avoid BytesWarning.
    When --setup-show is used with bytes parameter and -bb flag, no BytesWarning should be raised.
    This probe simulates the scenario by calling _show_fixture_action with a bytes cached_param.
    """
    # Import required modules
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    # Create mock fixturedef with bytes cached_param
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    
    # Mock config and terminal writer
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Mock capture manager to avoid None checks
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    # Capture output
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    # Call the function
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "bytes_warning_raised": False}
    except BytesWarning:
        return {"output": "", "bytes_warning_raised": True}
    except Exception as e:
        return {"output": "", "bytes_warning_raised": False, "other_exception": type(e).__name__}

def probe_02_string_param():
    """O02: _show_fixture_action should preserve existing behavior for string parameters.
    String parameters should display normally without saferepr formatting.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = "Hello World"
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_hello": "Hello World" in output}
    except Exception as e:
        return {"output": "", "contains_hello": False, "exception": type(e).__name__}

def probe_03_int_param():
    """O02: _show_fixture_action should preserve existing behavior for int parameters.
    Integer parameters should display normally.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "count"
    fixturedef.cached_param = 42
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_42": "42" in output}
    except Exception as e:
        return {"output": "", "contains_42": False, "exception": type(e).__name__}

def probe_04_none_param():
    """O02: _show_fixture_action should preserve existing behavior for None parameters.
    None should display as 'None'.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "optional"
    fixturedef.cached_param = None
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_none": "None" in output}
    except Exception as e:
        return {"output": "", "contains_none": False, "exception": type(e).__name__}

def probe_05_bool_param():
    """O02: _show_fixture_action should preserve existing behavior for boolean parameters.
    Booleans should display as 'True' or 'False'.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "flag"
    fixturedef.cached_param = True
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_true": "True" in output}
    except Exception as e:
        return {"output": "", "contains_true": False, "exception": type(e).__name__}

def probe_06_list_param():
    """O02: _show_fixture_action should preserve existing behavior for list parameters.
    Lists should display normally (not truncated or modified).
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "items"
    fixturedef.cached_param = [1, 2, 3]
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_list": "[1, 2, 3]" in output or "[1, 2, 3]" in output}
    except Exception as e:
        return {"output": "", "contains_list": False, "exception": type(e).__name__}

def probe_07_dict_param():
    """O02: _show_fixture_action should preserve existing behavior for dict parameters.
    Dicts should display normally.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "config"
    fixturedef.cached_param = {"key": "value", "num": 42}
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "contains_dict": "{'key': 'value'" in output or "{'key': 'value'" in output}
    except Exception as e:
        return {"output": "", "contains_dict": False, "exception": type(e).__name__}

def probe_08_nested_bytes():
    """O01 [B vs D]: Both B and D use saferepr with maxsize=42, but they differ in how they handle nested bytes.
    This tests a nested structure containing bytes to see if saferepr handles it correctly.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    # Create nested structure with bytes
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "nested"
    fixturedef.cached_param = {"data": b'Hello', "more": [b'World']}
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "bytes_warning_raised": False}
    except BytesWarning:
        return {"output": "", "bytes_warning_raised": True}
    except Exception as e:
        return {"output": "", "bytes_warning_raised": False, "other_exception": type(e).__name__}

def probe_09_empty_bytes():
    """O01 [C vs B/D]: Patch C has special handling only for bytes, while B/D use saferepr universally.
    This tests empty bytes to see if all patches handle it consistently.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "empty"
    fixturedef.cached_param = b''
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "bytes_warning_raised": False}
    except BytesWarning:
        return {"output": "", "bytes_warning_raised": True}
    except Exception as e:
        return {"output": "", "bytes_warning_raised": False, "other_exception": type(e).__name__}

def probe_10_unicode_bytes():
    """O01 [A vs C]: Patch A uses ascii_escaped for STRING_TYPES but doesn't handle bytes specially,
    while Patch C explicitly checks for bytes. This tests unicode bytes that might trigger different behavior.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "unicode"
    fixturedef.cached_param = b'\xc3\xa9'  # UTF-8 encoded é
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "bytes_warning_raised": False}
    except BytesWarning:
        return {"output": "", "bytes_warning_raised": True}
    except Exception as e:
        return {"output": "", "bytes_warning_raised": False, "other_exception": type(e).__name__}

def probe_11_maxsize_effect():
    """O01 [B vs D]: Both B and D use maxsize=42, but they are identical, so this is a sanity check.
    Tests that long bytes get truncated appropriately by saferepr.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    # Create long bytes that should be truncated
    long_bytes = b'x' * 100
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "long"
    fixturedef.cached_param = long_bytes
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "truncated": len(output) < 100}
    except BytesWarning:
        return {"output": "", "truncated": False, "bytes_warning_raised": True}
    except Exception as e:
        return {"output": "", "truncated": False, "other_exception": type(e).__name__}

def probe_12_import_saferepr():
    """O03: src/_pytest/setuponly.py should import saferepr from _pytest._io.saferepr.
    This probe attempts to import saferepr to verify the import exists.
    """
    try:
        from _pytest._io.saferepr import saferepr
        return {"import_works": True, "saferepr_exists": hasattr(saferepr, '__call__')}
    except ImportError:
        return {"import_works": False, "saferepr_exists": False}
    except Exception as e:
        return {"import_works": False, "saferepr_exists": False, "exception": type(e).__name__}

def probe_13_setupshow_hook_functionality():
    """O04: The pytest_fixture_setup hook should continue to work correctly with all existing fixture parameter types.
    This tests that the hook wrapper executes without error for various parameter types.
    """
    from _pytest.setuponly import pytest_fixture_setup
    from unittest.mock import Mock, MagicMock
    
    # Create mock fixturedef and request
    fixturedef = Mock()
    request = Mock()
    request.config = Mock()
    request.config.option = Mock()
    request.config.option.setupshow = True
    request.param = b'Hello World'
    
    # Mock the yield behavior
    class HookWrapperResult:
        def __init__(self):
            self.excinfo = None
            self.result = None
    
    # Try to call the hook
    try:
        # We need to simulate the hookwrapper behavior
        # Since we can't easily test the actual hookwrapper, we'll test the internal logic
        from _pytest.setuponly import _show_fixture_action
        
        # Test that the internal logic works
        fixturedef.cached_param = b'Hello World'
        fixturedef.ids = None
        fixturedef.scopenum = 2
        fixturedef.scope = "function"
        fixturedef.argname = "data"
        
        config = Mock()
        tw = Mock()
        config.get_terminal_writer.return_value = tw
        fixturedef._fixturemanager = Mock()
        fixturedef._fixturemanager.config = config
        
        capman = Mock()
        config.pluginmanager.getplugin.return_value = capman
        
        captured = io.StringIO()
        tw.write = lambda s: captured.write(s)
        tw.line = lambda: captured.write('\n')
        tw.flush = lambda: None
        
        _show_fixture_action(fixturedef, "SETUP")
        return {"hook_executes": True}
    except Exception as e:
        return {"hook_executes": False, "exception": type(e).__name__}

def probe_14_no_cached_param():
    """PRESERVE: _show_fixture_action should not crash when cached_param is not present.
    This tests the behavior when cached_param attribute is missing.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    # No cached_param attribute
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "no_cached_param_safe": True}
    except Exception as e:
        return {"output": "", "no_cached_param_safe": False, "exception": type(e).__name__}

def probe_15_teardown_behavior():
    """PRESERVE: _show_fixture_action should work for TEARDOWN messages as well as SETUP.
    This tests that the function handles TEARDOWN correctly.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "TEARDOWN")
        output = captured.getvalue()
        return {"output": output, "teardown_works": True}
    except Exception as e:
        return {"output": "", "teardown_works": False, "exception": type(e).__name__}

def probe_16_fixture_scope_levels():
    """PRESERVE: _show_fixture_action should handle different scopenum values correctly.
    This tests scopenum=0 (session scope) to ensure indentation works.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 0  # session scope
    fixturedef.scope = "session"
    fixturedef.argname = "session_data"
    fixturedef.cached_param = b'session'
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        # Should have 0 spaces of indentation
        lines = output.strip().split('\n')
        if lines:
            first_line = lines[0]
            leading_spaces = len(first_line) - len(first_line.lstrip())
            return {"output": output, "indentation_correct": leading_spaces == 0}
        return {"output": output, "indentation_correct": True}
    except Exception as e:
        return {"output": "", "indentation_correct": False, "exception": type(e).__name__}

def probe_17_no_capture_manager():
    """PRESERVE: _show_fixture_action should work when capture manager plugin is not available.
    This tests the fallback behavior when capman is None.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    # Set capture manager to None
    config.pluginmanager.getplugin.return_value = None
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "no_capman_safe": True}
    except Exception as e:
        return {"output": "", "no_capman_safe": False, "exception": type(e).__name__}

def probe_18_fixture_dependencies():
    """PRESERVE: _show_fixture_action should correctly display fixture dependencies in SETUP.
    This tests the deps section of the output.
    """
    from _pytest.setuponly import _show_fixture_action
    from unittest.mock import Mock, MagicMock
    
    fixturedef = Mock()
    fixturedef.scopenum = 2
    fixturedef.scope = "function"
    fixturedef.argname = "data"
    fixturedef.cached_param = b'Hello World'
    fixturedef.argnames = ["request", "other_fixture"]
    
    config = Mock()
    tw = Mock()
    config.get_terminal_writer.return_value = tw
    fixturedef._fixturemanager = Mock()
    fixturedef._fixturemanager.config = config
    
    capman = Mock()
    config.pluginmanager.getplugin.return_value = capman
    
    captured = io.StringIO()
    tw.write = lambda s: captured.write(s)
    tw.line = lambda: captured.write('\n')
    tw.flush = lambda: None
    
    try:
        _show_fixture_action(fixturedef, "SETUP")
        output = captured.getvalue()
        return {"output": output, "has_deps_section": "(fixtures used:" in output}
    except Exception as e:
        return {"output": "", "has_deps_section": False, "exception": type(e).__name__}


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
