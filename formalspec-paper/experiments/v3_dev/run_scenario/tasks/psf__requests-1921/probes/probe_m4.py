import tempfile
import os
import sys
from io import StringIO

def probe_01_merge_setting_session_none_removes_key():
    """O01: merge_setting should remove keys from merged dict when session_setting has None value for that key"""
    # Import inside function to avoid issues with missing modules in some patches
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Simulate session headers with Accept-Encoding=None and request headers empty
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Content-Type': 'application/json'})
    
    # This should merge but remove Accept-Encoding because session has None for it
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Return whether Accept-Encoding is present (should be absent)
    return 'Accept-Encoding' not in result

def probe_02_merge_setting_request_none_returns_request():
    """O02: merge_setting should preserve existing behavior where request_setting being None returns request_setting"""
    from requests.sessions import merge_setting
    
    # When request_setting is None, should return request_setting (i.e., None)
    result = merge_setting(None, {'User-Agent': 'test'})
    return result is None

def probe_03_merge_setting_request_dict_none_removes_keys():
    """O03: merge_setting should preserve existing behavior where request_setting having None values removes those keys"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # request_setting has None value, should remove that key from merged result
    session_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'Content-Type': 'application/json'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Accept-Encoding should be removed, Content-Type should remain
    return {'Accept-Encoding': False, 'Content-Type': True} == {
        'Accept-Encoding': 'Accept-Encoding' in result,
        'Content-Type': 'Content-Type' in result
    }

def probe_04_session_headers_set_none_removes_header():
    """O04: Session.headers should allow setting a header value to None to remove that header"""
    from requests.sessions import Session
    
    session = Session()
    # Set Accept-Encoding to None - this should remove it from headers
    session.headers['Accept-Encoding'] = None
    
    # Check if Accept-Encoding is no longer in the headers
    return 'Accept-Encoding' not in session.headers

def probe_05_session_accept_encoding_none_not_sent():
    """O05: Setting session.headers['Accept-Encoding'] = None should prevent sending it"""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    
    # Create a request and prepare it to see what headers are set
    req = session.prepare_request(
        # Use minimal Request object that works with prepare_request
        type('Request', (), {
            'method': 'GET',
            'url': 'http://example.com',
            'headers': {},
            'files': {},
            'data': {},
            'params': {},
            'auth': None,
            'cookies': {},
            'hooks': {}
        })()
    )
    
    # Check if Accept-Encoding is in the prepared request headers
    return 'Accept-Encoding' not in req.headers

def probe_06_session_headers_del_works_preserve():
    """PRESERVE: del session.headers['Accept-Encoding'] should continue to work"""
    from requests.sessions import Session
    
    session = Session()
    # First ensure it's present
    if 'Accept-Encoding' not in session.headers:
        session.headers['Accept-Encoding'] = 'gzip'
    
    # Then delete it
    del session.headers['Accept-Encoding']
    
    # Should be absent after deletion
    return 'Accept-Encoding' not in session.headers

def probe_07_session_headers_none_value_string():
    """PRESERVE: Setting to None should not send string 'None' as value"""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    
    # Prepare a request to inspect headers
    req = session.prepare_request(
        type('Request', (), {
            'method': 'GET',
            'url': 'http://example.com',
            'headers': {},
            'files': {},
            'data': {},
            'params': {},
            'auth': None,
            'cookies': {},
            'hooks': {}
        })()
    )
    
    # If Accept-Encoding is present, check its value is not 'None'
    if 'Accept-Encoding' in req.headers:
        return req.headers['Accept-Encoding'] != 'None'
    else:
        return True  # Not present is correct

def probe_08_merge_setting_non_dict_preserve():
    """PRESERVE: Non-dict settings should bypass merging logic"""
    from requests.sessions import merge_setting
    
    # When settings are not mappings, should return request_setting directly
    result = merge_setting('custom-verify', True)
    return result == 'custom-verify'

def probe_09_session_headers_case_insensitive_set_none():
    """O04: Session.headers should handle case-insensitive setting to None"""
    from requests.sessions import Session
    
    session = Session()
    # Set using different case
    session.headers['accept-encoding'] = None
    
    # Should be removed regardless of case
    return 'Accept-Encoding' not in session.headers and 'accept-encoding' not in session.headers

def probe_10_session_headers_multiple_none_settings():
    """O01/O04: Multiple headers set to None should all be removed"""
    from requests.sessions import Session
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    session.headers['User-Agent'] = None
    
    # Both should be absent
    return ('Accept-Encoding' not in session.headers and 
            'User-Agent' not in session.headers)

def probe_11_merge_setting_session_none_with_empty_request():
    """O01: merge_setting with session_setting having None and empty request_setting"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Accept-Encoding should be removed, User-Agent should remain
    return {'Accept-Encoding': False, 'User-Agent': True} == {
        'Accept-Encoding': 'Accept-Encoding' in result,
        'User-Agent': 'User-Agent' in result
    }

def probe_12_session_headers_none_after_initialization():
    """O05: Setting None on newly created session headers should work immediately"""
    from requests.sessions import Session
    
    session = Session()
    # Clear any default Accept-Encoding by setting to None
    session.headers['Accept-Encoding'] = None
    
    # Verify it's gone from the initial headers
    return 'Accept-Encoding' not in session.headers

def probe_13_merge_setting_request_none_with_session_dict():
    """O02: merge_setting with request_setting=None and session_setting=dict should return None"""
    from requests.sessions import merge_setting
    
    result = merge_setting(None, {'User-Agent': 'test', 'Accept-Encoding': 'gzip'})
    return result is None

def probe_14_session_headers_none_in_prepared_request():
    """O05: Prepared request should not contain Accept-Encoding when set to None on session"""
    from requests.sessions import Session
    from requests.models import PreparedRequest
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    
    # Create minimal request and prepare it
    req_obj = type('Request', (), {
        'method': 'POST',
        'url': 'http://example.com',
        'headers': {},
        'files': {},
        'data': {},
        'params': {},
        'auth': None,
        'cookies': {},
        'hooks': {}
    })()
    
    prep_req = session.prepare_request(req_obj)
    
    # The prepared request headers should not have Accept-Encoding
    return 'Accept-Encoding' not in prep_req.headers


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
