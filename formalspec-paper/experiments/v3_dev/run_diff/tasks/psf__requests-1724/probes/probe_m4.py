# -*- coding: utf-8 -*-
"""
PROBES for Unicode method name handling in Python 2.7.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""

def probe_01_unicode_method_post():
    """O06: Unicode method names (e.g., u'POST') must be handled gracefully and converted to proper byte strings for HTTP transmission.
    O08: The HTTP method must remain uppercase after conversion (e.g., u'post' should become 'POST' as a byte string).
    """
    import requests
    # This should not raise UnicodeDecodeError and should succeed
    try:
        # We can't actually make a real request in probes, but we can test preparation
        # Create a Request with unicode method and check if preparation succeeds
        req = requests.Request(method=u'POST', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_02_unicode_method_post_lowercase():
    """O06: Unicode method names (e.g., u'post') must be handled gracefully and converted to proper byte strings for HTTP transmission.
    O08: The HTTP method must remain uppercase after conversion (e.g., u'post' should become 'POST' as a byte string).
    """
    import requests
    try:
        req = requests.Request(method=u'post', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_03_session_request_unicode_method():
    """O03: Session.request method should convert unicode method names to byte strings before creating the Request object.
    O03 [A vs others]: Patch A changes Session.request and prepare_request, while others only change models.py
    """
    import requests
    try:
        session = requests.Session()
        # This exercises the Session.request path with unicode method
        req = session.request(method=u'POST', url='http://example.com', allow_redirects=False)
        # We can't get the prepared request directly, but we can check if it gets created
        return {'success': True}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_04_api_request_unicode_method():
    """O03: Session.request method should convert unicode method names to byte strings before creating the Request object.
    This goes through the top-level api.request function which calls Session.request
    O03 [A vs others]: Patch A changes the Session.request call site, others don't
    """
    import requests
    try:
        # This goes through api.request -> Session.request -> prepare_request
        resp = requests.request(method=u'POST', url='http://example.com')
        return {'success': True}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_05_prepare_request_unicode_method():
    """O02: Session.prepare_request should ensure the method parameter is a byte string before passing to PreparedRequest.prepare().
    O02 [A vs others]: Patch A changes prepare_request to pass request.method unmodified, others don't
    """
    import requests
    try:
        req = requests.Request(method=u'POST', url='http://example.com')
        session = requests.Session()
        prep = session.prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_06_prepared_request_unicode_method():
    """O04: prepare_method in PreparedRequest should convert unicode method names to byte strings before calling .upper().
    O04 [all patches]: All patches modify the same line in models.py, so they should behave identically here
    """
    import requests
    try:
        prep = requests.PreparedRequest()
        # Directly call prepare_method with unicode
        prep.prepare_method(u'POST')
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_07_byte_string_method_preserved():
    """PRESERVE: Existing behavior with byte string method names (e.g., 'POST') must be preserved.
    This tests that normal ASCII strings still work identically
    """
    import requests
    try:
        req = requests.Request(method='POST', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_08_unicode_method_with_files():
    """O06: Unicode method names must be handled gracefully with files parameter (the original failing case).
    This reproduces the exact scenario from the bug report but without actual network I/O
    O06 [A vs others]: Patch A changes multiple layers, others only change models.py
    """
    import requests
    try:
        # Create a minimal files-like structure without actual file I/O
        # We just need to trigger the code path that causes the UnicodeDecodeError
        files = {u'file': b'test'}
        req = requests.Request(method=u'POST', url='http://example.com', files=files)
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_09_unicode_method_get():
    """O06: Unicode method names for other HTTP methods (GET, etc.)
    O08: Method must be uppercase after conversion
    """
    import requests
    try:
        req = requests.Request(method=u'get', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_10_none_method():
    """O05: Existing behavior with None method must be preserved (edge case)
    """
    import requests
    try:
        req = requests.Request(method=None, url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_11_unicode_method_with_special_chars():
    """O06: Unicode method names with non-ASCII characters (edge case for UTF-8 encoding)
    """
    import requests
    try:
        # u'PÓST' contains non-ASCII character
        req = requests.Request(method=u'PÓST', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_12_session_request_byte_string():
    """PRESERVE: Session.request with byte string method should work identically
    """
    import requests
    try:
        session = requests.Session()
        req = session.request(method='POST', url='http://example.com', allow_redirects=False)
        return {'success': True}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_13_api_request_byte_string():
    """PRESERVE: api.request with byte string method should work identically
    """
    import requests
    try:
        resp = requests.request(method='POST', url='http://example.com')
        return {'success': True}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_14_unicode_method_head():
    """O06: Unicode method names for HEAD method
    O08: Must be uppercase
    """
    import requests
    try:
        req = requests.Request(method=u'head', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_15_unicode_method_options():
    """O06: Unicode method names for OPTIONS method
    O08: Must be uppercase
    """
    import requests
    try:
        req = requests.Request(method=u'options', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_16_unicode_method_delete():
    """O06: Unicode method names for DELETE method
    O08: Must be uppercase
    """
    import requests
    try:
        req = requests.Request(method=u'delete', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_17_unicode_method_patch():
    """O06: Unicode method names for PATCH method
    O08: Must be uppercase
    """
    import requests
    try:
        req = requests.Request(method=u'patch', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_18_empty_unicode_method():
    """O06: Empty unicode method string edge case
    """
    import requests
    try:
        req = requests.Request(method=u'', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_19_unicode_method_with_numbers():
    """O06: Unicode method with numbers/other characters
    """
    import requests
    try:
        req = requests.Request(method=u'POST123', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


def probe_20_unicode_method_mixed_case():
    """O06: Unicode method with mixed case
    O08: Must be uppercase after conversion
    """
    import requests
    try:
        req = requests.Request(method=u'pOsT', url='http://example.com')
        prep = requests.Session().prepare_request(req)
        return {'method_type': type(prep.method).__name__, 'method_value': prep.method}
    except Exception as e:
        return {'error': type(e).__name__, 'message': str(e)}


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
