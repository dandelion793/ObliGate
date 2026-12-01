def probe_01_unencoded_colon_in_username():
    """O01: URLValidator should reject URLs with unencoded ':' in username [A vs B vs C vs D]: observe validation result for http://user:pass@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@example.com')
        return True
    except Exception:
        return False

def probe_02_unencoded_at_in_username():
    """O02: URLValidator should reject URLs with unencoded '@' in username [A vs B vs C vs D]: observe validation result for http://user@domain:pass@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user@domain:pass@example.com')
        return True
    except Exception:
        return False

def probe_03_unencoded_slash_in_password():
    """O03: URLValidator should reject URLs with unencoded '/' in password [A vs B vs C vs D]: observe validation result for http://user:pass/word@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass/word@example.com')
        return True
    except Exception:
        return False

def probe_04_encoded_colon_in_credentials():
    """O04: URLValidator should accept valid URLs with encoded characters like 'http://userid%3Apassword@example.com' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid%3Apassword@example.com')
        return True
    except Exception:
        return False

def probe_05_no_auth_scheme():
    """O05: URLValidator should accept valid URLs without username/password like 'http://example.com/' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://example.com/')
        return True
    except Exception:
        return False

def probe_06_username_only():
    """O06: URLValidator should accept valid URLs with username only like 'http://userid@example.com' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid@example.com')
        return True
    except Exception:
        return False

def probe_07_username_and_password():
    """O07: URLValidator should accept valid URLs with username and password like 'http://userid:password@example.com' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com')
        return True
    except Exception:
        return False

def probe_08_with_port():
    """O08: URLValidator should accept valid URLs with port numbers like 'http://userid:password@example.com:8080' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com:8080')
        return True
    except Exception:
        return False

def probe_09_with_path():
    """O09: URLValidator should accept valid URLs with paths like 'http://userid:password@example.com/path' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com/path')
        return True
    except Exception:
        return False

def probe_10_with_query_string():
    """O10: URLValidator should accept valid URLs with query strings like 'http://userid:password@example.com?param=value' [A vs B vs C vs D]: observe validation result"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://userid:password@example.com?param=value')
        return True
    except Exception:
        return False

def probe_11_malformed_user_part():
    """O01/O02/O03: URLValidator should reject malformed user part with multiple @ [A vs B vs C vs D]: observe validation result for http://user@@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user@@example.com')
        return True
    except Exception:
        return False

def probe_12_encoded_at_in_username():
    """O04: URLValidator should accept encoded '@' in username [A vs B vs C vs D]: observe validation result for http://user%40domain:pass@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user%40domain:pass@example.com')
        return True
    except Exception:
        return False

def probe_13_encoded_slash_in_password():
    """O04: URLValidator should accept encoded '/' in password [A vs B vs C vs D]: observe validation result for http://user:pass%2Fword@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass%2Fword@example.com')
        return True
    except Exception:
        return False

def probe_14_invalid_scheme():
    """PRESERVE: URLValidator should reject invalid schemes regardless of auth changes [A vs B vs C vs D]: observe validation result for ftp://user:pass@example.com when schemes=['http']"""
    from django.core.validators import URLValidator
    validator = URLValidator(schemes=['http'])
    try:
        validator('ftp://user:pass@example.com')
        return True
    except Exception:
        return False

def probe_15_ipv6_host():
    """PRESERVE: URLValidator should accept IPv6 hosts regardless of auth changes [A vs B vs C vs D]: observe validation result for http://user:pass@[::1]"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@[::1]')
        return True
    except Exception:
        return False

def probe_16_localhost():
    """PRESERVE: URLValidator should accept localhost regardless of auth changes [A vs B vs C vs D]: observe validation result for http://user:pass@localhost"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@localhost')
        return True
    except Exception:
        return False

def probe_17_empty_username():
    """O01/O02/O03: URLValidator behavior with empty username [A vs B vs C vs D]: observe validation result for http://:pass@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://:pass@example.com')
        return True
    except Exception:
        return False

def probe_18_empty_password():
    """O01/O02/O03: URLValidator behavior with empty password [A vs B vs C vs D]: observe validation result for http://user:@example.com"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:@example.com')
        return True
    except Exception:
        return False

def probe_19_colon_in_domain_part():
    """PRESERVE: URLValidator should not reject colons in domain part (invalid per RFC but handled separately) [A vs B vs C vs D]: observe validation result for http://user:pass@example.com:8080/path"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@example.com:8080/path')
        return True
    except Exception:
        return False

def probe_20_mixed_unencoded_encoded():
    """O01/O02/O03: URLValidator behavior with mixed unencoded/encoded chars [A vs B vs C vs D]: observe validation result for http://user:pass@domain:8080/path?query=foo%40bar"""
    from django.core.validators import URLValidator
    validator = URLValidator()
    try:
        validator('http://user:pass@domain:8080/path?query=foo%40bar')
        return True
    except Exception:
        return False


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
