import requests
from requests.models import PreparedRequest
from requests.sessions import Session


def probe_01_get_no_data_content_length():
    """PRESERVE: GET request with no data should not set Content-Length header in prepared request"""
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_02_head_no_data_content_length():
    """PRESERVE: HEAD request with no data should not set Content-Length header in prepared request"""
    req = requests.Request('HEAD', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_03_options_no_data_content_length():
    """PRESERVE: OPTIONS request with no data should not set Content-Length header in prepared request"""
    req = requests.Request('OPTIONS', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_04_post_empty_dict_content_length():
    """O01: POST request with empty dict data should set Content-Length header"""
    req = requests.Request('POST', 'http://example.com', data={})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'method': prep.method}


def probe_05_get_with_explicit_none_data_content_length():
    """O01: GET request with explicit data=None should not set Content-Length header"""
    req = requests.Request('GET', 'http://example.com', data=None)
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_06_get_with_empty_bytes_content_length():
    """O01: GET request with empty bytes data should not set Content-Length header"""
    req = requests.Request('GET', 'http://example.com', data=b'')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'body_length': len(prep.body) if prep.body else 0}


def probe_07_get_with_string_data_content_length():
    """O01: GET request with string data should not set Content-Length header (violates HTTP spec)"""
    req = requests.Request('GET', 'http://example.com', data='test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'method': prep.method, 'body': prep.body}


def probe_08_post_with_string_data_content_length():
    """O01: POST request with string data should set Content-Length header"""
    req = requests.Request('POST', 'http://example.com', data='test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'body_length': len(prep.body) if prep.body else 0}


def probe_09_get_with_headers_containing_content_length():
    """PRESERVE: GET request with explicit Content-Length header in headers should preserve it"""
    req = requests.Request('GET', 'http://example.com', headers={'Content-Length': '0'})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_10_get_with_files_content_length():
    """O01: GET request with files should not set Content-Length header (multipart is for POST/PUT)"""
    req = requests.Request('GET', 'http://example.com', files={'file': ('test.txt', b'test')})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'content_type': prep.headers.get('Content-Type')}


def probe_11_post_with_files_content_length():
    """O01: POST request with files should set Content-Length header for multipart body"""
    req = requests.Request('POST', 'http://example.com', files={'file': ('test.txt', b'test')})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length'), 'content_type': prep.headers.get('Content-Type')}


def probe_12_get_session_request_content_length():
    """PRESERVE: Session.get() with no data should not set Content-Length header"""
    session = Session()
    req = session.prepare_request(requests.Request('GET', 'http://example.com'))
    return {'content_length_in_headers': 'Content-Length' in req.headers, 'content_length_value': req.headers.get('Content-Length')}


def probe_13_post_session_request_content_length():
    """O01: Session.post() with data should set Content-Length header"""
    session = Session()
    req = session.prepare_request(requests.Request('POST', 'http://example.com', data='test'))
    return {'content_length_in_headers': 'Content-Length' in req.headers, 'content_length_value': req.headers.get('Content-Length')}


def probe_14_get_api_call_content_length():
    """PRESERVE: requests.get() API call with no data should not set Content-Length header"""
    # We'll create a mock request to avoid network calls, but use the same preparation flow
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_15_delete_no_data_content_length():
    """PRESERVE: DELETE request with no data should not set Content-Length header"""
    req = requests.Request('DELETE', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_16_patch_no_data_content_length():
    """PRESERVE: PATCH request with no data should not set Content-Length header"""
    req = requests.Request('PATCH', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_17_get_with_none_headers_content_length():
    """O01: GET request with headers=None should not set Content-Length header"""
    req = requests.Request('GET', 'http://example.com', headers=None)
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_18_get_with_empty_headers_content_length():
    """PRESERVE: GET request with empty headers dict should not set Content-Length header"""
    req = requests.Request('GET', 'http://example.com', headers={})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_19_get_with_streaming_body_content_length():
    """O01: GET request with streaming body (iterable) should not set Content-Length header"""
    def streaming_body():
        yield b'test'
    
    req = requests.Request('GET', 'http://example.com', data=streaming_body())
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'transfer_encoding': prep.headers.get('Transfer-Encoding'), 'content_length_value': prep.headers.get('Content-Length')}


def probe_20_post_with_streaming_body_content_length():
    """O01: POST request with streaming body (iterable) should not set Content-Length but set Transfer-Encoding: chunked"""
    def streaming_body():
        yield b'test'
    
    req = requests.Request('POST', 'http://example.com', data=streaming_body())
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'transfer_encoding': prep.headers.get('Transfer-Encoding'), 'content_length_value': prep.headers.get('Content-Length')}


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
