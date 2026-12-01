import datetime
from django.http.response import HttpResponse, HttpResponseBase
from django.http.cookie import SimpleCookie


def probe_01_delete_cookie_signature():
    """O02: delete_cookie should accept samesite parameter with default None"""
    # Check signature by inspecting the method
    import inspect
    sig = inspect.signature(HttpResponseBase.delete_cookie)
    params = list(sig.parameters.keys())
    has_samesite = 'samesite' in params
    samesite_default = sig.parameters.get('samesite', None)
    default_is_none = samesite_default and samesite_default.default is None
    return {'has_samesite': has_samesite, 'default_is_none': default_is_none}


def probe_02_delete_cookie_calls_set_cookie_with_samesite():
    """O01: delete_cookie should pass samesite parameter to set_cookie"""
    # Create response and patch set_cookie to capture args
    response = HttpResponse()
    
    # Store original set_cookie
    original_set_cookie = response.set_cookie
    
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    # Call delete_cookie with samesite
    response.delete_cookie('test', samesite='Lax')
    
    return {'samesite_in_kwargs': 'samesite' in captured_kwargs, 'samesite_value': captured_kwargs.get('samesite')}


def probe_03_delete_cookie_without_samesite_preserves_behavior():
    """O03: delete_cookie without samesite should preserve existing behavior for other parameters"""
    response = HttpResponse()
    
    # Capture set_cookie calls
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    # Call delete_cookie without samesite
    response.delete_cookie('test', path='/custom', domain='example.com')
    
    # Check that path and domain were passed correctly
    return {
        'path': captured_kwargs.get('path'),
        'domain': captured_kwargs.get('domain'),
        'max_age': captured_kwargs.get('max_age'),
        'expires': captured_kwargs.get('expires'),
        'secure': captured_kwargs.get('secure'),
    }


def probe_04_secure_handling_unchanged_for_host_prefix():
    """O04: secure handling unchanged - __Host- prefix should set secure=True"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('__Host-test')
    
    return {'secure': captured_kwargs.get('secure')}


def probe_05_secure_handling_unchanged_for_secure_prefix():
    """O04: secure handling unchanged - __Secure- prefix should set secure=True"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('__Secure-test')
    
    return {'secure': captured_kwargs.get('secure')}


def probe_06_secure_handling_unchanged_for_regular_key():
    """O04: secure handling unchanged - regular key should set secure=False"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('regular-key')
    
    return {'secure': captured_kwargs.get('secure')}


def probe_07_samesite_none_passed_through():
    """O01: delete_cookie should pass samesite=None to set_cookie"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test', samesite=None)
    
    return {'samesite': captured_kwargs.get('samesite')}


def probe_08_samesite_lax_passed_through():
    """O01: delete_cookie should pass samesite='Lax' to set_cookie"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test', samesite='Lax')
    
    return {'samesite': captured_kwargs.get('samesite')}


def probe_09_samesite_strict_passed_through():
    """O01: delete_cookie should pass samesite='Strict' to set_cookie"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test', samesite='Strict')
    
    return {'samesite': captured_kwargs.get('samesite')}


def probe_10_samesite_none_case_insensitive():
    """O05: set_cookie should handle samesite case-insensitively (as per current implementation)"""
    # Test that set_cookie accepts 'None' (lowercase) as valid
    response = HttpResponse()
    
    # Try to call set_cookie with samesite='none' - should not raise ValueError
    try:
        response.set_cookie('test', samesite='none')
        # Check if it was set in cookies
        cookie = response.cookies.get('test')
        if cookie and hasattr(cookie, 'get') and cookie.get('samesite'):
            return {'samesite_set': True, 'value': cookie['samesite']}
        else:
            return {'samesite_set': False}
    except ValueError:
        return {'samesite_set': False, 'error': 'ValueError raised'}


def probe_11_delete_cookie_backward_compatibility():
    """O06: delete_cookie without samesite parameter should work exactly as before"""
    response = HttpResponse()
    
    # Call delete_cookie with minimal args (original signature)
    try:
        response.delete_cookie('test')
        # Check that a cookie was set with max_age=0 and expires header
        cookie = response.cookies.get('test')
        if cookie:
            max_age = cookie.get('max-age')
            expires = cookie.get('expires')
            return {'max_age': max_age, 'expires': expires, 'success': True}
        else:
            return {'success': False, 'cookie_missing': True}
    except Exception as e:
        return {'success': False, 'exception': str(type(e).__name__)}


def probe_12_delete_cookie_with_path_and_domain():
    """PRESERVE: delete_cookie should preserve path and domain handling"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test', path='/api', domain='.example.com')
    
    return {
        'path': captured_kwargs.get('path'),
        'domain': captured_kwargs.get('domain'),
        'max_age': captured_kwargs.get('max_age'),
        'expires': captured_kwargs.get('expires'),
    }


def probe_13_delete_cookie_secure_flag_logic():
    """PRESERVE: secure flag logic should remain unchanged for edge cases"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    # Test various key patterns
    test_keys = ['__Host-test', '__Secure-test', 'test', '__host-test', '__secure-test']
    results = {}
    for key in test_keys:
        # Reset captured kwargs
        captured_kwargs.clear()
        response.delete_cookie(key)
        results[key] = captured_kwargs.get('secure')
    
    return results


def probe_14_set_cookie_samesite_validation():
    """PRESERVE: set_cookie should continue to validate samesite values"""
    response = HttpResponse()
    
    # Test that invalid samesite values raise ValueError
    try:
        response.set_cookie('test', samesite='invalid')
        return {'validates': False, 'raised_error': False}
    except ValueError as e:
        return {'validates': True, 'error_message': str(e)}
    except Exception as e:
        return {'validates': False, 'other_error': str(type(e).__name__)}


def probe_15_delete_cookie_httponly_not_set():
    """PRESERVE: delete_cookie should not set httponly parameter"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test')
    
    return {'httponly_set': 'httponly' in captured_kwargs}


def probe_16_delete_cookie_max_age_zero():
    """PRESERVE: delete_cookie should set max_age=0"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test')
    
    return {'max_age': captured_kwargs.get('max_age')}


def probe_17_delete_cookie_expires_epoch():
    """PRESERVE: delete_cookie should set expires to epoch time string"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie('test')
    
    return {'expires': captured_kwargs.get('expires')}


def probe_18_delete_cookie_with_samesite_and_other_params():
    """O01: delete_cookie should pass samesite along with all other parameters"""
    response = HttpResponse()
    
    original_set_cookie = response.set_cookie
    captured_kwargs = {}
    
    def capturing_set_cookie(*args, **kwargs):
        captured_kwargs.update(kwargs)
        return original_set_cookie(*args, **kwargs)
    
    response.set_cookie = capturing_set_cookie
    
    response.delete_cookie(
        'test', 
        path='/custom', 
        domain='example.com', 
        samesite='Lax'
    )
    
    return {
        'path': captured_kwargs.get('path'),
        'domain': captured_kwargs.get('domain'),
        'samesite': captured_kwargs.get('samesite'),
        'max_age': captured_kwargs.get('max_age'),
        'expires': captured_kwargs.get('expires'),
    }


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
