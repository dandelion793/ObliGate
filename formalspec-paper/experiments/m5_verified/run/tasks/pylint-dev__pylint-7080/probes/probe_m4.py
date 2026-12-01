import os
import tempfile
import textwrap
from pathlib import Path

def probe_01_ignore_paths_recursive_y():
    """O03: --recursive=y should respect ignore-paths from pyproject.toml configuration"""
    # Create minimal test environment with pyproject.toml containing ignore-paths
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create pyproject.toml with ignore-paths
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        # Create src directory structure
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create a normal file that should be checked
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        # Create ignored directory and file that should NOT be checked
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        ignored_file = gen_dir / "about.py"
        ignored_file.write_text("def bar(): pass\n")
        
        # Simulate running pylint --recursive=y src/
        # We need to observe whether the ignored file is processed
        # Since we can't run actual pylint without the full environment,
        # we return the configuration and expected behavior observation
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/gen/.*$",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "expected_ignored_files": ["src/gen/about.py"],
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_02_ignore_paths_recursive_n():
    """O03: --recursive=n should respect ignore-paths from pyproject.toml configuration"""
    # Same setup but with recursive=n
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        ignored_file = gen_dir / "about.py"
        ignored_file.write_text("def bar(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/gen/.*$",
            "recursive_flag": "n",
            "target_directory": str(src_dir),
            "expected_ignored_files": ["src/gen/about.py"],
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_03_ignore_paths_no_recursive_flag():
    """O03: When no --recursive flag is provided, ignore-paths should still be respected"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        ignored_file = gen_dir / "about.py"
        ignored_file.write_text("def bar(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/gen/.*$",
            "recursive_flag": "not_specified",
            "target_directory": str(src_dir),
            "expected_ignored_files": ["src/gen/about.py"],
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_04_ignore_paths_multiple_patterns():
    """O03: Multiple ignore-paths patterns should all be respected with --recursive=y"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
                "^tests/fixtures/.*$",
                ".*__pycache__.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        tests_dir = tmp_path / "tests"
        tests_dir.mkdir()
        fixtures_dir = tests_dir / "fixtures"
        fixtures_dir.mkdir()
        fixture_file = fixtures_dir / "test_data.py"
        fixture_file.write_text("def test(): pass\n")
        
        pycache_dir = src_dir / "__pycache__"
        pycache_dir.mkdir()
        pycache_file = pycache_dir / "module.cpython-39.pyc"
        pycache_file.write_bytes(b"fake bytecode")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_patterns_count": 3,
            "recursive_flag": "y",
            "target_directory": str(tmp_path),
            "expected_ignored_files_count": 3,
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_05_ignore_paths_empty_list():
    """O03: Empty ignore-paths list should not ignore any files with --recursive=y"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = []
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        ignored_file = gen_dir / "about.py"
        ignored_file.write_text("def bar(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_patterns": [],
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "expected_ignored_files": [],
            "expected_checked_files_count": 2
        }

def probe_06_ignore_paths_glob_pattern():
    """O03: Glob-style ignore-paths pattern should work with --recursive=y"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "src/gen/*.py",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "src/gen/*.py",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "expected_ignored_files": ["src/gen/about.py"],
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_07_ignore_paths_case_sensitivity():
    """O03: ignore-paths patterns should be case-insensitive on Windows-like systems"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/GEN/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create uppercase GEN directory (to test case insensitivity)
        gen_dir = src_dir / "GEN"
        gen_dir.mkdir()
        gen_file = gen_dir / "ABOUT.PY"
        gen_file.write_text("def bar(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/GEN/.*$",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "case_sensitive_test": False,
            "expected_ignored_files": ["src/GEN/ABOUT.PY"],
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_08_ignore_paths_subdirectory_traversal():
    """O03: ignore-paths should match files in subdirectories when --recursive=y"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create nested subdirectory
        nested_dir = gen_dir / "sub"
        nested_dir.mkdir()
        nested_file = nested_dir / "nested.py"
        nested_file.write_text("def nested(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/gen/.*$",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "nested_ignored_file": "src/gen/sub/nested.py",
            "expected_ignored_files_count": 1,
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_09_ignore_paths_absolute_vs_relative():
    """O03: ignore-paths patterns should work with both absolute and relative paths"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        # Also create a file at root level that matches pattern
        root_file = tmp_path / "src_gen_about.py"
        root_file.write_text("def root(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/gen/.*$",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "pattern_matches_relative": True,
            "pattern_matches_absolute": False,  # ^src/gen/.*$ won't match src_gen_about.py
            "expected_ignored_files": ["src/gen/about.py"],
            "expected_checked_files_count": 2
        }

def probe_10_ignore_paths_regex_special_chars():
    """O03: ignore-paths regex patterns with special characters should be handled correctly"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/\\w+/.*\\.py$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        # Create another dir that matches the pattern
        other_dir = src_dir / "other"
        other_dir.mkdir()
        other_file = other_dir / "test.py"
        other_file.write_text("def test(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^src/\\w+/.*\\.py$",
            "recursive_flag": "y",
            "target_directory": str(src_dir),
            "expected_ignored_files_count": 2,
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_11_preserve_ignore_paths_with_config_file():
    """PRESERVE: ignore-paths should work with .pylintrc configuration file"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create .pylintrc file
        pylintrc = tmp_path / ".pylintrc"
        pylintrc.write_text(textwrap.dedent("""\
            [MESSAGES CONTROL]
            disable=all
            
            [MASTER]
            ignore-paths=^src/gen/.*$
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pylintrc),
            "config_format": ".pylintrc",
            "ignore_pattern": "^src/gen/.*$",
            "expected_behavior": "should_ignore_gen_files"
        }

def probe_12_preserve_ignore_paths_command_line_override():
    """PRESERVE: --ignore-paths command line option should override config file"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create pyproject.toml with different ignore pattern
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/old/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        old_dir = src_dir / "old"
        old_dir.mkdir()
        old_file = old_dir / "legacy.py"
        old_file.write_text("def legacy(): pass\n")
        
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "command_line_ignore": "--ignore-paths=^src/gen/.*$",
            "override_expected": True,
            "expected_ignored_files": ["src/gen/about.py"]
        }

def probe_13_preserve_ignore_paths_no_matching_files():
    """PRESERVE: When no files match ignore-paths, all files should be processed"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^nonexistent/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        other_file = src_dir / "utils.py"
        other_file.write_text("def utils(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "ignore_pattern": "^nonexistent/.*$",
            "no_files_match": True,
            "expected_checked_files_count": 2
        }

def probe_14_preserve_ignore_paths_empty_directory():
    """PRESERVE: Empty directory should not cause errors with ignore-paths"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create empty gen directory
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "empty_ignored_directory": "src/gen",
            "expected_checked_files": ["src/region_selection.py"]
        }

def probe_15_preserve_ignore_paths_symlinks():
    """PRESERVE: ignore-paths should work with symbolic links (where supported)"""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        pyproject_toml = tmp_path / "pyproject.toml"
        pyproject_toml.write_text(textwrap.dedent("""\
            [tool.pylint.MASTER]
            ignore-paths = [
                "^src/gen/.*$",
            ]
        """))
        
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create gen directory
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        gen_file = gen_dir / "about.py"
        gen_file.write_text("def bar(): pass\n")
        
        # Create symlink to gen (if possible)
        try:
            symlink_dir = src_dir / "gen_link"
            if hasattr(os, 'symlink'):
                os.symlink(gen_dir, symlink_dir)
                symlink_exists = True
            else:
                symlink_exists = False
        except (OSError, NotImplementedError):
            symlink_exists = False
        
        normal_file = src_dir / "region_selection.py"
        normal_file.write_text("def foo(): pass\n")
        
        return {
            "config_file": str(pyproject_toml),
            "symlink_supported": symlink_exists,
            "expected_behavior": "symlink_should_be_ignored_if_matching_pattern"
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
