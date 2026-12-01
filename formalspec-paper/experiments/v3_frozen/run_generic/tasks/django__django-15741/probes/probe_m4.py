import sys
from io import StringIO

def probe_01_lazy_string_l10n_enabled():
    """O01: get_format with lazy string format_type when use_l10n=True should not raise TypeError"""
    # Import inside to avoid issues with missing modules in test harness
    from django.utils.formats import get_format
    from django.utils.translation import gettext_lazy
    
    # This simulates the failing case from the bug report: some_date|date:_('Y-m-d')
    # We need to test that getattr(module, format_type, None) works with lazy strings
    # Since we can't easily mock locale modules, we test the code path that would trigger the error
    # by ensuring the lazy string gets converted to str before getattr
    try:
        # Try to call get_format with a lazy string - this should not raise TypeError about attribute name
        lazy_fmt = gettext_lazy("DATE_FORMAT")
        # We'll try to get a format that exists in settings to avoid falling back to modules
        # but we want to test the l10n path, so we force use_l10n=True and hope it finds something
        # or falls through gracefully
        result = get_format(lazy_fmt, use_l10n=True)
        return type(result).__name__
    except TypeError as e:
        if "attribute name must be string" in str(e):
            return "TypeError_attribute_name_must_be_string"
        return f"TypeError_{type(e).__name__}"
    except Exception as e:
        return f"OtherException_{type(e).__name__}"

def probe_02_lazy_string_fallback_to_settings():
    """O02: get_format with lazy string format_type should convert to str before getattr(settings, ...)"""
    from django.utils.formats import get_format
    from django.utils.translation import gettext_lazy
    
    try:
        # Test fallback path: when use_l10n=False or no module found, it should use settings
        # Use a format that's definitely in FORMAT_SETTINGS and settings
        lazy_fmt = gettext_lazy("DATE_FORMAT")
        result = get_format(lazy_fmt, use_l10n=False)
        return type(result).__name__
    except TypeError as e:
        if "attribute name must be string" in str(e):
            return "TypeError_attribute_name_must_be_string"
        return f"TypeError_{type(e).__name__}"
    except Exception as e:
        return f"OtherException_{type(e).__name__}"

def probe_03_string_input_unchanged():
    """O03: get_format with regular string format_type must continue to work unchanged"""
    from django.utils.formats import get_format
    
    try:
        # Regular string input - should work exactly as before
        result = get_format("DATE_FORMAT")
        return isinstance(result, str)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_04_bytes_input_behavior():
    """O03: get_format with bytes format_type (edge case)"""
    from django.utils.formats import get_format
    
    try:
        # Bytes input - not explicitly required but tests conversion robustness
        result = get_format(b"DATE_FORMAT")
        return type(result).__name__
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_05_none_input_behavior():
    """O03: get_format with None format_type (edge case)"""
    from django.utils.formats import get_format
    
    try:
        result = get_format(None)
        return f"NoneInput_{type(result).__name__}"
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_06_int_input_behavior():
    """O03: get_format with int format_type (edge case)"""
    from django.utils.formats import get_format
    
    try:
        result = get_format(123)
        return f"IntInput_{type(result).__name__}"
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_07_cache_preservation():
    """O04: get_format cache behavior should be preserved"""
    from django.utils.formats import get_format, reset_format_cache
    
    # Reset cache first
    reset_format_cache()
    
    # Call with string
    result1 = get_format("DATE_FORMAT")
    
    # Call again with same string - should hit cache
    result2 = get_format("DATE_FORMAT")
    
    # They should be the same object or equal values
    return result1 == result2

def probe_08_cache_with_lazy_string():
    """O04: get_format cache should work with lazy strings (same key for equivalent inputs)"""
    from django.utils.formats import get_format, reset_format_cache
    from django.utils.translation import gettext_lazy
    
    reset_format_cache()
    
    lazy_fmt = gettext_lazy("DATE_FORMAT")
    result1 = get_format(lazy_fmt)
    
    # Call again with same lazy string
    result2 = get_format(lazy_fmt)
    
    return result1 == result2

def probe_09_iso_input_formats_path():
    """O04: get_format should preserve ISO_INPUT_FORMATS handling logic path"""
    from django.utils.formats import get_format
    
    try:
        # Test with an ISO input format that should trigger the special handling
        result = get_format("DATE_INPUT_FORMATS")
        # Should return a list (or at least not crash)
        return isinstance(result, (list, tuple))
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_10_non_format_setting():
    """O04: get_format should preserve behavior for non-FORMAT_SETTINGS inputs"""
    from django.utils.formats import get_format
    
    try:
        # Non-format setting should be returned as-is
        result = get_format("NOT_A_FORMAT_SETTING")
        return result == "NOT_A_FORMAT_SETTING"
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_11_use_l10n_none_behavior():
    """PRESERVE: get_format with use_l10n=None should use settings.USE_L10N"""
    from django.utils.formats import get_format
    from django.conf import settings
    
    try:
        # This should not crash and should respect settings.USE_L10N
        result = get_format("DATE_FORMAT", use_l10n=None)
        return isinstance(result, str)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_12_language_parameter():
    """PRESERVE: get_format with explicit lang parameter should work"""
    from django.utils.formats import get_format
    
    try:
        # Test with explicit language (should not crash)
        result = get_format("DATE_FORMAT", lang="en")
        return isinstance(result, str)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_13_get_format_lazy_exists():
    """PRESERVE: get_format_lazy should exist and be callable"""
    from django.utils.formats import get_format_lazy
    
    try:
        # Check if it's callable and what type it returns
        return callable(get_format_lazy)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_14_format_cache_global():
    """PRESERVE: _format_cache should be accessible and behave as expected"""
    from django.utils.formats import _format_cache, reset_format_cache
    
    try:
        # Reset and check initial state
        reset_format_cache()
        initial_len = len(_format_cache)
        # Call get_format to populate cache
        from django.utils.formats import get_format
        get_format("DATE_FORMAT")
        after_len = len(_format_cache)
        return {"initial": initial_len, "after": after_len}
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_15_format_modules_cache():
    """PRESERVE: _format_modules_cache should be accessible and behave as expected"""
    from django.utils.formats import _format_modules_cache, reset_format_cache
    
    try:
        # Reset and check initial state
        reset_format_cache()
        initial_len = len(_format_modules_cache)
        # Call get_format_modules to populate cache
        from django.utils.formats import get_format_modules
        get_format_modules()
        after_len = len(_format_modules_cache)
        return {"initial": initial_len, "after": after_len}
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_16_reset_format_cache_works():
    """PRESERVE: reset_format_cache should clear both caches"""
    from django.utils.formats import reset_format_cache, _format_cache, _format_modules_cache
    
    try:
        # Populate caches
        from django.utils.formats import get_format, get_format_modules
        get_format("DATE_FORMAT")
        get_format_modules()
        
        # Check they're populated
        cache_populated = len(_format_cache) > 0
        modules_populated = len(_format_modules_cache) > 0
        
        # Reset
        reset_format_cache()
        
        # Check they're cleared
        cache_cleared = len(_format_cache) == 0
        modules_cleared = len(_format_modules_cache) == 0
        
        return {"cache": cache_populated and cache_cleared, "modules": modules_populated and modules_cleared}
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_17_get_format_modules_returns_list():
    """PRESERVE: get_format_modules should return a list"""
    from django.utils.formats import get_format_modules
    
    try:
        result = get_format_modules()
        return isinstance(result, list)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_18_iter_format_modules_returns_iterator():
    """PRESERVE: iter_format_modules should return an iterator"""
    from django.utils.formats import iter_format_modules
    
    try:
        result = iter_format_modules("en")
        return hasattr(result, '__iter__') and not hasattr(result, '__len__')
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_19_date_format_uses_get_format():
    """PRESERVE: date_format should use get_format internally (indirect test)"""
    from django.utils.formats import date_format
    
    try:
        # This should not crash and should return a string
        # We'll use a simple datetime to avoid complex setup
        from datetime import datetime
        dt = datetime(2020, 1, 1)
        result = date_format(dt, "Y-m-d")
        return isinstance(result, str)
    except Exception as e:
        return f"Exception_{type(e).__name__}"

def probe_20_number_format_uses_get_format():
    """PRESERVE: number_format should use get_format internally (indirect test)"""
    from django.utils.formats import number_format
    
    try:
        # This should not crash and should return a string
        result = number_format(1234.56)
        return isinstance(result, str)
    except Exception as e:
        return f"Exception_{type(e).__name__}"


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
