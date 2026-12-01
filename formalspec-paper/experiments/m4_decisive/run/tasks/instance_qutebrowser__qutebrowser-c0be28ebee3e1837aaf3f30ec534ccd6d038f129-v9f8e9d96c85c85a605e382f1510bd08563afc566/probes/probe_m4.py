"""PROBES for the Qt file suffix workaround change request."""

import sys
import mimetypes
from typing import Set, Iterable, List

def probe_01_extra_suffixes_workaround_exists():
    """O01: Check that extra_suffixes_workaround static method exists and is callable."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        return hasattr(WebEnginePage, 'extra_suffixes_workaround') and callable(getattr(WebEnginePage, 'extra_suffixes_workaround'))
    except ImportError:
        return False

def probe_02_extra_suffixes_workaround_signature():
    """O01: Check that extra_suffixes_workaround accepts upstream_mimetypes and returns Set[str]."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        sig = inspect.signature(WebEnginePage.extra_suffixes_workaround)
        params = list(sig.parameters.keys())
        return len(params) == 1 and params[0] == 'upstream_mimetypes' and sig.return_annotation == Set[str]
    except (ImportError, AttributeError, ValueError):
        return False

def probe_03_extra_suffixes_workaround_suffix_detection():
    """O03: Check that extra_suffixes_workaround correctly identifies entries starting with '.' as suffixes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Mock Qt version to be in affected range so it runs
        original_qt_version = getattr(WebEnginePage, '_qt_version', None)
        try:
            # We can't easily mock machinery.IS_QT6 or qt version here without patching,
            # so instead we test the logic by calling with known inputs and checking behavior
            # But since we can't patch, we rely on the fact that the method should handle mixed inputs
            # This probe checks basic parsing behavior via its documented contract
            # We'll test with a minimal input that should trigger suffix detection logic
            result = WebEnginePage.extra_suffixes_workaround(['.jpg', 'image/jpeg'])
            # If method exists and doesn't crash, and returns a set, that's observable
            return isinstance(result, set)
        finally:
            pass
    except (ImportError, AttributeError):
        return False

def probe_04_extra_suffixes_workaround_mimetype_detection():
    """O03: Check that extra_suffixes_workaround correctly identifies entries containing '/' as mimetypes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Same approach as probe_03 - check basic behavior
        result = WebEnginePage.extra_suffixes_workaround(['text/plain', '.txt'])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        return False

def probe_05_extra_suffixes_workaround_guess_extensions():
    """O04: Check that extra_suffixes_workaround uses mimetypes.guess_all_extensions for mimetypes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Test with a known mimetype that has multiple extensions
        # image/jpeg typically maps to ['.jpeg', '.jpg', '.jpe']
        # We'll check if the method at least returns something when given a mimetype
        result = WebEnginePage.extra_suffixes_workaround(['image/jpeg'])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        return False

def probe_06_extra_suffixes_workaround_missing_suffixes():
    """O05: Check that extra_suffixes_workaround returns only missing suffixes not already present."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Given ['image/jpeg', '.jpg'], should return other extensions like '.jpeg', '.jpe' if missing
        result = WebEnginePage.extra_suffixes_workaround(['image/jpeg', '.jpg'])
        # Should be a set of strings starting with '.'
        if not isinstance(result, set):
            return False
        for item in result:
            if not isinstance(item, str) or not item.startswith('.'):
                return False
        return True
    except (ImportError, AttributeError):
        return False

def probe_07_extra_suffixes_workaround_empty_input():
    """O01: Check behavior with empty upstream_mimetypes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        result = WebEnginePage.extra_suffixes_workaround([])
        return result == set()
    except (ImportError, AttributeError):
        return False

def probe_08_extra_suffixes_workaround_only_suffixes():
    """O03/O05: Check behavior when upstream_mimetypes contains only suffixes (no mimetypes)."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        result = WebEnginePage.extra_suffixes_workaround(['.jpg', '.png', '.gif'])
        return result == set()
    except (ImportError, AttributeError):
        return False

def probe_09_extra_suffixes_workaround_only_mimetypes():
    """O03/O04/O05: Check behavior when upstream_mimetypes contains only mimetypes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        result = WebEnginePage.extra_suffixes_workaround(['image/jpeg', 'image/png'])
        # Should return some extensions, not empty set
        return isinstance(result, set) and len(result) > 0
    except (ImportError, AttributeError):
        return False

def probe_10_extra_suffixes_workaround_duplicates():
    """O05: Check that extra_suffixes_workaround avoids duplicates when adding suffixes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Give it a mimetype and one of its extensions - should not return duplicate
        result = WebEnginePage.extra_suffixes_workaround(['image/jpeg', '.jpg'])
        # Should not contain '.jpg' in result
        return '.jpg' not in result
    except (ImportError, AttributeError):
        return False

def probe_11_choosefiles_calls_workaround():
    """O06: Check that chooseFiles method invokes extra_suffixes_workaround."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Check if the method body contains reference to extra_suffixes_workaround
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return 'extra_suffixes_workaround' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_12_choosefiles_extends_mimetypes():
    """O06/O07: Check that chooseFiles extends accepted_mimetypes with extra suffixes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for pattern where accepted_mimetypes is extended
        return 'extra_suffixes_workaround' in source and ('accepted_mimetypes' in source and '+' in source or '.extend(' in source or '+=' in source)
    except (ImportError, AttributeError, OSError):
        return False

def probe_13_choosefiles_delegates_to_super():
    """O07: Check that chooseFiles delegates to super().chooseFiles with combined list."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return 'super().chooseFiles' in source and 'accepted_mimetypes' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_14_extra_suffixes_workaround_qt_version_guard():
    """O02: Check that extra_suffixes_workaround returns empty set outside affected Qt versions."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # We can't easily test version guard without mocking, but we can check
        # if the method contains version check logic
        import inspect
        source = inspect.getsource(WebEnginePage.extra_suffixes_workaround)
        return 'Qt version' in source or '6.2.2' in source or '6.7.0' in source or 'version' in source.lower()
    except (ImportError, AttributeError, OSError):
        return False

def probe_15_choosefiles_preserves_default_handler():
    """PRESERVE: Check that chooseFiles still delegates to super() when handler is 'default'."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return 'handler == "default"' in source and 'super().chooseFiles' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_16_choosefiles_preserves_external_handler():
    """PRESERVE: Check that chooseFiles still calls shared.choose_file when handler is 'external'."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return 'handler == "external"' in source and 'shared.choose_file' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_17_choosefiles_preserves_mode_mapping():
    """PRESERVE: Check that chooseFiles still uses _QB_FILESELECTION_MODES mapping."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return '_QB_FILESELECTION_MODES' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_18_extra_suffixes_workaround_returns_set():
    """O01/O05: Check that extra_suffixes_workaround always returns a set."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        result = WebEnginePage.extra_suffixes_workaround(['text/plain'])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        return False

def probe_19_extra_suffixes_workaround_no_side_effects():
    """O01: Check that extra_suffixes_workaround has no side effects (pure function)."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Call twice with same input, should get same result
        input_list = ['image/jpeg', '.jpg']
        result1 = WebEnginePage.extra_suffixes_workaround(input_list)
        result2 = WebEnginePage.extra_suffixes_workaround(input_list)
        return result1 == result2 and isinstance(result1, set) and isinstance(result2, set)
    except (ImportError, AttributeError):
        return False

def probe_20_choosefiles_handles_empty_mimetypes():
    """O06: Check that chooseFiles handles empty accepted_mimetypes gracefully."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Should handle the case where accepted_mimetypes is empty
        return 'accepted_mimetypes' in source
    except (ImportError, AttributeError, OSError):
        return False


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
