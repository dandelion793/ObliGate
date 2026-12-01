import sys
import tempfile
import os
from unittest import TestCase

def probe_01_control_char_newline():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\n' characters anywhere in the string."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/\n')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_02_control_char_carriage_return():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\r' characters anywhere in the string."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/\r')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_03_control_char_tab():
    """O01: URLValidator.__call__ should raise ValidationError when value contains '\t' characters anywhere in the string."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/\t')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_04_ipv6_control_char_newline():
    """O04: The test case value='http://[::ffff:192.9.5.5]\n' should raise ValidationError."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://[::ffff:192.9.5.5]\n')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_05_valid_url_no_control_chars():
    """PRESERVE: URLValidator.__call__ should preserve all existing behavior for strings that do not contain '\n', '\r', or '\t' characters."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/')
        return True  # Should succeed
    except ValidationError:
        return False

def probe_06_valid_ipv6_no_control_chars():
    """PRESERVE: URLValidator.__call__ should preserve all existing behavior for IPv6 URLs without control chars."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://[::ffff:192.9.5.5]')
        return True  # Should succeed
    except ValidationError:
        return False

def probe_07_control_char_validation_before_scheme():
    """O02: Control character validation must happen before scheme validation (line 105). This probe verifies that control chars in scheme part are caught."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http\n://www.example.com')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_08_control_char_in_netloc():
    """O01: URLValidator.__call__ should raise ValidationError when value contains control chars in netloc part."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.django\nproject.com/')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_09_control_char_in_path():
    """O01: URLValidator.__call__ should raise ValidationError when value contains control chars in path part."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/path\n')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_10_control_char_in_fragment():
    """O01: URLValidator.__call__ should raise ValidationError when value contains control chars in fragment part."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/#fragment\n')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_11_control_char_in_query():
    """O01: URLValidator.__call__ should raise ValidationError when value contains control chars in query part."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/?q=test\n')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_12_mixed_control_chars():
    """O01: URLValidator.__call__ should raise ValidationError when value contains multiple control chars."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('http://www.django\rproject.com/\npath\t')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_13_empty_string_no_control_chars():
    """PRESERVE: Empty string (no control chars) should behave as before - should raise ValidationError for empty string."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator('')
        return False  # Should not reach here
    except ValidationError:
        return True

def probe_14_none_value():
    """PRESERVE: None value should behave as before - should raise ValidationError."""
    from django.core.validators import URLValidator
    from django.core.exceptions import ValidationError
    validator = URLValidator()
    try:
        validator(None)
        return False  # Should not reach here
    except ValidationError:
        return True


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
