import requests
from requests.models import PreparedRequest
from requests.sessions import Session


def probe_01_get_no_body_content_length():
    """O03: When a GET or HEAD request has no data/files/body, the 'Content-Length' header should not be present in the final request headers"""
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers}


def probe_02_head_no_body_content_length():
    """O03: When a HEAD request has no data/files/body, the 'Content-Length' header should not be present in the final request headers"""
    req = requests.Request('HEAD', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers}


def probe_03_get_with_data_content_length():
    """O04: When a GET request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    req = requests.Request('GET', 'http://example.com', data=b'test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_04_head_with_data_content_length():
    """O04: When a HEAD request has data/files/body (which is unusual but possible), the 'Content-Length' header should still be set correctly"""
    req = requests.Request('HEAD', 'http://example.com', data=b'test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_05_post_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('POST', 'http://example.com', data=b'test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_06_put_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('PUT', 'http://example.com', data=b'test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_07_patch_with_data_content_length():
    """O02: The existing behavior for POST, PUT, PATCH, and other methods that typically have request bodies must be preserved"""
    req = requests.Request('PATCH', 'http://example.com', data=b'test')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_08_delete_no_body_content_length():
    """PRESERVE: DELETE without body should not have Content-Length (unchanged behavior)"""
    req = requests.Request('DELETE', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers}


def probe_09_options_no_body_content_length():
    """PRESERVE: OPTIONS without body should not have Content-Length (unchanged behavior)"""
    req = requests.Request('OPTIONS', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers}


def probe_10_get_with_empty_string_data():
    """O04: When a GET request has empty string data, the 'Content-Length' header should be set to '0'"""
    req = requests.Request('GET', 'http://example.com', data='')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_11_get_with_none_data():
    """O03: When a GET request has None data, the 'Content-Length' header should not be present"""
    req = requests.Request('GET', 'http://example.com', data=None)
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_12_get_with_dict_data():
    """O04: When a GET request has dict data, the 'Content-Length' header should be set correctly"""
    req = requests.Request('GET', 'http://example.com', data={'key': 'value'})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_13_head_with_none_data():
    """O03: When a HEAD request has None data, the 'Content-Length' header should not be present"""
    req = requests.Request('HEAD', 'http://example.com', data=None)
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_14_get_with_files():
    """O04: When a GET request has files, the 'Content-Length' header should be set correctly"""
    req = requests.Request('GET', 'http://example.com', files={'file': ('test.txt', b'test content')})
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_15_session_get_no_body():
    """O05: The `requests.get` function should continue to work as before for all valid use cases"""
    session = Session()
    req = session.prepare_request(requests.Request('GET', 'http://example.com'))
    return {'content_length_in_headers': 'Content-Length' in req.headers}


def probe_16_requests_get_no_body():
    """O05: The `requests.get` function should continue to work as before for all valid use cases"""
    # We can't actually call requests.get() without network, so we simulate the preparation path
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers}


def probe_17_get_with_bytes_data():
    """O04: When a GET request has bytes data, the 'Content-Length' header should be set correctly"""
    req = requests.Request('GET', 'http://example.com', data=b'hello world')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_18_head_with_bytes_data():
    """O04: When a HEAD request has bytes data, the 'Content-Length' header should be set correctly"""
    req = requests.Request('HEAD', 'http://example.com', data=b'hello world')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_19_get_with_empty_bytes_data():
    """O03: When a GET request has empty bytes data, the 'Content-Length' header should be set to '0'"""
    req = requests.Request('GET', 'http://example.com', data=b'')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


def probe_20_head_with_empty_bytes_data():
    """O03: When a HEAD request has empty bytes data, the 'Content-Length' header should be set to '0'"""
    req = requests.Request('HEAD', 'http://example.com', data=b'')
    prep = req.prepare()
    return {'content_length_in_headers': 'Content-Length' in prep.headers, 'content_length_value': prep.headers.get('Content-Length')}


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
