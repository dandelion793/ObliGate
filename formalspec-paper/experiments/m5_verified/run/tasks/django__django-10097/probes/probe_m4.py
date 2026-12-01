def probe_01_username_colon():
    """O03: URLValidator rejects username containing unencoded ':'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_02_username_at():
    """O03: URLValidator rejects username containing unencoded '@'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user@example:pass@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_03_username_slash():
    """O03: URLValidator rejects username containing unencoded '/'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user/pass@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_04_password_colon():
    """O03: URLValidator rejects password containing unencoded ':'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass:more@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_05_password_at():
    """O03: URLValidator rejects password containing unencoded '@'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@more@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_06_password_slash():
    """O03: URLValidator rejects password containing unencoded '/'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass/more@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_07_mixed_invalid_chars():
    """O03: URLValidator rejects username and password with multiple invalid chars"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://u:s/p@a:t@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_08_valid_encoded_username():
    """O03: URLValidator accepts username with properly encoded ':'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user%3Apass@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_09_valid_encoded_password():
    """O03: URLValidator accepts password with properly encoded '@'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass%40example@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_10_valid_encoded_both():
    """O03: URLValidator accepts both username and password with proper encoding"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user%2Fpass:pass%3Aword@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_11_no_auth_section():
    """PRESERVE: URLValidator continues to accept URLs without auth section"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/path?query=value')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_12_valid_scheme():
    """PRESERVE: URLValidator continues to validate schemes correctly"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('https://example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_13_invalid_scheme():
    """PRESERVE: URLValidator continues to reject invalid schemes"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('ftp://example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_14_ipv4_host():
    """PRESERVE: URLValidator continues to accept IPv4 hosts"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://192.168.1.1/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_15_ipv6_host():
    """PRESERVE: URLValidator continues to accept IPv6 hosts"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://[::1]/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_16_port_number():
    """PRESERVE: URLValidator continues to accept port numbers"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com:8080/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_17_path_fragment():
    """PRESERVE: URLValidator continues to accept paths and fragments"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/path/to/resource#section')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_18_query_string():
    """PRESERVE: URLValidator continues to accept query strings"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/?q=test&v=1')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_19_empty_username():
    """O03: URLValidator handles empty username (edge case)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__


def probe_20_empty_password():
    """O03: URLValidator handles empty password (edge case)"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:@example.com')
        return 'accepted'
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
