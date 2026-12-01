"""
Behaviour probes for the method = builtin_str(method) → to_native_string(method) change.
Each probe observes; it never asserts.
"""


def probe_01_prepare_method_bytes_get():
    """O04: PreparedRequest.prepare_method decodes bytes b'GET' before .upper()"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_02_prepare_method_lowercase_bytes():
    """O04: PreparedRequest.prepare_method decodes and uppercases b'get'"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'get')
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_03_prepare_method_mixed_case_bytes():
    """O04: PreparedRequest.prepare_method decodes and uppercases b'PuT'"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'PuT')
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_04_prepare_method_bytes_delete():
    """O04: PreparedRequest.prepare_method with b'DELETE' decodes and uppercases"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'DELETE')
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_05_builtin_str_on_bytes():
    """O01: builtin_str(b'GET') produces literal string "b'GET'" on Python 3"""
    from requests.compat import builtin_str
    return builtin_str(b'GET')


def probe_06_to_native_string_on_bytes():
    """O03: to_native_string(b'GET') decodes bytes to native string 'GET'"""
    from requests.utils import to_native_string
    result = to_native_string(b'GET')
    return (type(result).__name__, result)


def probe_07_to_native_string_on_str():
    """O03: to_native_string('GET') passes native string through unchanged"""
    from requests.utils import to_native_string
    result = to_native_string('GET')
    return (type(result).__name__, result)


def probe_08_request_prepare_bytes_method():
    """O02: Request with bytes method b'GET' prepares to correct native string"""
    from requests.models import Request
    req = Request(method=b'GET', url='http://example.com')
    p = req.prepare()
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_09_session_prepare_bytes_method():
    """O02: Session.prepare_request with bytes method Request produces native string method"""
    from requests.sessions import Session
    from requests.models import Request
    s = Session()
    req = Request(method=b'GET', url='http://example.com')
    p = s.prepare_request(req)
    m = p.method
    return (type(m).__name__, m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_10_session_request_bytes_via_adapter():
    """O02: Session.request with bytes method b'GET' sends correct method on PreparedRequest"""
    from requests.sessions import Session
    from requests.adapters import HTTPAdapter
    from requests.models import Response

    captured = {}

    class CapturingAdapter(HTTPAdapter):
        def send(self, request, stream=False, timeout=None,
                 verify=True, cert=None, proxies=None, **kwargs):
            captured['method'] = request.method
            captured['method_type'] = type(request.method).__name__
            resp = Response()
            resp.status_code = 200
            resp._content = b''
            resp.headers = {}
            resp.url = request.url
            resp.request = request
            resp.encoding = 'utf-8'
            resp.history = []
            return resp

    s = Session()
    s.mount('http://', CapturingAdapter())
    s.request(b'GET', 'http://example.com/', allow_redirects=False)

    m = captured.get('method')
    return (captured.get('method_type'), m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_11_prepare_method_str_get():
    """PRESERVE: PreparedRequest.prepare_method with native string 'GET' still works"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('GET')
    return (type(p.method).__name__, p.method)


def probe_12_prepare_method_lowercase_str():
    """PRESERVE: PreparedRequest.prepare_method with 'post' uppercases to 'POST'"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('post')
    return (type(p.method).__name__, p.method)


def probe_13_prepare_method_none():
    """PRESERVE: PreparedRequest.prepare_method with None preserves None"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(None)
    return p.method


def probe_14_session_prepare_str_method():
    """PRESERVE: Session.prepare_request with string method 'GET' works unchanged"""
    from requests.sessions import Session
    from requests.models import Request
    s = Session()
    req = Request(method='GET', url='http://example.com')
    p = s.prepare_request(req)
    return (type(p.method).__name__, p.method)


def probe_15_session_request_str_via_adapter():
    """PRESERVE: Session.request with string method 'GET' still works correctly"""
    from requests.sessions import Session
    from requests.adapters import HTTPAdapter
    from requests.models import Response

    captured = {}

    class CapturingAdapter(HTTPAdapter):
        def send(self, request, stream=False, timeout=None,
                 verify=True, cert=None, proxies=None, **kwargs):
            captured['method'] = request.method
            captured['method_type'] = type(request.method).__name__
            resp = Response()
            resp.status_code = 200
            resp._content = b''
            resp.headers = {}
            resp.url = request.url
            resp.request = request
            resp.encoding = 'utf-8'
            resp.history = []
            return resp

    s = Session()
    s.mount('http://', CapturingAdapter())
    s.request('GET', 'http://example.com/', allow_redirects=False)

    m = captured.get('method')
    return (captured.get('method_type'), m.decode('utf-8') if isinstance(m, bytes) else m)


def probe_16_builtin_str_vs_to_native_diff():
    """O01: builtin_str and to_native_string produce different results for bytes on Python 3"""
    from requests.compat import builtin_str
    from requests.utils import to_native_string
    b_result = builtin_str(b'GET')
    t_result = to_native_string(b'GET')
    return {'builtin_str_result': b_result,
            'to_native_string_result': t_result,
            'results_differ': b_result != t_result}


def probe_17_prepared_request_repr_bytes():
    """O04: PreparedRequest repr after prepare_method with bytes shows decoded method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    return repr(p)


def probe_18_to_native_string_lowercase_bytes():
    """O03: to_native_string(b'get') decodes bytes preserving case"""
    from requests.utils import to_native_string
    result = to_native_string(b'get')
    return (type(result).__name__, result)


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
