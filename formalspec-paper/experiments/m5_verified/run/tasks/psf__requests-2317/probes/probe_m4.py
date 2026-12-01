def probe_01_binary_method_in_request():
    """PRESERVE: Request constructor accepts binary method and stores it as-is"""
    from requests.models import Request
    req = Request(method=b'GET', url='http://example.com')
    return req.method

def probe_02_binary_method_in_prepared_request():
    """PRESERVE: PreparedRequest.prepare_method handles binary method by uppercasing"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    return p.method

def probe_03_binary_method_in_session_prepare():
    """O03: Session.prepare_request converts binary method to string via builtin_str"""
    from requests.sessions import Session
    from requests.models import Request
    session = Session()
    req = Request(method=b'GET', url='http://example.com')
    prepared = session.prepare_request(req)
    return prepared.method

def probe_04_builtin_str_on_bytes():
    """O04: builtin_str(b'GET') produces "b'GET'" string in Python 3"""
    from requests.compat import builtin_str
    result = builtin_str(b'GET')
    return result

def probe_05_builtin_str_on_str():
    """PRESERVE: builtin_str('GET') returns 'GET' unchanged"""
    from requests.compat import builtin_str
    result = builtin_str('GET')
    return result

def probe_06_method_uppercase_after_builtin_str():
    """O06: After builtin_str conversion, method.upper() on "b'GET'" produces "B'GET'" """
    from requests.compat import builtin_str
    method_str = builtin_str(b'GET')
    return method_str.upper()

def probe_07_request_with_binary_method_flow():
    """O07: Full flow from Request -> PreparedRequest with binary method shows transformation"""
    from requests.models import Request, PreparedRequest
    req = Request(method=b'GET', url='http://example.com')
    p = PreparedRequest()
    p.prepare(
        method=req.method,
        url=req.url,
        headers={},
        data=None,
        params=None,
        auth=None,
        cookies=None,
        hooks=None,
        json=None
    )
    return p.method

def probe_08_session_request_binary_method():
    """O08: Session.request with binary method shows where builtin_str is applied"""
    from requests.sessions import Session
    from unittest.mock import Mock, patch
    # We'll capture what happens in prepare_request without actual network calls
    session = Session()
    # Mock the prepare_request to see what method it receives
    original_prepare = session.prepare_request
    captured_method = []
    
    def mock_prepare_request(request):
        captured_method.append(request.method)
        return original_prepare(request)
    
    session.prepare_request = mock_prepare_request
    try:
        session.request(b'GET', 'http://example.com')
        return captured_method[0] if captured_method else None
    except Exception:
        return captured_method[0] if captured_method else None

def probe_09_redirect_method_handling():
    """O09: Redirect handling in SessionRedirectMixin uses method after builtin_str conversion"""
    from requests.sessions import SessionRedirectMixin
    mixin = SessionRedirectMixin()
    # Simulate redirect flow - we need to see how method is processed
    # The issue occurs in resolve_redirects where method = req.method then later used
    # Since req.method comes from Request which may be binary, and then gets processed
    # We'll check the method attribute directly on a Request that would be passed in
    from requests.models import Request
    req = Request(method=b'POST', url='http://example.com')
    # In resolve_redirects, method = req.method is assigned first
    # Then later method is used in prepared_request.method = method
    return req.method

def probe_10_to_native_string_on_binary():
    """PRESERVE: to_native_string(b'GET') produces 'GET' (not "b'GET'")"""
    from requests.utils import to_native_string
    result = to_native_string(b'GET')
    return result

def probe_11_to_native_string_on_str():
    """PRESERVE: to_native_string('GET') produces 'GET' unchanged"""
    from requests.utils import to_native_string
    result = to_native_string('GET')
    return result

def probe_12_prepared_request_method_uppercase():
    """O12: PreparedRequest.prepare_method applies upper() to whatever method is passed"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'get')
    return p.method

def probe_13_session_prepare_request_method_processing():
    """O13: Session.prepare_request calls request.method.upper() before builtin_str conversion"""
    from requests.sessions import Session
    from requests.models import Request
    session = Session()
    # The issue is in prepare_request where request.method.upper() is called first
    # Then later in the flow builtin_str is applied elsewhere
    # Let's trace the exact path: prepare_request calls p.prepare() which calls p.prepare_method()
    # which calls self.prepare_method(method) which does self.method = method.upper()
    # So for binary method, method.upper() is called first, then later builtin_str may be applied
    req = Request(method=b'get', url='http://example.com')
    # We want to see what happens to req.method when passed to prepare_request
    # The prepare_request method itself doesn't modify req.method, it passes it to p.prepare()
    # So the transformation happens in PreparedRequest.prepare_method
    p = session.prepare_request(req)
    return p.method

def probe_14_builtin_str_identity_on_str():
    """PRESERVE: builtin_str preserves str identity (no double encoding)"""
    from requests.compat import builtin_str
    s = 'GET'
    result = builtin_str(s)
    return (result, type(result).__name__)

def probe_15_builtin_str_on_unicode():
    """PRESERVE: builtin_str on unicode string returns same string"""
    from requests.compat import builtin_str
    s = 'GET'
    result = builtin_str(s)
    return result

def probe_16_empty_binary_method():
    """O16: Edge case - builtin_str(b'') produces "b''" """
    from requests.compat import builtin_str
    result = builtin_str(b'')
    return result

def probe_17_none_method():
    """O17: How None method is handled in prepare_method (should not crash)"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    try:
        p.prepare_method(None)
        return p.method
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_18_method_with_special_chars():
    """O18: builtin_str(b'POST\x00') produces "b'POST\\x00'" """
    from requests.compat import builtin_str
    result = builtin_str(b'POST\x00')
    return result

def probe_19_session_redirect_method_conversion():
    """O19: In redirect flow, method conversion happens before redirect processing"""
    from requests.sessions import SessionRedirectMixin
    from requests.models import Request, PreparedRequest
    # The redirect flow uses req.method directly, so if req.method is binary,
    # it gets passed through without conversion until later stages
    req = Request(method=b'GET', url='http://example.com')
    # In resolve_redirects: method = req.method
    # So the binary method flows through unchanged initially
    return req.method

def probe_20_prepared_request_copy_method():
    """PRESERVE: PreparedRequest.copy preserves method type (binary stays binary)"""
    from requests.models import PreparedRequest, Request
    req = Request(method=b'GET', url='http://example.com')
    p = PreparedRequest()
    p.prepare(method=req.method, url=req.url, headers={}, data=None)
    copied = p.copy()
    return copied.method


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
