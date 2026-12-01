import re
from urllib.parse import urlsplit

def probe_01_urlvalidator_newline_in_http():
    """PRESERVE: URLValidator should reject URLs with trailing newline in HTTP scheme"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://www.djangoproject.com/\n')
        return False
    except Exception as e:
        return type(e).__name__

def probe_02_urlvalidator_newline_in_ipv6():
    """PRESERVE: URLValidator should reject URLs with trailing newline in IPv6 format"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://[::ffff:192.9.5.5]\n')
        return False
    except Exception as e:
        return type(e).__name__

def probe_03_urlvalidator_carriage_return():
    """O03: URLValidator behavior on CR character (bpo-43882 related)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\r')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_04_urlvalidator_tab_character():
    """O03: URLValidator behavior on tab character (bpo-43882 related)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\t')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_05_urlvalidator_mixed_whitespace():
    """O03: URLValidator behavior on mixed CR/LF/tab characters"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\r\n\t')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_06_urlvalidator_whitespace_in_netloc():
    """O03: URLValidator behavior when whitespace appears in netloc portion"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://exa\rmple.com/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_07_urlvalidator_whitespace_in_scheme():
    """O03: URLValidator behavior when whitespace appears in scheme"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('ht\ntp://example.com/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_08_urlvalidator_whitespace_in_path():
    """O03: URLValidator behavior when whitespace appears in path"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/pa\nth/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_09_urlvalidator_whitespace_in_query():
    """O03: URLValidator behavior when whitespace appears in query"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/?q=te\rst')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_10_urlvalidator_whitespace_in_fragment():
    """O03: URLValidator behavior when whitespace appears in fragment"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/#fr\ng')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_11_urlvalidator_multiple_newlines():
    """O03: URLValidator behavior with multiple consecutive newlines"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/\n\n\n')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_12_urlvalidator_whitespace_only():
    """PRESERVE: URLValidator behavior on whitespace-only input"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('\n\r\t ')
        return 'rejected'
    except Exception as e:
        return type(e).__name__

def probe_13_urlvalidator_empty_string():
    """PRESERVE: URLValidator behavior on empty string"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('')
        return 'rejected'
    except Exception as e:
        return type(e).__name__

def probe_14_urlvalidator_none_input():
    """PRESERVE: URLValidator behavior on None input"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator(None)
        return 'rejected'
    except Exception as e:
        return type(e).__name__

def probe_15_urlvalidator_valid_url():
    """PRESERVE: URLValidator behavior on valid URL (baseline)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_16_urlvalidator_invalid_scheme():
    """PRESERVE: URLValidator behavior on invalid scheme"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('ftp://example.com/')
        return 'accepted'  # ftp is in default schemes
    except Exception as e:
        return type(e).__name__

def probe_17_urlvalidator_ipv6_bracketed():
    """PRESERVE: URLValidator behavior on valid IPv6 bracketed URL"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://[::1]/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_18_urlvalidator_urlsplit_behavior():
    """O03: Observe how urlsplit handles whitespace before validation"""
    from urllib.parse import urlsplit
    try:
        result = urlsplit('http://example.com/\n')
        return {
            'scheme': result.scheme,
            'netloc': result.netloc,
            'path': result.path,
            'query': result.query,
            'fragment': result.fragment,
            'has_newline': '\n' in 'http://example.com/\n'
        }
    except Exception as e:
        return type(e).__name__

def probe_19_urlvalidator_regex_match():
    """O03: Observe regex matching behavior on URL with trailing newline"""
    from django.core.validators import URLValidator
    import re
    # Extract the compiled regex from URLValidator
    validator = URLValidator()
    test_url = 'http://example.com/\n'
    # Simulate what the regex would match
    try:
        match = validator.regex.search(test_url)
        return bool(match)
    except Exception as e:
        return type(e).__name__

def probe_20_urlvalidator_scheme_split():
    """O03: Observe scheme extraction behavior with whitespace"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    test_url = 'http://example.com/\n'
    try:
        scheme = test_url.split('://')[0].lower()
        return scheme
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
