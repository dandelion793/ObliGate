import sys
import types

_setup_done = False
_admin_site = None


def _ensure_setup():
    global _setup_done, _admin_site
    if _setup_done:
        return
    _setup_done = True

    from django.conf import settings
    if not settings.configured:
        settings.configure(
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
            ],
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            ROOT_URLCONF='probes_test_urlconf',
            FORCE_SCRIPT_NAME='',
            APPEND_SLASH=True,
            SECRET_KEY='test-secret-key-for-probes',
            ALLOWED_HOSTS=['*'],
        )
        import django
        django.setup()

    from django.contrib.admin.sites import AdminSite
    from django.urls import path, clear_url_caches

    _admin_site = AdminSite()

    test_urls = types.ModuleType('probes_test_urlconf')
    test_urls.urlpatterns = [
        path('admin/', _admin_site.urls),
    ]
    sys.modules['probes_test_urlconf'] = test_urls

    clear_url_caches()


def probe_01_redirect_uses_path():
    """O01: catch_all_view should use request.path instead of request.path_info for redirect URL"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/prefix/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = '/prefix'

    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'url': response.url}


def probe_02_script_name_in_redirect():
    """O02: When FORCE_SCRIPT_NAME is set, redirect URL includes the script name prefix"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/myapp/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = '/myapp'

    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'url': response.url}


def probe_03_script_name_nested_path():
    """O02: With FORCE_SCRIPT_NAME, nested admin paths include prefix in redirect URL"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/password_change/done')
    request.path = '/prefix/admin/password_change/done'
    request.path_info = '/admin/password_change/done'
    request.META['SCRIPT_NAME'] = '/prefix'

    response = _admin_site.catch_all_view(request, 'password_change/done')
    return {'status_code': response.status_code, 'url': response.url}


def probe_04_no_script_name_redirect():
    """O03: Without FORCE_SCRIPT_NAME, catch_all_view still issues 301 redirect to trailing-slash URL"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'url': response.url}


def probe_05_path_equals_path_info():
    """O03: When request.path equals request.path_info, redirect behavior is preserved"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/logout')
    request.path = '/admin/logout'
    request.path_info = '/admin/logout'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, 'logout')
    return {'status_code': response.status_code, 'url': response.url}


def probe_06_http404_unresolvable():
    """O04: catch_all_view raises Http404 when URL does not resolve even with trailing slash"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/other/missing')
    request.path = '/other/missing'
    request.path_info = '/other/missing'
    request.META['SCRIPT_NAME'] = ''

    _admin_site.catch_all_view(request, 'other/missing')
    return 'no exception raised'


def probe_07_http404_trailing_slash():
    """O04: catch_all_view raises Http404 when URL already ends with trailing slash"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login/')
    request.path = '/admin/login/'
    request.path_info = '/admin/login/'
    request.META['SCRIPT_NAME'] = ''

    _admin_site.catch_all_view(request, 'login/')
    return 'no exception raised'


def probe_08_resolve_uses_path_info():
    """O05: resolve() inside catch_all_view uses request.path_info for URL resolution, not request.path"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    # path_info resolves with trailing slash (/admin/login/), but path does not (/prefix/admin/login/)
    request.path = '/prefix/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = '/prefix'

    # If resolve uses path_info, redirect happens; if it uses path, Http404 is raised
    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'url': response.url}


def probe_09_redirect_is_301():
    """PRESERVE: catch_all_view returns HttpResponsePermanentRedirect (status 301)"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'class_name': type(response).__name__}


def probe_10_redirect_url_trailing_slash():
    """PRESERVE: Redirect URL always ends with a trailing slash"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, 'login')
    return {'url': response.url, 'ends_with_slash': response.url.endswith('/')}


def probe_11_append_slash_false_404():
    """PRESERVE: When APPEND_SLASH is False, catch_all_view raises Http404"""
    _ensure_setup()
    from django.conf import settings
    from django.test import RequestFactory

    old = settings.APPEND_SLASH
    settings.APPEND_SLASH = False

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = ''

    try:
        _admin_site.catch_all_view(request, 'login')
        result = 'no exception'
    finally:
        settings.APPEND_SLASH = old

    return result


def probe_12_script_name_deep_path():
    """O01: With FORCE_SCRIPT_NAME, deep admin paths include full script name prefix in redirect"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/jsi18n')
    request.path = '/app/admin/jsi18n'
    request.path_info = '/admin/jsi18n'
    request.META['SCRIPT_NAME'] = '/app'

    response = _admin_site.catch_all_view(request, 'jsi18n')
    return {'status_code': response.status_code, 'url': response.url}


def probe_13_http404_with_script_name():
    """O04: Http404 is raised for unresolvable URL even when FORCE_SCRIPT_NAME is set"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/other/missing')
    request.path = '/prefix/other/missing'
    request.path_info = '/other/missing'
    request.META['SCRIPT_NAME'] = '/prefix'

    _admin_site.catch_all_view(request, 'other/missing')
    return 'no exception raised'


def probe_14_no_double_slash():
    """PRESERVE: Redirect URL does not contain accidental double slashes in path"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, 'login')
    url = response.url
    has_double_slash = '//' in url
    return {'url': url, 'has_double_slash': has_double_slash}


def probe_15_multi_segment_script_name():
    """O02: FORCE_SCRIPT_NAME with multi-segment prefix is fully included in redirect URL"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin/login')
    request.path = '/my/app/admin/login'
    request.path_info = '/admin/login'
    request.META['SCRIPT_NAME'] = '/my/app'

    response = _admin_site.catch_all_view(request, 'login')
    return {'status_code': response.status_code, 'url': response.url}


def probe_16_admin_root_redirect():
    """O03: Redirect from /admin (no trailing slash) to /admin/ works correctly without FORCE_SCRIPT_NAME"""
    _ensure_setup()
    from django.test import RequestFactory

    factory = RequestFactory()
    request = factory.get('/admin')
    request.path = '/admin'
    request.path_info = '/admin'
    request.META['SCRIPT_NAME'] = ''

    response = _admin_site.catch_all_view(request, '')
    return {'status_code': response.status_code, 'url': response.url}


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
