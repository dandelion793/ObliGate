import sys
import os
from unittest.mock import patch, MagicMock

def probe_01_xoptions_included():
    """O01: get_child_arguments includes -X options from sys._xoptions when present."""
    # Mock sys._xoptions to contain some X options
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': 'extra'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Check that -X utf8 and -X dev=extra appear in args
        x_options = [arg for arg in args if arg.startswith('-X ')]
        return sorted(x_options)
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_02_xoptions_boolean_format():
    """O04: get_child_arguments formats boolean True X options as '-X key'."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': False}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should have '-X utf8' but not '-X dev=False' or '-X dev'
        utf8_present = any(arg == '-X utf8' for arg in x_args)
        dev_present = any(arg.startswith('-X dev') for arg in x_args)
        return {'utf8_present': utf8_present, 'dev_present': dev_present}
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_03_xoptions_missing_graceful():
    """O03: get_child_arguments handles missing sys._xoptions gracefully."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        if hasattr(sys, '_xoptions'):
            delattr(sys, '_xoptions')
        from django.utils.autoreload import get_child_arguments
        # This should not raise AttributeError
        args = get_child_arguments()
        # Check it returns a list and contains expected base args
        return isinstance(args, list) and len(args) > 0 and args[0] == sys.executable
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions

def probe_04_xoptions_string_format():
    """O04: get_child_arguments formats string X options as '-X key=value'."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'dev': 'extra', 'warn_default': 'all'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        dev_extra = any(arg == '-X dev=extra' for arg in x_args)
        warn_all = any(arg == '-X warn_default=all' for arg in x_args)
        return {'dev_extra': dev_extra, 'warn_all': warn_all}
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_05_xoptions_preserved_in_subprocess():
    """O05: The auto-reloader subprocess receives the same -X options as original process."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': 'test'}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Check that all original X options are represented
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should have exactly two: -X utf8 and -X dev=test
        return len(x_args) == 2 and '-X utf8' in x_args and '-X dev=test' in x_args
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_06_warnings_preserved():
    """PRESERVE: get_child_arguments preserves existing -W warning options."""
    original_warnoptions = sys.warnoptions
    try:
        sys.warnoptions = ['ignore::DeprecationWarning', 'error']
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        w_args = [arg for arg in args if arg.startswith('-W')]
        return w_args == ['-Wignore::DeprecationWarning', '-Werror']
    finally:
        sys.warnoptions = original_warnoptions

def probe_07_module_execution_preserved():
    """PRESERVE: get_child_arguments preserves -m module execution when __spec__ is present."""
    # Mock __main__ with __spec__ to simulate -m execution
    original_main = sys.modules['__main__']
    mock_main = MagicMock()
    mock_main.__spec__ = MagicMock()
    mock_main.__spec__.name = '__main__'
    mock_main.__spec__.parent = 'django.core.management'
    sys.modules['__main__'] = mock_main
    
    original_argv = sys.argv
    try:
        sys.argv = ['manage.py', 'runserver']
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should contain ['-m', 'django.core.management'] and 'runserver'
        has_m = '-m' in args and 'django.core.management' in args
        has_runserver = 'runserver' in args
        return {'has_m': has_m, 'has_runserver': has_runserver}
    finally:
        sys.modules['__main__'] = original_main
        sys.argv = original_argv

def probe_08_script_execution_preserved():
    """PRESERVE: get_child_arguments preserves script execution for regular files."""
    original_argv = sys.argv
    original_main = sys.modules['__main__']
    
    # Create a mock main without __spec__ to trigger script path logic
    mock_main = MagicMock()
    mock_main.__spec__ = None
    sys.modules['__main__'] = mock_main
    
    try:
        # Simulate running a script file that exists
        sys.argv = ['manage.py', 'runserver']
        # Mock the Path.exists() check to return True
        from pathlib import Path
        original_exists = Path.exists
        Path.exists = lambda self: True
        
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should start with sys.executable and include manage.py and runserver
        return args[0] == sys.executable and 'manage.py' in args and 'runserver' in args
    finally:
        sys.argv = original_argv
        sys.modules['__main__'] = original_main
        Path.exists = original_exists

def probe_09_empty_xoptions():
    """O01/O04: get_child_arguments handles empty sys._xoptions dict."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        return len(x_args) == 0
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_10_mixed_xoptions_types():
    """O04: get_child_arguments handles mixed boolean/string X options correctly."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'utf8': True, 'dev': 'test', 'tracemalloc': 10}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should have: -X utf8, -X dev=test, -X tracemalloc=10
        expected = {'-X utf8', '-X dev=test', '-X tracemalloc=10'}
        actual = set(x_args)
        return {'expected_count': len(expected), 'actual_count': len(actual), 'matches': expected == actual}
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_11_platform_independence():
    """O07: get_child_arguments works on all platforms (simulated by checking no platform-specific failures)."""
    # Test that the function runs without platform-specific errors
    # We'll check it handles the Windows-specific exe logic without error
    original_argv = sys.argv
    original_main = sys.modules['__main__']
    
    mock_main = MagicMock()
    mock_main.__spec__ = None
    sys.modules['__main__'] = mock_main
    
    try:
        sys.argv = ['manage.py', 'runserver']
        # Mock Path.exists to return True to avoid file existence checks
        from pathlib import Path
        original_exists = Path.exists
        Path.exists = lambda self: True
        
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # Should return a list starting with sys.executable
        return isinstance(args, list) and len(args) > 0 and args[0] == sys.executable
    finally:
        sys.argv = original_argv
        sys.modules['__main__'] = original_main
        Path.exists = original_exists

def probe_12_noreload_flag_ignored():
    """PRESERVE: get_child_arguments does not process --noreload flag (it's handled elsewhere)."""
    original_argv = sys.argv
    try:
        sys.argv = ['manage.py', 'runserver', '--noreload']
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        # get_child_arguments should not filter out --noreload; it's for the main process
        return '--noreload' in args
    finally:
        sys.argv = original_argv

def probe_13_xoptions_none_value():
    """O04: get_child_arguments handles None values in sys._xoptions."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'test': None}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should skip None values or handle them safely
        return len(x_args) == 0 or all('None' not in arg for arg in x_args)
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_14_xoptions_empty_string():
    """O04: get_child_arguments handles empty string values in sys._xoptions."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'test': ''}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should produce '-X test='
        return '-X test=' in x_args
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')

def probe_15_xoptions_numeric_values():
    """O04: get_child_arguments handles numeric values in sys._xoptions."""
    original_xoptions = getattr(sys, '_xoptions', None)
    try:
        sys._xoptions = {'tracemalloc': 5, 'faulthandler': 1}
        from django.utils.autoreload import get_child_arguments
        args = get_child_arguments()
        x_args = [arg for arg in args if arg.startswith('-X ')]
        # Should produce '-X tracemalloc=5' and '-X faulthandler=1'
        return {'tracemalloc': '-X tracemalloc=5' in x_args, 'faulthandler': '-X faulthandler=1' in x_args}
    finally:
        if original_xoptions is not None:
            sys._xoptions = original_xoptions
        else:
            if hasattr(sys, '_xoptions'):
                delattr(sys, '_xoptions')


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
