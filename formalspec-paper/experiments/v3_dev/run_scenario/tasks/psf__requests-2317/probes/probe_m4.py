import sys
import tempfile
import os
from io import BytesIO

def probe_01_bytes_method_get():
    """O01: request method should decode bytes method parameter to string using UTF-8 encoding when the method parameter is of type bytes"""
    # Import inside function as required
    import requests
    from requests.sessions import Session
    
    # Create a minimal session and call request with bytes method
    # This simulates the neutronclient scenario where utils.safe_encode_list produces b'GET'
    session = Session()
    # We cannot actually send to a real server in probes, but we can observe what happens
    # with the method parameter before it's used - the bug manifests in the prepared request's method
    # So we'll use prepare_request which processes the method parameter
    req = requests.Request(method=b'GET', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_02_bytes_method_post():
    """O01: request method should decode bytes method parameter to string using UTF-8 encoding when the method parameter is of type bytes (POST variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'POST', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_03_string_method_get():
    """PRESERVE: request method should preserve existing behavior for string method parameters"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method='GET', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_04_string_method_post():
    """PRESERVE: request method should preserve existing behavior for string method parameters (POST variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method='POST', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_05_none_method():
    """O03: request method should preserve existing behavior for None and other non-string/non-bytes method parameters"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=None, url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_06_int_method():
    """O03: request method should preserve existing behavior for None and other non-string/non-bytes method parameters (int variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=123, url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_07_bytes_method_head():
    """O04: The method parameter handling should work correctly with binary strings like b'GET' to produce 'GET' instead of 'b\'GET\''"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'HEAD', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_08_bytes_method_put():
    """O04: The method parameter handling should work correctly with binary strings like b'GET' to produce 'GET' instead of 'b\'GET\'' (PUT variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'PUT', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_09_bytes_method_delete():
    """O04: The method parameter handling should work correctly with binary strings like b'GET' to produce 'GET' instead of 'b\'GET\'' (DELETE variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'DELETE', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_10_bytes_method_options():
    """O04: The method parameter handling should work correctly with binary strings like b'GET' to produce 'GET' instead of 'b\'GET\'' (OPTIONS variant)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'OPTIONS', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_11_unicode_method_get():
    """PRESERVE: request method should preserve existing behavior for string method parameters (unicode in Python 2, str in Python 3)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    # In Python 3, str is unicode, so this is the same as probe_03
    # But we test it explicitly as requested in requirements
    req = requests.Request(method='GET', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_12_empty_bytes_method():
    """O01: request method should decode bytes method parameter to string using UTF-8 encoding when the method parameter is of type bytes (edge case: empty)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    req = requests.Request(method=b'', url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_13_utf8_bytes_method():
    """O01: request method should decode bytes method parameter to string using UTF-8 encoding when the method parameter is of type bytes (UTF-8 encoded bytes)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    # b'GET' is ASCII, but test with UTF-8 bytes that need decoding
    req = requests.Request(method='GET'.encode('utf-8'), url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method

def probe_14_invalid_utf8_bytes_method():
    """O03: request method should preserve existing behavior for None and other non-string/non-bytes method parameters (invalid UTF-8 bytes)"""
    import requests
    from requests.sessions import Session
    
    session = Session()
    # Create invalid UTF-8 bytes to test error handling - this should not crash
    # but may raise an exception which is acceptable behavior for invalid input
    invalid_bytes = b'\xff\xfe\xfdGET'
    req = requests.Request(method=invalid_bytes, url='http://example.com')
    prep = session.prepare_request(req)
    return prep.method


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
