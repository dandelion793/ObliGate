import tempfile
import os
import sys
from io import StringIO
import pylint.lint
from pylint.lint import PyLinter
from pylint.checkers.similar import SimilarChecker


def probe_01_disable_with_zero():
    """O01: SimilarChecker should skip duplicate code checking entirely when min_similarity_lines is set to 0"""
    # Create a minimal test file with duplicate code
    test_code = '''def foo():
    x = 1
    y = 2
    return x + y

def bar():
    x = 1
    y = 2
    return x + y
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        # Configure linter with min-similarity-lines=0
        linter = PyLinter()
        linter.load_default_plugins()
        linter.set_option('min-similarity-lines', 0)
        
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        # Return the output - should not contain R0801 errors
        output = captured.getvalue()
        return output


def probe_02_positive_value_preserved():
    """O02: SimilarChecker should preserve existing behavior for all positive integer values of min_similarity_lines"""
    # Create a minimal test file with duplicate code
    test_code = '''def foo():
    x = 1
    y = 2
    return x + y

def bar():
    x = 1
    y = 2
    return x + y
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        # Configure linter with min-similarity-lines=4 (default)
        linter = PyLinter()
        linter.load_default_plugins()
        linter.set_option('min-similarity-lines', 4)
        
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        # Return the output - should contain R0801 errors for duplicate code
        output = captured.getvalue()
        return output


def probe_03_default_value_preserved():
    """O03: SimilarChecker should preserve existing behavior when min_similarity_lines is not set (using default value of 4)"""
    # Create a minimal test file with duplicate code
    test_code = '''def foo():
    x = 1
    y = 2
    return x + y

def bar():
    x = 1
    y = 2
    return x + y
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        # Configure linter without setting min-similarity-lines (use default)
        linter = PyLinter()
        linter.load_default_plugins()
        
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        # Return the output - should contain R0801 errors for duplicate code
        output = captured.getvalue()
        return output


def probe_04_negative_value_preserved():
    """O04: SimilarChecker should preserve existing behavior for negative values of min_similarity_lines"""
    # Create a minimal test file with duplicate code
    test_code = '''def foo():
    x = 1
    y = 2
    return x + y

def bar():
    x = 1
    y = 2
    return x + y
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        # Configure linter with min-similarity-lines=-1
        linter = PyLinter()
        linter.load_default_plugins()
        linter.set_option('min-similarity-lines', -1)
        
        # Capture output
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        # Return the output - should behave as before (likely error or no duplicates found)
        output = captured.getvalue()
        return output


def probe_05_config_option_interface_preserved():
    """O05: The configuration option min-similarity-lines should continue to accept integer values and maintain its current help text and default value"""
    # Test that the option exists and can be set to an integer
    linter = PyLinter()
    linter.load_default_plugins()
    
    # Check that we can set it to an integer without error
    linter.set_option('min-similarity-lines', 4)
    
    # Get the option value to verify it was set correctly
    # We'll check if the option is registered and accessible
    try:
        # Try to get the option value - this tests that the option exists and is accessible
        option_value = linter.config.min_similarity_lines
        return option_value
    except AttributeError:
        # If config attribute doesn't exist, try the legacy way
        try:
            return linter.get_option('min-similarity-lines')
        except:
            return "option_not_found"


def probe_06_duplicate_detection_enabled():
    """PRESERVE: SimilarChecker should detect duplicate code with default settings"""
    # Create a test file with obvious duplicate code
    test_code = '''def func1():
    print("hello")
    print("world")

def func2():
    print("hello")
    print("world")
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        linter = PyLinter()
        linter.load_default_plugins()
        # Use default min-similarity-lines (4)
        
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        output = captured.getvalue()
        return output


def probe_07_duplicate_detection_disabled_with_zero():
    """PRESERVE: Setting min-similarity-lines to 0 should disable duplicate code checking"""
    # Same duplicate code as above, but with min-similarity-lines=0
    test_code = '''def func1():
    print("hello")
    print("world")

def func2():
    print("hello")
    print("world")
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        linter = PyLinter()
        linter.load_default_plugins()
        linter.set_option('min-similarity-lines', 0)
        
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        output = captured.getvalue()
        return output


def probe_08_no_duplicate_errors_with_zero():
    """PRESERVE: Output with min-similarity-lines=0 should not contain R0801 errors"""
    # Create a test file that would trigger R0801 with default settings
    test_code = '''def a():
    x = 1
    y = 2

def b():
    x = 1
    y = 2
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        
        linter = PyLinter()
        linter.load_default_plugins()
        linter.set_option('min-similarity-lines', 0)
        
        old_stdout = sys.stdout
        sys.stdout = captured = StringIO()
        try:
            linter.check([f.name])
        finally:
            sys.stdout = old_stdout
        
        output = captured.getvalue()
        # Return whether R0801 appears in output
        return "R0801" not in output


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
