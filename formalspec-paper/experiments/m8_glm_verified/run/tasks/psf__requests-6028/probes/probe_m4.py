"""
Behaviour probes for the proxy authentication bug fix.
Each probe observes; it never asserts.
"""


def probe_01_get_auth_basic():
    """O01: get_auth_from_url returns (username, password) from URL with auth credentials."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://user:pass@example.com:8080/')


def probe_02_get_auth_https():
    """O01: get_auth_from_url returns (username, password) from HTTPS URL with auth credentials."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('https://admin:secret@proxy.example.org:443/')


def probe_03_get_auth_url_encoded():
    """O01: get_auth_from_url with URL-encoded special characters in credentials."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://user%40name:p%40ss@example.com/')


def probe_04_get_auth_with_path():
    """O01: get_auth_from_url with URL containing auth, path, and query string."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://user:pass@example.com/some/path?query=1')


def probe_05_get_auth_no_auth():
    """O02: get_auth_from_url returns ('', '') when URL has no authentication component."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://example.com:8080/')


def probe_06_get_auth_no_auth_simple():
    """O02: get_auth_from_url returns ('', '') for simple URL with no auth and no port."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://example.com/path')


def probe_07_proxy_headers_with_auth():
    """O03: proxy_headers includes Proxy-Authorization header when proxy URL has credentials."""
    from requests.adapters import HTTPAdapter
    adapter = HTTPAdapter()
    result = adapter.proxy_headers('http://user:pass@proxy.example.com:8080/')
    return ('Proxy-Authorization' in result, result.get('Proxy-Authorization'))


def probe_08_proxy_headers_auth_value():
    """O03: proxy_headers Proxy-Authorization value matches expected Basic auth encoding."""
    from requests.adapters import HTTPAdapter
    from requests.auth import _basic_auth_str
    adapter = HTTPAdapter()
    result = adapter.proxy_headers('http://user:pass@proxy.example.com:8080/')
    expected = _basic_auth_str('user', 'pass')
    return result.get('Proxy-Authorization') == expected


def probe_09_proxy_headers_https_auth():
    """O03: proxy_headers includes Proxy-Authorization for HTTPS proxy URL with credentials."""
    from requests.adapters import HTTPAdapter
    adapter = HTTPAdapter()
    result = adapter.proxy_headers('https://admin:secret@proxy.example.org:443/')
    return ('Proxy-Authorization' in result, result.get('Proxy-Authorization'))


def probe_10_proxy_headers_no_auth():
    """O06: proxy_headers returns empty dict when proxy URL has no credentials."""
    from requests.adapters import HTTPAdapter
    adapter = HTTPAdapter()
    return adapter.proxy_headers('http://proxy.example.com:8080/')


def probe_11_rebuild_proxies_with_auth():
    """O04: rebuild_proxies sets Proxy-Authorization header when proxy URL has credentials."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com/')
    proxies = {'http': 'http://user:pass@proxy.example.com:8080/'}
    session.rebuild_proxies(req, proxies)
    return ('Proxy-Authorization' in req.headers, req.headers.get('Proxy-Authorization'))


def probe_12_rebuild_proxies_auth_value():
    """O04: rebuild_proxies Proxy-Authorization value matches expected Basic auth encoding."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    from requests.auth import _basic_auth_str
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com/')
    proxies = {'http': 'http://user:pass@proxy.example.com:8080/'}
    session.rebuild_proxies(req, proxies)
    expected = _basic_auth_str('user', 'pass')
    return req.headers.get('Proxy-Authorization') == expected


def probe_13_rebuild_proxies_https_auth():
    """O04: rebuild_proxies sets Proxy-Authorization for HTTPS proxy URL with credentials."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='https://example.com/')
    proxies = {'https': 'https://admin:secret@proxy.example.org:443/'}
    session.rebuild_proxies(req, proxies)
    return ('Proxy-Authorization' in req.headers, req.headers.get('Proxy-Authorization'))


def probe_14_rebuild_proxies_no_auth():
    """O05: rebuild_proxies deletes Proxy-Authorization header when no proxy auth credentials are present."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com/')
    req.headers['Proxy-Authorization'] = 'Basic dXNlcjpwYXNz'
    proxies = {'http': 'http://proxy.example.com:8080/'}
    session.rebuild_proxies(req, proxies)
    return ('Proxy-Authorization' in req.headers,)


def probe_15_rebuild_proxies_no_matching_scheme():
    """PRESERVE: rebuild_proxies when request scheme not in proxies dict does not set Proxy-Authorization."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com/')
    proxies = {'https': 'https://proxy.example.com:443/'}
    session.rebuild_proxies(req, proxies)
    return ('Proxy-Authorization' in req.headers,)


def probe_16_rebuild_proxies_replaces_auth():
    """PRESERVE: rebuild_proxies replaces existing Proxy-Authorization with new proxy credentials."""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    from requests.auth import _basic_auth_str
    session = Session()
    session.trust_env = False
    req = PreparedRequest()
    req.prepare(method='GET', url='http://example.com/')
    req.headers['Proxy-Authorization'] = _basic_auth_str('old', 'value')
    proxies = {'http': 'http://newuser:newpass@proxy.example.com:8080/'}
    session.rebuild_proxies(req, proxies)
    return req.headers.get('Proxy-Authorization')


def probe_17_get_auth_no_trailing_slash():
    """PRESERVE: get_auth_from_url with URL containing auth and no trailing slash or path."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://user:pass@example.com')


def probe_18_get_auth_username_only():
    """PRESERVE: get_auth_from_url with URL containing only username and no password separator."""
    from requests.utils import get_auth_from_url
    return get_auth_from_url('http://user@example.com/')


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
