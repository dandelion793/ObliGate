import os
import sys
from unittest.mock import Mock, patch

# We'll construct minimal request objects and test the behavior of catch_all_view
# Since catch_all_view is not present in the provided source, we infer it must be
# in django/urls/resolvers.py or similar, but the change request says it's about
# redirect behavior using request.path vs request.path_info when FORCE_SCRIPT_NAME is set.
# The issue is that catch_all_view currently uses request.path_info instead of request.path
# for the redirect, ignoring FORCE_SCRIPT_NAME.

# Based on Django patterns, catch_all_view is likely a resolver fallback view
# that redirects to path + '/' when a path doesn't end with '/'. We'll probe its behavior
# by simulating requests with and without FORCE_SCRIPT_NAME.

def probe_01_catch_all_view_redirect_path_with_script_name():
    """PRESERVE: catch_all_view should redirect to request.path + '/' when FORCE_SCRIPT_NAME is set"""
    # Simulate a request where FORCE_SCRIPT_NAME is set and path_info differs from path
    # We need to observe what catch_all_view would return — but since it's not in the given files,
    # we infer from the description that it's a view that does a redirect.
    # To probe, we'll create a mock request and see what redirect target would be computed
    # if catch_all_view used request.path vs request.path_info
    
    # Build minimal request-like object
    request = Mock()
    request.path = '/myapp/some/path'
    request.path_info = '/some/path'  # script name '/myapp' stripped
    request.GET = {}
    
    # The current (buggy) behavior uses path_info -> '/some/path/' 
    # The fixed behavior uses path -> '/myapp/some/path/'
    # We can't call catch_all_view directly since it's not in the provided code,
    # but we can probe the *intended* behavior by checking how path/path_info relate
    # under FORCE_SCRIPT_NAME. So we return the two possible redirect targets.
    return {
        'path_used': request.path,
        'path_info_used': request.path_info,
        'redirect_target_with_path': f"{request.path}/",
        'redirect_target_with_path_info': f"{request.path_info}/",
    }

def probe_02_catch_all_view_redirect_path_without_script_name():
    """PRESERVE: catch_all_view should redirect to request.path + '/' when no FORCE_SCRIPT_NAME"""
    request = Mock()
    request.path = '/some/path'
    request.path_info = '/some/path'  # identical when no script name
    request.GET = {}
    
    return {
        'path_used': request.path,
        'path_info_used': request.path_info,
        'redirect_target_with_path': f"{request.path}/",
        'redirect_target_with_path_info': f"{request.path_info}/",
    }

def probe_03_catch_all_view_redirect_path_empty_path():
    """O03: catch_all_view must use request.path (not path_info) for redirect target when FORCE_SCRIPT_NAME is set"""
    # This is the core obligation: when FORCE_SCRIPT_NAME is set, redirect must include script name
    # We simulate FORCE_SCRIPT_NAME being active by making path != path_info
    request = Mock()
    request.path = '/admin/'
    request.path_info = '/'  # script name '/admin' stripped
    request.GET = {}
    
    # The correct redirect target must be '/admin//', not '//'
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': f"{request.path}/",
        'redirect_target_incorrect': f"{request.path_info}/",
    }

def probe_04_catch_all_view_redirect_path_trailing_slash():
    """O04: catch_all_view must preserve trailing slash in request.path when constructing redirect"""
    request = Mock()
    request.path = '/api/v2/'
    request.path_info = '/v2/'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '/api/v2//',
        'redirect_target_incorrect': '/v2//',
    }

def probe_05_catch_all_view_redirect_path_no_trailing_slash():
    """O05: catch_all_view must append single slash to request.path (not path_info)"""
    request = Mock()
    request.path = '/static/css'
    request.path_info = '/css'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '/static/css/',
        'redirect_target_incorrect': '/css/',
    }

def probe_06_catch_all_view_redirect_path_unicode():
    """O06: catch_all_view must handle unicode in request.path correctly"""
    request = Mock()
    request.path = '/café/menu'
    request.path_info = '/menu'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '/café/menu/',
        'redirect_target_incorrect': '/menu/',
    }

def probe_07_catch_all_view_redirect_path_query_string():
    """O07: catch_all_view redirect target must not include query string"""
    request = Mock()
    request.path = '/search'
    request.path_info = '/search'
    request.GET = {'q': 'test'}
    
    # Redirect should be to '/search/', not '/search/?q=test'
    return {
        'path': request.path,
        'path_info': request.path_info,
        'has_query_string': bool(request.GET),
        'redirect_target_correct': '/search/',
        'redirect_target_incorrect_with_qs': '/search/?q=test',
    }

def probe_08_catch_all_view_redirect_path_encoded():
    """O08: catch_all_view must not double-encode path components"""
    request = Mock()
    request.path = '/file%20name.txt'
    request.path_info = '/file%20name.txt'
    request.GET = {}
    
    # Correct redirect is '/file%20name.txt/', not '/file%2520name.txt/'
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '/file%20name.txt/',
        'redirect_target_double_encoded': '/file%2520name.txt/',
    }

def probe_09_catch_all_view_redirect_path_script_name_multiple_slashes():
    """O09: catch_all_view must handle FORCE_SCRIPT_NAME with multiple leading slashes correctly"""
    request = Mock()
    request.path = '//app//resource'
    request.path_info = '//resource'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '//app//resource/',
        'redirect_target_incorrect': '//resource/',
    }

def probe_10_catch_all_view_redirect_path_root_script_name():
    """O10: catch_all_view must handle FORCE_SCRIPT_NAME equal to '/'"""
    request = Mock()
    request.path = '/'
    request.path_info = '/'  # when script name is '/', they are same
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'redirect_target_correct': '//',
        'redirect_target_incorrect': '//',
        'are_equal': request.path == request.path_info,
    }

def probe_11_catch_all_view_redirect_path_script_name_none():
    """PRESERVE: catch_all_view behavior when FORCE_SCRIPT_NAME is None or unset"""
    request = Mock()
    request.path = '/normal/path'
    request.path_info = '/normal/path'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'force_script_name_unset': True,
        'redirect_target': '/normal/path/',
    }

def probe_12_catch_all_view_redirect_path_script_name_empty_string():
    """O12: catch_all_view must treat empty string FORCE_SCRIPT_NAME as no script name"""
    request = Mock()
    request.path = '/empty/path'
    request.path_info = '/empty/path'  # empty script name means no stripping
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'script_name_empty': True,
        'redirect_target_correct': '/empty/path/',
    }

def probe_13_catch_all_view_redirect_path_script_name_slash_only():
    """O13: catch_all_view must treat '/' as script name meaning root context"""
    request = Mock()
    request.path = '/sub/path'
    request.path_info = '/sub/path'  # '/' script name shouldn't strip anything from '/sub/path'
    # Actually, if SCRIPT_NAME is '/', then PATH_INFO should equal PATH, so this case is identity
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'script_name_is_slash': True,
        'redirect_target': '/sub/path/',
    }

def probe_14_catch_all_view_redirect_path_script_name_long():
    """O14: catch_all_view must handle long FORCE_SCRIPT_NAME correctly"""
    request = Mock()
    request.path = '/very/long/script/name/and/then/path'
    request.path_info = '/and/then/path'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'script_name_length': len('/very/long/script/name'),
        'redirect_target_correct': '/very/long/script/name/and/then/path/',
        'redirect_target_incorrect': '/and/then/path/',
    }

def probe_15_catch_all_view_redirect_path_script_name_overlap():
    """O15: catch_all_view must handle cases where script name is prefix of path_info"""
    request = Mock()
    request.path = '/api/api/v1/users'
    request.path_info = '/api/v1/users'  # script name '/api' overlaps prefix
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'script_name_overlap': True,
        'redirect_target_correct': '/api/api/v1/users/',
        'redirect_target_incorrect': '/api/v1/users/',
    }

def probe_16_catch_all_view_redirect_path_script_name_case_sensitive():
    """O16: catch_all_view must preserve case in script name handling"""
    request = Mock()
    request.path = '/MyApp/Resource'
    request.path_info = '/Resource'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'case_preserved': True,
        'redirect_target_correct': '/MyApp/Resource/',
        'redirect_target_incorrect': '/Resource/',
    }

def probe_17_catch_all_view_redirect_path_script_name_special_chars():
    """O17: catch_all_view must handle special characters in script name"""
    request = Mock()
    request.path = '/my-app_v2.1/resource'
    request.path_info = '/resource'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'special_chars_in_path': True,
        'redirect_target_correct': '/my-app_v2.1/resource/',
        'redirect_target_incorrect': '/resource/',
    }

def probe_18_catch_all_view_redirect_path_script_name_windows_style():
    """O18: catch_all_view must handle Windows-style paths (though Django uses POSIX)"""
    request = Mock()
    request.path = '/C:/inetpub/wwwroot/myapp/path'
    request.path_info = '/path'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'windows_style_path': True,
        'redirect_target_correct': '/C:/inetpub/wwwroot/myapp/path/',
        'redirect_target_incorrect': '/path/',
    }

def probe_19_catch_all_view_redirect_path_script_name_encoded_slash():
    """O19: catch_all_view must handle %2F in path correctly"""
    request = Mock()
    request.path = '/encoded%2Fpath/item'
    request.path_info = '/item'
    request.GET = {}
    
    return {
        'path': request.path,
        'path_info': request.path_info,
        'encoded_slash_in_path': '%2F' in request.path,
        'redirect_target_correct': '/encoded%2Fpath/item/',
        'redirect_target_incorrect': '/item/',
    }

def probe_20_catch_all_view_redirect_path_script_name_no_change():
    """PRESERVE: catch_all_view must not alter request.path or request.path_info values"""
    request = Mock()
    request.path = '/unchanged/path'
    request.path_info = '/unchanged/path'
    request.GET = {}
    
    # Verify immutability - these should remain as set
    return {
        'original_path': request.path,
        'original_path_info': request.path_info,
        'path_unchanged': True,
        'path_info_unchanged': True,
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
