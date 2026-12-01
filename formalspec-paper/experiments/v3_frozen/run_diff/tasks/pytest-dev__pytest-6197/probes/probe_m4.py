import os
import sys
import tempfile
import subprocess
import shutil
from pathlib import Path

def probe_01_standalone_init_py():
    """O01: pytest should skip standalone __init__.py files not in package contexts.
    Creates a directory with only __init__.py and runs pytest collection.
    Returns the stderr output containing collection errors if any."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create standalone __init__.py (no other files in directory)
        init_path = Path(tmpdir) / "foobar" / "__init__.py"
        init_path.parent.mkdir()
        init_path.write_text("assert False\n")
        
        # Run pytest collection (not execution) to see if it tries to import __init__.py
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        return result.stderr + result.stdout

def probe_02_package_with_init_py():
    """O04: pytest should still collect __init__.py files in proper packages (with other modules).
    Creates a package with __init__.py and test module, checks collection behavior."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg_dir = Path(tmpdir) / "mypackage"
        pkg_dir.mkdir()
        
        # Create __init__.py and test module
        (pkg_dir / "__init__.py").write_text("")
        (pkg_dir / "test_module.py").write_text("def test_foo(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(pkg_dir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # Look for evidence that both the package and test were collected
        has_package = "Package" in output and "mypackage" in output
        has_test = "test_module.py" in output and "test_foo" in output
        return {"has_package": has_package, "has_test": has_test, "output": output}

def probe_03_init_py_in_python_files_config():
    """O05: pytest should respect explicit python_files configuration including __init__.py.
    Tests with custom python_files setting that includes __init__.py."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create pyproject.toml with python_files = ["__init__.py", "test_*.py"]
        pyproject_path = Path(tmpdir) / "pyproject.toml"
        pyproject_path.write_text("""[tool.pytest.ini_options]
python_files = ["__init__.py", "test_*.py"]
""")
        
        # Create standalone __init__.py
        init_path = Path(tmpdir) / "standalone.py"
        init_path.write_text("assert False\n")  # This won't be collected since name doesn't match
        
        # Create __init__.py file
        init_path = Path(tmpdir) / "__init__.py"
        init_path.write_text("assert False\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # Should attempt to collect __init__.py due to config
        return {"attempts_init_collection": "__init__.py" in output, "output": output}

def probe_04_init_py_import_error_handling():
    """O06: Invalid __init__.py files should be silently skipped, not cause collection failures.
    Returns whether collection completes successfully despite failing __init__.py."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create problematic __init__.py
        init_path = Path(tmpdir) / "problem" / "__init__.py"
        init_path.parent.mkdir()
        init_path.write_text("assert False\n")
        
        # Create a valid test file
        (Path(tmpdir) / "test_valid.py").write_text("def test_ok(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        # Success means collection didn't crash on __init__.py import error
        return {
            "returncode": result.returncode,
            "stderr_contains_assertion": "AssertionError" in result.stderr,
            "stdout_contains_collected": "collected" in result.stdout,
            "error_count": result.stdout.count("ERROR") + result.stdout.count("error")
        }

def probe_05_path_matches_patterns_default():
    """O03: path_matches_patterns should not include __init__.py by default in patterns.
    Tests pattern matching behavior with default configuration."""
    # This requires inspecting the internal function, but we can test its effect
    # by checking what files pytest attempts to collect in a directory with various files
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create various files
        (tmp_path / "test_normal.py").write_text("def test_a(): pass\n")
        (tmp_path / "__init__.py").write_text("assert False\n")
        (tmp_path / "module.py").write_text("def foo(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # With correct behavior, __init__.py should not be collected unless in package context
        # Since this is standalone, it shouldn't appear in collection list
        return {
            "init_in_collection": "__init__.py" in output and "collected" in output,
            "test_normal_collected": "test_normal.py" in output,
            "output": output
        }

def probe_06_explicit_init_py_collection():
    """PRESERVE: Explicitly specified __init__.py files should still be collected when passed as args.
    Tests pytest <path> where <path> is __init__.py directly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        init_path = Path(tmpdir) / "__init__.py"
        init_path.write_text("def test_in_init(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", str(init_path), "--collect-only"],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "explicit_init_collected": "test_in_init" in output or "__init__.py" in output,
            "returncode": result.returncode,
            "output": output
        }

def probe_07_nested_package_structure():
    """PRESERVE: Nested packages with __init__.py should work correctly.
    Tests multi-level package structure."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        # Create nested package: pkg/subpkg/__init__.py
        (base / "pkg" / "subpkg").mkdir(parents=True)
        (base / "pkg" / "__init__.py").write_text("")
        (base / "pkg" / "subpkg" / "__init__.py").write_text("")
        (base / "pkg" / "subpkg" / "test_inner.py").write_text("def test_nested(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(base / "pkg")],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "nested_packages_collected": "subpkg" in output and "test_nested" in output,
            "output": output
        }

def probe_08_empty_init_py_in_package():
    """PRESERVE: Empty __init__.py in packages should be handled gracefully.
    Tests package with empty __init__.py and no tests inside."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "empty_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")  # Empty
        (pkg / "conftest.py").write_text("")  # Empty conftest
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(pkg)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "empty_init_handled": result.returncode == 0 or "collected 0 items" in output,
            "output": output
        }

def probe_09_init_py_with_syntax_error():
    """O06 [A vs B vs D]: Different patches handle syntax errors in __init__.py differently.
    Tests __init__.py with syntax error (not just assertion)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "syntax_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("invalid python syntax\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            "returncode": result.returncode,
            "stderr_contains_syntax": "SyntaxError" in result.stderr,
            "collection_continues": "collected" in result.stdout or result.returncode == 0,
            "output": result.stdout + result.stderr
        }

def probe_10_init_py_in_non_package_dir():
    """O01 [A vs B vs C vs D]: Standalone __init__.py in non-package directory behavior.
    Tests __init__.py at top level with no other files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        init_path = Path(tmpdir) / "__init__.py"
        init_path.write_text("assert False\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # Correct behavior: should not try to collect top-level __init__.py
        return {
            "top_level_init_attempted": "__init__.py" in output and "collected" in output,
            "returncode": result.returncode,
            "output": output
        }

def probe_11_init_py_with_test_functions():
    """O04 [A vs B vs C vs D]: __init__.py containing test functions should be collected in packages.
    Tests package where __init__.py itself contains test functions."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "test_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("def test_in_init(): assert True\n")
        (pkg / "test_other.py").write_text("def test_outside(): assert True\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(pkg)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "test_in_init_collected": "test_in_init" in output,
            "test_other_collected": "test_other.py" in output,
            "output": output
        }

def probe_12_python_files_customization():
    """O05 [C vs others]: Patch C modifies path_matches_patterns to always include __init__.py.
    Tests behavior with custom python_files that excludes __init__.py."""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create pyproject.toml that excludes __init__.py
        pyproject_path = Path(tmpdir) / "pyproject.toml"
        pyproject_path.write_text("""[tool.pytest.ini_options]
python_files = ["test_*.py"]
""")
        
        # Create __init__.py and test file
        (Path(tmpdir) / "__init__.py").write_text("assert False\n")
        (Path(tmpdir) / "test_normal.py").write_text("def test_ok(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(tmpdir)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # With patch C, __init__.py would be collected even when excluded from python_files
        return {
            "init_collected_despite_exclusion": "__init__.py" in output and "test_normal.py" in output,
            "only_test_collected": "test_normal.py" in output and "__init__.py" not in output,
            "output": output
        }

def probe_13_package_collect_method_behavior():
    """O02 [B vs D]: Different approaches to when _mount_obj_if_needed is called.
    Tests collection behavior with package containing only __init__.py (no other modules)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "minimal_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(pkg)],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        # Should collect the package but not crash on import
        return {
            "package_collected": "Package" in output and "minimal_pkg" in output,
            "init_module_collected": "__init__.py" in output,
            "returncode": result.returncode,
            "output": output
        }

def probe_14_init_py_import_mode_interaction():
    """O06 [A vs others]: Different import error handling strategies.
    Tests with --import-mode=importlib to see error propagation."""
    with tempfile.TemporaryDirectory() as tmpdir:
        pkg = Path(tmpdir) / "import_pkg"
        pkg.mkdir()
        (pkg / "__init__.py").write_text("assert False\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--import-mode=importlib", "--collect-only", str(pkg)],
            capture_output=True,
            text=True,
            timeout=30
        )
        return {
            "import_mode_effective": result.returncode == 0 or "collected" in result.stdout,
            "stderr_contains_assert": "AssertionError" in result.stderr,
            "output": result.stdout + result.stderr
        }

def probe_15_nested_init_py_collection():
    """O04 [A vs B vs C vs D]: Nested __init__.py files in multi-level packages.
    Tests deep nesting: a/b/c/__init__.py with tests in c/."""
    with tempfile.TemporaryDirectory() as tmpdir:
        base = Path(tmpdir)
        (base / "a" / "b" / "c").mkdir(parents=True)
        (base / "a" / "__init__.py").write_text("")
        (base / "a" / "b" / "__init__.py").write_text("")
        (base / "a" / "b" / "c" / "__init__.py").write_text("def test_deep(): pass\n")
        
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "--collect-only", str(base / "a")],
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout + result.stderr
        return {
            "deep_init_collected": "test_deep" in output,
            "all_levels_present": "a" in output and "b" in output and "c" in output,
            "output": output
        }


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
