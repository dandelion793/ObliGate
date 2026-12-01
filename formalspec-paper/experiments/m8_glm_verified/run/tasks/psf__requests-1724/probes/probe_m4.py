"""
Behaviour probes for the Unicode method name fix in requests.
"""


def probe_01_unicode_method_type_name():
    """O01: prepare_method converts unicode method to native str type"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(u'POST')
    return type(p.method).__name__


def probe_02_unicode_method_is_builtin_str():
    """O01: prepare_method unicode method is builtin_str instance"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare_method(u'POST')
    return isinstance(p.method, builtin_str)


def probe_03_native_method_type_name():
    """O04: Native string method type after prepare_method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('POST')
    return type(p.method).__name__


def probe_04_native_method_is_builtin_str():
    """O04: Native string method is builtin_str instance"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare_method('POST')
    return isinstance(p.method, builtin_str)


def probe_05_lowercase_native_uppercased():
    """O02: Lowercase native method is uppercased by prepare_method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('post')
    return p.method


def probe_06_unicode_lowercase_uppercased():
    """O02: Lowercase unicode method is uppercased by prepare_method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(u'post')
    return p.method


def probe_07_none_method():
    """O01: None method remains None after prepare_method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(None)
    return p.method


def probe_08_empty_unicode_method():
    """O01: Empty unicode string method type and builtin_str check"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare_method(u'')
    return (p.method, type(p.method).__name__, isinstance(p.method, builtin_str))


def probe_09_unicode_method_with_files():
    """O03: Full prepare with unicode method and file uploads observes method type"""
    from requests.models import PreparedRequest
    from io import BytesIO
    p = PreparedRequest()
    p.prepare(
        method=u'POST',
        url='http://httpbin.org/post',
        files={'file': ('test.txt', BytesIO(b'content'))},
    )
    return (type(p.method).__name__, p.method, p.body is not None)


def probe_10_native_method_with_files():
    """O04: Full prepare with native method and file uploads observes method type"""
    from requests.models import PreparedRequest
    from io import BytesIO
    p = PreparedRequest()
    p.prepare(
        method='POST',
        url='http://httpbin.org/post',
        files={'file': ('test.txt', BytesIO(b'content'))},
    )
    return (type(p.method).__name__, p.method, p.body is not None)


def probe_11_unicode_method_httplib_compat():
    """O03: Unicode method native str check for httplib bytes-concatenation safety"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str, is_py2
    p = PreparedRequest()
    p.prepare_method(u'POST')
    is_native = isinstance(p.method, builtin_str)
    if is_py2:
        if is_native:
            return 'py2_native_str_safe'
        return 'py2_unicode_would_fail'
    return 'py3_safe'


def probe_12_request_prepare_unicode_method():
    """O03: Request.prepare() with unicode method produces native str method"""
    from requests.models import Request
    from requests.compat import builtin_str
    r = Request(method=u'POST', url='http://example.com')
    p = r.prepare()
    return (type(p.method).__name__, isinstance(p.method, builtin_str))


def probe_13_session_prepare_unicode_method():
    """O03: Session.prepare_request with unicode method produces native str method"""
    from requests.sessions import Session
    from requests.models import Request
    from requests.compat import builtin_str
    s = Session()
    r = Request(method=u'POST', url='http://example.com')
    p = s.prepare_request(r)
    return (type(p.method).__name__, isinstance(p.method, builtin_str))


def probe_14_unicode_method_with_data():
    """O03: Full prepare with unicode method and form data observes method type"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare(
        method=u'POST',
        url='http://httpbin.org/post',
        data={'key': 'value'},
    )
    return (type(p.method).__name__, isinstance(p.method, builtin_str), p.method)


def probe_15_preserve_prepare_url():
    """PRESERVE: prepare_url still produces correct URL"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_url('http://example.com/path', None)
    return p.url


def probe_16_preserve_prepare_headers():
    """PRESERVE: prepare_headers still produces correct headers dict"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_headers({'Content-Type': 'application/json'})
    return dict(p.headers)


def probe_17_preserve_request_creation():
    """PRESERVE: Request object creation with method and url still works"""
    from requests.models import Request
    r = Request(method='GET', url='http://example.com')
    return (r.method, r.url)


def probe_18_preserve_copy():
    """PRESERVE: PreparedRequest copy preserves method and url"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('GET')
    p.prepare_url('http://example.com/', None)
    c = p.copy()
    return (c.method, c.url)


def probe_19_mixed_case_unicode_uppercased():
    """O02: Mixed case unicode method is uppercased and native str"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare_method(u'PoSt')
    return (p.method, isinstance(p.method, builtin_str))


def probe_20_bytes_method_type():
    """O01: Bytes method type after prepare_method edge case"""
    from requests.models import PreparedRequest
    from requests.compat import builtin_str
    p = PreparedRequest()
    p.prepare_method(b'POST')
    return (type(p.method).__name__, isinstance(p.method, builtin_str))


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
