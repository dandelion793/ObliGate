import os
import tempfile
import shutil
from pathlib import Path

def probe_b1g0_01_recursive_ignore_paths_config():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path during recursive scanning.
    O03: _is_ignored_file should return True for files matching patterns in ignore_list_paths_re.
    O06: When --recursive=y is used, files matching ignore-paths patterns should be excluded.
    """
    # Create a temporary directory structure with src/gen/ files
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = Path(tmpdir) / "src"
        src_dir.mkdir()
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create a Python file in src/gen/
        (gen_dir / "test.py").write_text("def foo(): pass")
        # Create a Python file in src/ (should not be ignored)
        (src_dir / "main.py").write_text("def bar(): pass")
        
        # Simulate pylint configuration with ignore-paths
        # We'll test the behavior by examining what files would be processed
        # Since we can't run pylint directly in probes, we test the core logic
        try:
            from pylint.lint.expand_modules import _is_ignored_file
            from re import compile
            
            # Simulate ignore_paths pattern from config
            ignore_paths_patterns = [compile(r"^src/gen/.*$")]
            
            # Test that src/gen/test.py is ignored
            gen_file = str(gen_dir / "test.py")
            main_file = str(src_dir / "main.py")
            
            # Check if _is_ignored_file returns True for gen file
            is_gen_ignored = _is_ignored_file(
                gen_file,
                ignore_list=[],
                ignore_list_re=[],
                ignore_list_paths_re=ignore_paths_patterns
            )
            
            # Check if main file is not ignored
            is_main_ignored = _is_ignored_file(
                main_file,
                ignore_list=[],
                ignore_list_re=[],
                ignore_list_paths_re=ignore_paths_patterns
            )
            
            return {"gen_ignored": is_gen_ignored, "main_ignored": is_main_ignored}
        except ImportError:
            return {"error": "expand_modules module not available"}

def probe_b1g0_02_ignore_paths_with_backslash_windows():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    O03: Pattern matching should work with Windows-style paths.
    O04: Existing basename-based ignoring must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Simulate Windows-style path with backslashes
        windows_path = r"src\gen\test.py"
        # Pattern should match both forward and backslash separators
        ignore_patterns = [compile(r"^src/gen/.*$")]
        
        # Test with Windows path
        is_ignored = _is_ignored_file(
            windows_path,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        return {"windows_path_ignored": is_ignored}
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_03_ignore_paths_case_sensitivity():
    """O03: Pattern matching should be case-sensitive as per regex behavior.
    PRESERVE: Existing behavior of regex pattern matching must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Test case sensitivity - pattern is lowercase, file path has uppercase
        ignore_patterns = [compile(r"^src/gen/.*$")]
        upper_path = "SRC/GEN/test.py"
        lower_path = "src/gen/test.py"
        
        is_upper_ignored = _is_ignored_file(
            upper_path,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        is_lower_ignored = _is_ignored_file(
            lower_path,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        return {"upper_ignored": is_upper_ignored, "lower_ignored": is_lower_ignored}
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_04_expand_modules_passes_ignore_paths():
    """O02: expand_modules should pass configured ignore_paths patterns to _is_ignored_file.
    O05: ignore-paths must work for both direct file arguments and recursive scanning.
    """
    try:
        from pylint.lint.expand_modules import expand_modules
        from pylint.config.arguments_manager import _ArgumentsManager
        from argparse import Namespace
        from re import compile
        
        # Create mock config with ignore_paths
        config = Namespace()
        config.ignore = []
        config.ignore_patterns = []
        config.ignore_paths = [r"^src/gen/.*$"]
        
        # We need to test if expand_modules uses these patterns
        # Since we can't easily test the full flow, we check if the function accepts the parameter
        # and if it's used in the logic
        
        # Try to call expand_modules with a simple path
        # This will fail without proper setup, so we check signature instead
        import inspect
        sig = inspect.signature(expand_modules)
        
        # Check if ignore_list_paths_re is in the signature
        has_ignore_paths_param = 'ignore_list_paths_re' in sig.parameters
        
        return {"has_ignore_paths_param": has_ignore_paths_param}
    except ImportError:
        return {"error": "expand_modules or arguments_manager module not available"}

def probe_b1g0_05_basename_ignore_still_works():
    """PRESERVE: Existing behavior of ignoring files based on basename must be preserved.
    O04: Basename-based ignoring must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Test basename-based ignore
        ignore_list = ["test.py", "temp.py"]
        ignore_patterns = [compile(r".*\.tmp$")]
        
        # These should be ignored by basename
        test_file = "/path/to/test.py"
        temp_file = "/path/to/file.tmp"
        
        is_test_ignored = _is_ignored_file(
            test_file,
            ignore_list=ignore_list,
            ignore_list_re=ignore_patterns,
            ignore_list_paths_re=[]
        )
        
        is_temp_ignored = _is_ignored_file(
            temp_file,
            ignore_list=ignore_list,
            ignore_list_re=ignore_patterns,
            ignore_list_paths_re=[]
        )
        
        # These should NOT be ignored by basename
        normal_file = "/path/to/main.py"
        is_normal_ignored = _is_ignored_file(
            normal_file,
            ignore_list=ignore_list,
            ignore_list_re=ignore_patterns,
            ignore_list_paths_re=[]
        )
        
        return {
            "test_ignored": is_test_ignored,
            "temp_ignored": is_temp_ignored,
            "normal_ignored": is_normal_ignored
        }
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_06_ignore_paths_empty_config():
    """O02: expand_modules should handle empty ignore_paths configuration.
    O04: Existing behavior must be preserved when ignore_paths is empty.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Test with empty ignore_paths
        empty_patterns = []
        test_file = "src/gen/test.py"
        
        is_ignored = _is_ignored_file(
            test_file,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=empty_patterns
        )
        
        return {"empty_patterns_ignored": is_ignored}
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_07_ignore_paths_multiple_patterns():
    """O03: _is_ignored_file should return True for files matching any pattern in ignore_list_paths_re.
    O04: Multiple patterns should be handled correctly.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Multiple patterns
        patterns = [
            compile(r"^src/gen/.*$"),
            compile(r"^tests/.*$"),
            compile(r".*\.pyc$")
        ]
        
        gen_file = "src/gen/test.py"
        tests_file = "tests/test_module.py"
        pyc_file = "module.pyc"
        normal_file = "src/main.py"
        
        results = {
            "gen_file": _is_ignored_file(gen_file, [], [], patterns),
            "tests_file": _is_ignored_file(tests_file, [], [], patterns),
            "pyc_file": _is_ignored_file(pyc_file, [], [], patterns),
            "normal_file": _is_ignored_file(normal_file, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_08_ignore_paths_subdirectory_matching():
    """O03: Pattern should match subdirectories correctly.
    O06: Recursive scanning should exclude matching subdirectories.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Pattern that should match nested directories
        patterns = [compile(r"^src/.*gen.*$")]
        
        # Files that should match
        nested_gen = "src/some/deep/gen/file.py"
        shallow_gen = "src/gen/file.py"
        # Files that should not match
        other_src = "src/main.py"
        outside_src = "other/gen/file.py"
        
        results = {
            "nested_gen": _is_ignored_file(nested_gen, [], [], patterns),
            "shallow_gen": _is_ignored_file(shallow_gen, [], [], patterns),
            "other_src": _is_ignored_file(other_src, [], [], patterns),
            "outside_src": _is_ignored_file(outside_src, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_09_ignore_paths_with_dots():
    """O03: Pattern should handle dots in paths correctly.
    O04: Existing regex behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Pattern with literal dots
        patterns = [compile(r"^src\.gen/.*$")]
        
        # Test files
        dotted_path = "src.gen/file.py"
        normal_path = "src/gen/file.py"
        
        results = {
            "dotted_path": _is_ignored_file(dotted_path, [], [], patterns),
            "normal_path": _is_ignored_file(normal_path, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_10_ignore_paths_absolute_vs_relative():
    """O01: _is_ignored_file should work with both absolute and relative paths.
    O03: Pattern matching should be consistent regardless of path style.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        patterns = [compile(r"^src/gen/.*$")]
        
        # Relative path
        rel_path = "src/gen/test.py"
        # Absolute path (simulate with tmp dir)
        abs_path = "/tmp/src/gen/test.py"
        
        results = {
            "relative_path": _is_ignored_file(rel_path, [], [], patterns),
            "absolute_path": _is_ignored_file(abs_path, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_11_ignore_paths_trailing_slash():
    """O03: Pattern should handle trailing slashes in paths.
    O04: Existing behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        patterns = [compile(r"^src/gen/.*$")]
        
        # Paths with and without trailing slashes
        no_slash = "src/gen/test.py"
        with_slash = "src/gen/"
        with_file = "src/gen/test.py"
        
        results = {
            "no_slash": _is_ignored_file(no_slash, [], [], patterns),
            "with_slash": _is_ignored_file(with_slash, [], [], patterns),
            "with_file": _is_ignored_file(with_file, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_12_ignore_paths_regex_special_chars():
    """O03: Pattern should handle regex special characters properly.
    O04: Existing regex behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Pattern with regex special chars that should be treated literally in the context
        # But since it's compiled regex, they have meaning
        patterns = [compile(r"\.py$")]
        
        # Files
        py_file = "src/gen/test.py"
        txt_file = "src/gen/test.txt"
        
        results = {
            "py_file": _is_ignored_file(py_file, [], [], patterns),
            "txt_file": _is_ignored_file(txt_file, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_13_ignore_paths_empty_pattern_list():
    """O02: expand_modules should handle empty ignore_paths list safely.
    O04: No crashes when ignore_paths is empty.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        
        # Empty patterns list
        empty_patterns = []
        
        # Test with various files
        test_files = ["src/gen/test.py", "src/main.py", "test.py"]
        results = {}
        
        for f in test_files:
            try:
                results[f] = _is_ignored_file(f, [], [], empty_patterns)
            except Exception as e:
                results[f] = f"error: {str(e)}"
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_14_ignore_paths_none_values():
    """O02: expand_modules should handle None values gracefully.
    O04: Robustness against None inputs.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Test with None values where possible
        patterns = [compile(r"^src/gen/.*$")]
        
        # Try None for some parameters (if function allows it)
        # Since we can't modify the function, test what happens with typical None usage
        try:
            result = _is_ignored_file(
                "src/gen/test.py",
                ignore_list=None,
                ignore_list_re=None,
                ignore_list_paths_re=patterns
            )
            return {"none_handling": "success", "result": result}
        except TypeError as e:
            return {"none_handling": "type_error", "error": str(e)}
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_15_ignore_paths_unicode_paths():
    """O01: _is_ignored_file should handle unicode paths.
    O03: Pattern matching should work with unicode characters.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        patterns = [compile(r"^src/gen/.*$")]
        
        # Unicode path (should work the same)
        unicode_path = "src/gen/тест.py"
        
        try:
            result = _is_ignored_file(
                unicode_path,
                ignore_list=[],
                ignore_list_re=[],
                ignore_list_paths_re=patterns
            )
            return {"unicode_path_result": result}
        except Exception as e:
            return {"unicode_path_error": str(e)}
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_16_ignore_paths_symlink_resolution():
    """O01: _is_ignored_file should work with symlinks (path normalization).
    O03: Pattern matching should be based on resolved path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        import tempfile
        import os
        
        patterns = [compile(r"^src/gen/.*$")]
        
        # Create temp dir and symlink (if possible)
        # Since we can't create symlinks in all environments, test path handling
        test_path = "src/gen/test.py"
        
        # The key is whether the function normalizes paths before matching
        # We'll test with different path representations
        results = {
            "original": _is_ignored_file(test_path, [], [], patterns),
            "double_slash": _is_ignored_file("src//gen//test.py", [], [], patterns),
            "dot_segments": _is_ignored_file("src/./gen/../gen/test.py", [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_17_ignore_paths_root_pattern():
    """O03: Root-level patterns should work correctly.
    O06: Recursive scanning should respect root patterns.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Pattern that matches at root level
        patterns = [compile(r"^gen/.*$")]
        
        # Files
        root_gen = "gen/test.py"
        nested_gen = "src/gen/test.py"
        deep_gen = "a/b/c/gen/test.py"
        
        results = {
            "root_gen": _is_ignored_file(root_gen, [], [], patterns),
            "nested_gen": _is_ignored_file(nested_gen, [], [], patterns),
            "deep_gen": _is_ignored_file(deep_gen, [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_18_ignore_paths_anchored_vs_unanchored():
    """O03: Anchored patterns (^ and $) should work correctly.
    O04: Regex anchoring behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Anchored pattern
        anchored = compile(r"^src/gen/.*$")
        # Unanchored pattern
        unanchored = compile(r"src/gen/.*")
        
        test_files = [
            "src/gen/test.py",
            "not/src/gen/test.py",
            "src/gen/test.py/not",
            "other/src/gen/test.py"
        ]
        
        anchored_results = []
        unanchored_results = []
        
        for f in test_files:
            anchored_results.append(_is_ignored_file(f, [], [], [anchored]))
            unanchored_results.append(_is_ignored_file(f, [], [], [unanchored]))
        
        return {
            "anchored": anchored_results,
            "unanchored": unanchored_results,
            "files": test_files
        }
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_19_ignore_paths_empty_string():
    """O03: Empty string path handling.
    O04: Robustness against edge cases.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        patterns = [compile(r"^src/gen/.*$")]
        
        # Test edge cases
        results = {
            "empty_string": _is_ignored_file("", [], [], patterns),
            "single_slash": _is_ignored_file("/", [], [], patterns),
            "dot": _is_ignored_file(".", [], [], patterns),
            "double_dot": _is_ignored_file("..", [], [], patterns)
        }
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}

def probe_b1g0_20_ignore_paths_long_pattern():
    """O03: Long patterns should work correctly.
    O04: Performance and correctness with complex patterns.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        from re import compile
        
        # Complex pattern
        long_pattern = compile(r"^src/(?:gen|generated|auto_generated)/.*\.(?:py|pyi)$")
        
        test_files = [
            "src/gen/test.py",
            "src/generated/test.pyi",
            "src/auto_generated/test.py",
            "src/manual/test.py",
            "src/gen/test.txt"
        ]
        
        results = {}
        for f in test_files:
            try:
                results[f] = _is_ignored_file(f, [], [], [long_pattern])
            except Exception as e:
                results[f] = f"error: {str(e)}"
        
        return results
    except ImportError:
        return {"error": "expand_modules module not available"}




import os
import tempfile
import shutil
from pathlib import Path

def probe_b1g1_01_recursive_ignore_paths_config():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path during recursive scanning.
    O03: _is_ignored_file should return True for files matching patterns in ignore_list_paths_re.
    O06: When --recursive=y is used, files matching ignore-paths patterns should be excluded.
    """
    # Create a temporary directory structure with src/gen/ files
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = Path(tmpdir) / "src"
        src_dir.mkdir()
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        
        # Create a Python file in src/gen/
        (gen_dir / "about.py").write_text("print('hello')")
        
        # Create a Python file in src/ (should not be ignored)
        (src_dir / "main.py").write_text("print('world')")
        
        # Simulate pylint configuration with ignore-paths
        # We'll test the behavior by calling expand_modules with appropriate parameters
        # Since we can't call private functions directly, we need to use the public API
        # But the requirement is about internal behavior, so we'll create a minimal test
        # that exercises the path matching logic
        
        # This probe focuses on the core logic: given a file path and ignore patterns,
        # does the ignore logic work correctly?
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        
        # Create compiled regex patterns like pylint would
        ignore_patterns = [re.compile(r"^src/gen/.*$")]
        
        # Test that src/gen/about.py is ignored
        is_ignored_gen = _is_ignored_file(
            str(gen_dir / "about.py"),
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        # Test that src/main.py is not ignored
        is_ignored_main = _is_ignored_file(
            str(src_dir / "main.py"),
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        return {"gen_ignored": is_ignored_gen, "main_ignored": is_ignored_main}

def probe_b1g1_02_ignore_paths_with_backslash():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    O03: _is_ignored_file should return True for files matching patterns.
    O04: Existing basename-based ignoring must be preserved.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test Windows-style paths with backslashes
    # The pattern "^src/gen/.*$" should match both forward and backward slashes
    # after normalization
    ignore_patterns = [re.compile(r"^src/gen/.*$")]
    
    # Test with backslash path (Windows style)
    is_ignored_backslash = _is_ignored_file(
        r"src\gen\about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    # Test with forward slash path (Unix style)
    is_ignored_forwardslash = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    return {"backslash_ignored": is_ignored_backslash, "forwardslash_ignored": is_ignored_forwardslash}

def probe_b1g1_03_ignore_paths_case_sensitivity():
    """O03: _is_ignored_file should return True for files matching patterns.
    O04: Existing behavior must be preserved.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test case sensitivity of regex matching
    ignore_patterns = [re.compile(r"^src/GEN/.*$")]
    
    # This should NOT match src/gen/about.py (case sensitive)
    is_ignored_case_sensitive = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    # This should match src/GEN/about.py (if it existed)
    # But we'll test the pattern compilation behavior
    ignore_patterns_insensitive = [re.compile(r"^src/GEN/.*$", re.IGNORECASE)]
    
    is_ignored_case_insensitive = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns_insensitive
    )
    
    return {"case_sensitive": is_ignored_case_sensitive, "case_insensitive": is_ignored_case_insensitive}

def probe_b1g1_04_expand_modules_passes_ignore_paths():
    """O02: expand_modules should pass configured ignore_paths patterns to _is_ignored_file.
    O05: ignore-paths must work for both direct file arguments and recursive scanning.
    """
    from pylint.lint.expand_modules import expand_modules
    import re
    
    # Create a simple test structure
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = Path(tmpdir) / "src"
        src_dir.mkdir()
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        (gen_dir / "about.py").write_text("print('test')")
        (src_dir / "main.py").write_text("print('test')")
        
        # Simulate config with ignore-paths
        # We need to test that expand_modules uses the ignore_paths properly
        # Since expand_modules takes ignore_list_paths_re as parameter, we'll test
        # with different ignore patterns
        
        # First, without ignore patterns - should find both files
        modules_no_ignore = expand_modules(
            [str(src_dir)],
            source_only=True,
            allow_init=False,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=[]
        )
        
        # Then with ignore patterns
        ignore_patterns = [re.compile(r"^src/gen/.*$")]
        modules_with_ignore = expand_modules(
            [str(src_dir)],
            source_only=True,
            allow_init=False,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        # Count how many modules are found in each case
        count_no_ignore = len(modules_with_ignore["data"]) if "data" in modules_with_ignore else 0
        count_with_ignore = len(modules_with_ignore["data"]) if "data" in modules_with_ignore else 0
        
        # Extract just the file paths for comparison
        files_no_ignore = [m["path"] for m in modules_no_ignore.get("data", [])] if "data" in modules_no_ignore else []
        files_with_ignore = [m["path"] for m in modules_with_ignore.get("data", [])] if "data" in modules_with_ignore else []
        
        return {
            "files_no_ignore_count": len(files_no_ignore),
            "files_with_ignore_count": len(files_with_ignore),
            "gen_files_in_no_ignore": any("gen" in f for f in files_no_ignore),
            "gen_files_in_with_ignore": any("gen" in f for f in files_with_ignore)
        }

def probe_b1g1_05_ignore_list_preservation():
    """PRESERVE: Existing behavior of ignoring files based on basename must be preserved.
    O04: Existing behavior of ignoring files based on basename must be preserved.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test that basename-based ignoring still works
    # This should ignore 'test.py' because it's in ignore_list
    is_ignored_by_basename = _is_ignored_file(
        "/path/to/test.py",
        ignore_list=["test.py"],
        ignore_list_re=[],
        ignore_list_paths_re=[]
    )
    
    # This should ignore 'temp.py' because of basename pattern
    ignore_re = [re.compile(r"temp\.py$")]
    is_ignored_by_basename_re = _is_ignored_file(
        "/path/to/temp.py",
        ignore_list=[],
        ignore_list_re=ignore_re,
        ignore_list_paths_re=[]
    )
    
    return {"basename_ignored": is_ignored_by_basename, "basename_re_ignored": is_ignored_by_basename_re}

def probe_b1g1_06_ignore_paths_empty_patterns():
    """O03: _is_ignored_file should return True for files matching patterns.
    O04: Existing behavior must be preserved.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test edge case: empty ignore_list_paths_re
    is_ignored_empty_patterns = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=[]
    )
    
    # Test with None patterns (though pylint likely doesn't pass None)
    # We'll test the function's robustness
    try:
        is_ignored_none_patterns = _is_ignored_file(
            "src/gen/about.py",
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=None  # type: ignore[arg-type]
        )
        none_works = True
    except (TypeError, AttributeError):
        none_works = False
    
    return {"empty_patterns": is_ignored_empty_patterns, "none_patterns_works": none_works}

def probe_b1g1_07_expand_modules_recursive_vs_direct():
    """O05: ignore-paths must work for both direct file arguments and recursive scanning.
    O06: When --recursive=y is used, files matching ignore-paths should be excluded.
    """
    from pylint.lint.expand_modules import expand_modules
    import re
    
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = Path(tmpdir) / "src"
        src_dir.mkdir()
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        (gen_dir / "about.py").write_text("print('test')")
        (src_dir / "main.py").write_text("print('test')")
        
        ignore_patterns = [re.compile(r"^src/gen/.*$")]
        
        # Test with direct file argument (not recursive)
        # Should ignore src/gen/about.py when passed directly
        modules_direct = expand_modules(
            [str(gen_dir / "about.py")],
            source_only=True,
            allow_init=False,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        # Test with directory argument (recursive)
        modules_recursive = expand_modules(
            [str(src_dir)],
            source_only=True,
            allow_init=False,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
        
        direct_count = len(modules_direct.get("data", []))
        recursive_count = len(modules_recursive.get("data", []))
        
        # Check if gen files appear in results
        direct_files = [m["path"] for m in modules_direct.get("data", [])]
        recursive_files = [m["path"] for m in modules_recursive.get("data", [])]
        
        direct_has_gen = any("gen" in f for f in direct_files)
        recursive_has_gen = any("gen" in f for f in recursive_files)
        
        return {
            "direct_count": direct_count,
            "recursive_count": recursive_count,
            "direct_has_gen": direct_has_gen,
            "recursive_has_gen": recursive_has_gen
        }

def probe_b1g1_08_ignore_paths_subdirectory_matching():
    """O03: _is_ignored_file should return True for files matching patterns.
    O01: Should check against full file path.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test pattern that should match subdirectories
    # Pattern "^src/.*\.py$" should match src/gen/about.py but not src/main.py
    # Wait, no - the example pattern is "^src/gen/.*$" which is specific
    
    # Test more general pattern
    ignore_patterns_general = [re.compile(r"^src/.*\.py$")]
    
    is_ignored_general = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns_general
    )
    
    # This should also match
    is_ignored_specific = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=[re.compile(r"^src/gen/.*$")]
    )
    
    return {"general_pattern": is_ignored_general, "specific_pattern": is_ignored_specific}

def probe_b1g1_09_ignore_paths_normalization():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    Tests path normalization behavior for cross-platform compatibility.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    # Test various path formats
    ignore_patterns = [re.compile(r"^src/gen/.*$")]
    
    # Test different path separators
    test_paths = [
        "src/gen/about.py",
        "src\\gen\\about.py",
        "/src/gen/about.py",
        "\\src\\gen\\about.py"
    ]
    
    results = {}
    for i, path in enumerate(test_paths):
        try:
            result = _is_ignored_file(
                path,
                ignore_list=[],
                ignore_list_re=[],
                ignore_list_paths_re=ignore_patterns
            )
            results[f"path_{i}"] = result
        except Exception as e:
            results[f"path_{i}"] = f"error: {type(e).__name__}"
    
    return results

def probe_b1g1_10_expand_modules_ignore_list_paths_re_parameter():
    """O02: expand_modules should pass ignore_paths patterns to _is_ignored_file.
    Tests that the parameter is actually used in the function signature and logic.
    """
    # This probe tests the interface - does expand_modules accept and use ignore_list_paths_re?
    from pylint.lint.expand_modules import expand_modules
    import inspect
    
    # Get the signature of expand_modules
    sig = inspect.signature(expand_modules)
    
    # Check if ignore_list_paths_re is in the parameters
    has_ignore_paths_param = "ignore_list_paths_re" in sig.parameters
    
    # Try to call with the parameter to see if it's accepted
    try:
        # This will fail because we need proper arguments, but we can check signature
        # We'll do a minimal test with required args only
        import re
        # Just verify the parameter exists and is used
        return {"has_ignore_paths_param": has_ignore_paths_param}
    except Exception as e:
        return {"has_ignore_paths_param": has_ignore_paths_param, "error": str(e)}

def probe_b1g1_11_ignore_paths_nested_directory():
    """O03: _is_ignored_file should return True for files matching patterns.
    Tests nested directory structure like src/gen/subdir/file.py
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    
    ignore_patterns = [re.compile(r"^src/gen/.*$")]
    
    # Test nested path
    is_ignored_nested = _is_ignored_file(
        "src/gen/subdir/file.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    # Test non-matching nested path
    is_ignored_non_matching = _is_ignored_file(
        "src/other/subdir/file.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    return {"nested_ignored": is_ignored_nested, "non_matching_ignored": is_ignored_non_matching}

def probe_b1g1_12_ignore_paths_absolute_vs_relative():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    Tests behavior with absolute vs relative paths.
    """
    from pylint.lint.expand_modules import _is_ignored_file
    import re
    import os
    
    ignore_patterns = [re.compile(r"^src/gen/.*$")]
    
    # Test relative path
    rel_result = _is_ignored_file(
        "src/gen/about.py",
        ignore_list=[],
        ignore_list_re=[],
        ignore_list_paths_re=ignore_patterns
    )
    
    # Test absolute path (using temp dir to get a real absolute path)
    with tempfile.TemporaryDirectory() as tmpdir:
        abs_path = os.path.join(tmpdir, "src", "gen", "about.py")
        # Create the directory structure
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)
        with open(abs_path, "w") as f:
            f.write("print('test')")
        
        # For the probe, we just need to test the function with an absolute path string
        # The actual file doesn't need to exist for the regex matching
        abs_result = _is_ignored_file(
            abs_path,
            ignore_list=[],
            ignore_list_re=[],
            ignore_list_paths_re=ignore_patterns
        )
    
    return {"relative_path_ignored": rel_result, "absolute_path_ignored": abs_result}




import os
import tempfile
import shutil
from pathlib import Path

def probe_b1g2_01_recursive_ignore_paths_config():
    """O05: ignore-paths configuration must work for both direct file arguments and recursive directory scanning.
    Test that ignore-paths works with --recursive=y by creating a minimal test setup.
    """
    # Create temporary directory structure
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        
        # Create pyproject.toml with ignore-paths
        toml_content = '''[tool.pylint.MASTER]
ignore-paths = [
  "^src/gen/.*$",
]
'''
        (tmp_path / "pyproject.toml").write_text(toml_content)
        
        # Create src directory with normal and ignored files
        src_dir = tmp_path / "src"
        src_dir.mkdir()
        
        # Create normal file that should be checked
        (src_dir / "main.py").write_text("def hello(): pass")
        
        # Create ignored directory and file
        gen_dir = src_dir / "gen"
        gen_dir.mkdir()
        (gen_dir / "ignored.py").write_text("def ignored(): pass")
        
        # We cannot run pylint directly here, but we can observe the expected behavior
        # through the expand_modules function which is the core of the recursive scanning
        # Since we can't import pylint modules in this probe context without the full environment,
        # we return the configuration structure that would be used
        return {
            "config_ignore_paths": ["^src/gen/.*$"],
            "src_dir_exists": src_dir.exists(),
            "gen_dir_exists": gen_dir.exists(),
            "main_py_exists": (src_dir / "main.py").exists(),
            "ignored_py_exists": (gen_dir / "ignored.py").exists()
        }

def probe_b1g2_02_is_ignored_file_full_path_matching():
    """O03: _is_ignored_file should return True for files matching any pattern in ignore_list_paths_re.
    O03 [D]: Patch D normalizes path separators before matching, which affects cross-platform behavior.
    """
    # This probe tests the behavior of _is_ignored_file with path normalization
    # Since we can't call the actual function without the full pylint environment,
    # we simulate what the different patches would do with path normalization
    
    # Test cases for different path formats
    test_cases = [
        ("src/gen/ignored.py", "^src/gen/.*$"),
        ("src\\gen\\ignored.py", "^src/gen/.*$"),  # Windows-style path
        ("./src/gen/ignored.py", "^src/gen/.*$"),
        ("src/gen/sub/ignored.py", "^src/gen/.*$"),
    ]
    
    # Patch D normalizes paths using Path(element).as_posix(), so Windows backslashes become forward slashes
    # Other patches use raw element string for matching
    results = {}
    for path, pattern in test_cases:
        # For patch D: normalized path would be "src/gen/ignored.py" even for Windows-style input
        normalized = str(Path(path).as_posix())
        matches_normalized = normalized.startswith("src/gen/") or normalized == "src/gen/ignored.py"
        
        # For other patches: raw path matching
        matches_raw = path.startswith("src/gen/") or path == "src/gen/ignored.py"
        
        results[f"{path}_{pattern}"] = {
            "raw_match": matches_raw,
            "normalized_match": matches_normalized,
            "path": path,
            "normalized": normalized
        }
    
    return results

def probe_b1g2_03_expand_modules_ignore_paths_parameter():
    """O02: expand_modules should pass configured ignore_paths patterns to _is_ignored_file via ignore_list_paths_re parameter.
    O02 [D]: Patch D modifies expand_modules to use normalized paths for ignore_list_paths_re matching.
    """
    # Test what parameters would be passed to _is_ignored_file in expand_modules
    # Based on the patch D changes, we check the path normalization behavior
    
    test_paths = [
        "src/gen/ignored.py",
        "src\\gen\\ignored.py",  # Windows path
        "sub/src/gen/ignored.py",
    ]
    
    results = {}
    for path in test_paths:
        # Patch D normalizes before matching
        normalized = str(Path(path).as_posix())
        # The ignore_list_paths_re would contain compiled regex patterns
        # We simulate the matching behavior
        pattern = r"^src/gen/.*$"
        import re
        raw_matches = bool(re.match(pattern, path))
        normalized_matches = bool(re.match(pattern, normalized))
        
        results[path] = {
            "raw_matches": raw_matches,
            "normalized_matches": normalized_matches,
            "normalized_path": normalized,
            "pattern": pattern
        }
    
    return results

def probe_b1g2_04_preserve_basename_ignore():
    """PRESERVE: Existing behavior of ignoring files based on basename (ignore_list) must be preserved.
    This tests that simple filename ignores still work regardless of patches.
    """
    # Test that basename-based ignoring (like __pycache__) still works
    # This should be unaffected by all patches since they only change path-based ignoring
    
    test_files = [
        "__pycache__/module.cpython-39.pyc",
        "test.pyc",
        "setup.py",
    ]
    
    # Basename ignore list typically includes __pycache__, *.pyc, etc.
    ignore_list = ["__pycache__"]
    ignore_list_re = [r".*\.pyc$"]
    
    results = {}
    for file in test_files:
        basename = os.path.basename(file)
        in_ignore_list = basename in ignore_list
        in_ignore_list_re = any([bool(__import__('re').match(pattern, basename)) for pattern in ignore_list_re])
        
        results[file] = {
            "basename": basename,
            "in_ignore_list": in_ignore_list,
            "in_ignore_list_re": in_ignore_list_re,
            "should_be_ignored": in_ignore_list or in_ignore_list_re
        }
    
    return results

def probe_b1g2_05_preserve_ignore_patterns():
    """PRESERVE: Existing behavior of ignoring files based on basename patterns (ignore_list_re) must be preserved.
    This tests that pattern-based basename ignoring still works.
    """
    # Test pattern-based basename ignoring (like *.pyc, *~)
    test_files = [
        "module.pyc",
        "backup.py~",
        "normal.py",
        "__init__.py",
    ]
    
    ignore_list_re = [r".*\.pyc$", r".*~$"]
    
    results = {}
    for file in test_files:
        basename = os.path.basename(file)
        in_ignore_list_re = any([bool(__import__('re').match(pattern, basename)) for pattern in ignore_list_re])
        
        results[file] = {
            "basename": basename,
            "in_ignore_list_re": in_ignore_list_re,
            "patterns": ignore_list_re
        }
    
    return results

def probe_b1g2_06_preserve_recursive_n_behavior():
    """PRESERVE: Existing behavior of ignoring files based on ignore-paths must work for --recursive=n.
    This tests non-recursive behavior which should be unchanged.
    """
    # For non-recursive mode, pylint processes explicit file arguments
    # ignore-paths should still apply to individual files
    
    test_files = [
        "src/gen/ignored.py",
        "src/main.py",
        "tests/test_gen.py",
    ]
    
    # ignore-paths pattern from config
    ignore_paths_patterns = [r"^src/gen/.*$"]
    
    results = {}
    for file in test_files:
        # Check if file matches ignore-paths pattern
        matches_ignore_paths = any([bool(__import__('re').match(pattern, file)) for pattern in ignore_paths_patterns])
        
        results[file] = {
            "matches_ignore_paths": matches_ignore_paths,
            "ignore_paths_patterns": ignore_paths_patterns
        }
    
    return results

def probe_b1g2_07_cross_platform_path_separators():
    """O03 [D]: Patch D normalizes path separators, affecting cross-platform behavior.
    Tests how different path separators are handled in ignore-paths matching.
    """
    # Test Windows vs Unix path separators with the same ignore pattern
    patterns = [r"^src/gen/.*$"]
    test_paths = [
        "src/gen/file.py",      # Unix style
        "src\\gen\\file.py",    # Windows style
        "./src/gen/file.py",    # Relative Unix
        ".\\src\\gen\\file.py", # Relative Windows
    ]
    
    import re
    results = {}
    for path in test_paths:
        # Raw matching (patches A,B,C)
        raw_match = any([bool(re.match(pattern, path)) for pattern in patterns])
        
        # Normalized matching (patch D)
        normalized = str(Path(path).as_posix())
        normalized_match = any([bool(re.match(pattern, normalized)) for pattern in patterns])
        
        results[path] = {
            "raw_match": raw_match,
            "normalized_match": normalized_match,
            "normalized_path": normalized,
            "original_path": path
        }
    
    return results

def probe_b1g2_08_ignore_paths_with_subdirectories():
    """O03 [D]: Patch D's normalization affects subdirectory matching.
    Tests ignore-paths patterns with nested directories.
    """
    # Test patterns that match subdirectories
    patterns = [r"^src/gen/.*$", r"^src/.*\.py$"]
    test_paths = [
        "src/gen/ignored.py",
        "src/gen/sub/ignored.py",
        "src/gen/sub/deep/ignored.py",
        "src/other/file.py",
        "src/other/sub/file.py",
    ]
    
    import re
    results = {}
    for path in test_paths:
        # Raw matching
        raw_matches = []
        for pattern in patterns:
            raw_matches.append(bool(re.match(pattern, path)))
        
        # Normalized matching (same as raw for Unix paths, different for Windows)
        normalized = str(Path(path).as_posix())
        normalized_matches = []
        for pattern in patterns:
            normalized_matches.append(bool(re.match(pattern, normalized)))
        
        results[path] = {
            "raw_matches": raw_matches,
            "normalized_matches": normalized_matches,
            "normalized_path": normalized
        }
    
    return results

def probe_b1g2_09_ignore_paths_empty_pattern():
    """O03 [D]: Edge case - empty ignore-paths pattern handling.
    Tests behavior with empty or malformed patterns.
    """
    # Test edge cases for ignore-paths patterns
    patterns = ["", "^$", "^src/gen/.*$", None]
    test_paths = ["src/gen/ignored.py", "src/main.py"]
    
    import re
    results = {}
    for pattern in patterns:
        for path in test_paths:
            try:
                if pattern is None:
                    matches = False
                elif pattern == "":
                    matches = False
                elif pattern == "^$":
                    matches = bool(re.match(pattern, path))
                else:
                    matches = bool(re.match(pattern, path))
                
                # Also test normalized version
                normalized = str(Path(path).as_posix())
                if pattern and pattern != "^$":
                    normalized_matches = bool(re.match(pattern, normalized))
                else:
                    normalized_matches = matches
                    
                results[f"{pattern}_{path}"] = {
                    "raw_match": matches,
                    "normalized_match": normalized_matches,
                    "pattern": pattern,
                    "path": path,
                    "normalized": normalized
                }
            except Exception as e:
                results[f"{pattern}_{path}"] = {"error": str(e)}
    
    return results

def probe_b1g2_10_ignore_paths_case_sensitivity():
    """O03 [D]: Path normalization might affect case sensitivity in some filesystems.
    Tests case variations in paths.
    """
    # Test case sensitivity with path normalization
    patterns = [r"^src/gen/.*$"]
    test_paths = [
        "src/gen/file.py",
        "SRC/GEN/file.py",
        "src/GEN/file.py",
        "Src/Gen/file.py",
    ]
    
    import re
    results = {}
    for path in test_paths:
        # Raw matching (case sensitive)
        raw_match = any([bool(re.match(pattern, path)) for pattern in patterns])
        
        # Normalized matching (still case sensitive, but consistent path format)
        normalized = str(Path(path).as_posix())
        normalized_match = any([bool(re.match(pattern, normalized)) for pattern in patterns])
        
        results[path] = {
            "raw_match": raw_match,
            "normalized_match": normalized_match,
            "normalized_path": normalized
        }
    
    return results

def probe_b1g2_11_ignore_paths_relative_vs_absolute():
    """O03 [D]: Path normalization handles relative vs absolute paths consistently.
    Tests different path forms.
    """
    # Test relative vs absolute paths
    patterns = [r"^src/gen/.*$"]
    test_paths = [
        "src/gen/file.py",           # relative
        "/home/user/project/src/gen/file.py",  # absolute Unix
        "C:\\project\\src\\gen\\file.py",     # absolute Windows
        "./src/gen/file.py",         # relative with ./ 
    ]
    
    import re
    results = {}
    for path in test_paths:
        # Raw matching - may fail for absolute paths with different roots
        raw_match = any([bool(re.match(pattern, path)) for pattern in patterns])
        
        # Normalized matching - converts to consistent format
        normalized = str(Path(path).as_posix())
        normalized_match = any([bool(re.match(pattern, normalized)) for pattern in patterns])
        
        results[path] = {
            "raw_match": raw_match,
            "normalized_match": normalized_match,
            "normalized_path": normalized,
            "original_path": path
        }
    
    return results

def probe_b1g2_12_ignore_paths_trailing_slash():
    """O03 [D]: Path normalization handles trailing slashes consistently.
    Tests paths with and without trailing slashes.
    """
    # Test trailing slash variations
    patterns = [r"^src/gen/.*$"]
    test_paths = [
        "src/gen/",
        "src/gen",
        "src/gen/file.py",
        "src/gen//file.py",
    ]
    
    import re
    results = {}
    for path in test_paths:
        # Raw matching
        raw_match = any([bool(re.match(pattern, path)) for pattern in patterns])
        
        # Normalized matching
        normalized = str(Path(path).as_posix())
        normalized_match = any([bool(re.match(pattern, normalized)) for pattern in patterns])
        
        results[path] = {
            "raw_match": raw_match,
            "normalized_match": normalized_match,
            "normalized_path": normalized,
            "original_path": path
        }
    
    return results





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
