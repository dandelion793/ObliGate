import sys
from unittest.mock import patch, MagicMock

def probe_01_path_info_vs_path_redirect():
    """
    O01: catch_all_view should use request.path instead of request.path_info when constructing redirect path.
    Tests behavior when FORCE_SCRIPT_NAME is set and path_info differs from path.
    """
    # Import inside to avoid dependency issues in unchanged code
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    # Create request with FORCE_SCRIPT_NAME set and differing path/path_info
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/extra/'
    request.path_info = '/myapp/mymodel/extra/'
    request.method = 'GET'
    
    # Mock resolver to match a view that should append slash (e.g., admin model changelist)
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    # Patch settings to simulate FORCE_SCRIPT_NAME
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'status_code': response.status_code, 'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_02_no_force_script_name_normal():
    """
    PRESERVE: catch_all_view preserves existing behavior when FORCE_SCRIPT_NAME is not set.
    Tests normal operation without FORCE_SCRIPT_NAME.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/'
    request.path_info = '/admin/myapp/mymodel/'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    # Ensure FORCE_SCRIPT_NAME is not set
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', None):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'status_code': response.status_code, 'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_03_force_script_name_redirect_correctness():
    """
    O01: catch_all_view uses request.path for redirect construction when FORCE_SCRIPT_NAME is set.
    Verifies the redirect URL includes the full script name prefix.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/extra'
    request.path_info = '/myapp/mymodel/extra'  # Different from path due to FORCE_SCRIPT_NAME
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                # Should redirect to '/admin/myapp/mymodel/extra/' (with trailing slash and full path)
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_04_path_info_only_redirect():
    """
    O01: catch_all_view does NOT use request.path_info for redirect when FORCE_SCRIPT_NAME is set.
    Tests that path_info is ignored in favor of path for redirect construction.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/extra'
    # Set path_info to something that would produce wrong redirect if used
    request.path_info = '/wrong/prefix/mymodel/extra'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                # Should NOT contain '/wrong/prefix/', should contain '/admin/'
                return {'redirect_url': response.url, 'uses_path_info': '/wrong/prefix/' in response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_05_no_matching_view_404():
    """
    O04: catch_all_view raises Http404 when no matching view is found.
    Tests case where resolver_match is None or no view matches.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/nonexistent/'
    request.path_info = '/nonexistent/'
    request.method = 'GET'
    
    # Simulate no resolver match (404 case)
    request.resolver_match = None
    
    try:
        response = catch_all_view(request)
        return {'type': type(response).__name__}
    except Exception as e:
        return {'error': str(e), 'type': type(e).__name__}

def probe_06_matching_view_redirect():
    """
    O03: catch_all_view returns HttpResponsePermanentRedirect when resolved path matches a view that should append slash.
    Tests with a resolver match that indicates a slash-appending view.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.method = 'GET'
    
    # Mock resolver match with url_name that typically requires trailing slash
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'status_code': response.status_code, 'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_07_empty_path_handling():
    """
    O02: catch_all_view preserves behavior for empty/edge cases when FORCE_SCRIPT_NAME not set.
    Tests with empty path.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = ''
    request.path_info = ''
    request.method = 'GET'
    
    # No resolver match for empty path
    request.resolver_match = None
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', None):
        try:
            response = catch_all_view(request)
            return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_08_force_script_name_none_handling():
    """
    PRESERVE: catch_all_view handles FORCE_SCRIPT_NAME=None correctly (same as unset).
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/'
    request.path_info = '/admin/myapp/mymodel/'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', None):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_09_force_script_name_empty_string():
    """
    O02: catch_all_view preserves behavior when FORCE_SCRIPT_NAME is empty string.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/myapp/mymodel/'
    request.path_info = '/myapp/mymodel/'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', ''):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_10_method_not_get():
    """
    PRESERVE: catch_all_view behavior for non-GET methods (should still raise 404 or redirect appropriately).
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/'
    request.path_info = '/admin/myapp/mymodel/'
    request.method = 'POST'  # Not GET
    
    # No resolver match for POST on admin URLs typically
    request.resolver_match = None
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', None):
        try:
            response = catch_all_view(request)
            return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_11_redirect_with_query_string():
    """
    O01: catch_all_view uses request.path (including query string handling) for redirect construction.
    Tests path with query string.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel?param=value'
    request.path_info = '/myapp/mymodel?param=value'
    request.META['QUERY_STRING'] = 'param=value'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_12_force_script_name_slash_only():
    """
    O01: catch_all_view handles FORCE_SCRIPT_NAME='/' correctly.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/myapp/mymodel/extra'
    request.path_info = '/myapp/mymodel/extra'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_13_no_resolver_match_with_force_script():
    """
    O04: catch_all_view raises Http404 when no matching view is found even with FORCE_SCRIPT_NAME set.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/nonexistent/'
    request.path_info = '/nonexistent/'
    request.method = 'GET'
    
    # No resolver match
    request.resolver_match = None
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_14_trailing_slash_already_present():
    """
    O03: catch_all_view returns HttpResponsePermanentRedirect with corrected path even when trailing slash already present.
    Tests idempotency.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin/myapp/mymodel/'
    request.path_info = '/myapp/mymodel/'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url, 'ends_with_slash': response.url.endswith('/')}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}

def probe_15_force_script_name_with_port():
    """
    O01: catch_all_view handles FORCE_SCRIPT_NAME with port-like components correctly.
    """
    from django.contrib.admin.sites import catch_all_view
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.urls import ResolverMatch
    
    request = HttpRequest()
    request.path = '/admin:8000/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.method = 'GET'
    
    mock_resolver_match = MagicMock(spec=ResolverMatch)
    mock_resolver_match.url_name = 'admin:myapp_mymodel_changelist'
    request.resolver_match = mock_resolver_match
    
    with patch('django.conf.settings.FORCE_SCRIPT_NAME', '/admin:8000'):
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return {'redirect_url': response.url}
            else:
                return {'type': type(response).__name__}
        except Exception as e:
            return {'error': str(e), 'type': type(e).__name__}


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
