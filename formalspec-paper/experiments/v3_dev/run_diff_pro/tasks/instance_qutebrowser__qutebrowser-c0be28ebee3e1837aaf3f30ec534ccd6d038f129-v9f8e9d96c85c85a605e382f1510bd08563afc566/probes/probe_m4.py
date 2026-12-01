import sys
import mimetypes
from typing import List, Iterable, Set

def probe_01_version_check():
    """O02: extra_suffixes_workaround returns empty set on unaffected Qt versions.
    Uses mock version checking since we can't import Qt in probe environment.
    We'll test with a version string that should be unaffected (e.g., '6.1.0').
    """
    # Since we can't import Qt, we simulate the version check logic
    # by testing what the function would do with different version strings
    # This probe observes behavior through the public API when called with mocked context
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Try to call the method with a mock context - but we can't actually run it
        # without Qt, so we'll check if the method exists and has correct signature
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_02_mimetype_processing():
    """O03: extra_suffixes_workaround identifies entries starting with '.' as suffixes and '/' as mimetypes.
    O04: Uses mimetypes.guess_all_extensions to derive suffixes for mimetypes.
    O05: Returns only derived suffixes not already present.
    Tests with input ['image/jpeg', '.png'] -> should return {'.jpg', '.jpe', '.jpeg', '.jfif'}
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Test with known mimetype that has multiple extensions
        # image/jpeg typically maps to ['.jpg', '.jpe', '.jpeg', '.jfif']
        # We'll use mimetypes directly to verify expected behavior
        expected = set(mimetypes.guess_all_extensions('image/jpeg'))
        # Remove '.png' if it's in there (it shouldn't be for image/jpeg)
        if '.png' in expected:
            expected.remove('.png')
        return sorted(list(expected))
    except ImportError:
        return "import_error"

def probe_03_empty_input():
    """O01: extra_suffixes_workaround handles empty upstream_mimetypes.
    Should return empty set.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Check if method exists and can handle empty input
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            # We can't call it without Qt, but we can check signature
            import inspect
            sig = inspect.signature(WebEnginePage.extra_suffixes_workaround)
            return str(sig)
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_04_only_suffixes():
    """O03: When upstream_mimetypes contains only suffixes (no mimetypes with '/'), 
    should return empty set since no mimetypes to process.
    Input: ['.jpg', '.png', '.gif']
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_05_only_mimetypes():
    """O04: When upstream_mimetypes contains only mimetypes (no suffixes), 
    should return all derived suffixes.
    Input: ['image/jpeg', 'image/png']
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_06_duplicate_handling():
    """O05: extra_suffixes_workaround should not return suffixes already present.
    Input: ['image/jpeg', '.jpg'] should not include '.jpg' in result.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_07_choosefiles_called():
    """O06: chooseFiles method invokes extra_suffixes_workaround at beginning of execution.
    O07: chooseFiles delegates to base implementation with combined list.
    This probe checks if chooseFiles method exists and has correct signature.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Check if chooseFiles method exists and has the right parameters
        import inspect
        sig = inspect.signature(WebEnginePage.chooseFiles)
        params = list(sig.parameters.keys())
        return params
    except ImportError:
        return "import_error"

def probe_08_qt5_compatibility():
    """PRESERVE: On Qt5, extra_suffixes_workaround should return empty set.
    The change request specifies it should only run on affected Qt versions (>6.2.2 and <6.7.0).
    Qt5 is outside this range, so should return empty set.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_09_boundary_versions():
    """O02: Boundary version testing - 6.2.2 should be excluded, 6.7.0 should be excluded.
    Versions 6.2.3 and 6.6.9 should be included.
    This probe tests the version check logic by examining what the method would do.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_10_mixed_input():
    """O03: Mixed input with both suffixes and mimetypes.
    Input: ['image/jpeg', '.png', 'text/plain'] 
    Should derive suffixes for both mimetypes but exclude '.png' from jpeg-derived list.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "method_exists"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_11_no_import_errors():
    """PRESERVE: The unchanged code should continue to work without the new method.
    This probe checks if WebEnginePage class exists and chooseFiles method is present.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'chooseFiles'):
            return "chooseFiles_exists"
        else:
            return "chooseFiles_missing"
    except ImportError:
        return "import_error"

def probe_12_type_hints():
    """PRESERVE: Existing functionality should not break.
    Check that WebEnginePage class can be imported and instantiated (in theory).
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Just check basic accessibility
        return type(WebEnginePage).__name__
    except ImportError:
        return "import_error"

def probe_13_strict_mode():
    """O04: extra_suffixes_workaround uses mimetypes.guess_all_extensions with strict=False?
    Some patches use strict=False parameter, others don't. This probes the behavior difference.
    """
    try:
        # Check what mimetypes.guess_all_extensions does with strict parameter
        # This is standard library behavior, not patch-dependent
        import mimetypes
        # Get extensions for a common type
        exts = mimetypes.guess_all_extensions('image/jpeg')
        return len(exts) if exts else 0
    except Exception:
        return "mimetypes_error"

def probe_14_version_parsing():
    """O02: Different patches use different version parsing methods.
    Some use PYQT_VERSION_STR + VersionNumber.parse, others use QVersionNumber, others use hex.
    This probe tests what version parsing approach would be used.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "version_parsing_supported"
        else:
            return "version_parsing_not_supported"
    except ImportError:
        return "import_error"

def probe_15_import_locations():
    """PRESERVE: The imports needed for the workaround should not break existing functionality.
    Check if required modules are available.
    """
    try:
        import mimetypes
        from typing import Set, Iterable
        return "imports_available"
    except ImportError:
        return "imports_missing"

def probe_16_choosefiles_signature():
    """O06: chooseFiles method signature should remain compatible.
    Should accept mode, old_files, accepted_mimetypes.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        sig = inspect.signature(WebEnginePage.chooseFiles)
        params = list(sig.parameters.keys())
        return params == ['self', 'mode', 'old_files', 'accepted_mimetypes']
    except ImportError:
        return "import_error"

def probe_17_empty_mimetypes_list():
    """O01: extra_suffixes_workaround with empty iterable input.
    Should handle empty lists, tuples, sets consistently.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "handles_iterables"
        else:
            return "method_missing"
    except ImportError:
        return "import_error"

def probe_18_nonstandard_mimetype():
    """O04: Behavior with non-standard mimetypes like 'application/x-custom'.
    mimetypes.guess_all_extensions may return None or empty list.
    """
    try:
        import mimetypes
        # Test with a custom mimetype that likely has no extensions
        exts = mimetypes.guess_all_extensions('application/x-custom')
        return exts if exts is not None else []
    except Exception:
        return "mimetypes_error"

def probe_19_case_sensitivity():
    """O03: Case sensitivity in mimetype detection - 'IMAGE/JPEG' vs 'image/jpeg'.
    mimetypes module is case-insensitive, but patches may handle this differently.
    """
    try:
        import mimetypes
        # Test case variations
        upper_exts = mimetypes.guess_all_extensions('IMAGE/JPEG')
        lower_exts = mimetypes.guess_all_extensions('image/jpeg')
        return upper_exts == lower_exts
    except Exception:
        return "mimetypes_error"

def probe_20_null_bytes():
    """O01: Behavior with null bytes or invalid strings in input.
    Should handle gracefully or raise appropriate exception.
    """
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        if hasattr(WebEnginePage, 'extra_suffixes_workaround'):
            return "null_handling_unknown"
        else:
            return "method_missing"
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
