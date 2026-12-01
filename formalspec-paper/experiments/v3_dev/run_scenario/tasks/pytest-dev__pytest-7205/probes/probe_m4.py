import os
import sys
import tempfile
import subprocess
import shutil
from pathlib import Path

def probe_01_bytes_param_byteswarning():
    """O01: _show_fixture_action should use saferepr(fixturedef.cached_param) instead of direct string formatting to avoid BytesWarning when fixture parameters are bytes."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with bytes parameter
        test_file = tmpdir / "test_bytes.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [b'Hello World'])
def test_data(data):
    pass
''')
        
        # Run pytest with -bb (BytesWarning as error) and --setup-show
        # We need to run in a subprocess because BytesWarning as error affects the whole process
        env = os.environ.copy()
        env['PYTHONWARNINGS'] = 'error::BytesWarning'
        
        try:
            result = subprocess.run(
                [sys.executable, '-bb', '-m', 'pytest', '--setup-show', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # If it succeeds without BytesWarning, that's good
            # If it fails with BytesWarning, that's what we're testing for
            if result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning occurred"
            elif result.returncode == 0:
                return "no BytesWarning"
            else:
                return f"other_error_{result.returncode}"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_02_bytes_param_setupshow_output():
    """O01: Verify that setup-show output contains the bytes parameter representation without BytesWarning."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with bytes parameter
        test_file = tmpdir / "test_bytes.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [b'Hello World'])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show (without -bb to see normal behavior)
        env = os.environ.copy()
        # Don't set PYTHONWARNINGS so BytesWarning is not an error
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Look for the setup output line that should contain the bytes representation
            # Expected to see something like: "SETUP F data[...]" where ... is the representation
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "setup_output_present"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_occurred"
            else:
                return "no_setup_output"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_03_saferepr_import_available():
    """O03: src/_pytest/setuponly.py should import saferepr from _pytest._io.saferepr."""
    # Try to import saferepr directly to verify it's available
    try:
        from _pytest._io.saferepr import saferepr
        # Test it with a bytes object to see if it works without BytesWarning
        result = saferepr(b'Hello World')
        if isinstance(result, str) and "b'Hello World'" in result:
            return "saferepr_import_works"
        else:
            return "saferepr_returns_unexpected"
    except ImportError:
        return "saferepr_import_missing"
    except Exception as e:
        return f"saferepr_error_{type(e).__name__}"

def probe_04_string_param_no_change():
    """PRESERVE: _show_fixture_action should preserve existing behavior for string parameter types."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with string parameter (not bytes)
        test_file = tmpdir / "test_string.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', ['Hello World'])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without any BytesWarning
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "string_param_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_string"
            else:
                return "string_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_05_int_param_no_change():
    """PRESERVE: _show_fixture_action should preserve existing behavior for integer parameter types."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with integer parameter
        test_file = tmpdir / "test_int.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [42])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without any BytesWarning
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "int_param_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_int"
            else:
                return "int_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_06_bool_param_no_change():
    """PRESERVE: _show_fixture_action should preserve existing behavior for boolean parameter types."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with boolean parameter
        test_file = tmpdir / "test_bool.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [True, False])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without any BytesWarning
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "bool_param_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_bool"
            else:
                return "bool_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_07_none_param_no_change():
    """PRESERVE: _show_fixture_action should preserve existing behavior for None parameter type."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with None parameter
        test_file = tmpdir / "test_none.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [None])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without any BytesWarning
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "none_param_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_none"
            else:
                return "none_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_08_setupshow_hook_functionality():
    """O04: The pytest_fixture_setup hook should continue to work correctly with all existing fixture parameter types after the change."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with multiple parameter types
        test_file = tmpdir / "test_mixed.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [b'bytes', 'string', 42, True, None])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work for all parameter types without BytesWarning
            if result.returncode == 0:
                # Count how many SETUP lines we get (should be 5 for 5 parameters)
                setup_lines = [line for line in result.stdout.split('\n') if 'SETUP F data' in line]
                if len(setup_lines) == 5:
                    return "all_params_handled"
                else:
                    return f"wrong_setup_count_{len(setup_lines)}"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_in_mixed"
            else:
                return "mixed_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_09_saferepr_bytes_representation():
    """O01: saferepr should produce safe representation for bytes without BytesWarning."""
    try:
        from _pytest._io.saferepr import saferepr
        # Test with bytes
        result = saferepr(b'Hello World')
        # Should be a string containing the bytes representation
        if isinstance(result, str) and "b'Hello World'" in result:
            return "saferepr_bytes_safe"
        elif isinstance(result, str) and "b'Hello World'" not in result:
            return "saferepr_bytes_incorrect"
        else:
            return "saferepr_bytes_not_string"
    except ImportError:
        return "saferepr_import_error"
    except Exception as e:
        return f"saferepr_bytes_exception_{type(e).__name__}"

def probe_10_saferepr_string_representation():
    """PRESERVE: saferepr should preserve existing behavior for string representations."""
    try:
        from _pytest._io.saferepr import saferepr
        # Test with string
        result = saferepr('Hello World')
        if isinstance(result, str) and "'Hello World'" in result:
            return "saferepr_string_safe"
        else:
            return "saferepr_string_incorrect"
    except ImportError:
        return "saferepr_import_error"
    except Exception as e:
        return f"saferepr_string_exception_{type(e).__name__}"

def probe_11_saferepr_int_representation():
    """PRESERVE: saferepr should preserve existing behavior for integer representations."""
    try:
        from _pytest._io.saferepr import saferepr
        # Test with int
        result = saferepr(42)
        if isinstance(result, str) and "42" in result:
            return "saferepr_int_safe"
        else:
            return "saferepr_int_incorrect"
    except ImportError:
        return "saferepr_import_error"
    except Exception as e:
        return f"saferepr_int_exception_{type(e).__name__}"

def probe_12_saferepr_none_representation():
    """PRESERVE: saferepr should preserve existing behavior for None representation."""
    try:
        from _pytest._io.saferepr import saferepr
        # Test with None
        result = saferepr(None)
        if isinstance(result, str) and "None" in result:
            return "saferepr_none_safe"
        else:
            return "saferepr_none_incorrect"
    except ImportError:
        return "saferepr_import_error"
    except Exception as e:
        return f"saferepr_none_exception_{type(e).__name__}"

def probe_13_setupshow_with_ids():
    """O01: _show_fixture_action should handle fixture parameters with ids correctly."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with bytes parameter and custom ids
        test_file = tmpdir / "test_ids.py"
        test_file.write_text('''import pytest

@pytest.mark.parametrize('data', [b'Hello World'], ids=['custom_id'])
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without BytesWarning and show the custom id
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "ids_param_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_ids"
            else:
                return "ids_param_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"

def probe_14_setupshow_callable_ids():
    """O01: _show_fixture_action should handle callable ids correctly with bytes parameters."""
    # Create a temporary directory for the test project
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)
        # Create test file with bytes parameter and callable ids
        test_file = tmpdir / "test_callable_ids.py"
        test_file.write_text('''import pytest

def id_func(val):
    return f"custom_{val}"

@pytest.mark.parametrize('data', [b'Hello World'], ids=id_func)
def test_data(data):
    pass
''')
        
        # Run pytest with --setup-show
        env = os.environ.copy()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '--setup-show', '--tb=no', '-q', str(test_file)],
                capture_output=True,
                text=True,
                cwd=tmpdir,
                timeout=30,
                env=env
            )
            # Should work without BytesWarning
            if result.returncode == 0 and "SETUP F data" in result.stdout:
                return "callable_ids_works"
            elif result.returncode != 0 and "BytesWarning" in result.stderr:
                return "BytesWarning_with_callable_ids"
            else:
                return "callable_ids_issue"
        except subprocess.TimeoutExpired:
            return "timeout"
        except Exception:
            return "exception"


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
