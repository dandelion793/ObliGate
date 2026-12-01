import os
import tempfile
import shutil
import subprocess
import sys
from pathlib import Path

def probe_1_recursive_ignores_paths():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path during recursive scanning.
    O02: expand_modules should pass ignore_paths patterns to _is_ignored_file via ignore_list_paths_re.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re patterns.
    O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    O06: When --recursive=y is used, files matching ignore-paths patterns should be excluded."""
    # Create a temporary directory structure mimicking the bug report
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create src/gen/ directory with generated files
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create a simple generated Python file that should be ignored
        about_py = gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create a regular Python file that should NOT be ignored
        region_selection_py = src_dir / "region_selection.py"
        region_selection_py.write_text('def test_function():\n    x = 1\n    y = 2\n    z = 3\n    w = 4\n    v = 5\n    u = 6\n    t = 7\n    s = 8\n    r = 9\n    q = 10\n    p = 11\n    o = 12\n    n = 13\n    m = 14\n    l = 15\n    k = 16\n    j = 17\n')
        
        # Create pyproject.toml with ignore-paths configuration
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  # Auto generated
  "^src/gen/.*$",
]
''')
        
        # Run pylint with --recursive=y on src/ directory
        # We capture the output to see if src/gen/about.py is processed
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # Return the stderr and stdout to observe behavior
            # The key observation is whether src/gen/about.py appears in output
            output = result.stdout + result.stderr
            
            # Look for evidence that src/gen/about.py was processed (should NOT be there)
            # and that region_selection.py was processed (should be there)
            has_gen_file = "src/gen/about.py" in output
            has_region_file = "region_selection.py" in output
            
            # Return structured observation - we want to know if the ignore-paths worked
            return {
                "exit_code": result.returncode,
                "has_gen_file_in_output": has_gen_file,
                "has_region_file_in_output": has_region_file,
                "output_contains_errors": "R0914" in output or "too-many-locals" in output.lower(),
                "full_output_length": len(output)
            }
        except subprocess.TimeoutExpired:
            return {"error": "timeout", "exit_code": -1}
        except FileNotFoundError:
            return {"error": "pylint not found", "exit_code": -2}
        except Exception as e:
            return {"error": str(e), "exit_code": -3}

def probe_2_recursive_n_ignores_paths():
    """PRESERVE: ignore-paths should work with --recursive=n (the existing behavior that must be preserved).
    O04: Existing behavior of ignoring files based on basename and patterns must be preserved.
    O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning."""
    # Test the non-recursive case to ensure it still works
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create src/gen/ directory with generated files
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create generated Python file
        about_py = gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create regular Python file
        region_selection_py = src_dir / "region_selection.py"
        region_selection_py.write_text('def test_function():\n    x = 1\n    y = 2\n')
        
        # Create pyproject.toml with ignore-paths
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  "^src/gen/.*$",
]
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=n", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_gen_file = "src/gen/about.py" in output
            has_region_file = "region_selection.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_gen_file_in_output": has_gen_file,
                "has_region_file_in_output": has_region_file,
                "mode": "recursive=n"
            }
        except Exception as e:
            return {"error": str(e), "mode": "recursive=n"}

def probe_3_direct_file_args_ignore_paths():
    """O05: ignore-paths configuration must work for direct file arguments.
    O06: Files matching ignore-paths patterns should be excluded from modules to be checked."""
    # Test with direct file arguments (not recursive) to ensure ignore-paths works
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create src/gen/ directory
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create generated Python file
        about_py = gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create regular Python file
        region_selection_py = src_dir / "region_selection.py"
        region_selection_py.write_text('def test_function():\n    pass\n')
        
        # Create pyproject.toml with ignore-paths
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  "^src/gen/.*$",
]
''')
        
        try:
            # Run pylint on specific files (direct file arguments)
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "src/region_selection.py", "src/gen/about.py"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_gen_file = "src/gen/about.py" in output
            has_region_file = "region_selection.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_gen_file_in_output": has_gen_file,
                "has_region_file_in_output": has_region_file,
                "mode": "direct_files"
            }
        except Exception as e:
            return {"error": str(e), "mode": "direct_files"}

def probe_4_ignore_paths_regex_matching():
    """O03: _is_ignored_file should return True for files matching ignore_list_paths_re patterns.
    Tests that the regex "^src/gen/.*$" correctly matches "src/gen/about.py"."""
    # This probe tests the core regex matching behavior in isolation
    # We'll create a minimal scenario that exercises the pattern matching
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create the exact directory structure from the bug report
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        about_py = gen_dir / "about.py"
        about_py.write_text('# Auto-generated file\npass\n')
        
        # Create pyproject.toml with the exact ignore-paths from the report
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  # Auto generated
  "^src/gen/.*$",
]
''')
        
        try:
            # Run pylint with recursive=y to trigger the path-based ignoring logic
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            
            # Key observation: if ignore-paths works, src/gen/about.py should NOT appear in output
            # But src/region_selection.py should appear if we add it
            region_py = src_dir / "region_selection.py"
            region_py.write_text('def f():\n    x=1\n    y=2\n    z=3\n    a=4\n    b=5\n    c=6\n    d=7\n    e=8\n    f=9\n    g=10\n    h=11\n    i=12\n    j=13\n    k=14\n    l=15\n    m=16\n    n=17\n')
            
            # Re-run to get more definitive output
            result2 = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output2 = result2.stdout + result2.stderr
            has_gen_about = "src/gen/about.py" in output2
            has_region_selection = "region_selection.py" in output2
            
            return {
                "exit_code": result2.returncode,
                "gen_about_matched": has_gen_about,
                "region_selection_matched": has_region_selection,
                "regex_test": "src/gen/about.py" if has_gen_about else "NOT src/gen/about.py"
            }
        except Exception as e:
            return {"error": str(e)}

def probe_5_ignore_paths_with_different_pattern():
    """O03: _is_ignored_file should return True for files matching any pattern in ignore_list_paths_re.
    Tests a variant pattern that should also work."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create src/gen/ directory
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create generated Python file
        about_py = gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create pyproject.toml with a different but equivalent regex pattern
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  "src/gen/",
]
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_gen_file = "src/gen/about.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_gen_file_in_output": has_gen_file,
                "pattern_used": "src/gen/",
                "test_type": "different_pattern"
            }
        except Exception as e:
            return {"error": str(e), "test_type": "different_pattern"}

def probe_6_baseline_no_ignore_paths():
    """PRESERVE: Baseline behavior without ignore-paths configuration.
    O04: Existing behavior must be preserved when ignore-paths is not configured."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create src/gen/ directory
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create generated Python file
        about_py = gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create regular Python file
        region_selection_py = src_dir / "region_selection.py"
        region_selection_py.write_text('def test_function():\n    pass\n')
        
        # No pyproject.toml - test baseline behavior
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_gen_file = "src/gen/about.py" in output
            has_region_file = "region_selection.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_gen_file_in_output": has_gen_file,
                "has_region_file_in_output": has_region_file,
                "baseline": True
            }
        except Exception as e:
            return {"error": str(e), "baseline": True}

def probe_7_ignore_paths_with_subdirectory():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    Tests that the full path matching works correctly with subdirectories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create more complex directory structure: src/gen/subdir/
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        subdir = gen_dir / "subdir"
        subdir.mkdir()
        
        # Create file in subdirectory that should be ignored
        nested_py = subdir / "nested.py"
        nested_py.write_text('class Nested:\n    pass\n')
        
        # Create pyproject.toml with pattern that should match nested files
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  "^src/gen/.*$",
]
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_nested_file = "src/gen/subdir/nested.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_nested_file_in_output": has_nested_file,
                "nested_path": "src/gen/subdir/nested.py",
                "test_type": "subdirectory_matching"
            }
        except Exception as e:
            return {"error": str(e), "test_type": "subdirectory_matching"}

def probe_8_ignore_paths_case_sensitivity():
    """O03: _is_ignored_file should return True for files matching patterns.
    Tests case sensitivity of the regex matching."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create src/ directory
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create SRC/GEN/ directory (uppercase) to test case sensitivity
        upper_gen_dir = src_dir / "SRC" / "GEN"
        upper_gen_dir.mkdir(parents=True)
        
        # Create generated Python file
        about_py = upper_gen_dir / "about.py"
        about_py.write_text('class Ui_AboutAutoSplitWidget:\n    pass\n')
        
        # Create pyproject.toml with case-sensitive pattern
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text('''[tool.pylint.MASTER]
ignore-paths = [
  "^src/gen/.*$",
]
''')
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pylint", "--recursive=y", "src/"],
                cwd=tmp_path,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            output = result.stdout + result.stderr
            has_uppercase_file = "SRC/GEN/about.py" in output or "src/SRC/GEN/about.py" in output
            
            return {
                "exit_code": result.returncode,
                "has_uppercase_file_in_output": has_uppercase_file,
                "test_type": "case_sensitivity",
                "pattern": "^src/gen/.*$"
            }
        except Exception as e:
            return {"error": str(e), "test_type": "case_sensitivity"}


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
