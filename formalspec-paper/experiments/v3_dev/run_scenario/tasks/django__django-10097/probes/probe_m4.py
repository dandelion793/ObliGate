import re
from urllib.parse import urlsplit

def probe_01_unencoded_colon_in_user():
    """
    O01: URLValidator in django/core/validators.py should reject URLs with unencoded ':' characters in the username or password field when validating
    Example from change request: http://foo/bar@example.com (but with colon instead of slash to trigger O01)
    Actually, the change request states that ':' must be encoded in user/password fields.
    A direct example would be: http://user:pass@domain.com -> valid, but http://user:pass:extra@domain.com -> invalid due to unencoded colon in user part.
    However, the canonical invalid example for colon is like: http://user:name:password@example.com
    But the clearest is: http://user:pass@domain.com is valid, but http://user:pass:extra@domain.com has unencoded colon in user part.
    Let's use: http://user:pass:extra@example.com
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    # This URL has unencoded ':' in the username part (user:pass:extra) before @
    return validator('http://user:pass:extra@example.com')

def probe_02_unencoded_at_in_user():
    """
    O02: URLValidator in django/core/validators.py should reject URLs with unencoded '@' characters in the username or password field when validating
    The change request says '@' must be encoded in user/password fields.
    Example: http://foo/bar@example.com is mentioned as invalid, but that has '/' not '@'.
    For '@' in user/password: http://user@name:pass@example.com has unencoded '@' in username.
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    # Unencoded '@' in username part: 'user@name'
    return validator('http://user@name:pass@example.com')

def probe_03_unencoded_slash_in_user():
    """
    O03: URLValidator in django/core/validators.py should reject URLs with unencoded '/' characters in the username or password field when validating
    The change request explicitly gives http://foo/bar@example.com as an example that should be invalid.
    Here, 'foo/bar' is the username part containing unencoded '/'.
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    # This is the exact example from the change request
    return validator('http://foo/bar@example.com')

def probe_04_encoded_colon_in_user():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with encoded characters like 'http://userid%3Apassword@example.com' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    # %3A is encoded ':'
    return validator('http://userid%3Apassword@example.com')

def probe_05_no_auth():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs without username/password like 'http://example.com/' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://example.com/')

def probe_06_username_only():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with username only like 'http://userid@example.com' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://userid@example.com')

def probe_07_username_password():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with username and password like 'http://userid:password@example.com' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://userid:password@example.com')

def probe_08_with_port():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with port numbers like 'http://userid:password@example.com:8080' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://userid:password@example.com:8080')

def probe_09_with_path():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with paths like 'http://userid:password@example.com/path' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://userid:password@example.com/path')

def probe_10_with_query():
    """
    PRESERVE: URLValidator in django/core/validators.py should continue to accept valid URLs with query strings like 'http://userid:password@example.com?param=value' when validating
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://userid:password@example.com?param=value')

def probe_11_encoded_at_in_user():
    """
    PRESERVE: URLValidator should accept encoded '@' in user/password (e.g., %40)
    The change request doesn't explicitly state this, but it implies that encoded versions are allowed.
    Since O04 covers encoded colon, and the requirement is symmetric, we include encoded '@'.
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    # %40 is encoded '@'
    return validator('http://user%40name:pass@example.com')

def probe_12_encoded_slash_in_user():
    """
    PRESERVE: URLValidator should accept encoded '/' in user/password (e.g., %2F)
    Similarly, %2F is encoded '/'
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://user%2Fname:pass@example.com')

def probe_13_malformed_query_example():
    """
    O02: The change request mentions that appending ?m=foo@example.com to invalid URLs would make them valid under current implementation.
    So a URL like 'http://example.com?m=foo@example.com' is valid (no auth), but if we put the @ in the user part it becomes invalid.
    However, the request says many test cases in invalid_urls.txt would become valid by appending such query.
    So the probe should be: a URL that is currently valid but should remain valid — because the @ is in query, not auth.
    But the obligation is about user/password fields. So this is PRESERVE: @ in query is fine.
    Let's test: http://example.com?m=foo@example.com — this should still be valid.
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://example.com?m=foo@example.com')

def probe_14_double_at_in_auth():
    """
    O02: Another case of unencoded '@' in auth: username contains '@', e.g., 'a@b:c@d.com'
    This has two '@'s: one in username and one separating auth from host.
    The first '@' (in 'a@b') is unencoded and should be rejected.
    """
    from django.core.validators import URLValidator
    validator = URLValidator()
    return validator('http://a@b:c@d.com')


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
