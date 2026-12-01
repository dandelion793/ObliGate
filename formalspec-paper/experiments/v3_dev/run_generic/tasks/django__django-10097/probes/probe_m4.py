def probe_01_unencoded_colon_in_username():
    """O01: URLValidator should reject URLs with unencoded ':' characters in the username field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@example.com')  # valid - colon is separator, not in username
        validator('http://user:name:pass@example.com')  # invalid - colon in username
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_02_unencoded_at_in_username():
    """O02: URLValidator should reject URLs with unencoded '@' characters in the username field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user@example.com')  # valid - @ separates user from host
        validator('http://user@name@example.com')  # invalid - @ in username
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_03_unencoded_slash_in_username():
    """O03: URLValidator should reject URLs with unencoded '/' characters in the username field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@example.com/path')  # valid - / in path
        validator('http://user/name:pass@example.com')  # invalid - / in username
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_04_encoded_colon_in_username():
    """O04: URLValidator should continue to accept valid URLs with encoded characters like 'http://userid%3Apassword@example.com'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid%3Apassword@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_05_no_auth_basic():
    """PRESERVE: URLValidator should continue to accept valid URLs without username/password like 'http://example.com/'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_06_username_only():
    """PRESERVE: URLValidator should continue to accept valid URLs with username only like 'http://userid@example.com'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_07_username_password():
    """PRESERVE: URLValidator should continue to accept valid URLs with username and password like 'http://userid:password@example.com'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_08_with_port():
    """PRESERVE: URLValidator should continue to accept valid URLs with port numbers like 'http://userid:password@example.com:8080'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com:8080')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_09_with_path():
    """PRESERVE: URLValidator should continue to accept valid URLs with paths like 'http://userid:password@example.com/path'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com/path')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_10_with_query():
    """PRESERVE: URLValidator should continue to accept valid URLs with query strings like 'http://userid:password@example.com?param=value'"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com?param=value')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_11_unencoded_colon_in_password():
    """O01: URLValidator should reject URLs with unencoded ':' characters in the password field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass:word@example.com')  # invalid - colon in password
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_12_unencoded_at_in_password():
    """O02: URLValidator should reject URLs with unencoded '@' characters in the password field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@word@example.com')  # invalid - @ in password
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_13_unencoded_slash_in_password():
    """O03: URLValidator should reject URLs with unencoded '/' characters in the password field"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass/word@example.com')  # invalid - / in password
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_14_encoded_at_in_username():
    """O04: URLValidator should continue to accept valid URLs with encoded '@' in username"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user%40name:password@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_15_encoded_slash_in_password():
    """O04: URLValidator should continue to accept valid URLs with encoded '/' in password"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass%2Fword@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_16_malformed_auth_separator():
    """Edge case: URL with malformed auth section that might be misparsed"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass:@example.com')  # colon before @ in auth
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_17_encoded_colon_in_host():
    """PRESERVE: Ensure encoding in host part (not auth) still works"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        # This is a valid IDN hostname encoding, not auth-related
        validator('http://example.com/path?user%3Apass=value')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_18_empty_username():
    """Edge case: empty username with password"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://:password@example.com')
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_19_double_encoded():
    """Edge case: double-encoded characters in auth"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user%253Apass%2540word@example.com')  # %25 is '%', so %253A is '%3A'
        return 'accepted'
    except Exception as e:
        return type(e).__name__

def probe_20_scheme_case_insensitive():
    """PRESERVE: Ensure scheme case insensitivity still works"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('HTTP://userid:password@example.com')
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
