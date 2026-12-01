import os
import sys
from unittest.mock import patch, MagicMock

def probe_01_force_script_name_redirect():
    """
    O01: catch_all_view should use request.path instead of request.path_info when constructing redirect path.
    O02 [A vs B vs C vs D]: Preserve behavior when FORCE_SCRIPT_NAME is not set (normal operation).
    Tests behavior with FORCE_SCRIPT_NAME set to verify redirect path construction.
    """
    # Import inside function to avoid dependency issues
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect, Http404
    from django.urls import resolve, Resolver404
    from django.contrib.admin.sites import AdminSite
    
    # Mock request object with both path and path_info differing due to FORCE_SCRIPT_NAME
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    # Set FORCE_SCRIPT_NAME to simulate the condition
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        # Mock resolve to succeed for the path with slash
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            # First call should be for '/admin/myapp/mymodel/' (using request.path)
            # Second call should be for '/myapp/mymodel/' (using request.path_info) in some patches
            mock_resolve.side_effect = [
                MagicMock(func=MagicMock(should_append_slash=True)),  # for the first resolve attempt
                Resolver404()  # fallback if needed
            ]
            
            admin_site = AdminSite()
            
            # Call catch_all_view with url that doesn't end with slash
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                elif isinstance(result, Http404):
                    return 'Http404'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_02_no_force_script_name():
    """
    PRESERVE: catch_all_view should preserve existing behavior for cases where FORCE_SCRIPT_NAME is not set.
    Tests normal operation without FORCE_SCRIPT_NAME.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect, Http404
    from django.urls import resolve, Resolver404
    from django.contrib.admin.sites import AdminSite
    
    # Mock request object
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/admin/myapp/mymodel'
    request.urlconf = None
    
    # Ensure FORCE_SCRIPT_NAME is not set
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        if hasattr(settings, 'FORCE_SCRIPT_NAME'):
            delattr(settings, 'FORCE_SCRIPT_NAME')
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.side_effect = [
                MagicMock(func=MagicMock(should_append_slash=True)),
                Resolver404()
            ]
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                elif isinstance(result, Http404):
                    return 'Http404'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is not None:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_03_append_slash_disabled():
    """
    PRESERVE: catch_all_view should preserve existing behavior when APPEND_SLASH is False.
    """
    from django.conf import settings
    from django.http import Http404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = False
        
        admin_site = AdminSite()
        try:
            result = admin_site.catch_all_view(request, 'myapp/mymodel')
            return type(result).__name__
        except Http404:
            return 'Http404'
        except Exception as e:
            return f"Exception: {type(e).__name__}"
            
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_04_url_ends_with_slash():
    """
    PRESERVE: catch_all_view should preserve existing behavior when url already ends with slash.
    """
    from django.conf import settings
    from django.http import Http404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel/'
    request.path_info = '/myapp/mymodel/'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        admin_site = AdminSite()
        try:
            result = admin_site.catch_all_view(request, 'myapp/mymodel/')
            return type(result).__name__
        except Http404:
            return 'Http404'
        except Exception as e:
            return f"Exception: {type(e).__name__}"
            
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_05_resolver_fails():
    """
    O04: catch_all_view should continue to raise Http404 when no matching view is found.
    Tests case where resolve() raises Resolver404.
    """
    from django.conf import settings
    from django.http import Http404
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.side_effect = Resolver404()
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                return type(result).__name__
            except Http404:
                return 'Http404'
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_06_should_not_append_slash():
    """
    O03: catch_all_view should return HttpResponsePermanentRedirect only when should_append_slash is True.
    Tests case where match.func.should_append_slash is False.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect, Http404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=False))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                elif isinstance(result, Http404):
                    return 'Http404'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_07_redirect_path_with_force_script_name():
    """
    O01 [A vs B vs C vs D]: Different patches construct redirect path differently when FORCE_SCRIPT_NAME is set.
    Patch A uses request.path directly in the redirect, while B/C/D compute it inline but may have different logic.
    This probe tests the actual redirect location value.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            # Mock resolve to succeed
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_08_resolve_called_with_path_info():
    """
    O01 [B vs C vs D]: Patches B, C, D all use request.path_info in the resolve() call,
    while Patch A uses request.path. This probe detects whether resolve was called with path_info or path.
    """
    from django.conf import settings
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.side_effect = Resolver404()  # Force it to fail so we can check args
            
            admin_site = AdminSite()
            try:
                admin_site.catch_all_view(request, 'myapp/mymodel')
                return 'never_called'  # Should not reach here
            except:
                pass
            
            # Check what was passed to resolve
            if mock_resolve.called:
                args, _ = mock_resolve.call_args
                if len(args) > 0:
                    called_path = args[0]
                    if called_path == '/myapp/mymodel/':
                        return 'path_info_used'
                    elif called_path == '/admin/myapp/mymodel/':
                        return 'path_used'
                    else:
                        return f'other:{called_path}'
                else:
                    return 'no_args'
            else:
                return 'not_called'
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_09_redirect_constructed_inline():
    """
    O01 [B vs C vs D]: Patches B, C, D construct the redirect path inline in the return statement,
    while Patch A uses a variable. This probe checks if the redirect path matches request.path pattern.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    location = result['Location']
                    # Check if it uses the full path (with script name) or just path_info
                    if location.startswith('/admin/') and not location.startswith('/myapp/'):
                        return 'uses_path'
                    elif location.startswith('/myapp/') and not location.startswith('/admin/'):
                        return 'uses_path_info'
                    else:
                        return f'other:{location}'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_10_empty_url():
    """
    O02 [A vs B vs C vs D]: Edge case with empty url string.
    Tests behavior when url is empty.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect, Http404
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/'
    request.path_info = '/'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, '')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                elif isinstance(result, Http404):
                    return 'Http404'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_11_nested_path():
    """
    O01 [A vs B vs C vs D]: Test with nested path to see how script name is handled.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/app1/app2/model'
    request.path_info = '/app1/app2/model'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'app1/app2/model')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_12_no_append_slash_setting():
    """
    PRESERVE: Test behavior when APPEND_SLASH is False - should not attempt redirect.
    """
    from django.conf import settings
    from django.http import Http404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = False
        
        admin_site = AdminSite()
        try:
            result = admin_site.catch_all_view(request, 'myapp/mymodel')
            return type(result).__name__
        except Http404:
            return 'Http404'
        except Exception as e:
            return f"Exception: {type(e).__name__}"
            
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_13_redirect_with_query_string():
    """
    O01 [A vs B vs C vs D]: Test how query strings are handled in redirect (though not explicitly required,
    but differences in path construction could affect this).
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel?param=value'
    request.path_info = '/myapp/mymodel?param=value'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel?param=value')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_14_force_script_name_none():
    """
    PRESERVE: Test behavior when FORCE_SCRIPT_NAME is None (default case).
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect, Http404
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/admin/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        if hasattr(settings, 'FORCE_SCRIPT_NAME'):
            delattr(settings, 'FORCE_SCRIPT_NAME')
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    return result['Location']
                elif isinstance(result, Http404):
                    return 'Http404'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is not None:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


def probe_15_redirect_path_consistency():
    """
    O01 [A vs B vs C vs D]: Check consistency between resolve path and redirect path.
    Patch A uses same path for both, while others may differ.
    """
    from django.conf import settings
    from django.http import HttpResponsePermanentRedirect
    from django.urls import Resolver404
    from django.contrib.admin.sites import AdminSite
    
    request = MagicMock()
    request.path = '/admin/myapp/mymodel'
    request.path_info = '/myapp/mymodel'
    request.urlconf = None
    
    original_force_script_name = getattr(settings, 'FORCE_SCRIPT_NAME', None)
    try:
        settings.FORCE_SCRIPT_NAME = '/admin'
        settings.APPEND_SLASH = True
        
        with patch('django.contrib.admin.sites.resolve') as mock_resolve:
            # Make resolve succeed with a mock
            mock_resolve.return_value = MagicMock(func=MagicMock(should_append_slash=True))
            
            admin_site = AdminSite()
            try:
                result = admin_site.catch_all_view(request, 'myapp/mymodel')
                if isinstance(result, HttpResponsePermanentRedirect):
                    redirect_path = result['Location']
                    # The redirect should be based on request.path, not request.path_info
                    if redirect_path == '/admin/myapp/mymodel/':
                        return 'consistent_with_path'
                    elif redirect_path == '/myapp/mymodel/':
                        return 'consistent_with_path_info'
                    else:
                        return f'inconsistent:{redirect_path}'
                else:
                    return type(result).__name__
            except Exception as e:
                return f"Exception: {type(e).__name__}"
                
    finally:
        if original_force_script_name is None:
            if hasattr(settings, 'FORCE_SCRIPT_NAME'):
                delattr(settings, 'FORCE_SCRIPT_NAME')
        else:
            settings.FORCE_SCRIPT_NAME = original_force_script_name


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
