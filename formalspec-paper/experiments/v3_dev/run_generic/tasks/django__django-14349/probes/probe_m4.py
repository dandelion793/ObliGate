import re
from urllib.parse import urlsplit

def probe_01_control_char_newline():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\n'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\n')
        return False
    except Exception as e:
        return type(e).__name__

def probe_02_control_char_carriage_return():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\r'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\r')
        return False
    except Exception as e:
        return type(e).__name__

def probe_03_control_char_tab():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\t'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\t')
        return False
    except Exception as e:
        return type(e).__name__

def probe_04_control_char_mixed():
    """O01: URLValidator.__call__ should raise ValidationError when value contains multiple control chars"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\n\r\t')
        return False
    except Exception as e:
        return type(e).__name__

def probe_05_control_char_in_scheme():
    """O01: URLValidator.__call__ should raise ValidationError when control char is in scheme part"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http\n://example.com/')
        return False
    except Exception as e:
        return type(e).__name__

def probe_06_control_char_in_netloc():
    """O01: URLValidator.__call__ should raise ValidationError when control char is in netloc part"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://exa\nmple.com/')
        return False
    except Exception as e:
        return type(e).__name__

def probe_07_control_char_in_path():
    """O01: URLValidator.__call__ should raise ValidationError when control char is in path part"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/path\n/with')
        return False
    except Exception as e:
        return type(e).__name__

def probe_08_no_control_chars_valid():
    """O03: URLValidator.__call__ preserves behavior for strings without control chars (valid case)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/')
        return True
    except Exception as e:
        return type(e).__name__

def probe_09_no_control_chars_invalid():
    """O03: URLValidator.__call__ preserves behavior for strings without control chars (invalid case)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('invalid-url')
        return False
    except Exception as e:
        return type(e).__name__

def probe_10_empty_string():
    """O03: URLValidator.__call__ preserves behavior for empty string"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('')
        return False
    except Exception as e:
        return type(e).__name__

def probe_11_none_input():
    """O03: URLValidator.__call__ preserves behavior for None input"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator(None)
        return False
    except Exception as e:
        return type(e).__name__

def probe_12_non_string_input():
    """O03: URLValidator.__call__ preserves behavior for non-string input"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator(123)
        return False
    except Exception as e:
        return type(e).__name__

def probe_13_ipv6_with_newline():
    """O04: Test case http://[::ffff:192.9.5.5]\n should raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://[::ffff:192.9.5.5]\n')
        return False
    except Exception as e:
        return type(e).__name__

def probe_14_django_com_newline():
    """O04: Test case http://www.djangoproject.com/\n should raise ValidationError"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/\n')
        return False
    except Exception as e:
        return type(e).__name__

def probe_15_control_char_after_scheme():
    """O02: Control char validation happens before scheme validation (test with invalid scheme + newline)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        # This should fail on control char check, not scheme check
        validator('ftp\n://example.com/')
        return 'no_exception'
    except Exception as e:
        return type(e).__name__

def probe_16_control_char_in_host_part():
    """O02: Control char validation happens before regex validation (host part)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        # This has valid scheme but control char in host - should fail early
        validator('http://exa\nmple.com/')
        return 'no_exception'
    except Exception as e:
        return type(e).__name__

def probe_17_control_char_in_path_only():
    """PRESERVE: URLValidator should still validate path components correctly when no control chars"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/valid/path')
        return True
    except Exception as e:
        return type(e).__name__

def probe_18_control_char_in_query():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\n' in query"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/?q=test\nvalue')
        return False
    except Exception as e:
        return type(e).__name__

def probe_19_control_char_in_fragment():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\n' in fragment"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/#section\nname')
        return False
    except Exception as e:
        return type(e).__name__

def probe_20_multiple_control_chars_scattered():
    """O01: URLValidator.__call__ should raise ValidationError when control chars are scattered"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('h\ntt\rp://e\nxam\rple.\tcom/')
        return False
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
