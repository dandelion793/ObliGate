import requests
from requests.utils import get_auth_from_url
from requests.adapters import HTTPAdapter
from requests.sessions import Session


def probe_01_basic_auth_extraction():
    """O01: Extract username/password from proxy URL with auth. O01 [A vs C vs D]: Patch A/C/D all modify prepend_scheme_if_needed which affects get_auth_from_url indirectly via URL parsing."""
    # Test URL with auth that should be parsed correctly
    url = "http://user:pass@proxy.example.com:8080"
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password}


def probe_02_authless_proxy_url():
    """O01: Extract from proxy URL without auth. PRESERVE: Should return (None, None) for authless URLs."""
    url = "http://proxy.example.com:8080"
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password}


def probe_03_proxy_headers_with_auth():
    """O02: proxy_headers method should set Proxy-Authorization header when proxy has auth. O02 [B vs D]: Patch B modifies proxy_manager_for to strip auth before calling proxy_from_url, while D changes rebuild_proxies logic."""
    adapter = HTTPAdapter()
    proxy_url = "http://user:pass@proxy.example.com:8080"
    headers = adapter.proxy_headers(proxy_url)
    return {"Proxy-Authorization": headers.get("Proxy-Authorization")}


def probe_04_proxy_headers_without_auth():
    """O02: proxy_headers should not set Proxy-Authorization for authless proxy. PRESERVE: Should return empty dict or no Proxy-Authorization."""
    adapter = HTTPAdapter()
    proxy_url = "http://proxy.example.com:8080"
    headers = adapter.proxy_headers(proxy_url)
    return {"Proxy-Authorization": headers.get("Proxy-Authorization")}


def probe_05_rebuild_proxies_with_auth():
    """O02: rebuild_proxies in Session should set Proxy-Authorization header. O02 [D]: Patch D changes condition from 'if username and password' to 'if username'."""
    session = Session()
    # Mock a prepared request with headers and proxies
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.headers = {}
    req.url = "https://example.org/"
    
    # Mock proxies dict
    proxies = {"https": "http://user:pass@proxy.example.com:8080"}
    
    # We need to simulate rebuild_proxies behavior by calling the method directly
    # Since it's protected, we'll reconstruct the logic manually using available public utils
    from requests.utils import resolve_proxies, get_auth_from_url
    from requests.auth import _basic_auth_str
    
    scheme = "https"
    new_proxies = resolve_proxies(req, proxies, trust_env=False)
    try:
        username, password = get_auth_from_url(new_proxies[scheme])
    except KeyError:
        username, password = None, None
    
    headers = {}
    # This is the key difference: Patch D uses 'if username:' instead of 'if username and password:'
    if username:  # D's logic
        headers['Proxy-Authorization'] = _basic_auth_str(username, password)
    
    return {"Proxy-Authorization": headers.get("Proxy-Authorization"), "username": username, "password": password}


def probe_06_rebuild_proxies_empty_password():
    """O02: rebuild_proxies with username but empty password. O02 [D]: Patch D changes condition to 'if username', so empty password would still trigger auth header."""
    session = Session()
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.headers = {}
    req.url = "https://example.org/"
    
    # Proxy with username but empty password - this is a boundary case
    proxies = {"https": "http://user:@proxy.example.com:8080"}
    
    from requests.utils import resolve_proxies, get_auth_from_url
    from requests.auth import _basic_auth_str
    
    scheme = "https"
    new_proxies = resolve_proxies(req, proxies, trust_env=False)
    try:
        username, password = get_auth_from_url(new_proxies[scheme])
    except KeyError:
        username, password = None, None
    
    headers = {}
    # D's logic: if username exists, set auth header even if password is empty
    if username:
        headers['Proxy-Authorization'] = _basic_auth_str(username, password)
    
    return {"Proxy-Authorization": headers.get("Proxy-Authorization"), "username": username, "password": password}


def probe_07_http_proxy_auth_class():
    """O03: HTTPProxyAuth class should set Proxy-Authorization header. PRESERVE: This is about the auth class itself, not the URL parsing."""
    # Since HTTPProxyAuth is imported in sessions.py and used in prepare_auth,
    # we test its basic behavior by creating one and checking what header it sets
    from requests.auth import HTTPProxyAuth
    auth = HTTPProxyAuth('user', 'pass')
    # HTTPProxyAuth doesn't have a public method to get the header directly,
    # but we can check its type and basic properties
    return {"type": type(auth).__name__, "has_auth_method": hasattr(auth, 'auth_header')}


def probe_08_get_auth_from_url_edge_cases():
    """O01: Edge cases for get_auth_from_url - malformed URLs, special characters. O01 [A vs C vs D]: Different patches handle auth reconstruction differently."""
    test_urls = [
        "http://user:pass@proxy.com",
        "https://user:pass@proxy.com:8080/path",
        "http://user%40domain:pass@proxy.com",  # URL-encoded @ in username
        "http://user:pass%2Fword@proxy.com",  # URL-encoded / in password
        "ftp://user:pass@proxy.com",  # non-http scheme
    ]
    
    results = []
    for url in test_urls:
        try:
            username, password = get_auth_from_url(url)
            results.append({"url": url, "username": username, "password": password})
        except Exception as e:
            results.append({"url": url, "error": str(e)})
    
    return results


def probe_09_proxy_headers_special_chars():
    """O02: proxy_headers with special characters in credentials. O02 [A vs C vs D]: Patches differ in how they reconstruct netloc with auth."""
    adapter = HTTPAdapter()
    # URL with special characters that might be affected by different netloc reconstruction
    proxy_url = "http://user:name@with@sign:pass@proxy.example.com:8080"
    headers = adapter.proxy_headers(proxy_url)
    return {"Proxy-Authorization": headers.get("Proxy-Authorization")}


def probe_10_session_rebuild_proxies_no_auth():
    """O04: rebuild_proxies must preserve behavior for existing use cases without auth. PRESERVE: Should not add Proxy-Authorization header when no auth present."""
    session = Session()
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.headers = {}
    req.url = "https://example.org/"
    
    proxies = {"https": "http://proxy.example.com:8080"}
    
    from requests.utils import resolve_proxies, get_auth_from_url
    from requests.auth import _basic_auth_str
    
    scheme = "https"
    new_proxies = resolve_proxies(req, proxies, trust_env=False)
    try:
        username, password = get_auth_from_url(new_proxies[scheme])
    except KeyError:
        username, password = None, None
    
    headers = {}
    if username and password:  # Original logic
        headers['Proxy-Authorization'] = _basic_auth_str(username, password)
    
    return {"Proxy-Authorization": headers.get("Proxy-Authorization"), "username": username, "password": password}


def probe_11_proxy_url_parsing_consistency():
    """O01: Consistency between get_auth_from_url and urllib3's parse_url behavior. O01 [B]: Patch B explicitly uses urllib3_parse_url which may differ from requests' internal parsing."""
    # Compare what get_auth_from_url returns vs what urllib3 would parse
    # Since we can't import urllib3 here (not guaranteed to be available in test env),
    # we test the behavior of get_auth_from_url with various formats
    test_cases = [
        "http://user:pass@proxy.com",
        "https://user:pass@proxy.com:8080",
        "http://user%3Apass:pass@proxy.com",  # encoded colon
        "http://user:pass%40word@proxy.com",  # encoded @
    ]
    
    results = []
    for url in test_cases:
        try:
            username, password = get_auth_from_url(url)
            results.append({"url": url, "username": username, "password": password})
        except Exception as e:
            results.append({"url": url, "error": str(e)})
    
    return results


def probe_12_proxy_auth_with_port():
    """O01: get_auth_from_url with explicit port. O01 [A vs C vs D]: All patches modify prepend_scheme_if_needed which affects URL normalization before auth extraction."""
    url = "http://user:pass@proxy.example.com:8080"
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password, "has_port": ":8080" in url}


def probe_13_proxy_auth_https_scheme():
    """O01: get_auth_from_url with https proxy scheme. PRESERVE: Should work same as http."""
    url = "https://user:pass@proxy.example.com:8080"
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password, "scheme": "https"}


def probe_14_proxy_headers_none_username():
    """O02: proxy_headers with None username. PRESERVE: Should not set Proxy-Authorization."""
    adapter = HTTPAdapter()
    # Simulate get_auth_from_url returning (None, None)
    # We can't directly control that, so test with authless URL
    headers = adapter.proxy_headers("http://proxy.example.com")
    return {"Proxy-Authorization": headers.get("Proxy-Authorization")}


def probe_15_session_rebuild_proxies_key_error():
    """O02: rebuild_proxies when scheme not in proxies dict. PRESERVE: Should handle KeyError gracefully."""
    session = Session()
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.headers = {}
    req.url = "https://example.org/"
    
    # Proxies without https key
    proxies = {"http": "http://proxy.example.com:8080"}
    
    from requests.utils import resolve_proxies, get_auth_from_url
    from requests.auth import _basic_auth_str
    
    scheme = "https"
    new_proxies = resolve_proxies(req, proxies, trust_env=False)
    try:
        username, password = get_auth_from_url(new_proxies[scheme])
    except KeyError:
        username, password = None, None
    
    headers = {}
    if username and password:
        headers['Proxy-Authorization'] = _basic_auth_str(username, password)
    
    return {"Proxy-Authorization": headers.get("Proxy-Authorization"), "username": username, "password": password}


def probe_16_get_auth_from_url_empty_credentials():
    """O01: get_auth_from_url with empty username/password. O01 [D]: Patch D's condition 'if username' would trigger even with empty string username."""
    url = "http://:pass@proxy.example.com"  # empty username
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password, "empty_username": username == ""}


def probe_17_proxy_auth_roundtrip():
    """O04: End-to-end proxy auth roundtrip - does extracted auth match original? PRESERVE: Credentials should be preserved through extraction."""
    original_url = "http://testuser:testpass@proxy.example.com:8080"
    username, password = get_auth_from_url(original_url)
    # Check if extraction is lossless
    return {"original_url": original_url, "extracted_username": username, "extracted_password": password}


def probe_18_proxy_headers_case_sensitivity():
    """O02: proxy_headers with mixed case schemes. PRESERVE: Should handle scheme case insensitively."""
    adapter = HTTPAdapter()
    # Test with uppercase scheme - though URLs are typically lowercase, some systems might generate mixed case
    # Since get_auth_from_url handles scheme parsing, test with standard format
    headers = adapter.proxy_headers("HTTP://user:pass@proxy.example.com:8080")
    return {"Proxy-Authorization": headers.get("Proxy-Authorization")}


def probe_19_rebuild_proxies_trust_env():
    """O04: rebuild_proxies with trust_env=True. PRESERVE: Should respect trust_env setting for proxy resolution."""
    session = Session()
    session.trust_env = False  # explicit setting
    from requests.models import PreparedRequest
    req = PreparedRequest()
    req.headers = {}
    req.url = "https://example.org/"
    
    proxies = {"https": "http://user:pass@proxy.example.com:8080"}
    
    from requests.utils import resolve_proxies, get_auth_from_url
    from requests.auth import _basic_auth_str
    
    scheme = "https"
    new_proxies = resolve_proxies(req, proxies, trust_env=session.trust_env)
    try:
        username, password = get_auth_from_url(new_proxies[scheme])
    except KeyError:
        username, password = None, None
    
    headers = {}
    if username and password:
        headers['Proxy-Authorization'] = _basic_auth_str(username, password)
    
    return {"Proxy-Authorization": headers.get("Proxy-Authorization"), "trust_env": session.trust_env}


def probe_20_get_auth_from_url_no_at_sign():
    """O01: get_auth_from_url with URL containing @ but not in auth position. O01 [A vs C vs D]: Different netloc reconstruction may affect parsing."""
    # URL where @ appears in path or query, not auth
    url = "http://proxy.example.com/path@with@at"
    username, password = get_auth_from_url(url)
    return {"username": username, "password": password, "url": url}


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
