import sys
import tempfile
import os
import subprocess
import textwrap

def probe_01_evaluate_xfail_marks_static():
    """O01: evaluate_xfail_marks should return an Xfail instance when item.iter_markers(name="xfail") returns static markers"""
    # We can't import pytest internals directly in probes, so we'll use subprocess to run a test
    # and capture the behavior indirectly via test outcome
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.mark.xfail(reason="static xfail")
        def test_static():
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            # Look for xfailed status in output
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'has_xfailed': 'xfailed' in output.lower() or 'XFAIL' in output,
                'has_failed': 'FAILED' in output or 'failed' in output.lower()
            }
        finally:
            os.unlink(f.name)

def probe_02_evaluate_xfail_marks_dynamic():
    """O01: evaluate_xfail_marks should return an Xfail instance when item.iter_markers(name="xfail") returns dynamic markers"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic(request):
            mark = pytest.mark.xfail(reason="dynamic xfail")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'has_xfailed': 'xfailed' in output.lower() or 'XFAIL' in output,
                'has_failed': 'FAILED' in output or 'failed' in output.lower(),
                'output_lines': len(output.splitlines())
            }
        finally:
            os.unlink(f.name)

def probe_03_pytest_runtest_makereport_no_exception():
    """O03: pytest_runtest_makereport should not raise an exception when an xfail marker is added dynamically"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_no_exception(request):
            mark = pytest.mark.xfail(reason="dynamic xfail")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            # If it raises an exception internally, pytest will show error traceback
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'stderr_contains_exception': 'Exception' in result.stderr or 'Error' in result.stderr,
                'exit_code_indicates_failure': result.returncode != 0 and result.returncode != 5,  # 5 is xfail exit code
                'output_contains_traceback': 'Traceback' in output
            }
        finally:
            os.unlink(f.name)

def probe_04_pytest_runtest_makereport_sets_wasxfail_on_fail():
    """O02: pytest_runtest_makereport should set rep.wasxfail when test fails and evaluate_xfail_marks returned Xfail"""
    # This probe checks if the test is reported as xfailed (which requires rep.wasxfail to be set)
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_wasxfail(request):
            mark = pytest.mark.xfail(reason="dynamic xfail")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', '--strict-markers', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'output_contains_xfail_indicator': 'XFAIL' in output or 'xfailed' in output.lower(),
                'output_contains_fail_indicator': 'FAILED' in output or 'failed' in output.lower(),
                'full_output_length': len(output)
            }
        finally:
            os.unlink(f.name)

def probe_05_static_xfail_preserved():
    """PRESERVE: The behavior of statically marked xfail tests must be preserved"""
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.mark.xfail(reason="preserved static xfail")
        def test_preserved_static():
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'static_xfail_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'not_failed': 'FAILED' not in output and 'failed' not in output.lower(),
                'exit_code': result.returncode
            }
        finally:
            os.unlink(f.name)

def probe_06_dynamic_xfail_restored():
    """O05: The behavior of dynamically added xfail markers in pytest 5.x must be restored"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_restored_dynamic(request):
            mark = pytest.mark.xfail(reason="restored dynamic xfail")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'dynamic_restored_as_xfail': 'XFAIL' in output or 'xfailed' in output.lower(),
                'not_reported_as_fail': 'FAILED' not in output and 'failed' not in output.lower(),
                'output_contains_reason': 'xfail' in output.lower() or 'reason' in output.lower()
            }
        finally:
            os.unlink(f.name)

def probe_07_dynamic_xfail_with_conditional():
    """O01: evaluate_xfail_marks should handle dynamic markers with conditions"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_conditional(request):
            # Add conditional xfail
            mark = pytest.mark.xfail(condition=True, reason="conditional dynamic xfail")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'conditional_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'output_lines': len(output.splitlines())
            }
        finally:
            os.unlink(f.name)

def probe_08_dynamic_xfail_with_run():
    """O01: evaluate_xfail_marks should handle dynamic markers with run=False"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_run_false(request):
            # Add xfail with run=False (should skip, not xfail)
            mark = pytest.mark.xfail(run=False, reason="run false dynamic")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'run_false_dynamic_works': 'SKIPPED' in output or 'skipped' in output.lower(),
                'not_xfailed': 'XFAIL' not in output and 'xfailed' not in output.lower(),
                'not_failed': 'FAILED' not in output and 'failed' not in output.lower()
            }
        finally:
            os.unlink(f.name)

def probe_09_multiple_dynamic_markers():
    """O01: evaluate_xfail_marks should handle multiple dynamic markers"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_multiple_dynamic(request):
            # Add multiple xfail markers (should be handled)
            mark1 = pytest.mark.xfail(reason="first dynamic")
            mark2 = pytest.mark.xfail(reason="second dynamic")
            request.node.add_marker(mark1)
            request.node.add_marker(mark2)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'multiple_dynamic_handled': 'XFAIL' in output or 'xfailed' in output.lower(),
                'output_contains_multiple_reasons': output.lower().count('dynamic') >= 2
            }
        finally:
            os.unlink(f.name)

def probe_10_dynamic_xfail_passing_test():
    """O05: Dynamic xfail on passing test should be XPASS (not xfailed)"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_xfail_passing(request):
            mark = pytest.mark.xfail(reason="dynamic xfail passing")
            request.node.add_marker(mark)
            # This passes, so should be XPASS
            assert True
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'passing_dynamic_is_xpass': 'XPASS' in output or 'xpassed' in output.lower(),
                'not_xfailed': 'XFAIL' not in output and 'xfailed' not in output.lower(),
                'not_failed': 'FAILED' not in output and 'failed' not in output.lower()
            }
        finally:
            os.unlink(f.name)

def probe_11_static_and_dynamic_combined():
    """PRESERVE: Static and dynamic markers should coexist without conflict"""
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.mark.xfail(reason="static reason")
        def test_static_and_dynamic(request):
            mark = pytest.mark.xfail(reason="dynamic reason")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'combined_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'output_contains_both_reasons': 'static' in output.lower() and 'dynamic' in output.lower(),
                'not_failed': 'FAILED' not in output and 'failed' not in output.lower()
            }
        finally:
            os.unlink(f.name)

def probe_12_dynamic_xfail_in_setup():
    """O03: No exception when dynamic xfail added in setup phase"""
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.fixture(autouse=True)
        def add_xfail_marker(request):
            mark = pytest.mark.xfail(reason="xfail from setup")
            request.node.add_marker(mark)
        
        def test_with_setup_xfail():
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'setup_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'no_exception_in_setup': 'Exception' not in result.stderr and 'Error' not in result.stderr,
                'exit_code_ok_for_xfail': result.returncode in [0, 5]  # 0 for success, 5 for xfail
            }
        finally:
            os.unlink(f.name)

def probe_13_dynamic_xfail_with_strict():
    """O02: rep.wasxfail should be set even with --strict-markers"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_strict(request):
            mark = pytest.mark.xfail(reason="strict dynamic")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', '--strict-markers', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'strict_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'strict_mode_does_not_break': result.returncode != 4  # 4 is pytest strict error code
            }
        finally:
            os.unlink(f.name)

def probe_14_dynamic_xfail_with_verbose():
    """O01: evaluate_xfail_marks should work with verbose output"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_verbose(request):
            mark = pytest.mark.xfail(reason="verbose dynamic")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-vv', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'verbose_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'verbose_output_contains_reason': 'verbose dynamic' in output.lower(),
                'output_length': len(output)
            }
        finally:
            os.unlink(f.name)

def probe_15_dynamic_xfail_with_custom_reason():
    """O01: evaluate_xfail_marks should handle custom reasons properly"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_custom_reason(request):
            mark = pytest.mark.xfail(reason="custom reason with spaces and symbols!")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'custom_reason_handled': 'XFAIL' in output or 'xfailed' in output.lower(),
                'reason_appears_in_output': 'custom reason' in output.lower(),
                'symbols_in_reason_preserved': '!' in output
            }
        finally:
            os.unlink(f.name)

def probe_16_dynamic_xfail_in_class():
    """PRESERVE: Dynamic xfail should work inside test classes"""
    test_code = textwrap.dedent("""
        import pytest
        
        class TestClass:
            def test_dynamic_in_class(self, request):
                mark = pytest.mark.xfail(reason="class dynamic")
                request.node.add_marker(mark)
                assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'class_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'class_context_preserved': 'TestClass' in output or 'test_dynamic_in_class' in output
            }
        finally:
            os.unlink(f.name)

def probe_17_dynamic_xfail_with_parametrize():
    """O05: Dynamic xfail should work with parametrized tests"""
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.mark.parametrize("value", [1, 2])
        def test_dynamic_parametrize(request, value):
            mark = pytest.mark.xfail(reason=f"param {value}")
            request.node.add_marker(mark)
            assert value == 3
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'parametrize_dynamic_works': output.lower().count('xfailed') >= 2,
                'all_params_xfailed': 'XFAIL' in output and output.count('XFAIL') >= 2
            }
        finally:
            os.unlink(f.name)

def probe_18_dynamic_xfail_with_exception():
    """O03: No exception when dynamic xfail added and test raises exception"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_exception(request):
            mark = pytest.mark.xfail(reason="exception dynamic")
            request.node.add_marker(mark)
            raise ValueError("test exception")
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'exception_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'exception_handled_gracefully': 'ValueError' not in output or 'ERROR' not in output,
                'no_unexpected_errors': 'Exception' not in result.stderr and 'Traceback' not in result.stderr
            }
        finally:
            os.unlink(f.name)

def probe_19_static_xfail_with_run_true():
    """PRESERVE: Static xfail with run=True should work (default behavior)"""
    test_code = textwrap.dedent("""
        import pytest
        
        @pytest.mark.xfail(run=True, reason="run true static")
        def test_static_run_true():
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'static_run_true_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'run_true_is_default': result.returncode in [0, 5]
            }
        finally:
            os.unlink(f.name)

def probe_20_dynamic_xfail_with_strict_config():
    """O03: No exception with strict configuration and dynamic xfail"""
    test_code = textwrap.dedent("""
        import pytest
        
        def test_dynamic_strict_config(request):
            mark = pytest.mark.xfail(strict=True, reason="strict config dynamic")
            request.node.add_marker(mark)
            assert False
    """)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write(test_code)
        f.flush()
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'pytest', '-v', '--tb=no', f.name],
                capture_output=True,
                text=True,
                timeout=30
            )
            output = result.stdout + result.stderr
            return {
                'returncode': result.returncode,
                'strict_config_dynamic_works': 'XFAIL' in output or 'xfailed' in output.lower(),
                'strict_config_handled': 'strict' in output.lower() or 'STRICT' in output
            }
        finally:
            os.unlink(f.name)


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
