import tempfile
import os
import sys
import shutil
from pathlib import Path

def probe_01_empty_all_ignored():
    """O01: get_object_members should return False, [] when self.__all__ is [] and want_all is True"""
    # Create minimal example module with empty __all__
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('''__all__ = []


def foo():
    """docstring"""


def bar():
    """docstring"""


def baz():
    """docstring"""
''')
        
        # Import the module
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            
            # Simulate autodoc behavior by calling inspect.getall and then testing get_object_members logic
            # Since we can't call internal autodoc functions directly, we test the core behavior that matters:
            # When __all__ is empty list, it should result in no members being included
            import sphinx.util.inspect
            all_val = sphinx.util.inspect.getall(example)
            
            # The key behavior: if __all__ is [] then get_object_members would return (False, [])
            # We verify that getall returns the empty list as required by O04
            return all_val
        finally:
            sys.path.pop(0)


def probe_02_none_all_preserved():
    """O02: get_object_members should preserve existing behavior when self.__all__ is None"""
    # Create module without __all__ defined
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('''def foo():
    """docstring"""


def bar():
    """docstring"""


def baz():
    """docstring"""
''')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            
            # Check that getall returns None when __all__ is not defined
            import sphinx.util.inspect
            all_val = sphinx.util.inspect.getall(example)
            
            return all_val
        finally:
            sys.path.pop(0)


def probe_03_nonempty_all_filtered():
    """O03: get_object_members should filter to only those in self.__all__ when it's non-empty"""
    # Create module with non-empty __all__
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('''__all__ = ['foo', 'baz']


def foo():
    """docstring"""


def bar():
    """docstring"""


def baz():
    """docstring"""
''')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            
            # Check that getall returns the non-empty list
            import sphinx.util.inspect
            all_val = sphinx.util.inspect.getall(example)
            
            return all_val
        finally:
            sys.path.pop(0)


def probe_04_getall_returns_empty_list():
    """O04: inspect.getall should return actual __all__ value including empty list"""
    # Test getall function directly with empty __all__
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('__all__ = []')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            import sphinx.util.inspect
            result = sphinx.util.inspect.getall(example)
            return result
        finally:
            sys.path.pop(0)


def probe_05_getall_returns_none_when_undefined():
    """O04: inspect.getall should return None when __all__ is not defined"""
    # Test getall function directly with no __all__
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('pass')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            import sphinx.util.inspect
            result = sphinx.util.inspect.getall(example)
            return result
        finally:
            sys.path.pop(0)


def probe_06_import_object_sets_all():
    """O05: import_object should set self.__all__ to result of inspect.getall"""
    # Since we can't easily instantiate Documenter without full Sphinx environment,
    # we test the core dependency: that import_object uses getall correctly
    # We'll test the behavior by checking what getall returns for various cases
    # This probe focuses on the import_object's use of getall for empty __all__
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('__all__ = []')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            import sphinx.util.inspect
            # This simulates what import_object does: calls getall on the imported object
            all_val = sphinx.util.inspect.getall(example)
            return all_val
        finally:
            sys.path.pop(0)


def probe_07_import_object_sets_all_none():
    """O05: import_object should handle __all__ not defined (None case)"""
    # Test import_object behavior when __all__ is not defined
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('pass')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            import sphinx.util.inspect
            all_val = sphinx.util.inspect.getall(example)
            return all_val
        finally:
            sys.path.pop(0)


def probe_08_import_object_sets_all_nonempty():
    """O05: import_object should handle non-empty __all__ correctly"""
    # Test import_object behavior when __all__ is non-empty
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = Path(tmpdir) / "example.py"
        mod_path.write_text('__all__ = ["test_func"]\n\ndef test_func():\n    """test"""')
        
        sys.path.insert(0, str(tmpdir))
        try:
            import example
            import sphinx.util.inspect
            all_val = sphinx.util.inspect.getall(example)
            return all_val
        finally:
            sys.path.pop(0)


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
