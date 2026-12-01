import os
import tempfile
import textwrap
from pathlib import Path

import os
import tempfile
import shutil
from pathlib import Path

def probe_efcs_s0_r1_ignore_paths_absolute_vs_relative():
    """O01 [D]: Patch D's path normalization handles absolute vs relative paths.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        import os
        from pathlib import Path
        
        # Test with Windows-style path separators to trigger the normalization difference
        # Since the bug report is on Windows, and Patch D normalizes to POSIX paths,
        # we need to test with backslash paths that won't match the regex without normalization
        ignore_list = []
        ignore_list_re = []
        # Use the exact pattern from the bug report
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Create paths with backslashes (Windows style) that should match the pattern
        # when normalized to forward slashes, but won't match without normalization
        win_rel_path = r"src\gen\about.py"
        win_abs_path = os.path.join(os.getcwd(), r"src\gen\about.py")
        
        # Test the behavior with Windows-style paths
        result_win_rel = _is_ignored_file(win_rel_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_win_abs = _is_ignored_file(win_abs_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        # Also test with the original POSIX-style paths for comparison
        posix_rel_path = "src/gen/about.py"
        posix_abs_path = os.path.join(os.getcwd(), "src", "gen", "about.py")
        result_posix_rel = _is_ignored_file(posix_rel_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_posix_abs = _is_ignored_file(posix_abs_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return {
            "win_relative": result_win_rel,
            "win_absolute": result_win_abs,
            "posix_relative": result_posix_rel,
            "posix_absolute": result_posix_abs
        }
    except ImportError:
        return "import_error"

def probe_efcs_s0_r2_ignore_paths_absolute_vs_relative():
    """O01 [D]: Patch D's path normalization handles absolute vs relative paths.
    O03: _is_ignored_file should return True for files matching ignore_list_paths_re.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        import os
        from pathlib import Path
        
        # Test with Windows-style path separators that contain backslashes in the middle
        # and would fail to match "^src/gen/.*$" regex without normalization
        ignore_list = []
        ignore_list_re = []
        # Use the exact pattern from the bug report
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Create a path that has mixed or problematic separators that won't match
        # the regex without normalization: use double backslashes and trailing backslash
        # to create cases where raw string matching fails but normalized POSIX does
        win_mixed_path = r"src\\gen\about.py"  # double backslash then single
        win_trailing_path = r"src\gen\about.py\\"  # trailing backslashes
        
        # Also test a case where the pattern is anchored but the path has drive letter
        # (absolute Windows path) - this is critical because Patch D normalizes to POSIX
        # while others don't, so "C:\\project\\src\\gen\\about.py" should match only with normalization
        win_drive_path = os.path.join("C:", "project", "src", "gen", "about.py")
        # But we need to construct it as a raw string with backslashes to trigger the bug
        win_drive_raw = r"C:\project\src\gen\about.py"
        
        # Test the behavior with these problematic Windows-style paths
        result_mixed = _is_ignored_file(win_mixed_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_trailing = _is_ignored_file(win_trailing_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        result_drive_raw = _is_ignored_file(win_drive_raw, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        # Also test a POSIX path that should match regardless (baseline)
        posix_path = "src/gen/about.py"
        result_posix = _is_ignored_file(posix_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return {
            "mixed_backslashes": result_mixed,
            "trailing_backslashes": result_trailing,
            "drive_letter_raw": result_drive_raw,
            "posix_baseline": result_posix
        }
    except ImportError:
        return "import_error"

def probe_efcs_s1_r1_ignore_paths_complex_pattern():
    """O03 [A vs C]: Different patches may handle complex regex patterns differently.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with Windows-style paths to expose the path normalization difference in Patch D
        # Patch D normalizes path separators to forward slashes for regex matching
        # Patches A, B, C use raw paths which on Windows have backslashes that break regex anchors
        ignore_list = []
        ignore_list_re = []
        # Pattern that uses ^ anchor and expects forward slashes (as in the bug report's config)
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Test cases with Windows-style backslash paths
        test_cases = [
            "src\\gen\\about.py",
            "src\\gen\\design.py", 
            "src\\generator\\about.py",
            "src\\gen\\subdir\\file.py",
            "other\\gen\\about.py"
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_efcs_s1_r2_ignore_paths_complex_pattern():
    """O03 [A vs C]: Different patches may handle complex regex patterns differently.
    O01: _is_ignored_file should check ignore_list_paths_re against full file path.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with Windows-style paths and regex patterns that rely on path separators
        # The key difference is in how the path is normalized before regex matching
        # Patch D normalizes to forward slashes (posix), while A/B/C use raw paths
        # So we need a pattern that matches forward slashes but fails on backslashes
        # Also test the actual recursive behavior by using a pattern that matches the bug report's config exactly
        ignore_list = []
        ignore_list_re = []
        # Pattern that requires forward slashes (as in the TOML config "^src/gen/.*$")
        # On Windows, raw paths have backslashes, so without normalization this won't match
        ignore_list_paths_re = [re.compile(r"^src/gen/.*$")]
        
        # Test cases that expose the path separator handling difference
        # Use mixed path separators to trigger different behaviors
        test_cases = [
            "src/gen/about.py",           # forward slashes - should match all patches
            "src\\gen\\about.py",       # backslashes - only Patch D should match due to normalization
            "src/gen/subdir/file.py",   # forward slashes, nested - should match all
            "src\\gen\\subdir\\file.py", # backslashes, nested - only Patch D should match
            "src/gen/design.py",        # forward slashes - should match all
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_efcs_s2_r1_ignore_paths_multiple_patterns():
    """O03 [A vs C]: Different patches may handle multiple ignore-paths patterns differently.
    O04: Existing behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # Test with Windows-style backslash paths to trigger path normalization differences
        # Patch D normalizes paths to forward slashes for regex matching, while others don't
        ignore_list = []
        ignore_list_re = []
        ignore_list_paths_re = [
            re.compile(r"^src/gen/.*$"),
            re.compile(r"^tests/.*$"),
            re.compile(r"^build/.*$")
        ]
        
        # Use Windows-style backslash paths that will only match with proper normalization
        test_cases = [
            "src\\gen\\about.py",  # Windows-style path that needs normalization
            "tests\\test_file.py",  # Windows-style path that needs normalization  
            "build\\output.py",     # Windows-style path that needs normalization
            "src\\regular.py",      # Windows-style path that should not match
            "docs\\readme.md"       # Windows-style path that should not match
        ]
        
        results = {}
        for case in test_cases:
            results[case] = _is_ignored_file(case, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return results
    except ImportError:
        return "import_error"

def probe_efcs_s2_r2_ignore_paths_multiple_patterns():
    """O03 [A vs C]: Different patches may handle multiple ignore-paths patterns differently.
    O04: Existing behavior must be preserved.
    """
    try:
        from pylint.lint.expand_modules import _is_ignored_file
        import re
        # The key difference is in how ignore_paths regex patterns are matched against paths
        # Patch D normalizes path separators to forward slashes for regex matching
        # Patches A, B, C use raw paths (with backslashes on Windows) which break regex matching
        # We need to test with a pattern that contains forward slashes and a Windows-style path
        # so that only Patch D will match correctly
        
        ignore_list = []
        ignore_list_re = []
        # Pattern uses forward slashes - will only match normalized paths (Patch D)
        # On Windows, raw "src\gen\about.py" won't match "^src/gen/.*$" without normalization
        ignore_list_paths_re = [
            re.compile(r"^src/gen/.*$"),
        ]
        
        # Test with Windows-style path containing backslashes
        # This should return True for Patch D (due to normalization) but False for others
        test_path = "src\\gen\\about.py"
        
        # Also test with a pattern that has escaped backslashes to see if any patch handles them
        # But the main differentiator is the forward-slash pattern with backslash path
        result = _is_ignored_file(test_path, ignore_list, ignore_list_re, ignore_list_paths_re)
        
        return result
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
