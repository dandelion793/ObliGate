import sys
from unittest.mock import patch, Mock

def probe_01_proxy_auth_header_presence():
    """PRESERVE: rebuild_proxies adds Proxy-Authorization header when proxy URL contains auth"""
    from requests.sessions import Session
    from requests.utils import get_auth_from_url
    from requests.auth import _basic_auth_str
    
    # Mock get_auth_from_url to return credentials
    with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        session = Session()
        # Simulate a prepared request with proxy URL containing auth
        class MockPreparedRequest:
            def __init__(self):
                self.headers = {}
                self.url = 'http://example.com'
        
        req = MockPreparedRequest()
        # Mock urlparse to return http scheme
        with patch('requests.sessions.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'http'
            mock_urlparse.return_value = mock_parsed
            # Mock resolve_proxies to return proxy dict
            with patch('requests.sessions.resolve_proxies') as mock_resolve:
                mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
                # Call rebuild_proxies
                proxies = session.rebuild_proxies(req, {})
                return {
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                    'header_value': req.headers.get('Proxy-Authorization'),
                    'expected_header': _basic_auth_str('user', 'pass')
                }

def probe_02_proxy_auth_header_absence_no_auth():
    """PRESERVE: rebuild_proxies does not add Proxy-Authorization header when proxy URL has no auth"""
    from requests.sessions import Session
    
    # Mock get_auth_from_url to return None, None
    with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = (None, None)
        session = Session()
        class MockPreparedRequest:
            def __init__(self):
                self.headers = {}
                self.url = 'http://example.com'
        
        req = MockPreparedRequest()
        with patch('requests.sessions.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'http'
            mock_urlparse.return_value = mock_parsed
            with patch('requests.sessions.resolve_proxies') as mock_resolve:
                mock_resolve.return_value = {'http': 'http://proxy.example.com:8080'}
                proxies = session.rebuild_proxies(req, {})
                return {
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                    'headers_after': dict(req.headers)
                }

def probe_03_proxy_auth_header_absence_https():
    """PRESERVE: rebuild_proxies does not add Proxy-Authorization for HTTPS requests (no proxy auth needed)"""
    from requests.sessions import Session
    
    with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        session = Session()
        class MockPreparedRequest:
            def __init__(self):
                self.headers = {}
                self.url = 'https://example.com'
        
        req = MockPreparedRequest()
        with patch('requests.sessions.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'https'
            mock_urlparse.return_value = mock_parsed
            with patch('requests.sessions.resolve_proxies') as mock_resolve:
                mock_resolve.return_value = {'https': 'https://proxy.example.com:8080'}
                proxies = session.rebuild_proxies(req, {})
                return {
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                    'scheme': 'https'
                }

def probe_04_rebuild_proxies_deletes_existing_proxy_auth():
    """PRESERVE: rebuild_proxies deletes existing Proxy-Authorization header before setting new one"""
    from requests.sessions import Session
    
    with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        session = Session()
        class MockPreparedRequest:
            def __init__(self):
                self.headers = {'Proxy-Authorization': 'old-auth'}
                self.url = 'http://example.com'
        
        req = MockPreparedRequest()
        with patch('requests.sessions.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'http'
            mock_urlparse.return_value = mock_parsed
            with patch('requests.sessions.resolve_proxies') as mock_resolve:
                mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
                proxies = session.rebuild_proxies(req, {})
                return {
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                    'old_header_gone': 'old-auth' != req.headers.get('Proxy-Authorization')
                }

def probe_05_proxy_manager_for_http_proxy_with_auth():
    """PRESERVE: proxy_manager_for creates manager with proxy_headers containing Proxy-Authorization for HTTP proxy"""
    from requests.adapters import HTTPAdapter
    from requests.utils import get_auth_from_url
    
    adapter = HTTPAdapter()
    with patch('requests.adapters.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        with patch('requests.adapters.proxy_from_url') as mock_proxy_from_url:
            mock_manager = Mock()
            mock_proxy_from_url.return_value = mock_manager
            manager = adapter.proxy_manager_for('http://user:pass@proxy.example.com:8080')
            # Check if proxy_headers was called and returned expected header
            return {
                'manager_created': manager is not None,
                'proxy_headers_called': hasattr(mock_proxy_from_url, 'call_args') and mock_proxy_from_url.call_args is not None
            }

def probe_06_proxy_headers_returns_auth_header():
    """PRESERVE: proxy_headers returns Proxy-Authorization header when proxy URL contains auth"""
    from requests.adapters import HTTPAdapter
    from requests.utils import get_auth_from_url
    
    adapter = HTTPAdapter()
    with patch('requests.adapters.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        headers = adapter.proxy_headers('http://user:pass@proxy.example.com:8080')
        return {
            'has_proxy_auth': 'Proxy-Authorization' in headers,
            'header_value': headers.get('Proxy-Authorization')
        }

def probe_07_proxy_headers_no_auth_header_empty_proxy():
    """PRESERVE: proxy_headers returns empty dict when proxy URL has no auth"""
    from requests.adapters import HTTPAdapter
    from requests.utils import get_auth_from_url
    
    adapter = HTTPAdapter()
    with patch('requests.adapters.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = (None, None)
        headers = adapter.proxy_headers('http://proxy.example.com:8080')
        return {
            'headers_empty': len(headers) == 0,
            'headers': headers
        }

def probe_08_rebuild_proxies_handles_keyerror_gracefully():
    """O03: rebuild_proxies handles KeyError from missing scheme in proxies dict without crashing"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            # Return proxies dict without 'http' key
            mock_resolve.return_value = {'https': 'https://proxy.example.com:8080'}
            try:
                proxies = session.rebuild_proxies(req, {})
                return {
                    'no_exception': True,
                    'username_password': (None, None),
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers
                }
            except KeyError as e:
                return {
                    'key_error_raised': True,
                    'error_key': str(e)
                }

def probe_09_rebuild_proxies_python_version_dependent_behavior():
    """O03: rebuild_proxies behavior differs between Python versions due to urllib3 interaction"""
    from requests.sessions import Session
    import sys
    
    # This probe observes whether the proxy auth logic triggers differently
    # based on Python version by checking internal state flow
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'python_version': sys.version_info[:2],
                        'proxy_auth_set': 'Proxy-Authorization' in req.headers,
                        'auth_header_value': req.headers.get('Proxy-Authorization'),
                        'get_auth_called': mock_get_auth.called
                    }
                except Exception as e:
                    return {
                        'exception_type': type(e).__name__,
                        'python_version': sys.version_info[:2]
                    }

def probe_10_rebuild_proxies_with_none_proxies():
    """O03: rebuild_proxies handles None proxies argument gracefully"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                try:
                    proxies = session.rebuild_proxies(req, None)
                    return {
                        'proxies_arg_none_handled': True,
                        'proxy_auth_header_present': 'Proxy-Authorization' in req.headers
                    }
                except Exception as e:
                    return {
                        'exception': type(e).__name__
                    }

def probe_11_rebuild_proxies_with_empty_proxies_dict():
    """O03: rebuild_proxies handles empty proxies dict gracefully"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {}
            try:
                proxies = session.rebuild_proxies(req, {})
                return {
                    'empty_proxies_handled': True,
                    'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                    'proxies_returned': proxies
                }
            except Exception as e:
                return {
                    'exception': type(e).__name__
                }

def probe_12_proxy_auth_header_format_consistency():
    """O03: Proxy-Authorization header format is consistent across Python versions"""
    from requests.auth import _basic_auth_str
    from requests.sessions import Session
    
    # Test basic auth string generation
    auth_str = _basic_auth_str('user', 'pass')
    
    # Then test rebuild_proxies flow
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'basic_auth_str': auth_str,
                        'header_from_rebuild': req.headers.get('Proxy-Authorization'),
                        'match': auth_str == req.headers.get('Proxy-Authorization'),
                        'python_version': f"{sys.version_info.major}.{sys.version_info.minor}"
                    }
                except Exception as e:
                    return {
                        'exception': type(e).__name__,
                        'basic_auth_str': auth_str
                    }

def probe_13_rebuild_proxies_with_malformed_proxy_url():
    """O03: rebuild_proxies handles malformed proxy URL that causes get_auth_from_url to raise"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {'http': 'http://[::1]:8080'}  # IPv6 literal, may cause issues
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                # Simulate get_auth_from_url raising an exception
                mock_get_auth.side_effect = ValueError("malformed URL")
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'no_exception': False,
                        'exception_caught': False
                    }
                except ValueError:
                    return {
                        'value_error_raised': True,
                        'malformed_proxy_handled': 'Proxy-Authorization' not in req.headers
                    }
                except Exception as e:
                    return {
                        'other_exception': type(e).__name__
                    }

def probe_14_rebuild_proxies_with_unicode_credentials():
    """O03: rebuild_proxies handles unicode usernames/passwords in proxy URLs"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            # Unicode credentials
            mock_resolve.return_value = {'http': 'http://usér:páss@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('usér', 'páss')
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'unicode_auth_handled': True,
                        'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                        'header_contains_unicode': 'usér' in req.headers.get('Proxy-Authorization', '')
                    }
                except Exception as e:
                    return {
                        'exception': type(e).__name__
                    }

def probe_15_proxy_manager_for_socks_proxy():
    """PRESERVE: proxy_manager_for handles SOCKS proxies without Proxy-Authorization header in proxy_headers"""
    from requests.adapters import HTTPAdapter
    from requests.utils import get_auth_from_url
    
    adapter = HTTPAdapter()
    with patch('requests.adapters.get_auth_from_url') as mock_get_auth:
        mock_get_auth.return_value = ('user', 'pass')
        with patch('requests.adapters.SOCKSProxyManager') as mock_socks_manager:
            mock_manager = Mock()
            mock_socks_manager.return_value = mock_manager
            # SOCKS proxy URL
            manager = adapter.proxy_manager_for('socks5://user:pass@proxy.example.com:1080')
            return {
                'socks_manager_created': manager is not None,
                'socks_auth_used': mock_get_auth.called
            }

def probe_16_rebuild_auth_does_not_affect_proxy_auth():
    """PRESERVE: rebuild_auth does not interfere with Proxy-Authorization header set by rebuild_proxies"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {'Proxy-Authorization': 'existing-proxy-auth'}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    # Mock response for rebuild_auth
    class MockResponse:
        def __init__(self):
            self.request = Mock()
            self.request.url = 'http://old.example.com'
    
    resp = MockResponse()
    
    # First call rebuild_proxies to set proxy auth
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                session.rebuild_proxies(req, {})
    
    # Then call rebuild_auth
    session.rebuild_auth(req, resp)
    
    return {
        'proxy_auth_header_preserved': 'Proxy-Authorization' in req.headers,
        'proxy_auth_header_unchanged': req.headers['Proxy-Authorization'] == 'existing-proxy-auth',
        'rebuild_auth_called': True
    }

def probe_17_request_url_with_http_proxy():
    """PRESERVE: request_url returns full URL for HTTP requests through proxy"""
    from requests.adapters import HTTPAdapter
    from requests.utils import select_proxy
    
    adapter = HTTPAdapter()
    # Mock select_proxy to return a proxy
    with patch('requests.adapters.select_proxy') as mock_select:
        mock_select.return_value = 'http://proxy.example.com:8080'
        with patch('requests.adapters.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'http'
            mock_urlparse.return_value = mock_parsed
            # Mock request object
            class MockRequest:
                def __init__(self):
                    self.url = 'http://example.com/path?query=1'
                    self.path_url = '/path?query=1'
            
            req = MockRequest()
            url = adapter.request_url(req, {'http': 'http://proxy.example.com:8080'})
            return {
                'full_url_returned': url == 'http://example.com/path?query=1',
                'url_scheme': 'http'
            }

def probe_18_request_url_with_https_proxy():
    """PRESERVE: request_url returns path_url for HTTPS requests through proxy (CONNECT tunnel)"""
    from requests.adapters import HTTPAdapter
    from requests.utils import select_proxy
    
    adapter = HTTPAdapter()
    with patch('requests.adapters.select_proxy') as mock_select:
        mock_select.return_value = 'http://proxy.example.com:8080'
        with patch('requests.adapters.urlparse') as mock_urlparse:
            mock_parsed = Mock()
            mock_parsed.scheme = 'https'
            mock_urlparse.return_value = mock_parsed
            class MockRequest:
                def __init__(self):
                    self.url = 'https://example.com/path?query=1'
                    self.path_url = '/path?query=1'
            
            req = MockRequest()
            url = adapter.request_url(req, {'https': 'http://proxy.example.com:8080'})
            return {
                'path_url_returned': url == '/path?query=1',
                'url_scheme': 'https'
            }

def probe_19_rebuild_proxies_with_multiple_schemes():
    """O03: rebuild_proxies correctly handles proxies dict with multiple schemes including http and https"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'http://example.com'
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'http'
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            # Proxies dict with both http and https
            mock_resolve.return_value = {
                'http': 'http://user:pass@proxy.example.com:8080',
                'https': 'https://proxy.example.com:8443'
            }
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'http_proxy_auth_set': 'Proxy-Authorization' in req.headers,
                        'https_proxy_no_auth': True,  # https proxy shouldn't trigger auth header for http request
                        'proxies_count': len(mock_resolve.return_value)
                    }
                except Exception as e:
                    return {
                        'exception': type(e).__name__
                    }

def probe_20_rebuild_proxies_with_case_insensitive_scheme():
    """O03: rebuild_proxies handles scheme case variations (HTTP vs http)"""
    from requests.sessions import Session
    
    session = Session()
    class MockPreparedRequest:
        def __init__(self):
            self.headers = {}
            self.url = 'HTTP://example.com'  # uppercase scheme
    
    req = MockPreparedRequest()
    with patch('requests.sessions.urlparse') as mock_urlparse:
        mock_parsed = Mock()
        mock_parsed.scheme = 'HTTP'  # uppercase
        mock_urlparse.return_value = mock_parsed
        with patch('requests.sessions.resolve_proxies') as mock_resolve:
            # Use lowercase key in proxies dict
            mock_resolve.return_value = {'http': 'http://user:pass@proxy.example.com:8080'}
            with patch('requests.sessions.get_auth_from_url') as mock_get_auth:
                mock_get_auth.return_value = ('user', 'pass')
                try:
                    proxies = session.rebuild_proxies(req, {})
                    return {
                        'scheme_normalized': True,
                        'proxy_auth_header_present': 'Proxy-Authorization' in req.headers,
                        'parsed_scheme': 'HTTP'
                    }
                except Exception as e:
                    return {
                        'exception': type(e).__name__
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
