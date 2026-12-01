import requests
from io import BytesIO
import tempfile
import os

def probe_01_get_no_body_content_length():
    """O03: When a GET or HEAD request has no data/files/body, the 'Content-Length' header should not be present in the final request headers"""
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_02_head_no_body_content_length():
    """O03: When a GET or HEAD request has no data/files/body, the 'Content-Length' header should not be present in the final request headers"""
    req = requests.Request('HEAD', 'http://example.com')
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_03_get_with_data_content_length():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    req = requests.Request('GET', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_04_head_with_data_content_length():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    req = requests.Request('HEAD', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_05_post_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('POST', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_06_put_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('PUT', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_07_patch_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('PATCH', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_08_get_function_no_body():
    """PRESERVE: The `requests.get` function in `requests/api.py` should continue to work as before for all valid use cases"""
    # We can't actually make network calls, so we inspect the prepared request
    # by using a session and catching the prepared request before sending
    from requests import sessions
    session = sessions.Session()
    req = session.prepare_request(requests.Request('GET', 'http://example.com'))
    return 'Content-Length' in req.headers

def probe_09_get_function_with_data():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    from requests import sessions
    session = sessions.Session()
    req = session.prepare_request(requests.Request('GET', 'http://example.com', data=b'test'))
    return req.headers.get('Content-Length')

def probe_10_head_function_no_body():
    """O03: When a GET or HEAD request has no data/files/body, the 'Content-Length' header should not be present in the final request headers"""
    from requests import sessions
    session = sessions.Session()
    req = session.prepare_request(requests.Request('HEAD', 'http://example.com'))
    return 'Content-Length' in req.headers

def probe_11_get_with_files_content_length():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    # Test with files - this will trigger multipart encoding
    files = {'file': ('test.txt', b'test content')}
    req = requests.Request('GET', 'http://example.com', files=files)
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_12_post_with_files_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    files = {'file': ('test.txt', b'test content')}
    req = requests.Request('POST', 'http://example.com', files=files)
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_13_get_with_streaming_body():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    # Test with a streaming body (file-like object)
    body = BytesIO(b'test streaming content')
    req = requests.Request('GET', 'http://example.com', data=body)
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_14_head_with_streaming_body():
    """O04: When a GET or HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    # Test with a streaming body (file-like object)
    body = BytesIO(b'test streaming content')
    req = requests.Request('HEAD', 'http://example.com', data=body)
    prep = req.prepare()
    return prep.headers.get('Content-Length')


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
