def probe_01_setitem_none_deletes_key():
    """O01: __setitem__ in CaseInsensitiveDict deletes key when value is None."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    d['Accept-Encoding'] = None
    return 'Accept-Encoding' in d

def probe_02_setitem_none_empty_dict():
    """O01: __setitem__ in CaseInsensitiveDict deletes key when value is None on empty dict."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = None
    return 'Accept-Encoding' in d

def probe_03_setitem_none_preserves_other_keys():
    """O01: __setitem__ in CaseInsensitiveDict deletes only the specified key when value is None."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    d['User-Agent'] = 'test'
    d['Accept-Encoding'] = None
    return sorted(d.keys())

def probe_04_setitem_none_deletes_from_store():
    """O01: __setitem__ in CaseInsensitiveDict deletes the key from the store when value is None."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    d['Accept-Encoding'] = None
    return 'accept-encoding' in d._store

def probe_05_cid_update_with_none():
    """O01: CaseInsensitiveDict.update with a dict containing None values deletes those keys."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    d.update({'Accept-Encoding': None})
    return 'Accept-Encoding' in d

def probe_06_cid_init_with_none():
    """O01: CaseInsensitiveDict initialization with a dict containing None values deletes those keys."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict({'Accept-Encoding': None})
    return 'Accept-Encoding' in d

def probe_07_session_header_none_removes():
    """O02: Setting a session default header to None removes it from session.headers."""
    import requests
    s = requests.Session()
    s.headers['Accept-Encoding'] = None
    return 'Accept-Encoding' in s.headers

def probe_08_session_header_none_not_in_prepared():
    """O02: Setting a session default header to None removes it from prepared request headers."""
    import requests
    s = requests.Session()
    s.headers['Accept-Encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = s.prepare_request(req)
    return 'Accept-Encoding' in prep.headers

def probe_09_merge_setting_request_none():
    """O03: Removing a session-level header via a request-level header set to None works."""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    session_setting = CaseInsensitiveDict({'FOO': 'bar'})
    request_setting = CaseInsensitiveDict({'FOO': None})
    result = merge_setting(request_setting, session_setting, dict_class=CaseInsensitiveDict)
    return 'FOO' in result

def probe_10_merge_setting_request_none_case_insensitive():
    """O03: Removing a session-level header via a request-level header set to None is case-insensitive."""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    session_setting = CaseInsensitiveDict({'Foo': 'bar'})
    request_setting = CaseInsensitiveDict({'foo': None})
    result = merge_setting(request_setting, session_setting, dict_class=CaseInsensitiveDict)
    return 'foo' in result

def probe_11_merge_setting_request_none_not_in_session():
    """O03: Removing a non-existent session-level header via a request-level header set to None does not raise KeyError."""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    session_setting = CaseInsensitiveDict({'FOO': 'bar'})
    request_setting = CaseInsensitiveDict({'BAZ': None})
    result = merge_setting(request_setting, session_setting, dict_class=CaseInsensitiveDict)
    return 'BAZ' in result

def probe_12_session_header_none_decrements_length():
    """O04: After session.headers['Accept-Encoding'] = None, the length of session.headers decreases."""
    import requests
    s = requests.Session()
    initial_len = len(s.headers)
    s.headers['Accept-Encoding'] = None
    return len(s.headers) < initial_len

def probe_13_session_header_none_get_default():
    """O04: After session.headers['Accept-Encoding'] = None, session.headers.get('Accept-Encoding', 'MISSING') returns 'MISSING'."""
    import requests
    s = requests.Session()
    s.headers['Accept-Encoding'] = None
    return s.headers.get('Accept-Encoding', 'MISSING')

def probe_14_session_header_none_string_not_sent():
    """O05: The literal string 'None' must not be sent as a header value when a session header is set to None."""
    import requests
    s = requests.Session()
    s.headers['Accept-Encoding'] = None
    req = requests.Request('GET', 'http://example.com')
    prep = s.prepare_request(req)
    return None in prep.headers.values()

def probe_15_preserve_setitem_normal_value():
    """PRESERVE: CaseInsensitiveDict setitem with normal string value works."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    return d['Accept-Encoding']

def probe_16_preserve_case_insensitivity():
    """PRESERVE: CaseInsensitiveDict case insensitivity for getting items."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept'] = 'application/json'
    return d['aCCEPT']

def probe_17_preserve_merge_setting_no_none():
    """PRESERVE: merge_setting without None values merges correctly."""
    from requests.sessions import merge_setting
    from requests.structures import CaseInsensitiveDict
    session_setting = CaseInsensitiveDict({'FOO': 'bar'})
    request_setting = CaseInsensitiveDict({'BAZ': 'qux'})
    result = merge_setting(request_setting, session_setting, dict_class=CaseInsensitiveDict)
    return sorted(result.items())

def probe_18_preserve_session_default_headers():
    """PRESERVE: Session has default headers on creation."""
    import requests
    s = requests.Session()
    return 'Accept-Encoding' in s.headers

def probe_19_preserve_delitem():
    """PRESERVE: CaseInsensitiveDict delitem works."""
    from requests.structures import CaseInsensitiveDict
    d = CaseInsensitiveDict()
    d['Accept-Encoding'] = 'gzip'
    del d['Accept-Encoding']
    return 'Accept-Encoding' in d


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
