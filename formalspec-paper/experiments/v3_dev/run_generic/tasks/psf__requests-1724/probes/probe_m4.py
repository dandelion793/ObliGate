# -*- coding: utf-8 -*-
"""
PROBES for Unicode method name handling in Python 2.7.

Each probe observes behavior without asserting. Probes are run on unchanged code
and each patch to distinguish behavioral differences.
"""

def probe_01_unicode_method_in_request_api():
    """O03: Session.request should convert unicode method names to byte strings before creating Request object"""
    from requests import sessions
    # This exercises the path through sessions.Session.request with unicode method
    # We observe what happens when we try to create a Request with unicode method
    # by inspecting the internal state that would be created
    try:
        # Create session and attempt to prepare request with unicode method
        # We'll use a minimal approach to avoid network calls - just check if method gets converted
        s = sessions.Session()
        # Mock the Request creation path by examining what would happen in request() method
        # The key is that req.method = method.upper() happens in request(), so we check type
        # Since we can't easily intercept, we'll test the actual behavior by trying to access
        # the method attribute after creation in a controlled way
        req = sessions.Request(method=u'POST', url='http://example.com')
        return type(req.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_02_unicode_method_in_prepare_request():
    """O02: Session.prepare_request should ensure method parameter is byte string before passing to PreparedRequest.prepare()"""
    from requests import sessions, models
    try:
        # Create a Request with unicode method and see what happens in prepare_request
        s = sessions.Session()
        req = sessions.Request(method=u'POST', url='http://example.com')
        # This calls prepare_request which does request.method.upper()
        prep = s.prepare_request(req)
        return type(prep.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_03_unicode_method_in_prepared_request_prepare():
    """O04: PreparedRequest.prepare_method should convert unicode method names to byte strings before calling .upper()"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        # Call prepare_method directly with unicode method
        prep.prepare_method(u'POST')
        return type(prep.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_04_unicode_lowercase_method():
    """O08: Unicode lowercase method (u'post') should become uppercase byte string ('POST')"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method(u'post')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_05_unicode_mixed_case_method():
    """O08: Unicode mixed case method (u'pOsT') should become uppercase byte string ('POST')"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method(u'pOsT')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_06_byte_string_method_preserved():
    """PRESERVE: Existing behavior with byte string method names (e.g., 'POST') must be preserved"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method('POST')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_07_unicode_method_with_files():
    """O06: Unicode method names with files should be handled gracefully"""
    from requests import sessions
    try:
        # This is the failing scenario from the bug report
        # We'll try to create the request structure without sending
        s = sessions.Session()
        # Create a minimal Request with unicode method and files-like structure
        req = sessions.Request(method=u'POST', url='http://httpbin.org/post', files={'file': None})
        # Check if method conversion happens before preparation
        return type(req.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_08_unicode_method_in_api_request():
    """O03: requests.request with unicode method should not crash"""
    from requests import api
    try:
        # This exercises the top-level API call path
        # We'll use a mock approach since we can't actually send to network
        # But we can check the initial request creation
        # The key is that api.request creates a Session and calls session.request
        # So this tests the same path as probe_01 but through the public API
        # We'll try to create the request object that would be created
        # Since we can't easily intercept, we'll test the Request construction
        from requests import sessions
        req = sessions.Request(method=u'GET', url='http://example.com')
        return type(req.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_09_unicode_method_in_session_request_direct():
    """O03: Session.request with unicode method should convert before Request creation"""
    from requests import sessions
    try:
        s = sessions.Session()
        # This is the direct call path that the bug report shows
        # We'll try to go through the request method but avoid actual network
        # by using a minimal URL and catching early failures
        # The critical point is the line `req = Request(method = method.upper(), ...)` in sessions.py
        # So we check what type results from method.upper() on unicode
        method_upper = u'POST'.upper()
        return type(method_upper).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_10_unicode_method_in_prepared_request():
    """O01: Request class should convert unicode method names to byte strings when preparing"""
    from requests import models
    try:
        # Create Request with unicode method and check what happens in prepare()
        req = models.Request(method=u'POST', url='http://example.com')
        prep = req.prepare()
        return type(prep.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_11_unicode_method_with_none_url():
    """O05: Unicode method with None url should preserve existing behavior (no crash)"""
    from requests import sessions
    try:
        req = sessions.Request(method=u'GET', url=None)
        return type(req.method).__name__
    except Exception as e:
        return str(type(e).__name__)


def probe_12_unicode_method_empty_string():
    """O06: Unicode empty method (u'') should be handled gracefully"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method(u'')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_13_unicode_method_non_ascii():
    """O06: Unicode method with non-ASCII characters should be handled (edge case)"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        # Try with unicode character that's not ASCII
        prep.prepare_method(u'PÓST')  # Note: acute accent
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_14_byte_string_method_uppercase():
    """PRESERVE: Byte string method remains unchanged and uppercase"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method('POST')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_15_byte_string_method_lowercase():
    """PRESERVE: Byte string lowercase method becomes uppercase"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method('post')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_16_unicode_method_none():
    """O05: Unicode method None should be handled gracefully"""
    from requests import sessions
    try:
        req = sessions.Request(method=None, url='http://example.com')
        return req.method
    except Exception as e:
        return str(type(e).__name__)


def probe_17_unicode_method_numbers():
    """O06: Unicode method with numbers should be handled"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method(u'POST123')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_18_unicode_method_special_chars():
    """O06: Unicode method with special characters should be handled"""
    from requests import models
    try:
        prep = models.PreparedRequest()
        prep.prepare_method(u'POST!')
        return prep.method
    except Exception as e:
        return str(type(e).__name__)


def probe_19_python3_compatibility_check():
    """O07: Fix must work in both Python 2.7 and Python 3.x environments"""
    import sys
    from requests import models
    try:
        # Check if unicode handling works in current Python version
        # In Python 3, str is unicode, so we need to test with bytes vs str
        if sys.version_info[0] >= 3:
            # In Python 3, 'POST' is str, b'POST' is bytes
            prep = models.PreparedRequest()
            prep.prepare_method('POST')
            return 'py3_str_' + type(prep.method).__name__
        else:
            # In Python 2, 'POST' is str (bytes), u'POST' is unicode
            prep = models.PreparedRequest()
            prep.prepare_method(u'POST')
            return 'py2_unicode_' + type(prep.method).__name__
    except Exception as e:
        return 'error_' + str(type(e).__name__)


def probe_20_unicode_method_in_session_prepare_request():
    """O02: Session.prepare_request with unicode method should produce byte string method"""
    from requests import sessions
    try:
        s = sessions.Session()
        req = sessions.Request(method=u'PUT', url='http://example.com')
        prep = s.prepare_request(req)
        return type(prep.method).__name__
    except Exception as e:
        return str(type(e).__name__)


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
