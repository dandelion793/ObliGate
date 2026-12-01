import os
import tempfile
import shutil
from pathlib import Path

def probe_01_default_ignore_hidden_dirs():
    """O02: Default ignore-patterns '^\\.' should skip hidden directories like '.a' in recursive mode.
    Uses CLI entry point through subprocess to observe actual behavior."""
    # Create test directory structure
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create .a/foo.py and bar.py
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        # Simulate pylint --recursive=y . command
        # We'll capture what files would be processed by observing the behavior
        # Since we can't run subprocess in probes, we need to use the internal API
        # that the CLI uses - but the requirement says to use public API
        # The public API is the PyLinter class and its check method
        
        try:
            from pylint.lint import PyLinter
            linter = PyLinter()
            # Configure for recursive mode
            linter.config.recursive = True
            # Get the files that would be discovered
            # _discover_files is not public, so we need to use the public check method
            # and capture output, but probes shouldn't do I/O capture
            # Instead, we'll use the expand_modules function which is called by check
            from pylint.lint.expand_modules import expand_modules
            
            # Get default ignore patterns
            default_ignore_patterns = [r'^\.']
            
            # Test with just the directory path
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=['CVS'],  # default
                ignore_list_re=default_ignore_patterns,
                ignore_list_paths_re=[]
            )
            
            # Return the module paths that would be processed
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_02_ignore_flag_respects_directory():
    """O01: --ignore=.a should skip files in .a directory when --recursive=y is used.
    O01 [A vs B vs C vs D]: Different patches handle ignore differently in recursive mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint import PyLinter
            from pylint.lint.expand_modules import expand_modules
            
            linter = PyLinter()
            # Simulate --ignore=.a
            ignore_list = ['.a']
            ignore_list_re = []  # no patterns
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_03_ignore_patterns_respects_basename():
    """O01: --ignore-patterns='^\\.a' should skip files in .a directory using basename matching.
    O01 [A vs B vs C vs D]: Different patches apply pattern matching to different things."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = [re.compile(r'^\.a')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_04_ignore_paths_respects_full_path():
    """O04: --ignore-paths should match against full paths, not just basename.
    O04 [A vs B vs C vs D]: Different patches use different path normalization."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = []
            # Pattern that should match the full path to .a directory
            ignore_list_paths_re = [re.compile(r'/\.a$')]
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_05_recursive_vs_nonrecursive_behavior():
    """O05: Non-recursive mode should preserve existing behavior (ignore only initial list).
    PRESERVE: Non-recursive mode should not apply ignore logic to recursively discovered files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            # Non-recursive mode: ignore_list should only affect initial files_or_modules
            ignore_list = ['.a']
            ignore_list_re = []
            ignore_list_paths_re = []
            
            # In non-recursive mode, we'd pass individual files, not directories
            files_or_modules = [str(tmp_path / ".a" / "foo.py"), str(tmp_path / "bar.py")]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_06_ignore_logic_applied_to_initial_and_recursive():
    """O03: Ignore logic should be applied to both top-level files/directories AND recursively discovered files.
    O03 [A vs B vs C vs D]: Different patches apply ignore checks at different points in the recursion."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create nested structure: .a/subdir/foo.py
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "subdir").mkdir()
        (tmp_path / ".a" / "subdir" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = [re.compile(r'^\.a')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_07_consistent_ignore_checks_in_loops():
    """O07: Same ignore checks should be applied in initial processing loop AND recursive subfile loop.
    O07 [A vs B vs C vs D]: Different patches duplicate or omit ignore checks in different loops."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        # Also create a deeper nested ignored file
        (tmp_path / "deep").mkdir()
        (tmp_path / "deep" / ".hidden").mkdir()
        (tmp_path / "deep" / ".hidden" / "nested.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = [re.compile(r'^\.')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_08_ignore_paths_with_windows_style():
    """O04: --ignore-paths should work with Windows-style paths (backslashes) in regex patterns.
    O04 [A vs B vs C vs D]: Different patches normalize paths differently."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = []
            # Windows-style pattern
            ignore_list_paths_re = [re.compile(r'\\.a$')]
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_09_empty_ignore_lists():
    """O01: Empty ignore lists should not cause errors and should process all files.
    PRESERVE: Empty ignore configurations should behave predictably."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=[],
                ignore_list_re=[],
                ignore_list_paths_re=[]
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_10_ignore_with_package_structure():
    """O03: Ignore logic should work correctly with package structures (__init__.py).
    O03 [A vs B vs C vs D]: Different patches handle package discovery and ignore differently."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        # Create package: .a/__init__.py and .a/module.py
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "__init__.py").write_text("")
        (tmp_path / ".a" / "module.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = [re.compile(r'^\.a')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_11_multiple_ignore_sources():
    """O01: Multiple ignore sources (--ignore, --ignore-patterns, --ignore-paths) should all be respected.
    O01 [A vs B vs C vs D]: Different patches combine ignore sources differently."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        (tmp_path / "baz.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            # Simulate multiple ignore sources
            ignore_list = ['baz.py']  # ignore specific file
            ignore_list_re = [re.compile(r'^\.a')]  # ignore .a directory
            ignore_list_paths_re = [re.compile(r'/bar\.py$')]  # ignore bar.py by path
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_12_ignore_paths_normalization():
    """O04: --ignore-paths should use normalized paths for matching.
    O04 [A vs B vs C vs D]: Different patches normalize paths differently (os.path.normpath vs other)."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = []
            # Pattern that matches normalized path
            ignore_list_paths_re = [re.compile(r'/.a$')]
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_13_preserve_non_recursive_ignore():
    """PRESERVE: Non-recursive mode should only apply ignore to initial files_or_modules list.
    Tests that recursive ignore logic doesn't leak into non-recursive mode."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".a").mkdir()
        (tmp_path / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            # Non-recursive: pass individual files, not directory
            ignore_list = ['.a']
            ignore_list_re = []
            ignore_list_paths_re = []
            
            # In non-recursive mode, we'd pass the files directly
            files_or_modules = [str(tmp_path / ".a" / "foo.py"), str(tmp_path / "bar.py")]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            # With ignore_list=['.a'], foo.py should NOT be ignored because 
            # we're passing the full path, not the basename '.a'
            # So both files should be processed
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_14_preserve_ignore_defaults():
    """PRESERVE: Default ignore settings should remain unchanged for non-recursive mode.
    Default ignore=['CVS'] should still work as before."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "CVS").mkdir()
        (tmp_path / "CVS" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            
            # Default ignore list
            ignore_list = ['CVS']
            ignore_list_re = []
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path / "CVS" / "foo.py"), str(tmp_path / "bar.py")]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_15_preserve_ignore_patterns_defaults():
    """PRESERVE: Default ignore-patterns should remain '^\\.#' for non-recursive mode.
    But for recursive mode, the requirement adds '^\\.' as default."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / ".#temp.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            # Default ignore-patterns is '^\\.#'
            ignore_list = []
            ignore_list_re = [re.compile(r'^\.#')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path / ".#temp.py"), str(tmp_path / "bar.py")]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_16_ignore_paths_with_subdirectories():
    """O04: --ignore-paths should match subdirectories correctly.
    O04 [A vs B vs C vs D]: Different patches handle directory vs file matching differently."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "subdir").mkdir()
        (tmp_path / "subdir" / ".a").mkdir()
        (tmp_path / "subdir" / ".a" / "foo.py").write_text("# import re\n")
        (tmp_path / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = []
            # Should match any .a directory anywhere
            ignore_list_paths_re = [re.compile(r'/\.a$')]
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_17_ignore_patterns_case_sensitivity():
    """O01: ignore-patterns should be case-sensitive as per regex behavior.
    O01 [A vs B vs C vs D]: Different patches may apply different regex flags."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "AAA").mkdir()
        (tmp_path / "AAA" / "foo.py").write_text("# import re\n")
        (tmp_path / "aaa").mkdir()
        (tmp_path / "aaa" / "bar.py").write_text("# import re\n")
        
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            # Case-sensitive pattern
            ignore_list_re = [re.compile(r'^AAA')]
            ignore_list_paths_re = []
            
            files_or_modules = [str(tmp_path)]
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
        except ImportError:
            return ["IMPORT_ERROR"]

def probe_18_ignore_with_symlinks():
    """O03: Ignore logic should work correctly with symbolic links (if supported).
    PRESERVE: Symlink handling should not break existing behavior."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "real_dir").mkdir()
        (tmp_path / "real_dir" / "foo.py").write_text("# import re\n")
        # Try to create symlink if possible
        try:
            (tmp_path / "link_dir").symlink_to(tmp_path / "real_dir")
            has_symlink = True
        except (OSError, NotImplementedError):
            has_symlink = False
            
        try:
            from pylint.lint.expand_modules import expand_modules
            import re
            
            ignore_list = []
            ignore_list_re = [re.compile(r'^real_dir')]
            ignore_list_paths_re = []
            
            if has_symlink:
                files_or_modules = [str(tmp_path / "link_dir")]
            else:
                files_or_modules = [str(tmp_path / "real_dir")]
                
            modules, errors = expand_modules(
                files_or_modules,
                ignore_list=ignore_list,
                ignore_list_re=ignore_list_re,
                ignore_list_paths_re=ignore_list_paths_re
            )
            
            module_paths = [mod['path'] for mod in modules]
            return sorted([os.path.relpath(p, tmpdir) for p in module_paths])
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
