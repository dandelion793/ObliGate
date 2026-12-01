def probe_01_merge_session_none_removes_key():
    """O01: merge_setting removes keys from merged dict when session_setting has None value for that key.
    Tests session headers with None value being removed during merge.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session_setting has None for Accept-Encoding, request_setting is empty
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    # Observe whether Accept-Encoding is present (should be absent)
    return {'Accept-Encoding' in result, 'User-Agent' in result, len(result)}


def probe_02_merge_request_none_returns_request():
    """O02: merge_setting preserves existing behavior where request_setting being None returns request_setting.
    O02 [A vs B vs C vs D]: All patches preserve this, but unchanged code does too - verify baseline.
    """
    from requests.sessions import merge_setting
    
    # request_setting is None, session_setting is non-None
    result = merge_setting(None, {'User-Agent': 'test'})
    
    return result


def probe_03_merge_request_none_values_remove_keys():
    """O03: merge_setting preserves existing behavior where request_setting having None values removes those keys.
    O03 [A vs C]: Patch A iterates over request_setting.items() (original), Patch C iterates over merged_setting.items()
    but filters during construction. This affects behavior when session has keys that request overrides with None.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session has Accept-Encoding: gzip, request sets it to None
    session_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip', 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'Accept-Encoding' in result, 'User-Agent' in result, result.get('Accept-Encoding')}


def probe_04_session_headers_set_none_removes():
    """O04: Session.headers should allow setting a header value to None to remove that header.
    Tests direct assignment to session.headers[key] = None
    """
    import requests
    
    session = requests.Session()
    # Set Accept-Encoding to None
    session.headers['Accept-Encoding'] = None
    
    # Observe internal state of headers
    headers_dict = dict(session.headers)
    
    return {'Accept-Encoding' in headers_dict, 'User-Agent' in headers_dict, len(headers_dict)}


def probe_05_accept_encoding_not_sent():
    """O05: Setting session.headers['Accept-Encoding'] = None should prevent it from being sent.
    Uses prepare_request to observe actual prepared headers.
    """
    import requests
    from requests.models import Request
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Prepare a request and inspect its headers
    req = Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Observe prepared headers
    headers_dict = dict(prep.headers)
    
    return {'Accept-Encoding' in headers_dict, 'User-Agent' in headers_dict, headers_dict.get('Accept-Encoding')}


def probe_06_merge_session_none_with_request_non_none():
    """O01 [C vs others]: Patch C filters session_setting during construction, while others only filter after update.
    When session has None and request has non-None for same key, behavior differs.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # session has Accept-Encoding: None, request has Accept-Encoding: identity
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'session'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'identity', 'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'Accept-Encoding' in result, 'User-Agent' in result, 'Content-Type' in result, result.get('Accept-Encoding')}


def probe_07_merge_session_none_with_request_none():
    """O01 & O03 [C vs others]: When both session and request set same key to None, behavior differs.
    Patch C removes during construction and then handles request None separately.
    Others only handle request None in the loop.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    # Both set Accept-Encoding to None
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'User-Agent': 'session'})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': None, 'Content-Type': 'text/plain'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'Accept-Encoding' in result, 'User-Agent' in result, 'Content-Type' in result}


def probe_08_merge_empty_dicts():
    """PRESERVE: merge_setting with empty dicts should behave consistently across patches.
    Tests edge case of empty mappings.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    result = merge_setting(CaseInsensitiveDict({}), CaseInsensitiveDict({}))
    
    return len(result)


def probe_09_merge_non_dict_settings():
    """PRESERVE: merge_setting with non-dict settings should return request_setting (line 41-45 logic).
    Verifies unchanged behavior for non-mapping types.
    """
    from requests.sessions import merge_setting
    
    # request_setting is None, session_setting is string
    result = merge_setting(None, "verify")
    
    return result


def probe_10_merge_verify_bool():
    """PRESERVE: merge_setting with boolean/other non-dict settings should bypass merging logic.
    Tests verification setting merging.
    """
    from requests.sessions import merge_setting
    
    result = merge_setting(True, False)
    
    return result


def probe_11_session_headers_case_insensitive_set():
    """O04 [A vs C]: Case-insensitive behavior when setting None - test with mixed case keys.
    """
    import requests
    
    session = requests.Session()
    # Set with different case
    session.headers['accept-encoding'] = None
    
    headers_dict = dict(session.headers)
    
    return {'Accept-Encoding' in headers_dict, 'accept-encoding' in headers_dict, len(headers_dict)}


def probe_12_prepare_request_with_session_none_header():
    """O05 [C vs others]: How prepared request handles session None header when request also provides headers.
    """
    import requests
    from requests.models import Request
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Request provides its own headers including Accept-Encoding
    req = Request('GET', 'http://example.com', headers={'Accept-Encoding': 'identity'})
    prep = session.prepare_request(req)
    
    headers_dict = dict(prep.headers)
    
    return {'Accept-Encoding' in headers_dict, headers_dict.get('Accept-Encoding')}


def probe_13_merge_setting_none_session_non_none_request():
    """O01 [D vs others]: Patch D changes comment but not logic - verify it behaves like original.
    Test session None with non-None request for same key.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'Accept-Encoding': None})
    request_headers = CaseInsensitiveDict({'Accept-Encoding': 'gzip'})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'Accept-Encoding' in result, result.get('Accept-Encoding')}


def probe_14_session_headers_del_vs_none():
    """PRESERVE: Verify that del session.headers[key] still works as before (baseline behavior).
    """
    import requests
    
    session = requests.Session()
    del session.headers['Accept-Encoding']
    
    headers_dict = dict(session.headers)
    
    return {'Accept-Encoding' in headers_dict, len(headers_dict)}


def probe_15_merge_setting_none_request_none_session():
    """O02 & O03 [A vs C]: When request_setting is None but session_setting has None values,
    behavior should be request_setting (None) per O02, regardless of session None values.
    """
    from requests.sessions import merge_setting
    
    result = merge_setting(None, {'Accept-Encoding': None})
    
    return result


def probe_16_session_headers_iterate_after_none_set():
    """O04: After setting header to None, iteration should not include that key.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Convert to list to observe iteration order/content
    headers_list = list(session.headers.items())
    
    return len(headers_list)


def probe_17_merge_setting_nested_none():
    """O01: Test with nested structures - though headers are flat, test robustness with complex keys.
    """
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    
    session_headers = CaseInsensitiveDict({'X-Custom': None, 'User-Agent': 'test'})
    request_headers = CaseInsensitiveDict({})
    
    result = merge_setting(request_headers, session_headers, dict_class=CaseInsensitiveDict)
    
    return {'X-Custom' in result, 'User-Agent' in result}


def probe_18_prepare_request_no_accept_encoding():
    """O05: Final end-to-end check - prepared request should not have Accept-Encoding when session sets it to None.
    """
    import requests
    
    session = requests.Session()
    session.headers['Accept-Encoding'] = None
    
    # Make a real prepared request
    req = requests.Request('GET', 'http://example.com')
    prep = session.prepare_request(req)
    
    # Check actual headers dict
    headers = dict(prep.headers)
    
    return {
        'Accept-Encoding' in headers,
        'User-Agent' in headers,
        'Accept' in headers,
        len(headers)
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
