def probe_01_get_no_body_content_length():
    """O03: GET request with no body should not have Content-Length header.
    O03 [C vs D vs unchanged]: C and D remove the initial '0' assignment, but only C fixes the str() conversion in stream handling.
    """
    import requests
    req = requests.Request('GET', 'http://example.com')
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_02_head_no_body_content_length():
    """O03: HEAD request with no body should not have Content-Length header.
    O03 [C vs D vs unchanged]: Same as probe_01 but for HEAD method.
    """
    import requests
    req = requests.Request('HEAD', 'http://example.com')
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_03_get_with_data_content_length():
    """O04: GET request with data/body should have Content-Length header set correctly.
    O04 [C vs D vs unchanged]: C fixes str() conversion for length, D doesn't; unchanged has wrong str() in stream path.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', data='hello')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_04_head_with_data_content_length():
    """O04: HEAD request with data/body should have Content-Length header set correctly.
    O04 [C vs D vs unchanged]: Same as probe_03 but for HEAD method.
    """
    import requests
    req = requests.Request('HEAD', 'http://example.com', data='hello')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_05_post_no_body_content_length():
    """O02: POST request with no body should have Content-Length header (existing behavior preserved).
    PRESERVE [C vs D vs unchanged]: All should set Content-Length: 0 for empty POST.
    """
    import requests
    req = requests.Request('POST', 'http://example.com')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_06_put_no_body_content_length():
    """O02: PUT request with no body should have Content-Length header (existing behavior preserved).
    PRESERVE [C vs D vs unchanged]: All should set Content-Length: 0 for empty PUT.
    """
    import requests
    req = requests.Request('PUT', 'http://example.com')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_07_patch_no_body_content_length():
    """O02: PATCH request with no body should have Content-Length header (existing behavior preserved).
    PRESERVE [C vs D vs unchanged]: All should set Content-Length: 0 for empty PATCH.
    """
    import requests
    req = requests.Request('PATCH', 'http://example.com')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_08_get_with_files_content_length():
    """O04: GET request with files should have Content-Length header set correctly.
    O04 [C vs D vs unchanged]: C fixes str() conversion in stream handling, D doesn't; unchanged has bug.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', files={'file': ('test.txt', b'content')})
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_09_get_empty_string_data_content_length():
    """O04: GET request with empty string data should have Content-Length: 0.
    O04 [C vs D vs unchanged]: C fixes str() conversion, D doesn't; unchanged has bug in stream path.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', data='')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_10_get_none_data_content_length():
    """O03: GET request with data=None should not have Content-Length header.
    O03 [C vs D vs unchanged]: C and D both remove initial '0' assignment, but unchanged sets it unconditionally.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', data=None)
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_11_get_bytes_data_content_length():
    """O04: GET request with bytes data should have correct Content-Length.
    O04 [C vs D vs unchanged]: C fixes str() conversion in stream handling, D doesn't; unchanged has bug.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', data=b'test')
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_12_get_dict_data_content_length():
    """O04: GET request with dict data should have correct Content-Length (form-encoded).
    O04 [C vs D vs unchanged]: C fixes str() conversion in stream handling, D doesn't; unchanged has bug.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', data={'key': 'value'})
    prep = req.prepare()
    return prep.headers.get('Content-Length')

def probe_13_get_streaming_body_content_length():
    """O04: GET request with streaming body should have Content-Length if length is known, else Transfer-Encoding.
    O04 [C vs D vs unchanged]: C fixes str() conversion of length, D doesn't; unchanged has bug in stream path.
    """
    import requests
    class MockStream:
        def __iter__(self):
            return iter([b'hello'])
        def __len__(self):
            return 5
    req = requests.Request('GET', 'http://example.com', data=MockStream())
    prep = req.prepare()
    return {
        'content_length': prep.headers.get('Content-Length'),
        'transfer_encoding': prep.headers.get('Transfer-Encoding')
    }

def probe_14_api_get_function_works():
    """O05: requests.get function should work as before for valid use cases.
    PRESERVE [C vs D vs unchanged]: All patches should preserve basic GET functionality.
    """
    import requests
    # Use a mock session to avoid network calls - just check preparation works
    from requests.models import Request
    req = Request('GET', 'http://example.com')
    prep = req.prepare()
    return prep.method == 'GET' and prep.url == 'http://example.com'

def probe_15_api_post_function_works():
    """O05: requests.post function should work as before for valid use cases.
    PRESERVE [C vs D vs unchanged]: All patches should preserve basic POST functionality.
    """
    import requests
    from requests.models import Request
    req = Request('POST', 'http://example.com')
    prep = req.prepare()
    return prep.method == 'POST' and prep.url == 'http://example.com'

def probe_16_get_with_params_content_length():
    """O03: GET request with params only (no body) should not have Content-Length header.
    O03 [C vs D vs unchanged]: C and D both remove initial '0' assignment, unchanged sets it.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', params={'q': 'test'})
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_17_head_with_params_content_length():
    """O03: HEAD request with params only (no body) should not have Content-Length header.
    O03 [C vs D vs unchanged]: C and D both remove initial '0' assignment, unchanged sets it.
    """
    import requests
    req = requests.Request('HEAD', 'http://example.com', params={'q': 'test'})
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_18_get_with_headers_only_content_length():
    """O03: GET request with headers only (no body) should not have Content-Length header.
    O03 [C vs D vs unchanged]: C and D both remove initial '0' assignment, unchanged sets it.
    """
    import requests
    req = requests.Request('GET', 'http://example.com', headers={'User-Agent': 'test'})
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_19_options_no_body_content_length():
    """O03: OPTIONS request with no body should not have Content-Length header (not specified but consistent with GET/HEAD).
    O03 [C vs D vs unchanged]: C and D both remove initial '0' assignment, unchanged sets it.
    """
    import requests
    req = requests.Request('OPTIONS', 'http://example.com')
    prep = req.prepare()
    return 'Content-Length' in prep.headers

def probe_20_delete_no_body_content_length():
    """O02: DELETE request with no body should have Content-Length header (existing behavior preserved, like POST/PUT).
    PRESERVE [C vs D vs unchanged]: All should set Content-Length: 0 for empty DELETE.
    """
    import requests
    req = requests.Request('DELETE', 'http://example.com')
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
