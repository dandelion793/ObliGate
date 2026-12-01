import sys
from typing import Iterable, Set

# PRESERVE probes: existing behavior that must remain unchanged
def probe_01_preserve_choosefiles_signature():
    """PRESERVE: chooseFiles method signature and basic call pattern remains unchanged."""
    # We can't call chooseFiles directly without a real WebEnginePage instance,
    # but we can verify the signature exists in the module as expected
    import qutebrowser.browser.webengine.webview
    page_class = qutebrowser.browser.webengine.webview.WebEnginePage
    # Check that chooseFiles exists and has expected parameters
    import inspect
    sig = inspect.signature(page_class.chooseFiles)
    params = list(sig.parameters.keys())
    return {"has_choosefiles": hasattr(page_class, "chooseFiles"),
            "params": params,
            "return_annotation": sig.return_annotation}

def probe_02_preserve_qt6_only():
    """PRESERVE: workaround only applies to Qt6, not Qt5."""
    # We can't change Qt version at runtime, but we can check if machinery.IS_QT6 exists
    import qutebrowser.qt.machinery
    return {"is_qt6": qutebrowser.qt.machinery.IS_QT6}

def probe_03_preserve_no_extra_suffixes_function():
    """PRESERVE: unchanged code does not have extra_suffixes_workaround function."""
    import qutebrowser.browser.webengine.webview
    has_func = hasattr(qutebrowser.browser.webengine.webview, "extra_suffixes_workaround")
    return {"has_extra_suffixes_workaround": has_func}

def probe_04_preserve_choosefiles_default_handler():
    """PRESERVE: when handler is 'default', super().chooseFiles is called with modified args."""
    # We can't call it without real objects, but we can verify the logic structure
    import qutebrowser.browser.webengine.webview
    # Check the method contains the expected conditional structure
    import inspect
    source = inspect.getsource(qutebrowser.browser.webengine.webview.WebEnginePage.chooseFiles)
    has_default_branch = "handler == \"default\":" in source
    has_super_call = "super().chooseFiles(" in source
    return {"has_default_branch": has_default_branch, "has_super_call": has_super_call}

# Obligation O01: function accepts iterable and returns set of additional extensions
def probe_05_o01_basic_interface():
    """O01: extra_suffixes_workaround accepts iterable and returns set."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/jpeg"])
        return {"type": type(result).__name__, "is_set": isinstance(result, set)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Obligation O02: only applies for Qt versions >=6.2.3 and <6.7.0
def probe_06_o02_version_range():
    """O02: returns empty set outside affected Qt version range."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        # Test with input that would produce results in affected range
        result = func(["image/jpeg"])
        return {"result_len": len(result), "result": sorted(list(result))}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Obligation O03: wildcard MIME patterns like "image/*" include all matching extensions
def probe_07_o03_wildcard_handling():
    """O03: 'image/*' should return extensions for all image MIME types."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/*"])
        # Check if common image extensions are present
        jpg_in_result = any(ext in result for ext in [".jpg", ".jpeg", ".jpe"])
        png_in_result = ".png" in result
        gif_in_result = ".gif" in result
        return {"jpg_in_result": jpg_in_result, "png_in_result": png_in_result, "gif_in_result": gif_in_result, "result_len": len(result)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Obligation O04: specific MIME types like "image/jpeg" return missing extensions
def probe_08_o04_specific_mime():
    """O04: 'image/jpeg' should return .jpg, .jpeg, .jpe extensions."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/jpeg"])
        # Check for JPEG-related extensions
        jpeg_extensions = {".jpg", ".jpeg", ".jpe", ".jfif", ".jif"}
        found = jpeg_extensions & result
        return {"found_extensions": sorted(list(found)), "expected_count": len(jpeg_extensions), "actual_count": len(found)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Obligation O05: chooseFiles calls extra_suffixes_workaround and merges results
def probe_09_o05_choosefiles_integration():
    """O05: chooseFiles method calls extra_suffixes_workaround and merges results."""
    try:
        import qutebrowser.browser.webengine.webview
        # Check if chooseFiles contains calls to extra_suffixes_workaround
        import inspect
        source = inspect.getsource(qutebrowser.browser.webengine.webview.WebEnginePage.chooseFiles)
        has_call = "extra_suffixes_workaround(" in source
        has_merge = "merged =" in source or "+=" in source or "list(" in source
        return {"has_call": has_call, "has_merge": has_merge}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Obligation O06: handles both MIME types and extensions, prevents duplicates
def probe_10_o06_duplicate_prevention():
    """O06: when input already contains .jpg, it should not appear in result."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        # Input contains both MIME type and extension
        result = func(["image/jpeg", ".jpg"])
        jpg_in_result = ".jpg" in result
        jpeg_in_result = ".jpeg" in result
        return {"jpg_in_input_not_in_result": not jpg_in_result, "jpeg_in_result": jpeg_in_result}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: empty input
def probe_11_o01_empty_input():
    """O01 [A vs D vs P]: behavior with empty iterable input."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func([])
        return {"result_type": type(result).__name__, "result_len": len(result), "result": list(result)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: mixed input with wildcards and specific types
def probe_12_o03_o04_mixed():
    """O03/O04 [D vs P vs U]: behavior with mixed 'image/*' and 'image/png'."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/*", "image/png"])
        # Should contain PNG extensions but not duplicate them
        png_extensions = {".png"}
        found = png_extensions & result
        return {"png_found": bool(found), "result_len": len(result), "result": sorted(list(result))}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: input with parameters (e.g., "image/jpeg; charset=utf-8")
def probe_13_o04_mime_parameters():
    """O04 [U vs others]: handling of MIME types with parameters."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/jpeg; charset=utf-8"])
        # Should handle parameter stripping
        jpg_in_result = ".jpg" in result or ".jpeg" in result or ".jpe" in result
        return {"jpg_related_found": jpg_in_result, "result_len": len(result)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: uppercase extensions in input
def probe_14_o06_case_handling():
    """O06 [D vs P vs U]: case handling - if input has '.JPG', should .jpg be excluded?"""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/jpeg", ".JPG"])
        # Most patches normalize to lowercase, so .jpg shouldn't appear
        jpg_lower_in_result = ".jpg" in result
        jpg_upper_in_result = ".JPG" in result
        return {"lower_jpg_in_result": jpg_lower_in_result, "upper_jpg_in_result": jpg_upper_in_result}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: non-image MIME type
def probe_15_o03_non_image_wildcard():
    """O03 [D vs P]: 'audio/*' wildcard handling."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["audio/*"])
        # Should return some audio extensions
        mp3_in_result = ".mp3" in result
        wav_in_result = ".wav" in result
        return {"mp3_in_result": mp3_in_result, "wav_in_result": wav_in_result, "result_len": len(result)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: input with both MIME types and extensions for same type
def probe_16_o06_overlap_handling():
    """O06 [D vs P vs U]: when input has 'image/jpeg' and '.jpeg', no duplicate .jpg."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/jpeg", ".jpeg"])
        # Should not include .jpg if .jpeg is already present (some patches do this, others don't)
        jpg_in_result = ".jpg" in result
        jpeg_in_result = ".jpeg" in result
        return {"jpg_in_result": jpg_in_result, "jpeg_in_result": jpeg_in_result}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: invalid MIME type
def probe_17_o04_invalid_mime():
    """O04 [D vs P]: behavior with invalid MIME type like 'invalid/type'."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["invalid/type"])
        return {"result_len": len(result), "result": sorted(list(result))}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: Qt version string parsing differences
def probe_18_o02_version_parsing():
    """O02 [A vs K vs N vs O]: different approaches to Qt version parsing."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        # We can't control Qt version, but we can check what version info is available
        import qutebrowser.qt.core
        has_qVersion = hasattr(qutebrowser.qt.core, "qVersion")
        has_QT_VERSION_STR = hasattr(qutebrowser.qt.core, "QT_VERSION_STR")
        has_QT_VERSION = hasattr(qutebrowser.qt.core, "QT_VERSION")
        has_QVersionNumber = hasattr(qutebrowser.qt.core, "QVersionNumber")
        return {"has_qVersion": has_qVersion, "has_QT_VERSION_STR": has_QT_VERSION_STR, "has_QT_VERSION": has_QT_VERSION, "has_QVersionNumber": has_QVersionNumber}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: input with multiple wildcards
def probe_19_o03_multiple_wildcards():
    """O03 [D vs P]: 'image/*' and 'video/*' together."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func(["image/*", "video/*"])
        # Should contain both image and video extensions
        image_exts = [".jpg", ".png", ".gif"]
        video_exts = [".mp4", ".webm", ".avi"]
        image_found = any(ext in result for ext in image_exts)
        video_found = any(ext in result for ext in video_exts)
        return {"image_found": image_found, "video_found": video_found, "result_len": len(result)}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}

# Edge case: empty MIME type string
def probe_20_o01_empty_string():
    """O01 [A vs D vs P]: behavior with empty string in input."""
    try:
        import qutebrowser.browser.webengine.webview
        func = qutebrowser.browser.webengine.webview.extra_suffixes_workaround
        result = func([""])
        return {"result_len": len(result), "result": sorted(list(result))}
    except AttributeError:
        return {"error": "function_not_found"}
    except Exception as e:
        return {"error": str(type(e).__name__)}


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
