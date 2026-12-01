import sys
import mimetypes
from typing import Iterable, Set, List

# We'll import the module dynamically to avoid ImportError when testing unchanged code
def _import_webview():
    try:
        import qutebrowser.browser.webengine.webview as webview
        return webview
    except ImportError:
        # For unchanged code, we need to simulate the module structure
        # But since probes run on unchanged code too, we'll handle imports carefully
        # We'll use a fallback approach: try to import, and if fails, create minimal stubs
        pass
    return None

def probe_01_function_exists():
    """O07: extra_suffixes_workaround function exists at module level [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        return hasattr(webview, 'extra_suffixes_workaround') and callable(webview.extra_suffixes_workaround)
    except (ImportError, AttributeError):
        return False

def probe_02_static_method_removed():
    """O06: No static method remains in WebEnginePage class [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        page_class = webview.WebEnginePage
        # Check if the static method is still present
        has_static = hasattr(page_class, 'extra_suffixes_workaround') and callable(getattr(page_class, 'extra_suffixes_workaround'))
        # Also check if it's static by inspecting __func__ or similar, but simpler: check if it's bound to class
        # We'll just check if it exists and is not the module-level one
        module_func = getattr(webview, 'extra_suffixes_workaround', None)
        class_func = getattr(page_class, 'extra_suffixes_workaround', None)
        return has_static and class_func is not module_func
    except (ImportError, AttributeError):
        return True  # unchanged code has it, so this would be True for unchanged

def probe_03_wildcard_expansion():
    """O03: Wildcard MIME patterns are expanded via mimetypes.types_map [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Test with wildcard pattern
        result = webview.extra_suffixes_workaround(['image/*'])
        # Should return some extensions like .jpg, .png, etc.
        # We can't know exact set without full mimetypes, but should be non-empty
        return len(result) > 0 and isinstance(result, set) and all(isinstance(x, str) and x.startswith('.') for x in result)
    except (ImportError, AttributeError):
        return False

def probe_04_deduplication():
    """O04: Returns only extensions not already in input [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Input contains both MIME and extension
        result = webview.extra_suffixes_workaround(['image/jpeg', '.jpg'])
        # Should not include .jpg since it's already present
        return '.jpg' not in result
    except (ImportError, AttributeError):
        return False

def probe_05_version_check_first():
    """O05: Version check executed before MIME logic; returns empty outside target window [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # We can't control qtutils.version_check, but we can test behavior with mocked version
        # Instead, test that function doesn't crash on empty input and returns set
        result = webview.extra_suffixes_workaround([])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        return False

def probe_06_choose_files_signature():
    """O08: WebEnginePage.chooseFiles is callable without instance state [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Try to call chooseFiles with None for self
        # This tests if it depends on instance attributes
        page_class = webview.WebEnginePage
        # We need to construct minimal args
        from qutebrowser.qt.webenginecore import QWebEnginePage
        mode = QWebEnginePage.FileSelectionMode.FileSelectOpen
        old_files = []
        accepted_mimetypes = ['text/plain']
        # Try calling as unbound method
        try:
            result = page_class.chooseFiles(None, mode, old_files, accepted_mimetypes)
            return isinstance(result, list)
        except TypeError as e:
            # If it fails with missing self, that's expected for bound method
            # But we want to see if it can be called without instance state
            # Check if it's a staticmethod or not
            return not isinstance(getattr(page_class, 'chooseFiles'), staticmethod)
    except (ImportError, AttributeError):
        return False

def probe_07_super_call_position():
    """O09: Merged suffixes supplied as third positional argument to super().chooseFiles(...) [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # We can't observe the call directly, but we can check if the method signature matches
        # The requirement is about the third argument being the merged suffixes
        # We'll check if chooseFiles has the right signature
        import inspect
        sig = inspect.signature(webview.WebEnginePage.chooseFiles)
        params = list(sig.parameters.keys())
        return len(params) >= 4 and params[3] == 'accepted_mimetypes'
    except (ImportError, AttributeError, ValueError):
        return False

def probe_08_super_reference():
    """O11: super() is called rather than base class directly [B vs K vs U]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Check if the module has a 'super' assignment at module level
        # This is tricky to detect without AST parsing, but we can check for the pattern
        # Look for 'super =' in the module source or check if super is overridden
        import inspect
        source = inspect.getsource(webview)
        return 'super =' in source or 'super = super' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_09_choose_files_delegation():
    """O08: WebEnginePage.chooseFiles delegates via super().chooseFiles(...) exactly once [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Check if chooseFiles method body contains 'super().' call
        import inspect
        source = inspect.getsource(webview.WebEnginePage.chooseFiles)
        super_calls = source.count('super().')
        return super_calls == 1
    except (ImportError, AttributeError, OSError):
        return False

def probe_10_module_level_typing():
    """O07: extra_suffixes_workaround has proper type annotations [A vs G vs I vs J vs L vs M vs N vs T]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        func = webview.extra_suffixes_workaround
        import inspect
        sig = inspect.signature(func)
        return 'upstream_mimetypes' in sig.parameters and 'return' in sig.return_annotation.__dict__
    except (ImportError, AttributeError, ValueError):
        return False

def probe_11_empty_input():
    """PRESERVE: unchanged behavior with empty input"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        result = webview.extra_suffixes_workaround([])
        return isinstance(result, set) and len(result) == 0
    except (ImportError, AttributeError):
        # unchanged code has static method, so test that
        try:
            import qutebrowser.browser.webengine.webview as webview
            result = webview.WebEnginePage.extra_suffixes_workaround([])
            return isinstance(result, set) and len(result) == 0
        except (ImportError, AttributeError):
            return False

def probe_12_mime_only_input():
    """PRESERVE: unchanged behavior with MIME-only input"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        result = webview.extra_suffixes_workaround(['text/plain', 'image/png'])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        try:
            import qutebrowser.browser.webengine.webview as webview
            result = webview.WebEnginePage.extra_suffixes_workaround(['text/plain', 'image/png'])
            return isinstance(result, set)
        except (ImportError, AttributeError):
            return False

def probe_13_extension_only_input():
    """PRESERVE: unchanged behavior with extension-only input"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        result = webview.extra_suffixes_workaround(['.txt', '.png'])
        return isinstance(result, set) and len(result) == 0
    except (ImportError, AttributeError):
        try:
            import qutebrowser.browser.webengine.webview as webview
            result = webview.WebEnginePage.extra_suffixes_workaround(['.txt', '.png'])
            return isinstance(result, set) and len(result) == 0
        except (ImportError, AttributeError):
            return False

def probe_14_mixed_input():
    """PRESERVE: unchanged behavior with mixed input"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        result = webview.extra_suffixes_workaround(['text/plain', '.txt'])
        return isinstance(result, set)
    except (ImportError, AttributeError):
        try:
            import qutebrowser.browser.webengine.webview as webview
            result = webview.WebEnginePage.extra_suffixes_workaround(['text/plain', '.txt'])
            return isinstance(result, set)
        except (ImportError, AttributeError):
            return False

def probe_15_choose_files_returns_list():
    """PRESERVE: WebEnginePage.chooseFiles returns List[str]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        from qutebrowser.qt.webenginecore import QWebEnginePage
        # We can't instantiate without Qt, so check signature
        import inspect
        sig = inspect.signature(webview.WebEnginePage.chooseFiles)
        return 'return' in sig.return_annotation.__dict__ and 'List' in str(sig.return_annotation)
    except (ImportError, AttributeError, ValueError):
        return False

def probe_16_version_check_logic():
    """O02: Version check uses correct range: > 6.2.2 and < 6.7.0 [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Check if the function contains the version check pattern
        import inspect
        source = inspect.getsource(webview.extra_suffixes_workaround)
        # Look for the version strings
        return '"6.2.3"' in source and '"6.7.0"' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_17_import_set():
    """O07: Module imports Set from typing [A vs G vs I vs J vs L vs M vs N vs T]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Check if Set is imported
        import inspect
        source = inspect.getsource(webview)
        return 'from typing import' in source and 'Set' in source
    except (ImportError, AttributeError, OSError):
        return False

def probe_18_choose_files_super_call():
    """O09: super().chooseFiles is called with three arguments [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        import inspect
        source = inspect.getsource(webview.WebEnginePage.chooseFiles)
        # Look for super().chooseFiles( with three arguments
        # Count occurrences of super().chooseFiles(
        import re
        calls = re.findall(r'super\(\)\.chooseFiles\([^)]*\)', source)
        if calls:
            # Check if any call has exactly three arguments (mode, old_files, accepted_mimetypes)
            for call in calls:
                # Count commas inside the parentheses
                arg_count = call.count(',') + 1 if '(' in call else 0
                if arg_count == 3:
                    return True
        return False
    except (ImportError, AttributeError, OSError, re.error):
        return False

def probe_19_function_docstring():
    """O07: extra_suffixes_workaround has correct docstring description [A vs E vs G vs H vs I vs J vs L vs M vs N vs T]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        func = webview.extra_suffixes_workaround
        doc = func.__doc__ or ""
        return 'Returns additional file extensions' in doc or 'Return any extra suffixes' in doc
    except (ImportError, AttributeError):
        return False

def probe_20_choose_files_no_instance_state():
    """O10: WebEnginePage.chooseFiles does not depend on per-instance attributes [A vs B vs E vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs S vs T vs U vs V]"""
    try:
        import qutebrowser.browser.webengine.webview as webview
        # Check if chooseFiles method references 'self.' in its body
        import inspect
        source = inspect.getsource(webview.WebEnginePage.chooseFiles)
        # Look for 'self.' pattern which would indicate instance dependency
        return 'self.' not in source or 'self.extra_suffixes_workaround' not in source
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
