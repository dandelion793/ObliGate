import tempfile
import os
import sys
import subprocess
import pathlib
from typing import Any

def probe_01_comma_in_regex_crash() -> Any:
    """O02: _regexp_csv_transfomer should handle regex patterns containing commas (like `(foo{1,3})`) as single patterns rather than splitting them at commas.
    
    This probe reproduces the crash described in the change request when using
    bad-name-rgxs = "(foo{1,3})" which contains a comma inside regex syntax.
    """
    # Create minimal pylint config file with the problematic regex
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "(foo{1,3})"
"""
    
    # Create temporary directory and config file
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        # Create a minimal Python file to lint
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        # Run pylint with the config file
        # We use subprocess to capture the actual crash behavior as described
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return the error output that would be visible to user
        # The probe observes - it never asserts - so we return the stderr content
        # which contains the traceback when the crash occurs
        return result.stderr

def probe_02_simple_comma_separated_patterns() -> Any:
    """PRESERVE: _regexp_csv_transfomer should preserve existing behavior for regex patterns without commas (e.g., `foo,bar` should still be parsed as two separate patterns)."""
    # Test the existing working case: simple comma-separated patterns without regex commas
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "foo,bar"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        # Run pylint - this should work without crashing
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        # Return stderr to observe if there's any error (should be empty or contain normal output)
        return result.stderr

def probe_03_valid_regex_without_commas() -> Any:
    """PRESERVE: _regexp_csv_transfomer should preserve existing behavior for regex patterns without commas."""
    # Test another valid case without commas that should work
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "^test$"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr

def probe_04_complex_regex_with_commas() -> Any:
    """O01: _regexp_csv_transfomer should parse comma-separated regular expressions correctly without splitting on commas that are part of regex syntax."""
    # Test a more complex regex with commas in different positions
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "(a{1,5}|b{2,4})"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr

def probe_05_multiple_patterns_with_one_containing_comma() -> Any:
    """O03: _regexp_csv_transfomer should preserve existing behavior for regex patterns without commas while handling patterns with commas."""
    # Test mixed case: one pattern with comma, one without
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "simple,(foo{1,3})"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr

def probe_06_empty_config_value() -> Any:
    """PRESERVE: _regexp_csv_transfomer should not break existing functionality for other comma-separated options."""
    # Test empty value case (should not crash)
    config_content = """[tool.pylint.basic]
bad-name-rgxs = ""
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr

def probe_07_bracketed_comma_regex() -> Any:
    """O02: _regexp_csv_transfomer should handle regex patterns containing commas (like `(foo{1,3})`) as single patterns."""
    # Test the exact example from the bug report
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "(foo{1,3})"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr

def probe_08_nested_parentheses_with_commas() -> Any:
    """O01: _regexp_csv_transfomer should parse comma-separated regular expressions correctly without splitting on commas that are part of regex syntax."""
    # Test nested parentheses with commas
    config_content = """[tool.pylint.basic]
bad-name-rgxs = "((a|b){1,3},(c|d){2,4})"
"""
    
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "pyproject.toml")
        with open(config_path, "w") as f:
            f.write(config_content)
        
        py_file = os.path.join(tmpdir, "foo.py")
        with open(py_file, "w") as f:
            f.write("x = 1\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--config=" + config_path, py_file],
            capture_output=True,
            text=True,
            cwd=tmpdir
        )
        
        return result.stderr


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
