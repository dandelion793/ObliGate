import tempfile
import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_proxy_auth_extraction():
    """O01: get_auth_from_url should extract username and password from proxy URLs correctly for all Python versions"""
    # Import inside function as required
    from requests.utils import get_auth_from_url
    
    # Test the exact format mentioned in O01: http://user:pass@proxyhost:port
    proxy_url = "http://user:pass@proxyhost:port"
    username, password = get_auth_from_url(proxy_url)
    return (username, password)


def probe_02_proxy_headers_with_auth():
    """O02: proxy_headers method should set Proxy-Authorization header using extracted credentials"""
    # Import inside function as required
    from requests.adapters import HTTPAdapter
    
    # Create adapter instance and call proxy_headers with auth URL
    adapter = HTTPAdapter()
    proxy_url = "http://user:pass@proxyhost:port"
    headers = adapter.proxy_headers(proxy_url)
    return headers.get('Proxy-Authorization')


def probe_03_http_proxy_auth_header():
    """O03: HTTPProxyAuth class should continue to set Proxy-Authorization header with Basic auth"""
    # Import inside function as required
    from requests.auth import HTTPProxyAuth
    
    auth = HTTPProxyAuth('user', 'pass')
    # HTTPProxyAuth doesn't directly expose header setting - we test its prepare method
    # which is called by requests internally, but we can test the auth string generation
    from requests.auth import _basic_auth_str
    expected = _basic_auth_str('user', 'pass')
    return expected


def probe_04_rebuild_proxies_with_auth():
    """O04: rebuild_proxies should preserve proxy authentication for existing use cases"""
    # Import inside function as required
    from requests.sessions import Session
    from requests.utils import get_auth_from_url
    
    # Test the rebuild_proxies logic path that extracts auth from proxy URL
    # This is the key logic in sessions.py rebuild_proxies method
    session = Session()
    # Mock a prepared request with headers and proxies
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.prepare(method='GET', url='https://example.org/')
    req.headers = {}
    
    # Simulate the proxy extraction logic from rebuild_proxies
    proxies = {'https': 'http://user:pass@proxyhost:port'}
    scheme = 'https'
    try:
        username, password = get_auth_from_url(proxies[scheme])
    except KeyError:
        username, password = None, None
    
    return (username, password)


def probe_05_python3812_specific_auth():
    """O05: Fix must ensure proxy authentication works correctly with Python 3.8.12 specifically"""
    # Import inside function as required
    from requests.utils import get_auth_from_url
    
    # Test the exact scenario from the change request: proxy URL with auth
    # The issue is specific to Python 3.8.12 parsing behavior
    proxy_url = "http://testuser:testpass@proxy.example.com:8080"
    username, password = get_auth_from_url(proxy_url)
    return (username, password)


def probe_06_session_rebuild_proxies_auth_flow():
    """PRESERVE: rebuild_proxies should work with proxy URLs containing authentication information"""
    # Import inside function as required
    from requests.sessions import Session
    
    # Test the full flow that would be used in the change request scenario
    # This exercises the same code path as the user's requests.get() call
    session = Session()
    # We need to test the internal rebuild_proxies method which is called during request processing
    # Since we can't easily trigger the full flow without network, we test the auth extraction part
    from requests.utils import get_auth_from_url
    proxy_url = "http://user:password@localhost:8080"
    username, password = get_auth_from_url(proxy_url)
    return {'username': username, 'password': password}


def probe_07_proxy_auth_in_http_adapter():
    """PRESERVE: proxy_headers method should work for HTTP adapter with auth URLs"""
    # Import inside function as required
    from requests.adapters import HTTPAdapter
    
    adapter = HTTPAdapter()
    # Test with various auth formats that should work
    proxy_url = "https://admin:secret@proxy.company.com:3128"
    headers = adapter.proxy_headers(proxy_url)
    return 'Proxy-Authorization' in headers


def probe_08_get_auth_from_url_edge_case():
    """O01: get_auth_from_url should handle edge cases mentioned in requirements"""
    # Import inside function as required
    from requests.utils import get_auth_from_url
    
    # Test the exact format from O01 specification
    proxy_url = "http://user:pass@proxyhost:port"
    username, password = get_auth_from_url(proxy_url)
    # Also test without port to ensure basic functionality
    proxy_url_no_port = "http://user:pass@proxyhost"
    username2, password2 = get_auth_from_url(proxy_url_no_port)
    return {
        'with_port': (username, password),
        'without_port': (username2, password2)
    }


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
