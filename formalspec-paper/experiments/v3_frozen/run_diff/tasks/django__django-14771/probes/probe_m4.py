import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

def probe_01_xoptions_included():
    """O01: get_child_arguments includes -X options when sys._xoptions is present.
    Uses mock to simulate sys._xoptions with boolean and string values.
    """
    # Mock sys._xoptions for this test
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': 'extra'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Look for -Xutf8 and -Xdev=extra in the args
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return sorted(x_flags)
    finally:
        if original_xoptions is None:
            delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_02_preserve_warnings():
    """PRESERVE: get_child_arguments preserves -W warnings options unchanged.
    Tests that existing warning flags are still present and correctly formatted.
    """
    original_warnoptions = sys.warnoptions
    try:
        sys.warnoptions = ['ignore', 'error::DeprecationWarning']
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        w_flags = [arg for arg in args if arg.startswith('-W')]
        return sorted(w_flags)
    finally:
        sys.warnoptions = original_warnoptions

def probe_03_graceful_missing_xoptions():
    """O03: get_child_arguments handles missing sys._xoptions gracefully.
    Removes _xoptions attribute and verifies no error occurs.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        if hasattr(sys, '_xoptions'):
            delattr(sys, '_xoptions')
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should not contain any -X flags
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return len(x_flags) == 0
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions

def probe_04_boolean_formatting():
    """O04: -X options are formatted as '-Xkey' for boolean True values.
    Tests boolean formatting specifically.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': False}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        # Should have -Xutf8 but not -Xdev=False or -Xdev
        utf8_flag = any(arg == '-Xutf8' for arg in x_flags)
        dev_flag = any(arg.startswith('-Xdev') for arg in x_flags)
        return (utf8_flag, dev_flag)
    finally:
        if original_xoptions is None:
            delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_05_string_formatting():
    """O04: -X options are formatted as '-Xkey=value' for string values.
    Tests string value formatting specifically.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'dev': 'extra', 'tracemalloc': '10'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        # Should have -Xdev=extra and -Xtracemalloc=10
        dev_flag = any(arg == '-Xdev=extra' for arg in x_flags)
        trace_flag = any(arg == '-Xtracemalloc=10' for arg in x_flags)
        return (dev_flag, trace_flag)
    finally:
        if original_xoptions is None:
            delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_06_empty_xoptions():
    """O03 [A vs D]: Behavior when sys._xoptions exists but is empty dict.
    Patch A would iterate over empty dict (no -X flags), Patch D checks truthiness.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return len(x_flags) == 0
    finally:
        if original_xoptions is None:
            delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_07_cpython_check():
    """O01 [B vs others]: Patch B adds cpython implementation check.
    We'll test behavior on non-cpython by mocking sys.implementation.name.
    """
    original_implementation = sys.implementation
    try:
        # Mock a non-cpython implementation
        class MockImplementation:
            name = 'pypy'
        sys.implementation = MockImplementation()
        sys._xoptions = {'utf8': True}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return len(x_flags) == 0
    finally:
        sys.implementation = original_implementation

def probe_08_script_entrypoint_interaction():
    """O02 [C vs others]: Patch C modifies script entrypoint logic when xoptions exist.
    Tests whether script entrypoint path is used when xoptions are present.
    This probes the control flow difference in the elif branch.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    original_argv = sys.argv
    try:
        sys._xoptions = {'utf8': True}
        # Mock argv[0] to be a non-existent script that has a -script.py counterpart
        test_script = Path('/tmp/test.py')
        sys.argv = [str(test_script), 'arg1', 'arg2']
        
        # Mock Path.exists() to return False for the main script but True for script.py
        from django.utils.autoreload import get_child_arguments
        # We need to patch Path.exists to control behavior
        with patch('django.utils.autoreload.Path.exists') as mock_exists:
            mock_exists.return_value = False
            # Also mock the specific paths
            with patch('django.utils.autoreload.Path.with_suffix') as mock_with_suffix, \
                 patch('django.utils.autoreload.Path.with_name') as mock_with_name:
                mock_with_suffix.return_value = MagicMock()
                mock_with_suffix.return_value.exists.return_value = False
                script_entrypoint = MagicMock()
                script_entrypoint.exists.return_value = True
                mock_with_name.return_value = script_entrypoint
                
                args = get_child_arguments()
                # If patch C's logic applies, it should return [*args, script_entrypoint, *sys.argv[1:]]
                # So args should start with sys.executable and end with 'arg1', 'arg2'
                # But we can't easily detect the exact structure without deeper inspection
                # Instead, check if script_entrypoint appears in args
                return any(str(test_script).replace('.py', '-script.py') in str(a) or 
                          'script.py' in str(a) for a in args)
    finally:
        sys.argv = original_argv
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_09_module_execution_preserved():
    """PRESERVE: get_child_arguments preserves module execution (-m) behavior.
    Tests that -m flag and module name are included when __main__.__spec__ is set.
    """
    original_main = sys.modules['__main__']
    try:
        # Create a mock __main__ with __spec__
        mock_main = MagicMock()
        mock_spec = MagicMock()
        mock_spec.name = 'django.core.management'
        mock_spec.parent = 'django.core'
        mock_main.__spec__ = mock_spec
        sys.modules['__main__'] = mock_main
        sys.argv = ['manage.py', 'runserver']
        
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should contain -m and django.core
        m_index = -1
        for i, arg in enumerate(args):
            if arg == '-m':
                m_index = i
                break
        if m_index != -1 and m_index + 1 < len(args):
            module_name = args[m_index + 1]
            return ('-m' in args and 'django.core' in module_name)
        return False
    finally:
        sys.modules['__main__'] = original_main

def probe_10_executable_preserved():
    """PRESERVE: get_child_arguments preserves executable path.
    Tests that sys.executable is the first argument.
    """
    from django.utils.autoreload import get_child_arguments
    args = get_child_arguments()
    return args[0] == sys.executable if args else False

def probe_11_xoptions_order():
    """O02 [A vs B vs C vs D]: Order of -X flags relative to other arguments.
    All patches insert -X flags after -W flags but before -m/script args.
    This tests the position is consistent.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Find positions of different flag types
        w_positions = [i for i, arg in enumerate(args) if arg.startswith('-W')]
        x_positions = [i for i, arg in enumerate(args) if arg.startswith('-X')]
        m_positions = [i for i, arg in enumerate(args) if arg == '-m']
        
        # -X should come after -W and before -m if -m is present
        if w_positions and x_positions and m_positions:
            return w_positions[0] < x_positions[0] < m_positions[0]
        elif w_positions and x_positions:
            return w_positions[0] < x_positions[0]
        else:
            return True
    finally:
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_12_none_xoptions_value():
    """O04 [A vs C]: Handling of None values in _xoptions (edge case).
    Patch A would crash on None, Patch C uses getattr with default {}.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        # Simulate _xoptions that might be None (though unlikely, testing robustness)
        # We'll test what happens when _xoptions is None vs {} vs actual dict
        # First test with None
        sys._xoptions = None
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return len(x_flags) == 0
    except (AttributeError, TypeError):
        return 'error'
    finally:
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_13_multiple_xoptions():
    """O01 [D vs others]: Patch D uses list comprehension ['-X%s' % o for o in sys._xoptions]
    which would treat keys as strings, but _xoptions is a dict so this would fail.
    This probes whether the code attempts to format dict keys directly.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': 'extra'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        # Count how many -X flags we got
        return len(x_flags)
    except (TypeError, ValueError):
        return 'format_error'
    finally:
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_14_platform_independence():
    """O07: get_child_arguments works on all platforms (simulated via sys.platform).
    Tests that the function doesn't crash regardless of platform setting.
    """
    original_platform = sys.platform
    try:
        # Test with different platform values
        platforms = ['win32', 'darwin', 'linux', 'cygwin']
        results = []
        for plat in platforms:
            sys.platform = plat
            from django.utils.autoreload import get_child_arguments
            try:
                args = get_child_arguments()
                results.append(len(args) > 0)
            except Exception:
                results.append(False)
        return results
    finally:
        sys.platform = original_platform

def probe_15_noreload_preserved():
    """PRESERVE: The runserver command with --noreload still works.
    Tests that the autoreloader isn't involved when --noreload is used.
    """
    # This is more of an integration test - we'll check that the function
    # structure allows noreload to bypass autoreload
    from django.core.management.commands.runserver import Command
    cmd = Command()
    # The command should have use_reloader=False when --noreload is passed
    # We'll check the argument parsing logic
    parser = cmd.create_parser('test', 'runserver')
    try:
        args = parser.parse_args(['--noreload'])
        return args.use_reloader is False
    except Exception:
        return 'parse_error'

def probe_16_xoptions_with_script():
    """O02 [C vs others]: When script execution path is taken (not -m), xoptions are included.
    Tests the main branch where py_script.exists() is True.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    original_argv = sys.argv
    try:
        sys._xoptions = {'utf8': True}
        # Set up argv to point to an existing script
        test_script = Path(__file__)  # This file exists
        sys.argv = [str(test_script), 'arg1', 'arg2']
        
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        # Should include -Xutf8 and the script path
        script_in_args = any(str(test_script) in str(arg) or 
                           'autoreload' in str(arg).lower() for arg in args)
        return (len(x_flags) > 0, script_in_args)
    finally:
        sys.argv = original_argv
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_17_xoptions_edge_case():
    """O04 [A vs C]: Handling of integer values in _xoptions.
    Some implementations might use integers, test robustness.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'tracemalloc': 10}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return any('-Xtracemalloc=10' in arg for arg in x_flags)
    except Exception as e:
        return f'error: {type(e).__name__}'
    finally:
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_18_warning_options_still_work():
    """PRESERVE: -W options work alongside -X options.
    Tests combined presence of both warning and xoptions.
    """
    original_xoptions = getattr(sys, '_xoptions', None)
    original_warnoptions = sys.warnoptions
    try:
        sys._xoptions = {'utf8': True}
        sys.warnoptions = ['ignore']
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        w_flags = [arg for arg in args if arg.startswith('-W')]
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return (len(w_flags) == 1 and len(x_flags) == 1)
    finally:
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions
        sys.warnoptions = original_warnoptions

def probe_19_cpython_only_flag():
    """O01 [B vs others]: Patch B restricts to CPython only.
    Test that on CPython it works, but the restriction logic is present.
    """
    original_implementation = sys.implementation
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        # Mock CPython implementation
        class MockImplementation:
            name = 'cpython'
        sys.implementation = MockImplementation()
        sys._xoptions = {'utf8': True}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_flags = [arg for arg in args if arg.startswith('-X')]
        return len(x_flags) == 1
    finally:
        sys.implementation = original_implementation
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions

def probe_20_empty_sys_argv():
    """O02 [A vs C vs D]: Behavior when sys.argv is empty or minimal.
    Tests edge case handling in the argument construction logic.
    """
    original_argv = sys.argv
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys.argv = ['']
        if original_xoptions is not None:
            sys._xoptions = {'utf8': True}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should at least have sys.executable
        return len(args) >= 1 and args[0] == sys.executable
    finally:
        sys.argv = original_argv
        if original_xoptions is None:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')
        else:
            sys._xoptions = original_xoptions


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
