def probe_01_merge_setting_session_none_removes_key():
    """O01: merge_setting should remove keys from merged dict when session_setting has None value for that key"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session_setting has None for 'Accept-Encoding', request_setting has it as 'gzip'
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Should not contain 'Accept-Encoding' because session set it to None
    # Should contain 'User-Agent' from session and 'Content-Type' from request
    return {
        'has_accept_encoding': 'Accept-Encoding' in result,
        'user_agent': result.get('User-Agent'),
        'content_type': result.get('Content-Type')
    }


def probe_02_merge_setting_request_none_returns_session():
    """O02: merge_setting should preserve existing behavior where request_setting being None returns session_setting"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'User-Agent': 'test', 'Accept': 'application/json'})
    
    result = merge_setting(None, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'result_is_session': result is session_headers,
        'user_agent': result.get('User-Agent'),
        'accept': result.get('Accept')
    }


def probe_03_merge_setting_request_dict_with_none_removes_keys():
    """O03: merge_setting should preserve existing behavior where request_setting having None values removes those keys"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'has_accept_encoding': 'Accept-Encoding' in result,
        'user_agent': result.get('User-Agent'),
        'content_type': result.get('Content-Type')
    }


def probe_04_session_headers_set_none_removes_header():
    """O04: Session.headers should allow setting a header value to None to remove that header"""
    from requests.sessions import Session
    from requests.structures import CaseInsensitiveDict
    
    session = Session()
    # Set Accept-Encoding to None - should remove it from headers
    session.headers['Accept-Encoding'] = None
    
    # Check internal state
    return {
        'has_accept_encoding': 'Accept-Encoding' in session.headers,
        'accept_encoding_value': session.headers.get('Accept-Encoding') if 'Accept-Encoding' in session.headers else None
    }


def probe_05_session_headers_none_prevents_sending():
    """O05: Setting session.headers['Accept-Encoding'] = None should prevent sending Accept-Encoding header"""
    from requests.sessions import Session
    from requests.models import Request, PreparedRequest
    
    session = Session()
    # Remove Accept-Encoding from session headers
    session.headers['Accept-Encoding'] = None
    
    # Create a request and prepare it
    req = Request(method='GET', url='http://example.com')
    prep = session.prepare_request(req)
    
    # Check if Accept-Encoding is present in prepared headers
    return {
        'has_accept_encoding': 'Accept-Encoding' in prep.headers,
        'headers_keys': list(prep.headers.keys()) if hasattr(prep.headers, 'keys') else []
    }


def probe_06_merge_setting_non_dict_preserves_request():
    """PRESERVE: merge_setting should bypass dictionary merging for non-dict values (e.g., verify)"""
    from requests.sessions import merge_setting
    
    # Test with boolean values (non-Mapping)
    session_verify = True
    request_verify = False
    
    result = merge_setting(request_verify, session_verify)
    
    return {
        'result': result,
        'is_bool': isinstance(result, bool),
        'equals_request': result == request_verify
    }


def probe_07_merge_setting_session_none_with_empty_request():
    """PRESERVE: merge_setting with session_setting=None should return request_setting even if empty"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = None
    request_headers = CaseInsensitiveDict({})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'result_is_request': result is request_headers,
        'is_empty': len(result) == 0
    }


def probe_08_session_headers_case_insensitive_behavior():
    """PRESERVE: Session.headers should maintain case-insensitive behavior after None assignment"""
    from requests.sessions import Session
    from requests.structures import CaseInsensitiveDict
    
    session = Session()
    # Set with mixed case
    session.headers['aCCEPT-eNcODiNG'] = None
    
    # Check with different case variations
    return {
        'lowercase_check': 'accept-encoding' in session.headers,
        'uppercase_check': 'ACCEPT-ENCODING' in session.headers,
        'mixed_case_check': 'aCCEPT-eNcODiNG' in session.headers
    }


def probe_09_merge_setting_nested_none_handling():
    """O01: merge_setting should handle None in nested dictionaries correctly"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Test with more complex scenario: session has None, request has value
    session_headers = CaseInsensitiveDict({
        'Accept-Encoding': None,
        'User-Agent': 'session-agent',
        'Cache-Control': 'no-cache'
    })
    request_headers = CaseInsensitiveDict({
        'Accept-Encoding': 'gzip, deflate',
        'Authorization': 'Bearer token'
    })
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'has_accept_encoding': 'Accept-Encoding' in result,
        'user_agent': result.get('User-Agent'),
        'cache_control': result.get('Cache-Control'),
        'authorization': result.get('Authorization')
    }


def probe_10_session_headers_default_initialization():
    """PRESERVE: Session.headers should initialize with default_headers containing Accept-Encoding"""
    from requests.sessions import Session
    from requests.utils import default_headers
    
    session = Session()
    
    # Check that default headers include Accept-Encoding initially
    default = default_headers()
    return {
        'default_has_accept_encoding': 'Accept-Encoding' in default,
        'session_has_accept_encoding': 'Accept-Encoding' in session.headers,
        'default_value': default.get('Accept-Encoding'),
        'session_value': session.headers.get('Accept-Encoding')
    }


def probe_11_merge_setting_request_none_with_none_values():
    """O02/O03: merge_setting with request_setting=None should return session_setting even when session has None values"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    
    result = merge_setting(None, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'result_is_session': result is session_headers,
        'has_accept_encoding': 'Accept-Encoding' in result,
        'user_agent': result.get('User-Agent')
    }


def probe_12_session_headers_del_vs_none_equivalence():
    """O04/O05: Setting to None should have same effect as del for header removal"""
    from requests.sessions import Session
    from requests.structures import CaseInsensitiveDict
    
    # Test both approaches
    session1 = Session()
    session1.headers['Accept-Encoding'] = None
    
    session2 = Session()
    del session2.headers['Accept-Encoding']
    
    # Compare resulting headers
    return {
        'session1_has_accept_encoding': 'Accept-Encoding' in session1.headers,
        'session2_has_accept_encoding': 'Accept-Encoding' in session2.headers,
        'session1_keys': sorted(k.lower() for k in session1.headers.keys()),
        'session2_keys': sorted(k.lower() for k in session2.headers.keys())
    }


def probe_13_merge_setting_case_insensitive_none_removal():
    """O01: merge_setting should remove keys case-insensitively when session_setting has None"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Session sets 'aCCEPT-eNcODiNG' to None
    session_headers = CaseInsensitiveDict({'aCCEPT-eNcODiNG': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'has_accept_encoding': 'Accept-Encoding' in result or 'accept-encoding' in result,
        'user_agent': result.get('User-Agent'),
        'content_type': result.get('Content-Type')
    }


def probe_14_session_headers_multiple_none_assignments():
    """O04: Multiple None assignments to same header should remain removed"""
    from requests.sessions import Session
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    session.headers['Accept-Encoding'] = None  # Second assignment
    
    return {
        'has_accept_encoding_after_double_none': 'Accept-Encoding' in session.headers
    }


def probe_15_merge_setting_empty_dicts():
    """PRESERVE: merge_setting should handle empty dictionaries correctly"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({})
    request_headers = CaseInsensitiveDict({})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'result_is_empty': len(result) == 0,
        'result_type': type(result).__name__
    }


def probe_16_session_headers_none_vs_string_none():
    """O05: Setting to None should not be confused with string 'None'"""
    from requests.sessions import Session
    from requests.structures import CaseInsensitiveDict
    
    session = Session()
    # First set to string 'None'
    session.headers['Accept-Encoding'] = 'None'
    string_none_value = session.headers.get('Accept-Encoding')
    
    # Then set to actual None
    session.headers['Accept-Encoding'] = None
    none_value = 'Accept-Encoding' in session.headers
    
    return {
        'string_none_value': string_none_value,
        'none_still_present': none_value
    }


def probe_17_merge_setting_mixed_case_session_none():
    """O01: merge_setting should handle mixed-case keys with None values correctly"""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'uSer-AgEnT': None, 'Content-Type': 'application/json'})
    request_headers = CaseInsensitiveDict({'User-Agent': 'test-agent', 'Accept': 'text/html'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {
        'has_user_agent': 'User-Agent' in result or 'uSer-AgEnT' in result,
        'content_type': result.get('Content-Type'),
        'accept': result.get('Accept')
    }


def probe_18_session_headers_none_inheritance():
    """O04: Session.headers None assignment should affect all subsequent requests"""
    from requests.sessions import Session
    
    session = Session()
    session.headers['Accept-Encoding'] = None
    
    # Make two requests and check headers
    req1 = session.prepare_request(type('Request', (), {'method': 'GET', 'url': 'http://a.com', 'headers': {}})())
    req2 = session.prepare_request(type('Request', (), {'method': 'POST', 'url': 'http://b.com', 'headers': {}})())
    
    return {
        'req1_has_accept_encoding': 'Accept-Encoding' in req1.headers,
        'req2_has_accept_encoding': 'Accept-Encoding' in req2.headers,
        'req1_headers': list(req1.headers.keys()),
        'req2_headers': list(req2.headers.keys())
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
