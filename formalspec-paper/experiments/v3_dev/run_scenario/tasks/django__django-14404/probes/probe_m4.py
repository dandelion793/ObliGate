import os
import tempfile
import sys
from unittest.mock import patch, MagicMock

def probe_01_force_script_name_redirect():
    """
    O01: catch_all_view should use request.path instead of request.path_info when constructing redirect path
    Scenario: FORCE_SCRIPT_NAME is set, and catch_all_view is called with a path that should append slash
    """
    # Import inside function to avoid dependency issues
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='/admin',
        )
    
    # Create a mock request with FORCE_SCRIPT_NAME behavior
    request = HttpRequest()
    request.path = '/admin/somepath'
    request.path_info = '/somepath'  # This is what would be cut off incorrectly
    request.method = 'GET'
    
    # Mock the resolver to make it think this path matches a view that should append slash
    # We need to simulate that the resolved view has append_slash=True
    mock_resolver_match = MagicMock()
    mock_resolver_match.url_name = 'admin:index'
    mock_resolver_match.app_name = 'admin'
    request.resolver_match = mock_resolver_match
    
    # Patch the urlresolvers to return a match that should append slash
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin/somepath/'
        # We'll catch the redirect and check its path
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return response['Location']
            return type(response).__name__
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_02_normal_operation_preserved():
    """
    PRESERVE: catch_all_view should preserve existing behavior when FORCE_SCRIPT_NAME is not set
    Scenario: Normal operation without FORCE_SCRIPT_NAME, should behave as before
    """
    from django.conf import settings
    from django.http import HttpRequest
    from django.contrib.admin.sites import catch_all_view
    
    # Configure Django settings without FORCE_SCRIPT_NAME
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
        )
    
    # Create a normal request
    request = HttpRequest()
    request.path = '/admin/somepath'
    request.path_info = '/admin/somepath'  # Same as path when no FORCE_SCRIPT_NAME
    request.method = 'GET'
    
    # Mock resolver match
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    mock_resolver_match.url_name = 'admin:index'
    request.resolver_match = mock_resolver_match
    
    # Patch resolve_url to simulate redirect behavior
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin/somepath/'
        try:
            response = catch_all_view(request)
            return type(response).__name__
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_03_redirect_with_correct_path():
    """
    O03: catch_all_view should continue to return HttpResponsePermanentRedirect with corrected path
    Scenario: When resolved path matches a view that should append slash, return redirect with request.path
    """
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='/myapp',
        )
    
    request = HttpRequest()
    request.path = '/myapp/admin'
    request.path_info = '/admin'  # Different from path due to FORCE_SCRIPT_NAME
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/myapp/admin/'
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return response['Location']
            return f"NOT_REDIRECT: {type(response).__name__}"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_04_http404_when_no_match():
    """
    O04: catch_all_view should continue to raise Http404 when no matching view is found
    Scenario: No resolver match found, should raise Http404
    """
    from django.conf import settings
    from django.http import HttpRequest
    from django.contrib.admin.sites import catch_all_view
    from django.core.exceptions import ImproperlyConfigured
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
        )
    
    request = HttpRequest()
    request.path = '/nonexistent'
    request.path_info = '/nonexistent'
    request.method = 'GET'
    
    # Simulate no resolver match by setting resolver_match to None
    request.resolver_match = None
    
    try:
        catch_all_view(request)
        return "NO_EXCEPTION"
    except Exception as e:
        return type(e).__name__


def probe_05_force_script_name_different_path():
    """
    O01: catch_all_view should use request.path instead of request.path_info (second example)
    Scenario: FORCE_SCRIPT_NAME set to different value, verify redirect uses full path
    """
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='/dashboard',
        )
    
    request = HttpRequest()
    request.path = '/dashboard/users'
    request.path_info = '/users'  # What would be cut off incorrectly
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/dashboard/users/'
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return response['Location']
            return f"WRONG_TYPE: {type(response).__name__}"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_06_normal_operation_no_force_script_name():
    """
    PRESERVE: catch_all_view preserves behavior when FORCE_SCRIPT_NAME not set (second case)
    Scenario: Normal operation, no FORCE_SCRIPT_NAME, path and path_info identical
    """
    from django.conf import settings
    from django.http import HttpRequest
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
        )
    
    request = HttpRequest()
    request.path = '/admin/login'
    request.path_info = '/admin/login'  # Same as path
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin/login/'
        try:
            response = catch_all_view(request)
            return type(response).__name__
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_07_redirect_path_contains_script_name():
    """
    O01: Verify redirect path contains FORCE_SCRIPT_NAME when set
    Scenario: Check that the redirect location includes the full script name prefix
    """
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='/api/v1',
        )
    
    request = HttpRequest()
    request.path = '/api/v1/resources'
    request.path_info = '/resources'
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/api/v1/resources/'
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                location = response['Location']
                # Should contain the full script name prefix
                return location.startswith('/api/v1/') and location.endswith('/')
            return f"NOT_REDIRECT: {type(response).__name__}"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_08_http404_still_raised():
    """
    O04: Http404 still raised when no match (second case)
    Scenario: Another case where no resolver match exists
    """
    from django.conf import settings
    from django.http import HttpRequest
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
        )
    
    request = HttpRequest()
    request.path = '/unknown/endpoint'
    request.path_info = '/unknown/endpoint'
    request.method = 'GET'
    
    # Force no resolver match
    request.resolver_match = None
    
    try:
        catch_all_view(request)
        return "SHOULD_HAVE_RAISED_404"
    except Exception as e:
        # Check if it's Http404 or similar
        if 'Http404' in type(e).__name__ or 'NotFound' in type(e).__name__:
            return "HTTP404_RAISED"
        return f"OTHER_EXCEPTION: {type(e).__name__}"


def probe_09_force_script_name_edge_case():
    """
    O01: catch_all_view uses request.path even when FORCE_SCRIPT_NAME is empty string
    Scenario: FORCE_SCRIPT_NAME set to empty string (edge case mentioned in Django docs)
    """
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='',
        )
    
    request = HttpRequest()
    request.path = '/admin/test'
    request.path_info = '/admin/test'  # Should be same when FORCE_SCRIPT_NAME is empty
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin/test/'
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return response['Location']
            return f"NOT_REDIRECT: {type(response).__name__}"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_10_normal_operation_with_query_string():
    """
    PRESERVE: catch_all_view preserves behavior with query strings (implied by normal operation)
    Scenario: Normal operation with query string, should work as before
    """
    from django.conf import settings
    from django.http import HttpRequest
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
        )
    
    request = HttpRequest()
    request.path = '/admin/?q=test'
    request.path_info = '/admin/?q=test'
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin/?q=test/'
        try:
            response = catch_all_view(request)
            return type(response).__name__
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


def probe_11_force_script_name_with_trailing_slash():
    """
    O01: catch_all_view uses request.path when FORCE_SCRIPT_NAME has trailing slash
    Scenario: FORCE_SCRIPT_NAME ends with slash, verify path construction
    """
    from django.conf import settings
    from django.http import HttpRequest, HttpResponsePermanentRedirect
    from django.contrib.admin.sites import catch_all_view
    
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            ROOT_URLCONF='django.conf.urls',
            FORCE_SCRIPT_NAME='/admin/',
        )
    
    request = HttpRequest()
    request.path = '/admin//users'  # Note double slash due to FORCE_SCRIPT_NAME ending in /
    request.path_info = '/users'
    request.method = 'GET'
    
    from unittest.mock import MagicMock
    mock_resolver_match = MagicMock()
    request.resolver_match = mock_resolver_match
    
    with patch('django.contrib.admin.sites.resolve_url') as mock_resolve_url:
        mock_resolve_url.return_value = '/admin//users/'
        try:
            response = catch_all_view(request)
            if isinstance(response, HttpResponsePermanentRedirect):
                return response['Location']
            return f"NOT_REDIRECT: {type(response).__name__}"
        except Exception as e:
            return f"ERROR: {type(e).__name__}"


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
