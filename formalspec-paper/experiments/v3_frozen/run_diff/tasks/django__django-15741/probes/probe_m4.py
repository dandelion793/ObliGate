import sys
from io import StringIO

def probe_01_lazy_string_in_get_format():
    """O01 [A vs B vs C vs D]: get_format with lazy string should not raise TypeError on getattr"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    lazy_format = gettext_lazy('DATE_FORMAT')
    # This should succeed without TypeError: getattr(): attribute name must be string
    return formats.get_format(lazy_format)

def probe_02_lazy_string_in_date_filter():
    """O01 [A vs B vs C vs D]: date template filter with lazy string should not raise TypeError"""
    from django.template.defaultfilters import date
    from django.utils.translation import gettext_lazy
    from datetime import date as datetime_date
    lazy_format = gettext_lazy('Y-m-d')
    test_date = datetime_date(2023, 1, 1)
    return date(test_date, lazy_format)

def probe_03_regular_string_still_works():
    """O03 [A vs B vs C vs D]: get_format with regular string must continue to work unchanged"""
    from django.utils import formats
    return formats.get_format('DATE_FORMAT')

def probe_04_none_input_handling():
    """O03 [A vs B vs C vs D]: get_format with None should behave consistently (likely raises)"""
    from django.utils import formats
    try:
        return formats.get_format(None)
    except Exception as e:
        return type(e).__name__

def probe_05_empty_string_handling():
    """O03 [A vs B vs C vs D]: get_format with empty string should behave consistently"""
    from django.utils import formats
    try:
        return formats.get_format('')
    except Exception as e:
        return type(e).__name__

def probe_06_int_input_handling():
    """O03 [A vs B vs C vs D]: get_format with int should behave consistently (likely raises)"""
    from django.utils import formats
    try:
        return formats.get_format(123)
    except Exception as e:
        return type(e).__name__

def probe_07_cache_behavior_with_lazy():
    """O04 [A vs B vs C vs D]: cache key should be consistent for same logical format_type"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    # Reset cache first
    formats.reset_format_cache()
    lazy_format = gettext_lazy('DATE_FORMAT')
    # First call
    result1 = formats.get_format(lazy_format)
    # Second call - should use cache
    result2 = formats.get_format(lazy_format)
    return (result1 == result2, type(result1).__name__)

def probe_08_cache_behavior_with_string():
    """O04 [A vs B vs C vs D]: cache behavior with string should be unchanged"""
    from django.utils import formats
    # Reset cache first
    formats.reset_format_cache()
    # First call
    result1 = formats.get_format('DATE_FORMAT')
    # Second call - should use cache
    result2 = formats.get_format('DATE_FORMAT')
    return (result1 == result2, type(result1).__name__)

def probe_09_non_setting_format_type():
    """O03 [A vs B vs C vs D]: get_format with non-FORMAT_SETTINGS value should return it unchanged"""
    from django.utils import formats
    # 'FOO' is not in FORMAT_SETTINGS, so should be returned as-is
    return formats.get_format('FOO')

def probe_10_lazy_non_setting_format_type():
    """O03 [A vs B vs C vs D]: get_format with lazy non-FORMAT_SETTINGS value should return it unchanged"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    lazy_foo = gettext_lazy('FOO')
    return formats.get_format(lazy_foo)

def probe_11_use_l10n_false_with_lazy():
    """O01 [A vs B vs C vs D]: get_format with lazy format_type and use_l10n=False should work"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    lazy_format = gettext_lazy('DATE_FORMAT')
    return formats.get_format(lazy_format, use_l10n=False)

def probe_12_lang_parameter_with_lazy():
    """O01 [A vs B vs C vs D]: get_format with lazy format_type and explicit lang should work"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    lazy_format = gettext_lazy('DATE_FORMAT')
    # Use 'en' which should be available
    return formats.get_format(lazy_format, lang='en')

def probe_13_preserve_cache_after_reset():
    """PRESERVE: reset_format_cache should clear the cache completely"""
    from django.utils import formats
    # Prime cache
    formats.get_format('DATE_FORMAT')
    # Check cache has entry
    cache_has_entry = len(formats._format_cache) > 0
    # Reset
    formats.reset_format_cache()
    # Check cache is empty
    cache_empty = len(formats._format_cache) == 0
    return (cache_has_entry, cache_empty)

def probe_14_preserve_get_format_modules_interface():
    """PRESERVE: get_format_modules should still return list of modules"""
    from django.utils import formats
    # This should not raise and should return a list
    result = formats.get_format_modules()
    return type(result).__name__ == 'list'

def probe_15_preserve_iter_format_modules_interface():
    """PRESERVE: iter_format_modules should be iterable"""
    from django.utils import formats
    # This should be iterable and yield modules
    try:
        modules = list(formats.iter_format_modules('en'))
        return len(modules)
    except Exception:
        return 'error'

def probe_16_preserve_ISO_INPUT_FORMATS_behavior():
    """PRESERVE: ISO_INPUT_FORMATS handling should be unchanged"""
    from django.utils import formats
    # Test with DATE_INPUT_FORMATS which is in ISO_INPUT_FORMATS
    try:
        result = formats.get_format('DATE_INPUT_FORMATS')
        # Should be a list containing ISO formats
        if isinstance(result, list):
            return len(result) >= 1
        return type(result).__name__
    except Exception as e:
        return type(e).__name__

def probe_17_preserve_format_settings_const():
    """PRESERVE: FORMAT_SETTINGS should remain a frozenset"""
    from django.utils import formats
    return type(formats.FORMAT_SETTINGS).__name__ == 'frozenset'

def probe_18_lazy_string_in_number_format():
    """O01 [A vs B vs C vs D]: number_format with lazy format_type should work"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    # number_format internally calls get_format for DECIMAL_SEPARATOR etc.
    # but we can test direct usage pattern
    lazy_format = gettext_lazy('DECIMAL_SEPARATOR')
    try:
        return formats.get_format(lazy_format)
    except Exception as e:
        return type(e).__name__

def probe_19_get_format_lazy_still_works():
    """PRESERVE: get_format_lazy should still be available and callable"""
    from django.utils import formats
    # This should exist and be callable
    try:
        # get_format_lazy is lazy(get_format, str, list, tuple)
        # We can check if it's callable and what type it is
        return type(formats.get_format_lazy).__name__
    except Exception as e:
        return type(e).__name__

def probe_20_format_type_conversion_consistency():
    """O01 [A vs B vs C vs D]: All patches should convert format_type to string before getattr"""
    from django.utils import formats
    from django.utils.translation import gettext_lazy
    import types
    
    # Test that the conversion happens early enough by checking behavior
    # with a lazy object that has __str__ method
    class MockLazy:
        def __init__(self, value):
            self.value = value
        def __str__(self):
            return self.value
    
    mock_lazy = MockLazy('DATE_FORMAT')
    
    try:
        result = formats.get_format(mock_lazy)
        return type(result).__name__
    except Exception as e:
        return type(e).__name__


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
