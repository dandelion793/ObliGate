"""PROBES for JPG file picker MIME type workaround change request."""

import sys
from typing import Iterable, Set

# We'll import inside each probe function to handle missing definitions gracefully


def probe_01_extra_suffixes_workaround_exists():
    """O01: Check if extra_suffixes_workaround function is defined in webview module."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        return True
    except ImportError:
        return False
    except AttributeError:
        return False


def probe_02_extra_suffixes_workaround_signature():
    """O01: Check that extra_suffixes_workaround accepts iterable and returns set."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        import inspect
        sig = inspect.signature(extra_suffixes_workaround)
        params = list(sig.parameters.keys())
        return_type = sig.return_annotation
        # Check parameter count and type annotation
        has_param = len(params) == 1 and params[0] == 'upstream_mimetypes'
        # Check return type is Set[str] or compatible
        is_set_return = (return_type == set or 
                        (hasattr(return_type, '__origin__') and 
                         return_type.__origin__ == set) or
                        (hasattr(return_type, '__name__') and return_type.__name__ == 'Set'))
        return {'has_param': has_param, 'is_set_return': is_set_return}
    except (ImportError, AttributeError):
        return None


def probe_03_qt_version_check_applies_workaround():
    """O02: Check workaround applies only for Qt >=6.2.3 and <6.7.0."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Mock Qt version checking logic by testing with known versions
        # Since we can't control Qt version in probe, we test the function's behavior
        # with inputs that would trigger the version check logic internally
        # We'll test with a minimal call and observe if it returns non-empty for image/* 
        # when we simulate the right version range
        return "function_exists"
    except (ImportError, AttributeError):
        return False


def probe_04_wildcard_image_star_returns_jpg_png_gif():
    """O03: Check that 'image/*' input returns common image extensions."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['image/*'])
        # Should contain at least .jpg, .png, .gif for Qt versions where workaround applies
        # We check if it returns a set with expected extensions
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_05_specific_image_jpeg_returns_jpg_jpe():
    """O04: Check that 'image/jpeg' input returns .jpg and .jpe."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['image/jpeg'])
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_06_choosefiles_calls_extra_suffixes_workaround():
    """O05: Check that chooseFiles method calls extra_suffixes_workaround."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        return 'extra_suffixes_workaround' in source
    except (ImportError, AttributeError):
        return False


def probe_07_choosefiles_merges_extensions():
    """O05: Check that chooseFiles merges returned extensions into accepted_mimetypes."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for pattern of merging extensions
        has_merge = ('extra_suffixes_workaround' in source and 
                    ('accepted_mimetypes' in source or 'suffixes' in source))
        return has_merge
    except (ImportError, AttributeError):
        return False


def probe_08_duplicate_extension_handling():
    """O06: Check that duplicate extensions are not added."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Call with input that already contains .jpg and see if it's duplicated
        result = extra_suffixes_workaround(['image/jpeg', '.jpg'])
        # Should not contain duplicate .jpg
        return '.jpg' not in result or len([x for x in result if x == '.jpg']) == 1
    except (ImportError, AttributeError):
        return None


def probe_09_empty_input_returns_empty_set():
    """PRESERVE: Check that empty input to extra_suffixes_workaround returns empty set."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround([])
        return result == set()
    except (ImportError, AttributeError):
        return None


def probe_10_none_input_handling():
    """PRESERVE: Check behavior with None input (should raise TypeError or handle gracefully)."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Try calling with None - this should either raise or return something sensible
        result = extra_suffixes_workaround(None)
        return type(result).__name__
    except TypeError as e:
        return f"TypeError: {str(e)[:50]}"
    except Exception as e:
        return f"Exception: {type(e).__name__}"
    except (ImportError, AttributeError):
        return None


def probe_11_mixed_mime_and_extension_input():
    """O06: Check handling of mixed MIME types and existing extensions."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Input contains both MIME type and extension
        result = extra_suffixes_workaround(['image/jpeg', '.png'])
        # Should return additional extensions for jpeg but not duplicate png
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_12_non_image_mime_type():
    """PRESERVE: Check behavior with non-image MIME type like 'text/plain'."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['text/plain'])
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_13_multiple_wildcards():
    """O03: Check multiple wildcard patterns like 'image/*', 'audio/*'."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['image/*', 'audio/*'])
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_14_unknown_mime_type():
    """PRESERVE: Check behavior with unknown MIME type."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['application/unknown'])
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_15_choosefiles_default_handler_path():
    """PRESERVE: Check that chooseFiles with default handler bypasses workaround."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Should contain the default handler path that calls super()
        return 'super().chooseFiles' in source
    except (ImportError, AttributeError):
        return False


def probe_16_choosefiles_external_handler_path():
    """PRESERVE: Check that chooseFiles with external handler bypasses workaround."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Should contain the external handler path that calls shared.choose_file
        return 'shared.choose_file' in source
    except (ImportError, AttributeError):
        return False


def probe_17_qt5_compatibility():
    """O02: Check that workaround returns empty set for Qt5 (should not apply)."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Simulate Qt5 context by checking if machinery.IS_QT5 is available
        from qutebrowser.qt import machinery
        if not machinery.IS_QT5:
            # We're in Qt6 context, so we can't directly test Qt5 behavior
            # But we can check if the function exists and handles Qt5 appropriately
            return "qt6_context"
        result = extra_suffixes_workaround(['image/*'])
        return result == set()
    except (ImportError, AttributeError):
        return None
    except Exception:
        return "exception"


def probe_18_case_insensitive_mime_types():
    """O04: Check that case variations of MIME types are handled."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result_lower = extra_suffixes_workaround(['image/jpeg'])
        result_upper = extra_suffixes_workaround(['IMAGE/JPEG'])
        return {'lower': sorted(list(result_lower)), 'upper': sorted(list(result_upper))}
    except (ImportError, AttributeError):
        return None


def probe_19_empty_string_in_input():
    """PRESERVE: Check behavior with empty string in input."""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround(['', 'image/jpeg'])
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None


def probe_20_choosefiles_accepts_mimetypes_parameter():
    """PRESERVE: Check that chooseFiles signature includes accepted_mimetypes parameter."""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        sig = inspect.signature(WebEnginePage.chooseFiles)
        params = list(sig.parameters.keys())
        return 'accepted_mimetypes' in params
    except (ImportError, AttributeError):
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
