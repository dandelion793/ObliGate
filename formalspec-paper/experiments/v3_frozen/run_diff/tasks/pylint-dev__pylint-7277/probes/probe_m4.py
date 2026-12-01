import os
import sys
import runpy
from unittest import mock


def probe_01_empty_path_first():
    """O03: sys.path[0] is not modified when it's 'something' (neither '', '.', nor cwd)
    O03 [A vs B vs C vs D]: Patch C lacks bounds check and will crash on empty sys.path
    """
    original_path = sys.path[:]
    try:
        sys.path.insert(0, "something")
        # Run pylint module programmatically to trigger modify_sys_path
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0]
    finally:
        sys.path[:] = original_path


def probe_02_empty_string_first():
    """O02: sys.path[0] is removed when it's ""
    PRESERVE: existing behavior for empty string case
    """
    original_path = sys.path[:]
    try:
        sys.path.insert(0, "")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path


def probe_03_dot_first():
    """O02: sys.path[0] is removed when it's "."
    PRESERVE: existing behavior for "." case
    """
    original_path = sys.path[:]
    try:
        sys.path.insert(0, ".")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path


def probe_04_cwd_first():
    """O02: sys.path[0] is removed when it's os.getcwd()
    PRESERVE: existing behavior for cwd case
    """
    original_path = sys.path[:]
    cwd = os.getcwd()
    try:
        sys.path.insert(0, cwd)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path


def probe_05_non_cwd_absolute_path():
    """O03: sys.path[0] is preserved when it's an absolute path different from cwd
    O03 [A vs B vs C vs D]: Patch C crashes on empty path; A/D handle edge cases differently
    """
    original_path = sys.path[:]
    try:
        # Use a path that's absolute but not cwd
        alt_path = "/" if os.getcwd() != "/" else "/tmp"
        sys.path.insert(0, alt_path)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0]
    finally:
        sys.path[:] = original_path


def probe_06_pythonpath_start_colon_no_cwd():
    """O04: PYTHONPATH starting with ":" should remove cwd from position 0 only if present
    O04 [A vs B vs C vs D]: Patch A/D have more complex logic for PYTHONPATH handling
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    try:
        os.environ["PYTHONPATH"] = ":/other/path"
        sys.path.insert(0, os.getcwd())
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0] if sys.path else None
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_07_pythonpath_end_colon_no_cwd():
    """O04: PYTHONPATH ending with ":" should remove cwd from position 1 only if present
    O04 [A vs B vs C vs D]: Patch A/D have different index logic for end-colon case
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    try:
        os.environ["PYTHONPATH"] = "/other/path:"
        # Insert two items so position 1 exists
        sys.path.insert(0, "first")
        sys.path.insert(1, os.getcwd())
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[1] if len(sys.path) > 1 else None
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_08_empty_sys_path():
    """O03: Behavior when sys.path is empty before modify_sys_path runs
    O03 [C]: Patch C will crash with IndexError, others handle gracefully
    """
    original_path = sys.path[:]
    try:
        sys.path.clear()
        with mock.patch("sys.argv", ["pylint"]):
            # This should trigger modify_sys_path
            try:
                runpy.run_module("pylint", run_name="__main__", alter_sys=True)
                return "no_exception"
            except Exception as e:
                return type(e).__name__
    finally:
        sys.path[:] = original_path


def probe_09_pythonpath_start_colon_with_dot():
    """O04: PYTHONPATH ":." should NOT remove anything (per requirement)
    PRESERVE: existing behavior for special PYTHONPATH cases
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    try:
        os.environ["PYTHONPATH"] = ":."
        sys.path.insert(0, ".")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0]
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_10_pythonpath_end_colon_with_cwd():
    """O04: PYTHONPATH "cwd:" should NOT remove anything (per requirement)
    PRESERVE: existing behavior for special PYTHONPATH cases
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    try:
        os.environ["PYTHONPATH"] = f"{cwd}:"
        sys.path.insert(1, cwd)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[1] if len(sys.path) > 1 else None
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_11_relative_path_not_dot():
    """O03: sys.path[0] is preserved when it's a relative path like "subdir" (not "." or "")
    O03 [A vs B vs C vs D]: All patches should preserve, but A/D have more complex cwd resolution
    """
    original_path = sys.path[:]
    try:
        sys.path.insert(0, "subdir")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0]
    finally:
        sys.path[:] = original_path


def probe_12_cwd_normalization():
    """O03: sys.path[0] with normalized cwd should be removed (e.g., "./" vs cwd)
    O03 [D]: Only Patch D attempts path normalization; others use exact string match
    """
    original_path = sys.path[:]
    try:
        # On Unix, "./" may normalize to cwd; on Windows, same idea
        cwd = os.getcwd()
        # Try a variant that might normalize
        test_path = os.path.join(".", "")  # This gives "./" on Unix, ".\\" on Windows
        sys.path.insert(0, test_path)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path


def probe_13_pythonpath_start_colon_with_empty():
    """O04: PYTHONPATH ":" should remove cwd from position 0 if present
    O04 [A vs D]: Different handling of empty PYTHONPATH entries
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    try:
        os.environ["PYTHONPATH"] = ":"
        sys.path.insert(0, os.getcwd())
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_14_multiple_cwd_entries():
    """O04: When multiple cwd entries exist, only specified positions should be affected
    O04 [A vs D]: Different strategies for which index to remove in PYTHONPATH cases
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    try:
        os.environ["PYTHONPATH"] = ":"
        # Insert cwd at positions 0 and 1
        sys.path.insert(0, cwd)
        sys.path.insert(1, cwd)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return [sys.path[0] if sys.path else None,
                sys.path[1] if len(sys.path) > 1 else None]
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_15_unicode_path():
    """O03: sys.path[0] with unicode path that equals cwd should be handled
    O03 [D]: Only Patch D normalizes paths; others do exact string comparison
    """
    original_path = sys.path[:]
    try:
        cwd = os.getcwd()
        # Use same cwd but ensure it's a string (it already is)
        sys.path.insert(0, cwd)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path


def probe_16_pythonpath_end_colon_with_dot():
    """O04: PYTHONPATH ".:" should NOT remove anything (per requirement)
    PRESERVE: existing behavior for special PYTHONPATH cases
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    try:
        os.environ["PYTHONPATH"] = ".:"
        sys.path.insert(1, ".")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[1] if len(sys.path) > 1 else None
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_17_sys_path_none_check():
    """O03 [A vs B vs C]: Patch C has no sys.path check before indexing, others do
    O03: Behavior when sys.path is unexpectedly None (though unlikely in practice)
    """
    original_path = sys.path[:]
    try:
        # Temporarily replace sys.path with None to test bounds checking
        # But we can't actually set it to None, so we test the empty case instead
        # which reveals the same issue as probe_08
        sys.path.clear()
        with mock.patch("sys.argv", ["pylint"]):
            try:
                runpy.run_module("pylint", run_name="__main__", alter_sys=True)
                return "no_exception"
            except IndexError:
                return "IndexError"
            except Exception as e:
                return type(e).__name__
    finally:
        sys.path[:] = original_path


def probe_18_absolute_vs_relative_cwd():
    """O03 [D]: Patch D normalizes paths, so "./" and cwd should be equivalent
    Others use exact string match so they won't remove "./" unless it equals cwd string
    """
    original_path = sys.path[:]
    try:
        cwd = os.getcwd()
        # On most systems, "./" is not equal to cwd string, but normalizes to it
        sys.path.insert(0, "./")
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return sys.path[0] if sys.path else None
    finally:
        sys.path[:] = original_path


def probe_19_pythonpath_complex():
    """O04 [A vs D]: Complex PYTHONPATH like "::path:" should trigger specific removal logic
    A uses simple index-based removal, D uses loop-based first-match
    """
    original_path = sys.path[:]
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    try:
        os.environ["PYTHONPATH"] = "::" + cwd + ":"
        # Insert cwd at position 0 and 1
        sys.path.insert(0, cwd)
        sys.path.insert(1, cwd)
        with mock.patch("sys.argv", ["pylint"]):
            runpy.run_module("pylint", run_name="__main__", alter_sys=True)
        return len(sys.path)
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


def probe_20_non_string_path_entry():
    """O03 [D]: Patch D has try/except around os.path.abspath, others don't handle exceptions
    Test with invalid path entry that causes exception during normalization
    """
    original_path = sys.path[:]
    try:
        # Insert something that might cause os.path.abspath to fail
        # Like a bytes object on some systems, but we'll use a string that's problematic
        sys.path.insert(0, "\x00invalid")
        with mock.patch("sys.argv", ["pylint"]):
            try:
                runpy.run_module("pylint", run_name="__main__", alter_sys=True)
                return "no_exception"
            except Exception as e:
                return type(e).__name__
    finally:
        sys.path[:] = original_path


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
