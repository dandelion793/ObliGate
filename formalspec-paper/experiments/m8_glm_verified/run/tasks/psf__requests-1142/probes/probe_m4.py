"""
Behaviour probes for the change request:
requests.get should NOT send Content-Length header when body is None.
"""


def probe_01_none_body_no_content_length():
    """O01: prepare_content_length should NOT set Content-Length when body is None"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.prepare_content_length(None)
    return 'Content-Length' in p.headers


def probe_02_empty_str_body_cl_zero():
    """O02: prepare_content_length should set Content-Length to '0' for empty string body"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.prepare_content_length('')
    return p.headers.get('Content-Length')


def probe_03_empty_bytes_body_cl_zero():
    """O02: prepare_content_length should set Content-Length to '0' for empty bytes body"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.prepare_content_length(b'')
    return p.headers.get('Content-Length')


def probe_04_file_like_body_cl():
    """O03: prepare_content_length should set Content-Length via tell() for file-like body"""
    from requests.models import PreparedRequest
    from io import BytesIO
    p = PreparedRequest()
    p.headers = {}
    body = BytesIO(b'hello world')
    p.prepare_content_length(body)
    return p.headers.get('Content-Length')


def probe_05_str_body_cl():
    """O04: prepare_content_length should set Content-Length via len() for string body"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.prepare_content_length('hello')
    return p.headers.get('Content-Length')


def probe_06_bytes_body_cl():
    """O04: prepare_content_length should set Content-Length via len() for bytes body"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.prepare_content_length(b'hello')
    return p.headers.get('Content-Length')


def probe_07_prepare_body_none_no_cl():
    """O05: prepare_body with data=None and no files should not set Content-Length"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers(None)
    p.prepare_body(None, None)
    return 'Content-Length' in p.headers


def probe_08_get_request_no_cl():
    """O05: GET request via Request.prepare() should not have Content-Length"""
    from requests import Request
    req = Request('GET', 'http://example.com')
    p = req.prepare()
    return 'Content-Length' in p.headers


def probe_09_auth_none_body_no_cl():
    """O06: prepare_auth with self.body=None should not add Content-Length"""
    from requests import Request
    req = Request('GET', 'http://example.com', auth=('user', 'pass'))
    p = req.prepare()
    return 'Content-Length' in p.headers


def probe_10_stream_known_length_cl():
    """O07: Stream with known length should set Content-Length"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers(None)
    p.prepare_body([1, 2, 3], None)
    return p.headers.get('Content-Length')


def probe_11_stream_unknown_length_chunked():
    """O07: Stream with unknown length should set Transfer-Encoding: chunked"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers(None)
    def gen():
        yield b'a'
        yield b'b'
    p.prepare_body(gen(), None)
    return p.headers.get('Transfer-Encoding')


def probe_12_post_form_data_cl():
    """PRESERVE: POST with form data should set Content-Length"""
    from requests import Request
    req = Request('POST', 'http://example.com', data={'key': 'value'})
    p = req.prepare()
    return p.headers.get('Content-Length')


def probe_13_post_with_files_cl():
    """PRESERVE: POST with files should set Content-Length"""
    from requests import Request
    from io import BytesIO
    req = Request('POST', 'http://example.com',
                  files={'file': ('test.txt', BytesIO(b'content'), 'text/plain')})
    p = req.prepare()
    return p.headers.get('Content-Length')


def probe_14_file_seek_preserved():
    """PRESERVE: File-like body seek position preserved after prepare_content_length"""
    from requests.models import PreparedRequest
    from io import BytesIO
    p = PreparedRequest()
    p.headers = {}
    body = BytesIO(b'hello world')
    p.prepare_content_length(body)
    return body.tell()


def probe_15_get_request_body_none():
    """O05: GET request body should be None"""
    from requests import Request
    req = Request('GET', 'http://example.com')
    p = req.prepare()
    return p.body


def probe_16_prepare_body_empty_dict_no_cl():
    """O01: prepare_body with empty dict data should not set Content-Length"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers(None)
    p.prepare_body({}, None)
    return 'Content-Length' in p.headers


def probe_17_post_string_data_cl():
    """PRESERVE: POST with string data should set Content-Length"""
    from requests import Request
    req = Request('POST', 'http://example.com', data='hello world')
    p = req.prepare()
    return p.headers.get('Content-Length')


def probe_18_stream_no_cl_when_unknown():
    """O07: Stream with unknown length should NOT set Content-Length"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers(None)
    def gen():
        yield b'a'
        yield b'b'
    p.prepare_body(gen(), None)
    return 'Content-Length' in p.headers


def probe_19_auth_with_body_cl():
    """PRESERVE: prepare_auth with non-None body should still set Content-Length"""
    from requests import Request
    req = Request('POST', 'http://example.com', data='hello', auth=('user', 'pass'))
    p = req.prepare()
    return p.headers.get('Content-Length')


def probe_20_cl_not_overwritten_by_none():
    """O01: prepare_content_length(None) should not overwrite existing Content-Length"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.headers = {}
    p.headers['Content-Length'] = '42'
    p.prepare_content_length(None)
    return p.headers.get('Content-Length')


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
