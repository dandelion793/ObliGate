import requests


def probe_01_set_none_header():
    """O03: Setting session.headers[key] = None should prevent sending that header"""
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    # Observe what headers would be sent in a prepared request
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_02_del_header_works():
    """PRESERVE: del session.headers[key] should remove the header"""
    session = requests.Session()
    del session.headers['Accept-Encoding']
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_03_default_headers_present():
    """PRESERVE: Default headers should be present initially"""
    session = requests.Session()
    return dict(session.headers)


def probe_04_set_none_to_existing_header():
    """O03: Setting an existing header to None should remove it from transmission"""
    session = requests.Session()
    # First set a custom value
    session.headers['User-Agent'] = 'test-agent'
    # Then set to None
    session.headers['User-Agent'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_05_set_none_to_nonexistent_header():
    """O03: Setting a non-existent header to None should have no effect (no KeyError)"""
    session = requests.Session()
    try:
        session.headers['X-Nonexistent'] = None
        req = requests.Request('GET', 'http://example.com')
        prep = session.prepare_request(req)
        return dict(prep.headers)
    except Exception as e:
        return type(e).__name__


def probe_06_case_insensitive_none_setting():
    """O03: Case-insensitive header setting to None should work"""
    session = requests.Session()
    session.headers['accept-encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_07_multiple_none_settings():
    """O03: Setting multiple headers to None should remove all of them"""
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    session.headers['User-Agent'] = None
    session.headers['Connection'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_08_none_vs_empty_string():
    """O03: Setting to None should differ from setting to empty string"""
    # Test None behavior
    session1 = requests.Session()
    session1.headers['Accept-Encoding'] = None
    req1 = requests.Request('GET', 'http://example.com')
    prep1 = session1.prepare_request(req1)
    
    # Test empty string behavior
    session2 = requests.Session()
    session2.headers['Accept-Encoding'] = ''
    req2 = requests.Request('GET', 'http://example.com')
    prep2 = session2.prepare_request(req2)
    
    return {
        'none_headers': dict(prep1.headers),
        'empty_string_headers': dict(prep2.headers)
    }


def probe_09_none_in_merge_setting():
    """O03: merge_setting should remove keys set to None in session headers"""
    # This tests the merge_setting function directly with session headers scenario
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Simulate session headers with None value
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    return dict(result)


def probe_10_none_in_case_insensitive_dict():
    """PRESERVE: CaseInsensitiveDict should store None values when set"""
    from requests.structures import CaseInsensitiveDict
    cid = CaseInsensitiveDict()
    cid['Accept-Encoding'] = None
    return {'stored_value': cid['Accept-Encoding'], 'has_key': 'Accept-Encoding' in cid}


def probe_11_none_after_preparation():
    """O03: PreparedRequest headers should not contain keys set to None in session"""
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    session.headers['Custom-Header'] = 'present'
    
    req = requests.Request('GET', 'http://example.com', headers={'X-Request': 'value'})
    prep = session.prepare_request(req)
    
    # Check if Accept-Encoding is absent and others are present
    headers_dict = dict(prep.headers)
    return {
        'accept_encoding_absent': 'Accept-Encoding' not in headers_dict,
        'custom_header_present': 'Custom-Header' in headers_dict,
        'request_header_present': 'X-Request' in headers_dict,
        'all_headers': headers_dict
    }


def probe_12_none_with_special_chars():
    """O03: Setting header with special characters to None should work"""
    session = requests.Session()
    session.headers['X-Custom-Header'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_13_none_in_subclass():
    """PRESERVE: Session subclass should inherit the header behavior"""
    class CustomSession(requests.Session):
        pass
    
    session = CustomSession()
    session.headers['Accept-Encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_14_none_vs_false():
    """O03: Setting to None should differ from setting to False"""
    # Test None behavior
    session1 = requests.Session()
    session1.headers['Accept-Encoding'] = None
    req1 = requests.Request('GET', 'http://example.com')
    prep1 = session1.prepare_request(req1)
    
    # Test False behavior
    session2 = requests.Session()
    session2.headers['Accept-Encoding'] = False
    req2 = requests.Request('GET', 'http://example.com')
    prep2 = session2.prepare_request(req2)
    
    return {
        'none_headers': dict(prep1.headers),
        'false_headers': dict(prep2.headers)
    }


def probe_15_none_in_request_vs_session():
    """O03: Setting None in request headers should override session headers"""
    session = requests.Session()
    session.headers['Accept-Encoding'] = 'gzip, deflate'
    
    # Request header sets it to None
    req = requests.Request('GET', 'http://example.com', headers={'Accept-Encoding': None})
    prep = session.prepare_request(req)
    
    return dict(prep.headers)


def probe_16_none_with_unicode_key():
    """O03: Setting Unicode header key to None should work"""
    session = requests.Session()
    session.headers[u'Accept-Encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_17_none_in_empty_session():
    """O03: Setting None in freshly created session should work"""
    session = requests.Session()
    # Clear all default headers first
    for key in list(session.headers.keys()):
        del session.headers[key]
    session.headers['Test-Header'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_18_none_and_then_reassign():
    """O03: Setting to None then reassigning should work correctly"""
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    # Now reassign to a real value
    session.headers['Accept-Encoding'] = 'gzip'
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


def probe_19_none_in_case_insensitive_operations():
    """O03: Case-insensitive operations should handle None consistently"""
    from requests.structures import CaseInsensitiveDict
    cid = CaseInsensitiveDict()
    cid['Accept-Encoding'] = None
    # Test case-insensitive get
    return {
        'get_upper': cid.get('ACCEPT-ENCODING'),
        'get_lower': cid.get('accept-encoding'),
        'in_upper': 'ACCEPT-ENCODING' in cid,
        'in_lower': 'accept-encoding' in cid,
        'keys': list(cid.keys())
    }


def probe_20_none_with_iterative_setting():
    """O03: Multiple None assignments should not cause errors"""
    session = requests.Session()
    for _ in range(3):
        session.headers['Accept-Encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    return dict(prep.headers)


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
