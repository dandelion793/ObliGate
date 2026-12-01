import datetime
from django.http import HttpResponse
from django.conf import settings


def probe_01_samesite_none_with_secure():
    """O01: delete_cookie passes samesite parameter to set_cookie when called with samesite='None'
    O02: delete_cookie accepts samesite parameter with default None
    O04: secure handling unchanged - samesite=None should trigger secure=True for __Secure- prefix
    O06: backward compatibility maintained for calls without samesite
    """
    # Test with __Secure- prefixed key and samesite='None' - should set secure=True
    response = HttpResponse()
    response.delete_cookie('__Secure-test', samesite='None')
    cookie = response.cookies.get('__Secure-test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age'),
            'expires': cookie.get('expires')
        }
    return {'error': 'cookie not found'}


def probe_02_samesite_lax_no_secure():
    """O01: delete_cookie passes samesite parameter to set_cookie when called with samesite='Lax'
    O04: secure handling unchanged - samesite='Lax' should NOT trigger secure=True for regular key
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='Lax')
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_03_backward_compatibility_no_samesite():
    """O03: delete_cookie preserves existing behavior for all other parameters when samesite not provided
    O06: existing calls without samesite parameter work exactly as before
    PRESERVE: original secure logic (key.startswith) still applies
    """
    response = HttpResponse()
    response.delete_cookie('test', path='/custom/', domain='example.com')
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'path': cookie.get('path'),
            'domain': cookie.get('domain'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_04_samesite_none_regular_key():
    """O04: delete_cookie should not change secure parameter handling - samesite='None' on regular key
    should NOT automatically set secure=True (only __Secure-/__Host- prefixes do that)
    O01: samesite parameter is passed through
    """
    response = HttpResponse()
    response.delete_cookie('regular', samesite='None')
    cookie = response.cookies.get('regular')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_05_samesite_strict_explicit_secure():
    """O02: delete_cookie accepts samesite parameter with default None
    O01: samesite parameter is passed to set_cookie
    O04: explicit secure=True should be respected regardless of key prefix
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='Strict', secure=True)
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_06_samesite_none_with_explicit_secure_false():
    """O04: delete_cookie should not change secure parameter handling - explicit secure=False should override
    O02: samesite parameter accepted
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='None', secure=False)
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_07_messages_scenario_samesite_preservation():
    """O01: delete_cookie preserves samesite value that was used when cookie was originally set
    This simulates the messages system pattern where SESSION_COOKIE_SAMESITE is used
    """
    # Simulate messages storage pattern: set cookie with samesite, then delete
    response = HttpResponse()
    # First set a cookie like messages would do
    response.set_cookie('messages', 'data', samesite='Lax', httponly=True)
    # Then delete it - should preserve samesite='Lax'
    response.delete_cookie('messages', samesite='Lax')
    cookie = response.cookies.get('messages')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'httponly': cookie.get('httponly'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_08_samesite_none_requires_secure():
    """O04: samesite='None' requires secure=True per browser requirements
    This tests whether patches correctly handle the security requirement
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='None')
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_09_empty_samesite_parameter():
    """O02: delete_cookie accepts samesite parameter with default None
    O01: when samesite=None is explicitly passed, it should be passed to set_cookie
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite=None)
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_10_samesite_mixed_case():
    """O05: set_cookie continues to accept and handle samesite parameter as before
    O01: delete_cookie passes samesite parameter to set_cookie
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='lax')  # lowercase
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_11_domain_none_vs_unset():
    """O03: delete_cookie preserves existing behavior for domain parameter
    PRESERVE: domain=None vs not providing domain should behave the same
    """
    # Test with domain=None explicitly
    response1 = HttpResponse()
    response1.delete_cookie('test', domain=None)
    
    # Test without domain parameter
    response2 = HttpResponse()
    response2.delete_cookie('test')
    
    cookie1 = response1.cookies.get('test')
    cookie2 = response2.cookies.get('test')
    
    return {
        'domain1': cookie1.get('domain') if cookie1 else None,
        'domain2': cookie2.get('domain') if cookie2 else None,
        'same': cookie1.get('domain') == cookie2.get('domain') if cookie1 and cookie2 else False
    }


def probe_12_httponly_preservation():
    """O03: delete_cookie preserves existing behavior for httponly parameter when samesite not provided
    PRESERVE: httponly behavior unchanged
    """
    response = HttpResponse()
    response.delete_cookie('test', path='/')
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'httponly': cookie.get('httponly'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_13_samesite_none_with_host_prefix():
    """O04: secure handling unchanged - __Host- prefix should set secure=True regardless of samesite
    O01: samesite parameter is passed through
    """
    response = HttpResponse()
    response.delete_cookie('__Host-test', samesite='None')
    cookie = response.cookies.get('__Host-test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_14_multiple_delete_calls():
    """PRESERVE: delete_cookie behavior for multiple calls on same response
    O06: backward compatibility maintained
    """
    response = HttpResponse()
    response.delete_cookie('test1')
    response.delete_cookie('test2', samesite='Lax')
    cookies = list(response.cookies.keys())
    return {
        'cookies': sorted(cookies),
        'test1_samesite': response.cookies.get('test1', {}).get('samesite'),
        'test2_samesite': response.cookies.get('test2', {}).get('samesite')
    }


def probe_15_path_customization():
    """O03: delete_cookie preserves existing behavior for path parameter when samesite not provided
    PRESERVE: path behavior unchanged
    """
    response = HttpResponse()
    response.delete_cookie('test', path='/api/')
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'path': cookie.get('path'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


def probe_16_samesite_invalid_value():
    """O05: set_cookie continues to handle samesite parameter validation as before
    This should raise ValueError for invalid samesite values
    """
    try:
        response = HttpResponse()
        response.delete_cookie('test', samesite='invalid')
        # If no exception, return the samesite value
        cookie = response.cookies.get('test')
        if cookie:
            return {'samesite': cookie.get('samesite')}
        return {'error': 'cookie not found'}
    except ValueError as e:
        return {'error_type': 'ValueError', 'message': str(e)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_17_secure_override_behavior():
    """O04: delete_cookie should not change secure parameter handling
    Explicit secure=True should always win over automatic detection
    """
    response = HttpResponse()
    response.delete_cookie('__Host-test', secure=True, samesite='Lax')
    cookie = response.cookies.get('__Host-test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure')
        }
    return {'error': 'cookie not found'}


def probe_18_samesite_none_with_secure_true():
    """O04: explicit secure=True with samesite='None' should be preserved
    O01: samesite parameter passed through
    """
    response = HttpResponse()
    response.delete_cookie('test', samesite='None', secure=True)
    cookie = response.cookies.get('test')
    if cookie:
        return {
            'samesite': cookie.get('samesite'),
            'secure': cookie.get('secure'),
            'max_age': cookie.get('max-age')
        }
    return {'error': 'cookie not found'}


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
