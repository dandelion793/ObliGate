def probe_01_bytes_method_decode():
    """O01: method parameter of type bytes should be decoded to string using UTF-8 before builtin_str.
    Tests that b'GET' becomes 'GET', not "b'GET'".
    """
    from requests.sessions import Session
    s = Session()
    # We need to observe the method handling in request() method
    # Since we can't directly access internal processing, we'll use prepare_request
    # which processes method and reveals the transformation
    from requests.models import Request
    req = Request(method=b'GET', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_02_string_method_preserved():
    """O02: string method parameters should preserve existing behavior.
    Tests that 'POST' remains 'POST'.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method='POST', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_03_none_method_preserved():
    """O03: None and other non-string/non-bytes method parameters should preserve existing behavior.
    Tests that None remains None.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=None, url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_04_bytes_get_correctly_decoded():
    """O04: binary strings like b'GET' should produce 'GET', not 'b\'GET\''. 
    Tests exact string value for b'GET'.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'GET', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method == 'GET'

def probe_05_normal_string_unchanged():
    """O05: normal string method parameters like 'GET' should not break.
    Tests that 'GET' remains 'GET' (not modified).
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method='GET', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_06_bytes_post_decoded():
    """O01 [A vs C vs D]: b'POST' should become 'POST', testing different byte inputs.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'POST', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_07_bytes_head_decoded():
    """O01 [A vs C vs D]: b'HEAD' should become 'HEAD'.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'HEAD', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_08_bytes_with_utf8_chars():
    """O01 [A vs C vs D]: b'G\xc3\x89T' (UTF-8 encoded 'GÉT') should become 'GÉT'.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'G\xc3\x89T', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_09_bytes_invalid_utf8():
    """O03 [A vs C vs D]: invalid UTF-8 bytes should raise UnicodeDecodeError in patches that decode.
    This distinguishes patches that do strict decoding vs those that use to_native_string.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    try:
        req = Request(method=b'GET\x80', url='http://example.com')
        prepared = s.prepare_request(req)
        return prepared.method
    except UnicodeDecodeError:
        return 'UnicodeDecodeError'
    except Exception as e:
        return type(e).__name__

def probe_10_builtin_str_on_int():
    """O03 [A vs B vs C vs D]: non-string/non-bytes like int(123) should go through builtin_str.
    Tests behavior with integer input.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=123, url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_11_builtin_str_on_float():
    """O03 [A vs B vs C vs D]: float should go through builtin_str.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=3.14, url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_12_builtin_str_on_bool():
    """O03 [A vs B vs C vs D]: bool should go through builtin_str.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=True, url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_13_to_native_string_available():
    """PRESERVE: to_native_string exists and works on strings in unchanged code.
    Tests that to_native_string is available and preserves str.
    """
    from requests.utils import to_native_string
    return to_native_string('test')

def probe_14_to_native_string_on_bytes():
    """PRESERVE: to_native_string on bytes should decode to str in Python 3.
    Tests baseline behavior of to_native_string.
    """
    from requests.utils import to_native_string
    return to_native_string(b'test')

def probe_15_builtin_str_available():
    """PRESERVE: builtin_str exists and works on strings.
    Tests that builtin_str is available and preserves str.
    """
    from requests.compat import builtin_str
    return builtin_str('test')

def probe_16_builtin_str_on_bytes():
    """PRESERVE: builtin_str on bytes produces string representation like "b'test'".
    This is the buggy behavior described in the issue.
    """
    from requests.compat import builtin_str
    return builtin_str(b'test')

def probe_17_method_uppercase_handling():
    """PRESERVE: method.upper() should work on resulting string.
    Tests that the final method is uppercase as expected.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'get', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_18_method_empty_bytes():
    """O01 [A vs C vs D]: b'' should become ''.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_19_method_unicode_string():
    """O02 [A vs B vs C vs D]: unicode string (in py2) or str (in py3) should be preserved.
    Uses a unicode literal that works in both Python 2 and 3.
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=u'PUT', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method

def probe_20_method_mixed_case_bytes():
    """O01 [A vs C vs D]: b'gEt' should become 'GET' after decoding and uppercasing.
    Tests the full flow: decode then upper().
    """
    from requests.sessions import Session
    s = Session()
    from requests.models import Request
    req = Request(method=b'gEt', url='http://example.com')
    prepared = s.prepare_request(req)
    return prepared.method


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
