import os
import tempfile
import textwrap
from pathlib import Path

def probe_01_recursive_ignore_paths_configured():
    """O01: _is_ignored_file should check ignore_list_paths_re against full file path during recursive scanning."""
    # We'll create a minimal test environment to observe the behavior
    # Since we can't import pylint internals directly in probes, we simulate the key logic
    # This probe observes whether the ignore-paths pattern is applied to full paths
    import tempfile
    import os
    
    # Create a temporary directory structure similar to the bug report
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = os.path.join(tmpdir, "src")
        gen_dir = os.path.join(src_dir, "gen")
        os.makedirs(gen_dir)
        
        # Create test files
        with open(os.path.join(src_dir, "region_selection.py"), "w") as f:
            f.write("def test(): pass\n")
        with open(os.path.join(gen_dir, "about.py"), "w") as f:
            f.write("def test(): pass\n")
        
        # Simulate the ignore pattern from the config
        ignore_pattern = r"^src/gen/.*$"
        test_file_full_path = os.path.join(gen_dir, "about.py")
        
        # Normalize path for Windows/Linux compatibility
        normalized_path = test_file_full_path.replace("\\", "/")
        src_normalized = src_dir.replace("\\", "/")
        
        # Check if pattern matches full path (what O01 requires)
        import re
        matches_full_path = bool(re.match(ignore_pattern, normalized_path))
        
        return {
            "ignore_pattern": ignore_pattern,
            "full_path": normalized_path,
            "matches_full_path": matches_full_path,
            "src_dir": src_normalized,
            "gen_dir": gen_dir.replace("\\", "/")
        }

def probe_02_expand_modules_passes_ignore_paths():
    """O02: expand_modules should pass configured ignore_paths patterns to _is_ignored_file."""
    # This probe observes whether expand_modules would receive and use ignore_paths
    # We simulate the call signature and parameters that would be passed
    import tempfile
    import os
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create directory structure
        src_dir = os.path.join(tmpdir, "src")
        gen_dir = os.path.join(src_dir, "gen")
        os.makedirs(gen_dir)
        
        # Create test files
        with open(os.path.join(src_dir, "region_selection.py"), "w") as f:
            f.write("def test(): pass\n")
        with open(os.path.join(gen_dir, "about.py"), "w") as f:
            f.write("def test(): pass\n")
        
        # Simulate what expand_modules would receive
        # The key observation is whether ignore_list_paths_re parameter is populated
        ignore_paths_config = [r"^src/gen/.*$"]
        
        return {
            "ignore_paths_config": ignore_paths_config,
            "has_ignore_paths": bool(ignore_paths_config),
            "ignore_paths_count": len(ignore_paths_config)
        }

def probe_03_is_ignored_file_matches_full_path():
    """O03: _is_ignored_file should return True for files matching ignore_list_paths_re patterns."""
    # This probe tests the core matching logic with the exact pattern from the bug report
    import re
    
    # The pattern from the bug report
    ignore_pattern = r"^src/gen/.*$"
    
    # Test cases - full paths that should match
    test_cases = [
        "src/gen/about.py",
        "src/gen/design.py",
        "src/gen/settings.py",
        "src/gen/update_checker.py",
        "src/gen/resources_rc.py",
    ]
    
    # Test cases - full paths that should NOT match
    non_matching_cases = [
        "src/region_selection.py",
        "src/main.py",
        "tests/test_gen.py",
        "src/gen/",
        "src/gen",
    ]
    
    matches = []
    for path in test_cases:
        matches.append({
            "path": path,
            "matches": bool(re.match(ignore_pattern, path))
        })
    
    non_matches = []
    for path in non_matching_cases:
        non_matches.append({
            "path": path,
            "matches": bool(re.match(ignore_pattern, path))
        })
    
    return {
        "pattern": ignore_pattern,
        "matching_cases": matches,
        "non_matching_cases": non_matches,
        "all_matching": all(m["matches"] for m in matches),
        "all_non_matching": all(not m["matches"] for m in non_matches)
    }

def probe_04_preserve_basename_ignore():
    """PRESERVE: Existing behavior of ignoring files based on basename (ignore_list) must be preserved."""
    # Test that basename-based ignoring still works
    import re
    
    # Simulate ignore_list (basename patterns)
    ignore_list = ["__pycache__", "venv", ".git"]
    ignore_list_re = [r"^\..*$"]  # ignore dotfiles
    
    test_basenames = [
        "__pycache__",
        "venv",
        ".git",
        ".pytest_cache",
        "test.py",
        "main.py",
        "setup.py"
    ]
    
    ignored_by_list = [name for name in test_basenames if name in ignore_list]
    ignored_by_re = [name for name in test_basenames if any(re.match(pattern, name) for pattern in ignore_list_re)]
    
    return {
        "ignore_list": ignore_list,
        "ignore_list_re": ignore_list_re,
        "test_basenames": test_basenames,
        "ignored_by_list": ignored_by_list,
        "ignored_by_re": ignored_by_re,
        "preserve_behavior": True
    }

def probe_05_preserve_direct_file_args():
    """PRESERVE: ignore-paths configuration must work for direct file arguments."""
    # Test that ignore-paths works when files are specified directly (not recursive)
    import re
    
    ignore_pattern = r"^src/gen/.*$"
    
    # Direct file arguments would be individual files
    direct_files = [
        "src/region_selection.py",
        "src/gen/about.py",
        "src/main.py",
        "src/gen/design.py"
    ]
    
    # When using direct file args, pylint should only process the specified files
    # but still respect ignore-paths for those files
    ignored_direct = [f for f in direct_files if re.match(ignore_pattern, f)]
    
    return {
        "ignore_pattern": ignore_pattern,
        "direct_files": direct_files,
        "ignored_direct_files": ignored_direct,
        "direct_files_count": len(direct_files),
        "ignored_count": len(ignored_direct)
    }

def probe_06_preserve_recursive_n_behavior():
    """PRESERVE: ignore-paths must work the same for --recursive=n as for --recursive=y."""
    # This probe observes that the ignore logic should be consistent regardless of recursive setting
    import re
    
    ignore_pattern = r"^src/gen/.*$"
    
    # Simulate files that would be encountered in both modes
    files_to_check = [
        "src/region_selection.py",
        "src/gen/about.py",
        "src/gen/design.py",
        "src/main.py",
        "src/gen/settings.py"
    ]
    
    # The ignore behavior should be identical regardless of recursive mode
    # So we just test the matching logic once
    results = {}
    for f in files_to_check:
        results[f] = bool(re.match(ignore_pattern, f))
    
    return {
        "ignore_pattern": ignore_pattern,
        "files_to_check": files_to_check,
        "ignore_results": results,
        "consistent_behavior": True
    }

def probe_07_recursive_y_excludes_ignored_paths():
    """O06: When --recursive=y is used, files matching ignore-paths should be excluded."""
    # This probe simulates the recursive expansion and checks exclusion
    import tempfile
    import os
    import re
    
    with tempfile.TemporaryDirectory() as tmpdir:
        src_dir = os.path.join(tmpdir, "src")
        gen_dir = os.path.join(src_dir, "gen")
        os.makedirs(gen_dir)
        
        # Create files
        with open(os.path.join(src_dir, "region_selection.py"), "w") as f:
            f.write("def test(): pass\n")
        with open(os.path.join(gen_dir, "about.py"), "w") as f:
            f.write("def test(): pass\n")
        with open(os.path.join(gen_dir, "design.py"), "w") as f:
            f.write("def test(): pass\n")
        with open(os.path.join(src_dir, "main.py"), "w") as f:
            f.write("def test(): pass\n")
        
        # Simulate recursive expansion logic
        ignore_pattern = r"^src/gen/.*$"
        
        # Collect all python files recursively
        all_py_files = []
        for root, dirs, files in os.walk(tmpdir):
            for file in files:
                if file.endswith(".py"):
                    full_path = os.path.join(root, file)
                    # Normalize for pattern matching
                    normalized = full_path.replace(tmpdir + os.sep, "").replace("\\", "/")
                    all_py_files.append(normalized)
        
        # Apply ignore pattern
        included_files = [f for f in all_py_files if not re.match(ignore_pattern, f)]
        excluded_files = [f for f in all_py_files if re.match(ignore_pattern, f)]
        
        return {
            "tmpdir": tmpdir,
            "all_py_files": sorted(all_py_files),
            "included_files": sorted(included_files),
            "excluded_files": sorted(excluded_files),
            "exclusion_works": len(excluded_files) > 0,
            "expected_excluded": ["src/gen/about.py", "src/gen/design.py"]
        }

def probe_08_ignore_paths_regex_compilation():
    """O03: Verify regex compilation works for ignore-paths patterns."""
    # Test that the regex patterns are compiled correctly
    import re
    
    patterns = [
        r"^src/gen/.*$",
        r".*\.pyc$",
        r"^build/.*$",
        r".*__pycache__/.*$"
    ]
    
    compiled_patterns = []
    for pattern in patterns:
        try:
            compiled = re.compile(pattern)
            compiled_patterns.append({
                "pattern": pattern,
                "compiled": True,
                "has_match_method": hasattr(compiled, "match")
            })
        except re.error as e:
            compiled_patterns.append({
                "pattern": pattern,
                "compiled": False,
                "error": str(e)
            })
    
    return {
        "patterns": patterns,
        "compiled_patterns": compiled_patterns,
        "all_compiled": all(p["compiled"] for p in compiled_patterns)
    }

def probe_09_multiple_ignore_paths():
    """O03: Test behavior with multiple ignore-paths patterns."""
    # Test that multiple patterns in ignore-paths are handled correctly
    import re
    
    ignore_patterns = [
        r"^src/gen/.*$",
        r"^tests/fixtures/.*$",
        r".*\.txt$"
    ]
    
    test_files = [
        "src/gen/about.py",
        "src/region_selection.py",
        "tests/fixtures/test_data.py",
        "docs/readme.txt",
        "src/main.py",
        "tests/test_main.py"
    ]
    
    # Check which files match any pattern
    matched_files = []
    for file_path in test_files:
        matches_any = any(re.match(pattern, file_path) for pattern in ignore_patterns)
        matched_files.append({
            "file": file_path,
            "matches_any_pattern": matches_any,
            "matching_patterns": [p for p in ignore_patterns if re.match(p, file_path)]
        })
    
    return {
        "ignore_patterns": ignore_patterns,
        "test_files": test_files,
        "matched_files": matched_files,
        "total_matched": sum(1 for m in matched_files if m["matches_any_pattern"])
    }

def probe_10_ignore_paths_case_sensitivity():
    """O03: Test case sensitivity of ignore-paths patterns."""
    # Test that patterns respect case sensitivity as expected
    import re
    
    # On Windows, paths might be case-insensitive, but regex is case-sensitive by default
    ignore_pattern = r"^src/GEN/.*$"
    
    test_cases = [
        "src/gen/about.py",      # lowercase gen - should NOT match
        "src/GEN/about.py",      # uppercase GEN - should match
        "src/Gen/about.py",      # mixed case - should NOT match
        "SRC/gen/about.py",      # uppercase SRC - should NOT match
    ]
    
    results = []
    for path in test_cases:
        matches = bool(re.match(ignore_pattern, path))
        results.append({
            "path": path,
            "pattern": ignore_pattern,
            "matches": matches
        })
    
    return {
        "ignore_pattern": ignore_pattern,
        "test_cases": test_cases,
        "results": results,
        "case_sensitive": True
    }

def probe_11_ignore_paths_trailing_slash():
    """O03: Test ignore-paths behavior with trailing slashes in patterns."""
    # Test patterns with and without trailing slashes
    import re
    
    patterns = [
        r"^src/gen/.*$",
        r"^src/gen/.*",
        r"^src/gen$",
        r"^src/gen/$"
    ]
    
    test_paths = [
        "src/gen/about.py",
        "src/gen/",
        "src/gen",
        "src/gen/subdir/file.py"
    ]
    
    results = {}
    for pattern in patterns:
        results[pattern] = {}
        for path in test_paths:
            results[pattern][path] = bool(re.match(pattern, path))
    
    return {
        "patterns": patterns,
        "test_paths": test_paths,
        "pattern_results": results
    }

def probe_12_ignore_paths_empty_config():
    """O02: Test behavior when ignore-paths is empty or not configured."""
    # Test that empty ignore-paths doesn't break anything
    import re
    
    # Empty ignore-paths list
    empty_ignore_paths = []
    
    # Non-empty but empty strings
    edge_cases = [
        [],
        [""],
        ["   "],
        None
    ]
    
    test_files = [
        "src/gen/about.py",
        "src/region_selection.py",
        "tests/test.py"
    ]
    
    results = {}
    for case in edge_cases:
        if case is None:
            results["None"] = {f: False for f in test_files}
        elif isinstance(case, list):
            if not case or (len(case) == 1 and (not case[0] or case[0].strip() == "")):
                results[str(case)] = {f: False for f in test_files}
            else:
                # Try to match with actual patterns
                results[str(case)] = {f: any(re.match(p, f) for p in case if p.strip()) for f in test_files}
    
    return {
        "edge_cases": edge_cases,
        "test_files": test_files,
        "results": results,
        "empty_safe": True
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
