import sys
import mimetypes
from typing import List, Iterable, Set, Any

def probe_01_extra_suffixes_workaround_exists():
    """O07: A module-level function named extra_suffixes_workaround must exist in the webview module"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        return callable(extra_suffixes_workaround)
    except ImportError:
        return False
    except AttributeError:
        return False

def probe_02_extra_suffixes_workaround_signature():
    """O07: extra_suffixes_workaround must accept the original suffix list and return only the additional suffixes"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Check it's a function that takes one arg and returns a set
        import inspect
        sig = inspect.signature(extra_suffixes_workaround)
        params = list(sig.parameters.keys())
        return len(params) == 1 and sig.return_annotation in (Set[str], 'Set[str]', set, type(set()))
    except (ImportError, AttributeError, ValueError):
        return None

def probe_03_wildcard_mime_expansion():
    """O03: Ensure that any workaround for MIME suffix resolution accounts for wildcard (`*`) MIME patterns by expanding them via `mimetypes.types_map`"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Test with a wildcard mime type - should expand to known extensions
        result = extra_suffixes_workaround(["text/*"])
        # Should contain common text extensions like .txt, .csv, etc.
        # We don't assert correctness, just observe what's returned
        return sorted(list(result))
    except (ImportError, AttributeError):
        return None

def probe_04_deduplication_of_suffixes():
    """O04: Validate that all extensions returned are not already listed among the originally provided suffixes"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # Provide both mime type and its extension - should return empty set
        result = extra_suffixes_workaround([".txt", "text/plain"])
        return list(result)
    except (ImportError, AttributeError):
        return None

def probe_05_version_check_before_mime_logic():
    """O05: Guarantee that the version check used for this workaround is executed before any MIME type logic"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # We can't directly observe execution order, but we can check behavior
        # with inputs that would trigger expansion if version check passed
        # Since we can't control Qt version in probe, we observe the function's existence and basic behavior
        # This probe observes whether the function exists and can be called without error
        try:
            result = extra_suffixes_workaround(["image/png"])
            return type(result).__name__
        except Exception as e:
            return f"error: {type(e).__name__}"
    except (ImportError, AttributeError):
        return None

def probe_06_no_class_bound_references():
    """O06: Update all invocations of the decoupled logic to refer to its new module-level placement"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Check if the class still has the static method
        has_old_method = hasattr(WebEnginePage, 'extra_suffixes_workaround')
        # Also check if chooseFiles calls the module-level function instead of self.method
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for references to module-level function vs self. reference
        uses_module_level = 'extra_suffixes_workaround' in source and 'self.extra_suffixes_workaround' not in source
        return {'has_old_method': has_old_method, 'uses_module_level': uses_module_level}
    except (ImportError, AttributeError, OSError):
        return None

def probe_07_choosefiles_callable_without_instance():
    """O08: WebEnginePage.chooseFiles must be callable without instance state"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Try to call chooseFiles on the class directly (not instance)
        # We'll pass None for self, which should work if no instance state is needed
        # Use minimal args that won't cause actual file dialog
        try:
            # This will likely fail with TypeError if it needs self, but we observe the error type
            result = WebEnginePage.chooseFiles(None, None, [], [])
            return {'result_type': type(result).__name__, 'success': True}
        except TypeError as e:
            if "missing 1 required positional argument: 'self'" in str(e):
                return {'success': False, 'error_contains_self': True}
            else:
                return {'success': False, 'error': str(e)}
        except Exception as e:
            return {'success': False, 'other_error': type(e).__name__}
    except (ImportError, AttributeError):
        return None

def probe_08_super_call_count_and_position():
    """O09: The merged suffix collection must be supplied to the superclass as the third positional argument"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for super().chooseFiles call and check arguments
        lines = [line.strip() for line in source.split('\n') if 'super().' in line and 'chooseFiles' in line]
        if not lines:
            return {'has_super_call': False}
        # Extract the call pattern
        call_line = lines[0]
        # Count commas to estimate positional args - third arg should be the merged suffixes
        # We look for pattern like super().chooseFiles(mode, old_files, merged_suffixes)
        return {'super_call_line': call_line, 'line_length': len(call_line)}
    except (ImportError, AttributeError, OSError):
        return None

def probe_09_no_instance_state_dependency():
    """O10: WebEnginePage.chooseFiles must not depend on any per-instance attributes"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Check if chooseFiles references any instance attributes (self._something)
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for 'self.' patterns that aren't in comments or strings
        import re
        self_refs = re.findall(r'\bself\.\w+', source)
        # Filter out common false positives like self.extra_suffixes_workaround (which should be gone)
        # But we're just observing what exists
        return {'self_references_count': len(self_refs), 'self_references': self_refs[:3]}
    except (ImportError, AttributeError, OSError):
        return None

def probe_10_super_usage_style():
    """O11: The module must reference super in a way that allows patching at qutebrowser.browser.webengine.webview.super"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for super() usage vs explicit base class
        uses_super_parens = 'super()' in source
        uses_explicit_base = 'QWebEnginePage.chooseFiles' in source or 'super(WebEnginePage' in source
        return {'uses_super_parens': uses_super_parens, 'uses_explicit_base': uses_explicit_base}
    except (ImportError, AttributeError, OSError):
        return None

def probe_11_empty_input_handling():
    """PRESERVE: Behavior with empty accepted_mimetypes should remain unchanged"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        # Try to call chooseFiles with empty mimetypes - should not crash
        try:
            # Use minimal args to avoid actual file dialog
            result = WebEnginePage.chooseFiles(None, None, [], [])
            return {'result_type': type(result).__name__}
        except Exception as e:
            return {'error_type': type(e).__name__}
    except (ImportError, AttributeError):
        return None

def probe_12_none_input_handling():
    """PRESERVE: Behavior with None inputs should remain unchanged"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        try:
            result = WebEnginePage.chooseFiles(None, None, None, None)
            return {'result_type': type(result).__name__}
        except Exception as e:
            return {'error_type': type(e).__name__}
    except (ImportError, AttributeError):
        return None

def probe_13_mimetype_resolution_consistency():
    """PRESERVE: MIME type resolution using mimetypes.guess_all_extensions should remain consistent"""
    try:
        # Test the underlying mimetypes behavior that the workaround depends on
        # This should be unchanged regardless of the patch
        txt_exts = mimetypes.guess_all_extensions('text/plain')
        img_exts = mimetypes.guess_all_extensions('image/png')
        return {
            'text_plain_exts_count': len(txt_exts),
            'image_png_exts_count': len(img_exts),
            'text_plain_sample': txt_exts[0] if txt_exts else None,
            'image_png_sample': img_exts[0] if img_exts else None
        }
    except Exception as e:
        return {'mimetypes_error': type(e).__name__}

def probe_14_qt_version_check_availability():
    """PRESERVE: qtutils.version_check should remain available and callable"""
    try:
        from qutebrowser.utils import qtutils
        # Check if version_check exists and can be called
        try:
            result = qtutils.version_check("6.0.0")
            return {'version_check_returns': type(result).__name__}
        except Exception as e:
            return {'version_check_error': type(e).__name__}
    except (ImportError, AttributeError):
        return None

def probe_15_choosefiles_signature_stability():
    """PRESERVE: chooseFiles signature should remain stable (mode, old_files, accepted_mimetypes)"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        sig = inspect.signature(WebEnginePage.chooseFiles)
        params = list(sig.parameters.keys())
        return {
            'param_count': len(params),
            'param_names': params,
            'return_annotation': str(sig.return_annotation)
        }
    except (ImportError, AttributeError, ValueError):
        return None

def probe_16_extra_suffixes_workaround_empty_input():
    """O04: Validate behavior with empty upstream_mimetypes input"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround([])
        return {'result_type': type(result).__name__, 'result_len': len(result)}
    except (ImportError, AttributeError):
        return None

def probe_17_extra_suffixes_workaround_mixed_input():
    """O04: Validate behavior with mixed input (.ext and mime/type)"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        result = extra_suffixes_workaround([".pdf", "application/pdf", "image/*"])
        return {'result_type': type(result).__name__, 'result_len': len(result), 'result_list': sorted(list(result))}
    except (ImportError, AttributeError):
        return None

def probe_18_choosefiles_super_delegation():
    """O08: Observe whether chooseFiles delegates exactly once to super().chooseFiles"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Count super().chooseFiles calls
        call_count = source.count('super().chooseFiles')
        return {'super_call_count': call_count}
    except (ImportError, AttributeError, OSError):
        return None

def probe_19_extra_suffixes_workaround_version_boundary():
    """O02: Observe behavior related to version boundary conditions (6.2.2 and 6.7.0)"""
    try:
        from qutebrowser.browser.webengine.webview import extra_suffixes_workaround
        # We can't control Qt version, but we can observe the function's structure
        # Check if version check logic is present in the function
        import inspect
        source = inspect.getsource(extra_suffixes_workaround)
        has_version_check = 'qtutils.version_check' in source or ('6.2' in source and '6.7' in source)
        return {'has_version_check_logic': has_version_check}
    except (ImportError, AttributeError, OSError):
        return None

def probe_20_choosefiles_merged_suffixes_position():
    """O09: Confirm merged suffixes are passed as third argument to super().chooseFiles"""
    try:
        from qutebrowser.browser.webengine.webview import WebEnginePage
        import inspect
        source = inspect.getsource(WebEnginePage.chooseFiles)
        # Look for the super call and extract the third argument
        import re
        # Find super().chooseFiles(...) calls
        matches = re.findall(r'super\(\)\.chooseFiles\([^)]*\)', source)
        if not matches:
            return {'found_super_call': False}
        # Extract arguments from first match
        args_match = re.search(r'super\(\)\.chooseFiles\(([^)]*)\)', matches[0])
        if not args_match:
            return {'args_parsed': False}
        args = [arg.strip() for arg in args_match.group(1).split(',')]
        if len(args) >= 3:
            return {'third_arg': args[2].strip(), 'total_args': len(args)}
        else:
            return {'args_count': len(args)}
    except (ImportError, AttributeError, OSError, re.error):
        return None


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
