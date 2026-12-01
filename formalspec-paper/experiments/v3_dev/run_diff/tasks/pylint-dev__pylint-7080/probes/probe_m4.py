import os
import tempfile
import shutil
from pathlib import Path

def probe_01_ignore_paths_recursive():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path during recursive scanning.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re patterns.
    O06: When --recursive=y is used, files matching ignore-paths should be excluded from modules to be checked.
    """
    # Create a temporary directory structure with src/gen/ files
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = Path(tmpdir) / "src"
        gen_dir = src_dir / "gen"
        gen_dir.mkdir(parents=True)
        
        # Create a Python file in src/gen/
        (gen_dir / "about.py").write_text("print('hello')")
        # Create a regular Python file in src/
        (src_dir / "region_selection.py").write_text("print('world')")
        
        # Simulate pylint configuration with ignore-paths = ["^src/gen/.*$"]
        # We need to test the actual expand_modules behavior, but since we can't call it directly
        # without the full pylint infrastructure, we test the public API path
        # The key observation is whether src/gen/about.py appears in the expanded modules list
        
        # Since we can't run pylint CLI directly in probes, we simulate the core logic
        # by importing and calling the relevant functions that would be used
        try:
            from pylint.lint.expand_modules import _is_ignored_file
            import re
            # Test _is_ignored_file with the pattern and file path
            ignore_list = []
            ignore_list_re = []
            ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
            
            # Test with full path - should return True for src/gen/about.py
            full_path = str(gen_dir / "about.py")
            # Normalize path separators for Windows compatibility
            normalized_path = str(Path(full_path).as_posix())
            
            result = _is_ignored_file(
                normalized_path,
                ignore_list,
                ignore_list_re,
                ignore_list_paths_re
            )
            return result
        except ImportError:
            return "import_error"

def probe_02_ignore_paths_direct_file():
    """O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    PRESERVE: Existing behavior of ignoring files based on basename patterns must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with direct file argument scenario
        ignore_list = []
        ignore_list_re = [re.compile(r".*test.*")]
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Test basename matching (should match due to ignore_list_re)
        result_basename = _is_ignored_file(
            "test_file.py",
            ignore_list,
            ignore_list_re,
            ignore_list_paths_re
        )
        
        # Test path matching (should not match for this file)
        result_path = _is_ignored_file(
            "src/regular.py",
            ignore_list,
            ignore_list_re,
            ignore_list_paths_re
        )
        
        return {"basename_match": result_basename, "path_match": result_path}
    except ImportError:
        return "import_error"

def probe_03_ignore_paths_empty_config():
    """O04: Existing behavior of ignoring files based on basename (ignore_list) and basename patterns (ignore_list_re) must be preserved.
    O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with empty ignore configurations
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = []
        
        # Should not ignore any file with empty configs
        result1 = _is_ignored_file("test.py", ignore_list, ignore_list_re, ignore_list_paths_re)
        result2 = _is_ignored_file("src/gen/test.py", ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return {"empty_config_test": result1, "empty_config_path": result2}
    except ImportError:
        return "import_error"

def probe_04_ignore_paths_basename_vs_path():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    O03 [D]: Patch D normalizes path separators for path pattern matching.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with Windows-style path separators vs POSIX
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src\\gen\\.*$")]
        
        # On Windows, paths use backslashes; on Unix, forward slashes
        # Patch D normalizes to POSIX style, so the pattern should match regardless
        windows_path = r"src\gen\about.py"
        posix_path = "src/gen/about.py"
        
        # Without normalization (original behavior), windows_path might not match ^src/gen/.*$
        # With normalization (Patch D), both should match the same pattern
        
        # Test with POSIX pattern against Windows path
        result_windows = _is_ignored_file(windows_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_posix = _is_ignored_file(posix_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return {"windows_path": result_windows, "posix_path": result_posix}
    except ImportError:
        return "import_error"

def probe_05_ignore_paths_complex_pattern():
    """O03 [A vs C]: Different patches may handle complex regex patterns differently.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with a more complex pattern that includes anchors and special chars
        ignore_list = []
        ignore_list_re = []
        # Pattern that should match src/gen/anything.py but not src/generator/anything.py
        ignore_list_paths_re = [re.compile(r"^src/gen/.*\.py$")]
        
        # Test cases
        test_cases = [
            "src/gen/about.py",
            "src/gen/design.py", 
            "src/generator/about.py",
            "src/gen/subdir/file.py",
            "other/gen/about.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_06_ignore_paths_case_sensitivity():
    """O03 [D]: Patch D's path normalization may affect case sensitivity handling.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test case sensitivity with path patterns
        ignore_list = []
        ignore_list_re = []
        # Pattern with lowercase
        ignore_list_paths_re = [re.compile(r"^src/GEN/.*$")]
        
        # Test with different case variations
        test_cases = [
            "src/GEN/about.py",
            "src/gen/about.py",
            "src/Gen/about.py",
            "SRC/gen/about.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_07_ignore_paths_nested_directory():
    """O06: When --recursive=y is used, files matching ignore-paths patterns should be excluded.
    O03 [A vs C]: Different patches may handle nested directories differently.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test deep nesting
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Test various nested paths
        test_cases = [
            "src/gen/about.py",
            "src/gen/subdir/about.py",
            "src/gen/subdir/deep/about.py",
            "src/other/gen/about.py",
            "gen/about.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_08_ignore_paths_absolute_vs_relative():
    """O01 [D]: Patch D's path normalization handles absolute vs relative paths.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        import os
        # Test absolute vs relative paths with the same pattern
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Get current working directory for absolute path test
        cwd = os.getcwd()
        abs_path = os.path.join(cwd, "src", "gen", "about.py")
        rel_path = "src/gen/about.py"
        
        # Normalize for comparison
        abs_norm = str(Path(abs_path).as_posix())
        rel_norm = str(Path(rel_path).as_posix())
        
        result_abs = _is_ignored_file(abs_norm, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_rel = _is_ignored_file(rel_norm, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return {"absolute": result_abs, "relative": result_rel}
    except ImportError:
        return "import_error"

def probe_09_ignore_paths_multiple_patterns():
    """O03 [A vs C]: Different patches may handle multiple ignore-paths patterns differently.
    O04: Existing behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with multiple ignore patterns
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [
            re.compile(r"^src/gen/.*$"),
            re.compile(r"^tests/.*$"),
            re.compile(r"^build/.*$")
        ]
        
        test_cases = [
            "src/gen/about.py",
            "tests/test_file.py",
            "build/output.py",
            "src/regular.py",
            "docs/readme.md"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_10_ignore_paths_non_py_files():
    """PRESERVE: Existing behavior of ignoring files based on basename must be preserved.
    O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test that non-Python files are handled correctly
        ignore_list = ["__pycache__", "venv"]
        ignore_list_re = [re.compile(r".*\.pyc$")]
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        test_cases = [
            "__pycache__/module.cpython-39.pyc",
            "venv/bin/python",
            "src/gen/about.py",
            "src/regular.txt",
            "src/regular.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_11_ignore_paths_empty_pattern_list():
    """O04: Existing behavior must be preserved.
    O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test edge case: empty ignore_list_paths_re but other lists populated
        ignore_list = ["__init__.py"]
        ignore_list_re = [re.compile(r".*test.*")]
        ignore_list_paths_re = []
        
        test_cases = [
            "__init__.py",
            "test_file.py",
            "src/gen/about.py",
            "regular.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_12_ignore_paths_special_characters():
    """O03 [D]: Patch D's path normalization may handle special characters in paths.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test paths with special characters that might affect regex matching
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        test_cases = [
            "src/gen/file.py",
            "src/gen/file with spaces.py",
            "src/gen/file-with-dashes.py",
            "src/gen/file.with.dots.py",
            "src/gen/file@special.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_13_ignore_paths_root_pattern():
    """O03 [A vs C]: Different patches may handle root-level patterns differently.
    O06: When --recursive=y is used, files matching ignore-paths patterns should be excluded.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test pattern that matches at root level
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/.*$")]
        
        test_cases = [
            "src/gen/about.py",
            "src/region_selection.py",
            "src/__init__.py",
            "other/src/gen/about.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_14_ignore_paths_trailing_slash():
    """O03 [D]: Patch D's path normalization handles trailing slashes consistently.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test patterns with and without trailing slashes
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        test_cases = [
            "src/gen/about.py",
            "src/gen//about.py",  # double slash
            "src/gen/./about.py",  # current dir
            "/src/gen/about.py",  # absolute with leading slash
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_15_ignore_paths_unicode():
    """PRESERVE: Existing behavior must be preserved.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test unicode paths (common in international environments)
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        test_cases = [
            "src/gen/about.py",
            "src/gen/über.py",
            "src/gen/测试.py",
            "src/gen/αβγ.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"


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
