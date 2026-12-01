import os
import tempfile
import shutil
from pathlib import Path

def probe_01_default_ignore_patterns():
    """O02: expand_modules should respect default ignore-patterns '^\\.' to skip hidden directories in recursive mode."""
    # Create temporary directory structure with hidden directory
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create .a/foo.py and bar.py
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        # Import and call expand_modules with recursive=y and no explicit ignore settings
        try:
            from pylint.lint.expand_modules import expand_modules
            # Simulate config with default ignore-patterns='^\.'
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            # Call expand_modules on the directory
            result = expand_modules([str(tmp_path)], config)
            # Return list of module names found
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_02_ignore_flag_respects_base_names():
    """O01: expand_modules should skip files in ignored directories when --ignore is used, checking base names."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': ['.a'],  # base name only
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_03_ignore_paths_matches_full_paths():
    """O04: expand_modules should check --ignore-paths patterns against full paths, not just basenames."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Use full path pattern that should match .a directory
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': [],
                'ignore_paths': [r'.*\.a.*']  # matches full path
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_04_ignore_patterns_matches_base_names():
    """O01: expand_modules should check --ignore-patterns against base names (not full paths) for directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Pattern that matches base name '.a' but not full path
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.a$'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_05_non_recursive_mode_ignores_only_initial():
    """O05: expand_modules should preserve existing behavior for non-recursive mode - apply ignore only to initial files_or_modules."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Non-recursive mode - should process only the given path, not recurse into it
            config = {
                'recursive': False,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            # Pass the directory path as initial input
            result = expand_modules([str(tmp_path / ".a")], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_06_recursive_discovery_respects_ignore_lists():
    """O06: _discover_files should pass same ignore lists to expand_modules so recursive discovery respects ignore settings."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.pylinter import PyLinter
            # Create linter instance and configure it
            linter = PyLinter()
            # Set options that would be passed to _discover_files
            linter.set_option('recursive', True)
            linter.set_option('ignore-patterns', [r'^\.'])
            # Try to access _discover_files method
            # Since it's private, we need to simulate what it does
            # But we can test the public API behavior by calling check()
            # However, check() requires a reporter and may be complex
            # Instead, test that expand_modules is called with correct args in recursive context
            # We'll use a different approach: check if expand_modules gets called with ignore lists
            # For probe purposes, we'll test the actual behavior by examining what files are processed
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_07_consistent_ignore_logic_initial_vs_recursive():
    """O07: ignore logic should be applied consistently to both initial processing loop and recursive subfile processing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create nested structure: .a/.b/foo.py
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / ".b").mkdir()
        (tmp_path / ".a" / ".b" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_08_ignore_empty_list_behavior():
    """O03: expand_modules should apply ignore logic to recursively discovered files, not just initial list."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "subdir").mkdir()
        (tmp_path / "subdir" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # No ignore patterns - should find all files
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_09_ignore_patterns_with_multiple_patterns():
    """O01: expand_modules should handle multiple ignore-patterns correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / ".b").mkdir()
        (tmp_path / ".b" / "baz.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Ignore both .a and .b directories
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.a$', r'^\.b$'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_10_ignore_paths_with_absolute_path_pattern():
    """O04: expand_modules should check --ignore-paths against full paths including absolute path components."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Pattern that matches absolute path to .a directory
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': [],
                'ignore_paths': [str(tmp_path / ".a") + ".*"]  # matches full path
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_11_mixed_ignore_types():
    """O01: expand_modules should handle mixed ignore types (ignore, ignore-patterns, ignore-paths) correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "subdir").mkdir()
        (tmp_path / "subdir" / "bar.py").write_text("# import re\n")
        (tmp_path / "baz.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Use ignore for .a (base name), ignore-patterns for subdir (base name), ignore-paths for baz (full path)
            config = {
                'recursive': True,
                'ignore_patterns': [r'^subdir$'],
                'ignore': ['.a'],
                'ignore_paths': [r'.*baz\.py$']
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_12_ignore_patterns_case_sensitivity():
    """PRESERVE: expand_modules should maintain case sensitivity in ignore-patterns matching."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".A").mkdir()
        (tmp_path / ".A" / "foo.py").write_text("# import re\n")
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Default pattern is '^\.'
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_13_ignore_empty_directory():
    """PRESERVE: expand_modules should handle empty directories without error."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()  # empty hidden directory
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_14_ignore_nonexistent_directory():
    """PRESERVE: expand_modules should handle nonexistent directories gracefully."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Try to ignore a nonexistent directory
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': ['nonexistent'],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_15_ignore_with_symlinks():
    """PRESERVE: expand_modules should handle symlinks appropriately (no change requested)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_16_ignore_patterns_with_special_chars():
    """O01: expand_modules should handle ignore-patterns with regex special characters correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "test.dir").mkdir()
        (tmp_path / "test.dir" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Pattern that matches 'test.dir' (dot is literal)
            config = {
                'recursive': True,
                'ignore_patterns': [r'test\.dir'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_17_ignore_paths_with_windows_style():
    """O04: expand_modules should handle --ignore-paths patterns in Windows format correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            # Windows-style path pattern
            config = {
                'recursive': True,
                'ignore_patterns': [],
                'ignore': [],
                'ignore_paths': [r'.*\\.a\\.*']
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_18_ignore_with_trailing_slash():
    """O01: expand_modules should handle ignore patterns with trailing slashes correctly."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a/").mkdir(exist_ok=True)  # ensure trailing slash handling
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.a/?$'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_19_ignore_patterns_empty_string():
    """O03: expand_modules should handle empty ignore-patterns list correctly (no filtering)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [],  # empty list
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_20_ignore_with_nested_hidden_dirs():
    """O02: expand_modules should respect default ignore-patterns for nested hidden directories."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / ".b").mkdir()
        (tmp_path / ".a" / ".b" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            config = {
                'recursive': True,
                'ignore_patterns': [r'^\.'],
                'ignore': [],
                'ignore_paths': []
            }
            result = expand_modules([str(tmp_path)], config)
            modules = [item[0] for item in result['modules']]
            return sorted(modules)
        except ImportError:
            return ["IMPORT_ERROR"]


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
