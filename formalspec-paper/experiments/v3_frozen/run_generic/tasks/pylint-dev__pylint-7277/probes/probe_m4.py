import os
import sys
import tempfile
import runpy

def probe_01_empty_path():
    """O03: sys.path[0] is neither '', '.', nor os.getcwd() -> should not modify sys.path"""
    original_path = sys.path.copy()
    sys.path.insert(0, "/nonexistent/path/for/test")
    try:
        # Import and call modify_sys_path
        import pylint
        pylint.modify_sys_path()
        return sys.path[:len(original_path)] == original_path[:len(sys.path)]
    finally:
        sys.path[:] = original_path

def probe_02_empty_string_path():
    """O01: sys.path[0] is '' -> should remove first item"""
    original_path = sys.path.copy()
    sys.path.insert(0, "")
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) and sys.path[0] == original_path[1] if len(original_path) > 1 else True
    finally:
        sys.path[:] = original_path

def probe_03_dot_path():
    """O01: sys.path[0] is '.' -> should remove first item"""
    original_path = sys.path.copy()
    sys.path.insert(0, ".")
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) and sys.path[0] == original_path[1] if len(original_path) > 1 else True
    finally:
        sys.path[:] = original_path

def probe_04_cwd_path():
    """O01: sys.path[0] is os.getcwd() -> should remove first item"""
    original_path = sys.path.copy()
    cwd = os.getcwd()
    sys.path.insert(0, cwd)
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) and sys.path[0] == original_path[1] if len(original_path) > 1 else True
    finally:
        sys.path[:] = original_path

def probe_05_non_matching_path():
    """O03: sys.path[0] is a non-matching path (not '', '.', or cwd) -> should not modify sys.path"""
    original_path = sys.path.copy()
    test_path = "/tmp/test_path_for_probe"
    sys.path.insert(0, test_path)
    try:
        import pylint
        pylint.modify_sys_path()
        return sys.path[0] == test_path and len(sys.path) == len(original_path)
    finally:
        sys.path[:] = original_path

def probe_06_pythonpath_start_colon():
    """O04: PYTHONPATH starts with ':' but not ':<cwd>' or ':.' -> should pop second item"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    # Set PYTHONPATH to start with colon but not match cwd or dot
    os.environ["PYTHONPATH"] = ":/some/other/path"
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item (""), then second item due to PYTHONPATH
        return len(sys.path) == len(original_path) - 2
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_07_pythonpath_end_colon():
    """O04: PYTHONPATH ends with ':' but not '<cwd>:' or '.:' -> should pop third item (index 1)"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    # Set PYTHONPATH to end with colon but not match cwd or dot
    os.environ["PYTHONPATH"] = "/some/other/path:"
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item (""), then third item (index 1) due to PYTHONPATH
        return len(sys.path) == len(original_path) - 2
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_08_pythonpath_exact_cwd_colon():
    """O04: PYTHONPATH is '<cwd>:' -> should NOT pop third item"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    os.environ["PYTHONPATH"] = cwd + ":"
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item only
        return len(sys.path) == len(original_path) - 1
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_09_pythonpath_exact_dot_colon():
    """O04: PYTHONPATH is '.:' -> should NOT pop third item"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = ".:"
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item only
        return len(sys.path) == len(original_path) - 1
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_10_pythonpath_exact_colon_cwd():
    """O04: PYTHONPATH is ':<cwd>' -> should NOT pop second item"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    cwd = os.getcwd()
    os.environ["PYTHONPATH"] = ":" + cwd
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item only
        return len(sys.path) == len(original_path) - 1
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_11_pythonpath_exact_colon_dot():
    """O04: PYTHONPATH is ':.' -> should NOT pop second item"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    os.environ["PYTHONPATH"] = ":."
    sys.path.insert(0, "")  # ensure first item is removable per O01
    try:
        import pylint
        pylint.modify_sys_path()
        # Should have removed first item only
        return len(sys.path) == len(original_path) - 1
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env

def probe_12_runpy_integration():
    """PRESERVE: runpy.run_module('pylint', ...) should still work without crashing"""
    original_path = sys.path.copy()
    # Insert a custom path that shouldn't be removed
    test_path = "/tmp/pylint_test_path"
    sys.path.insert(0, test_path)
    try:
        # This should not raise an exception even if modify_sys_path is called internally
        # We can't capture stdout easily without patching, so we just check it doesn't crash
        import runpy
        # Use a minimal test that won't actually run full pylint but will trigger modify_sys_path
        # Since we can't easily intercept the actual run, we simulate by checking if the module loads
        import pylint
        pylint.modify_sys_path()  # This is what runpy would trigger
        return "no_exception"
    except Exception as e:
        return f"exception: {type(e).__name__}"
    finally:
        sys.path[:] = original_path

def probe_13_preserve_cwd_removal():
    """PRESERVE: When sys.path[0] is os.getcwd(), it is still removed (existing behavior)"""
    original_path = sys.path.copy()
    cwd = os.getcwd()
    sys.path.insert(0, cwd)
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) - 1 and sys.path[0] != cwd
    finally:
        sys.path[:] = original_path

def probe_14_preserve_empty_string_removal():
    """PRESERVE: When sys.path[0] is '', it is still removed (existing behavior)"""
    original_path = sys.path.copy()
    sys.path.insert(0, "")
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) - 1 and sys.path[0] != ""
    finally:
        sys.path[:] = original_path

def probe_15_preserve_dot_removal():
    """PRESERVE: When sys.path[0] is '.', it is still removed (existing behavior)"""
    original_path = sys.path.copy()
    sys.path.insert(0, ".")
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) - 1 and sys.path[0] != "."
    finally:
        sys.path[:] = original_path

def probe_16_runpy_with_custom_path():
    """O03: runpy.run_module with custom first path should preserve that path"""
    original_path = sys.path.copy()
    custom_path = "/custom/test/path/for/probe"
    sys.path.insert(0, custom_path)
    try:
        # Simulate what runpy would do: import pylint and call modify_sys_path
        import pylint
        pylint.modify_sys_path()
        # The custom path should remain at index 0 since it's not '', '.', or cwd
        return sys.path[0] == custom_path
    finally:
        sys.path[:] = original_path

def probe_17_cwd_mismatch_case():
    """O03: sys.path[0] is cwd but with different case (Windows) -> should still remove on case-insensitive systems"""
    original_path = sys.path.copy()
    cwd = os.getcwd()
    # On Windows, case might differ; on Unix, this is same
    # We'll test with lowercased version to see if implementation handles case
    if os.name == 'nt':
        alt_cwd = cwd.lower() if cwd != cwd.lower() else cwd.upper()
        sys.path.insert(0, alt_cwd)
        try:
            import pylint
            pylint.modify_sys_path()
            # If it was removed, length decreased; if not, length same
            return len(sys.path) == len(original_path) - 1
        finally:
            sys.path[:] = original_path
    else:
        # On Unix, this is same as cwd, so should be removed
        sys.path.insert(0, cwd)
        try:
            import pylint
            pylint.modify_sys_path()
            return len(sys.path) == len(original_path) - 1
        finally:
            sys.path[:] = original_path

def probe_18_empty_sys_path():
    """Edge case: sys.path is empty -> modify_sys_path should not crash"""
    original_path = sys.path.copy()
    sys.path.clear()
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == 0
    except IndexError:
        return "index_error"
    finally:
        sys.path[:] = original_path

def probe_19_pythonpath_none():
    """O04: PYTHONPATH not set -> should not affect sys.path beyond first item removal"""
    original_path = sys.path.copy()
    original_env = os.environ.get("PYTHONPATH", "")
    if "PYTHONPATH" in os.environ:
        del os.environ["PYTHONPATH"]
    sys.path.insert(0, "")
    try:
        import pylint
        pylint.modify_sys_path()
        return len(sys.path) == len(original_path) - 1
    finally:
        sys.path[:] = original_path
        if original_env == "":
            os.environ.pop("PYTHONPATH", None)
        else:
            os.environ["PYTHONPATH"] = original_env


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
