def probe_01_dynamic_xfail_failure():
    """O05 [A vs B vs C vs D]: Test that dynamically added xfail marker on failing test results in xfailed outcome, not failed.
    Uses pytest's public API via temporary test file and subprocess invocation to observe actual test result."""
    import tempfile
    import os
    import subprocess
    import sys
    
    # Create minimal test file that adds xfail dynamically and fails
    test_content = '''import pytest
def test_dynamic_xfail(request):
    request.node.add_marker(pytest.mark.xfail(reason="dynamic"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        # Run pytest with -v and capture output
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # Look for xfailed indicator in output
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_dynamic_xfail' in stdout
        has_failed = 'FAILED' in stdout and 'test_dynamic_xfail' in stdout
        
        # Return observation: what outcome was reported
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_02_static_xfail_preserve():
    """PRESERVE [A vs B vs C vs D]: Test that statically marked xfail tests continue to work as before."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
@pytest.mark.xfail(reason="static")
def test_static_xfail():
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_static_xfail' in stdout
        has_failed = 'FAILED' in stdout and 'test_static_xfail' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_03_dynamic_xfail_success():
    """O05 [A vs B vs C vs D]: Test that dynamically added xfail marker on passing test results in XPASS (not strict) or PASSED."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_pass(request):
    request.node.add_marker(pytest.mark.xfail(reason="dynamic"))
    assert True
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xpassed = 'XPASS' in stdout and 'test_dynamic_xfail_pass' in stdout
        has_passed = 'PASSED' in stdout and 'test_dynamic_xfail_pass' in stdout
        
        if has_xpassed:
            return "xpassed"
        elif has_passed:
            return "passed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_04_dynamic_xfail_strict():
    """O05 [A vs B vs C vs D]: Test that dynamically added xfail marker with strict=True on passing test results in FAILED."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_strict(request):
    request.node.add_marker(pytest.mark.xfail(reason="dynamic", strict=True))
    assert True
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_failed = 'FAILED' in stdout and 'test_dynamic_xfail_strict' in stdout
        has_xpassed = 'XPASS' in stdout and 'test_dynamic_xfail_strict' in stdout
        
        if has_failed and not has_xpassed:
            return "failed"
        elif has_xpassed:
            return "xpassed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_05_no_xfail_marker():
    """PRESERVE [A vs B vs C vs D]: Test that tests without any xfail markers behave normally (pass/fail as expected)."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''def test_normal_fail():
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_failed = 'FAILED' in stdout and 'test_normal_fail' in stdout
        has_passed = 'PASSED' in stdout and 'test_normal_fail' in stdout
        
        if has_failed:
            return "failed"
        elif has_passed:
            return "passed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_06_dynamic_xfail_during_setup():
    """O03 [A vs C vs D]: Test that adding xfail marker during setup phase (not call) works correctly."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_xfail_in_setup(request):
    if request.node.name == "test_xfail_in_setup":
        request.node.add_marker(pytest.mark.xfail(reason="setup-added"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_xfail_in_setup' in stdout
        has_failed = 'FAILED' in stdout and 'test_xfail_in_setup' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_07_multiple_dynamic_markers():
    """O05 [A vs B vs C vs D]: Test behavior when multiple xfail markers are added dynamically."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_multiple_dynamic_xfail(request):
    request.node.add_marker(pytest.mark.xfail(reason="first"))
    request.node.add_marker(pytest.mark.xfail(reason="second"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_multiple_dynamic_xfail' in stdout
        has_failed = 'FAILED' in stdout and 'test_multiple_dynamic_xfail' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_08_dynamic_xfail_with_raises():
    """O05 [A vs B vs C vs D]: Test dynamic xfail with specific exception type."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_raises(request):
    request.node.add_marker(pytest.mark.xfail(reason="raises", raises=AssertionError))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_dynamic_xfail_raises' in stdout
        has_failed = 'FAILED' in stdout and 'test_dynamic_xfail_raises' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_09_dynamic_xfail_non_assertion_error():
    """O05 [A vs B vs C vs D]: Test dynamic xfail with non-AssertionError failure."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_value_error(request):
    request.node.add_marker(pytest.mark.xfail(reason="value-error", raises=ValueError))
    raise ValueError("test error")
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_dynamic_xfail_value_error' in stdout
        has_failed = 'FAILED' in stdout and 'test_dynamic_xfail_value_error' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_10_runxfail_option():
    """O04 [A vs B vs C vs D]: Test that --runxfail option works with dynamic xfail markers."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_runxfail(request):
    request.node.add_marker(pytest.mark.xfail(reason="dynamic"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        # Run with --runxfail to see if it passes
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '--runxfail', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_passed = 'PASSED' in stdout and 'test_dynamic_xfail_runxfail' in stdout
        has_failed = 'FAILED' in stdout and 'test_dynamic_xfail_runxfail' in stdout
        
        if has_passed:
            return "passed"
        elif has_failed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_11_dynamic_xfail_in_teardown():
    """O03 [A vs C vs D]: Test behavior when xfail marker is added during teardown (should not affect current test)."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_xfail_in_teardown(request):
    assert False  # This will fail before teardown
def pytest_runtest_makereport(item, call):
    if item.name == "test_xfail_in_teardown" and call.when == "teardown":
        item.add_marker(pytest.mark.xfail(reason="teardown-added"))
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_failed = 'FAILED' in stdout and 'test_xfail_in_teardown' in stdout
        has_xfailed = 'XFAIL' in stdout and 'test_xfail_in_teardown' in stdout
        
        # Teardown addition shouldn't affect the current test's outcome
        if has_failed and not has_xfailed:
            return "failed"
        elif has_xfailed:
            return "xfailed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_12_no_exception_on_dynamic_add():
    """O03 [A vs B vs C vs D]: Test that adding xfail marker dynamically does not raise exceptions."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_no_exception(request):
    # This should not raise any exception
    request.node.add_marker(pytest.mark.xfail(reason="no-exception"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # Check if there's an internal pytest error/exception in stderr
        stderr = result.stderr
        has_internal_error = ('INTERNALERROR' in stderr or 
                            'Traceback' in stderr or 
                            'Exception' in stderr and 'test_dynamic_xfail_no_exception' not in stderr)
        
        if has_internal_error:
            return "internal_error"
        else:
            return "no_internal_error"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_13_dynamic_xfail_with_run_false():
    """O05 [A vs B vs C vs D]: Test dynamic xfail with run=False (should skip)."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
def test_dynamic_xfail_run_false(request):
    request.node.add_marker(pytest.mark.xfail(reason="run-false", run=False))
    assert True  # Should be skipped, not executed
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_skipped = 'SKIPPED' in stdout and 'test_dynamic_xfail_run_false' in stdout
        has_passed = 'PASSED' in stdout and 'test_dynamic_xfail_run_false' in stdout
        
        if has_skipped:
            return "skipped"
        elif has_passed:
            return "passed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_14_static_and_dynamic_combined():
    """PRESERVE [A vs B vs C vs D]: Test behavior when both static and dynamic xfail markers are present."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
@pytest.mark.xfail(reason="static")
def test_static_and_dynamic(request):
    request.node.add_marker(pytest.mark.xfail(reason="dynamic"))
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_static_and_dynamic' in stdout
        has_failed = 'FAILED' in stdout and 'test_static_and_dynamic' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


def probe_15_dynamic_xfail_in_fixture():
    """O05 [A vs B vs C vs D]: Test dynamic xfail added from within a fixture."""
    import tempfile
    import os
    import subprocess
    import sys
    
    test_content = '''import pytest
@pytest.fixture
def xfail_fixture(request):
    request.node.add_marker(pytest.mark.xfail(reason="from-fixture"))

def test_with_xfail_fixture(xfail_fixture):
    assert False
'''
    
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_content)
        temp_path = f.name
    
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', '-v', temp_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        stdout = result.stdout + result.stderr
        has_xfailed = 'XFAIL' in stdout and 'test_with_xfail_fixture' in stdout
        has_failed = 'FAILED' in stdout and 'test_with_xfail_fixture' in stdout
        
        if has_xfailed and not has_failed:
            return "xfailed"
        elif has_failed and not has_xfailed:
            return "failed"
        else:
            return "other"
    except (subprocess.TimeoutExpired, OSError, subprocess.SubprocessError):
        return "error"
    finally:
        os.unlink(temp_path)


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
