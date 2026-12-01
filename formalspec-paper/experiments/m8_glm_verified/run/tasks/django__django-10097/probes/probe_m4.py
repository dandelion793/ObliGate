from django.conf import settings
if not settings.configured:
    settings.configure(INSTALLED_APPS=[])
try:
    import django
    django.setup()
except Exception:
    pass


def probe_01_username_slash():
    """O01: URL with unencoded / in username should be rejected"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://foo/bar@example.com')
    return 'accepted'


def probe_02_username_at():
    """O01: URL with unencoded @ in username should be rejected"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://foo@bar@example.com')
    return 'accepted'


def probe_03_password_slash():
    """O02: URL with unencoded / in password should be rejected"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://user:pass/word@example.com')
    return 'accepted'


def probe_04_password_at():
    """O02: URL with unencoded @ in password should be rejected"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://user:pass@word@example.com')
    return 'accepted'


def probe_05_encoded_userinfo():
    """O03: URL with properly %-encoded chars in userinfo should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v("http://-.~_!$&'()*+,;=:%40:80%2f::::::@example.com")
    return 'accepted'


def probe_06_simple_auth_userpass():
    """O04: URL with simple user:pass authentication should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://userid:password@example.com')
    return 'accepted'


def probe_07_simple_auth_useronly():
    """O04: URL with user-only authentication should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://userid@example.com')
    return 'accepted'


def probe_08_simple_auth_with_port():
    """O04: URL with user:pass authentication and port should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://userid:password@example.com:8080/')
    return 'accepted'


def probe_09_invalid_url_query_at():
    """O05: Invalid URL with @ in query string must not become valid via auth misinterpretation"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://?m=foo@example.com')
    return 'accepted'


def probe_10_regex_pattern():
    """O06: URLValidator regex should not use \\S+ for user:pass authentication"""
    from django.core.validators import URLValidator
    v = URLValidator()
    pattern = v.regex.pattern
    return {
        'has_S_plus': '\\S+' in pattern,
        'has_S_star': '\\S*' in pattern,
    }


def probe_11_no_auth_url():
    """PRESERVE: URL without authentication should still be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://example.com/')
    return 'accepted'


def probe_12_colon_in_password():
    """PRESERVE: Colon in password should still be allowed"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://user:pass:word@example.com')
    return 'accepted'


def probe_13_ipv6_url():
    """PRESERVE: URL with IPv6 host should still be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://[::1]/')
    return 'accepted'


def probe_14_url_with_path_query():
    """PRESERVE: URL with path and query string should still be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://example.com/path?query=value')
    return 'accepted'


def probe_15_empty_password():
    """PRESERVE: URL with empty password should still be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://user:@example.com')
    return 'accepted'


def probe_16_encoded_at_in_username():
    """O03: URL with %-encoded @ in username should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://foo%40bar@example.com')
    return 'accepted'


def probe_17_encoded_slash_in_password():
    """O03: URL with %-encoded / in password should be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://user:pass%2fword@example.com')
    return 'accepted'


def probe_18_fragment_with_at():
    """PRESERVE: URL with @ in fragment should still be accepted"""
    from django.core.validators import URLValidator
    v = URLValidator()
    v('http://example.com/path#fragment@with@at')
    return 'accepted'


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
