def probe_01_bytes_method_decoding():
    """O01: request method should decode bytes method parameter to string using UTF-8 encoding when the method parameter is of type bytes"""
    from requests.sessions import Session
    s = Session()
    # We need to observe what happens when a bytes method is passed to request()
    # Since we can't directly observe the internal method processing without patching,
    # we'll create a mock that captures the method value after processing
    # But since probes must be pure observation, we'll use the public API and check behavior
    # However, the requirement is about internal handling - so we need to test via prepare_request
    # which calls prepare_method on PreparedRequest, which processes the method
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    return p.method

def probe_02_str_method_preserved():
    """O02: request method should preserve existing behavior for string method parameters"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('GET')
    return p.method

def probe_03_none_method_preserved():
    """O03: request method should preserve existing behavior for None and other non-string/non-bytes method parameters"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(None)
    return p.method

def probe_04_bytes_get_to_string():
    """O04: method parameter handling should work correctly with binary strings like b'GET' to produce 'GET' instead of 'b\'GET\''"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    return p.method

def probe_05_normal_str_unchanged():
    """O05: change should not break existing functionality for normal string method parameters like 'GET' or 'POST'"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('POST')
    return p.method

def probe_06_bytes_post_to_string():
    """O01, O04: Test bytes POST method decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'POST')
    return p.method

def probe_07_bytes_put_to_string():
    """O01, O04: Test bytes PUT method decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'PUT')
    return p.method

def probe_08_bytes_delete_to_string():
    """O01, O04: Test bytes DELETE method decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'DELETE')
    return p.method

def probe_09_bytes_head_to_string():
    """O01, O04: Test bytes HEAD method decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'HEAD')
    return p.method

def probe_10_bytes_options_to_string():
    """O01, O04: Test bytes OPTIONS method decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'OPTIONS')
    return p.method

def probe_11_empty_bytes_method():
    """O01, O04: Test empty bytes method b''"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'')
    return p.method

def probe_12_unicode_bytes_method():
    """O01, O04: Test bytes method with unicode content b'GET' (UTF-8 encoded)"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'GET')
    return p.method

def probe_13_int_method_preserved():
    """O03: Test integer method parameter (should be preserved as-is, though likely will cause error later)"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(123)
    return p.method

def probe_14_float_method_preserved():
    """O03: Test float method parameter"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(123.45)
    return p.method

def probe_15_list_method_preserved():
    """O03: Test list method parameter"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(['GET'])
    return p.method

def probe_16_uppercase_bytes_method():
    """O01, O04: Test bytes method that needs uppercasing after decoding"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'get')
    return p.method

def probe_17_mixed_case_bytes_method():
    """O01, O04: Test mixed case bytes method"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(b'Get')
    return p.method

def probe_18_utf8_non_ascii_bytes():
    """O01: Test bytes method with UTF-8 non-ASCII characters"""
    from requests.models import PreparedRequest
    # b'GÉT' in UTF-8
    p = PreparedRequest()
    p.prepare_method(b'G\xc3\x89T')
    return p.method

def probe_19_none_after_prepare():
    """PRESERVE: Test that None method remains None after prepare_method (existing behavior)"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method(None)
    return p.method

def probe_20_str_after_prepare():
    """PRESERVE: Test that str method remains str after prepare_method (existing behavior)"""
    from requests.models import PreparedRequest
    p = PreparedRequest()
    p.prepare_method('GET')
    return type(p.method).__name__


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
