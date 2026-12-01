import urllib.parse
from requests.utils import get_auth_from_url
from requests.adapters import HTTPAdapter
from requests.auth import _basic_auth_str
from requests.sessions import Session
from requests.models import PreparedRequest


def probe_01_get_auth_from_url_basic():
    """O01: Extract username and password from basic proxy URL with auth"""
    return get_auth_from_url('http://user:pass@proxy.example.com:8080')


def probe_02_get_auth_from_url_no_auth():
    """O01: Extract username and password from proxy URL without auth"""
    return get_auth_from_url('http://proxy.example.com:8080')


def probe_03_get_auth_from_url_https():
    """O01: Extract username and password from https proxy URL with auth"""
    return get_auth_from_url('https://user:pass@proxy.example.com:8080')


def probe_04_get_auth_from_url_encoded():
    """O01: Extract username and password from proxy URL with URL-encoded credentials"""
    # Python 3.8.12 changed urllib.parse behavior for special chars in auth
    return get_auth_from_url('http://user%40domain:pass%21@proxy.example.com:8080')


def probe_05_get_auth_from_url_empty_password():
    """O01: Extract username and password from proxy URL with empty password"""
    return get_auth_from_url('http://user:@proxy.example.com:8080')


def probe_06_get_auth_from_url_empty_username():
    """O01: Extract username and password from proxy URL with empty username"""
    return get_auth_from_url('http://:pass@proxy.example.com:8080')


def probe_07_get_auth_from_url_no_scheme():
    """O01: Extract username and password from proxy URL without scheme"""
    return get_auth_from_url('user:pass@proxy.example.com:8080')


def probe_08_proxy_headers_basic():
    """O02: proxy_headers returns Proxy-Authorization header for authenticated proxy"""
    adapter = HTTPAdapter()
    headers = adapter.proxy_headers('http://user:pass@proxy.example.com:8080')
    return headers.get('Proxy-Authorization')


def probe_09_proxy_headers_no_auth():
    """O02: proxy_headers returns empty dict for unauthenticated proxy"""
    adapter = HTTPAdapter()
    headers = adapter.proxy_headers('http://proxy.example.com:8080')
    return headers


def probe_10_proxy_headers_https():
    """O02: proxy_headers returns Proxy-Authorization header for https proxy with auth"""
    adapter = HTTPAdapter()
    headers = adapter.proxy_headers('https://user:pass@proxy.example.com:8080')
    return headers.get('Proxy-Authorization')


def probe_11_basic_auth_str():
    """O03: _basic_auth_str produces correct Basic auth string"""
    return _basic_auth_str('user', 'pass')


def probe_12_basic_auth_str_empty():
    """O03: _basic_auth_str handles empty username/password"""
    return _basic_auth_str('', '')


def probe_13_basic_auth_str_none():
    """O03: _basic_auth_str handles None username/password"""
    return _basic_auth_str(None, None)


def probe_14_session_rebuild_proxies_auth():
    """O04: Session.rebuild_proxies extracts auth from proxy URL and sets Proxy-Authorization"""
    session = Session()
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com')
    req.headers = {}
    proxies = {'http': 'http://user:pass@proxy.example.com:8080'}
    new_proxies = session.rebuild_proxies(req, proxies)
    return {
        'proxies': new_proxies,
        'headers': req.headers.copy()
    }


def probe_15_session_rebuild_proxies_no_auth():
    """O04: Session.rebuild_proxies handles proxy without auth"""
    session = Session()
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com')
    req.headers = {}
    proxies = {'http': 'http://proxy.example.com:8080'}
    new_proxies = session.rebuild_proxies(req, proxies)
    return {
        'proxies': new_proxies,
        'headers': req.headers.copy()
    }


def probe_16_get_auth_from_url_ipv6():
    """O01: Extract username and password from IPv6 proxy URL with auth"""
    return get_auth_from_url('http://user:pass@[2001:db8::1]:8080')


def probe_17_get_auth_from_url_portless():
    """O01: Extract username and password from proxy URL without port"""
    return get_auth_from_url('http://user:pass@proxy.example.com')


def probe_18_get_auth_from_url_special_chars():
    """O01: Extract username and password from proxy URL with special characters in credentials"""
    # Tests handling of characters that may be treated differently in Python 3.8.12's urllib.parse
    return get_auth_from_url('http://u:s:p@proxy.example.com:8080')


def probe_19_proxy_headers_edge_cases():
    """O02: proxy_headers handles edge cases like malformed URLs"""
    adapter = HTTPAdapter()
    # Malformed URL should not crash, should return empty headers
    try:
        headers = adapter.proxy_headers('http://user:pass@')
        return headers
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_20_preserve_get_auth_from_url_none_input():
    """PRESERVE: get_auth_from_url handles None input gracefully"""
    try:
        result = get_auth_from_url(None)
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
