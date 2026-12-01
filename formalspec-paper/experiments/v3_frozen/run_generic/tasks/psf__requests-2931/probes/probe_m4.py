# probes.py

def probe_01_bytes_input_returns_unchanged():
    """O01: _encode_params returns bytes input unchanged"""
    from requests.models import RequestEncodingMixin
    data = b"hello world"
    result = RequestEncodingMixin._encode_params(data)
    return result

def probe_02_str_input_calls_to_native_string():
    """O02: _encode_params calls to_native_string on str input"""
    from requests.models import RequestEncodingMixin
    from requests.utils import to_native_string
    # We'll check if the result is what to_native_string would produce
    data = "hello world"
    result = RequestEncodingMixin._encode_params(data)
    expected = to_native_string(data)
    return (result == expected, type(result).__name__)

def probe_03_unicode_string_encoded_as_utf8_bytes():
    """O03: _encode_params handles unicode strings correctly (utf-8 encoding)"""
    from requests.models import RequestEncodingMixin
    data = u"ööö"
    result = RequestEncodingMixin._encode_params(data)
    # Should be native string representation, which in py2 is str, py3 is str
    return (isinstance(result, str), len(result))

def probe_04_file_like_object_returns_unchanged():
    """O03: _encode_params returns file-like objects unchanged"""
    from requests.models import RequestEncodingMixin
    import io
    f = io.BytesIO(b"test")
    result = RequestEncodingMixin._encode_params(f)
    return (result is f, type(result).__name__)

def probe_05_iterable_dict_returns_urlencoded():
    """O03: _encode_params encodes dict as urlencoded string"""
    from requests.models import RequestEncodingMixin
    data = {"key": "value", "foo": "bar"}
    result = RequestEncodingMixin._encode_params(data)
    return isinstance(result, str) and "key=value" in result and "foo=bar" in result

def probe_06_iterable_list_of_tuples_returns_urlencoded():
    """O03: _encode_params encodes list of tuples as urlencoded string"""
    from requests.models import RequestEncodingMixin
    data = [("key", "value"), ("foo", "bar")]
    result = RequestEncodingMixin._encode_params(data)
    return isinstance(result, str) and "key=value" in result and "foo=bar" in result

def probe_07_none_input_returns_none():
    """PRESERVE: _encode_params returns None for None input"""
    from requests.models import RequestEncodingMixin
    result = RequestEncodingMixin._encode_params(None)
    return result is None

def probe_08_empty_bytes_returns_empty_bytes():
    """PRESERVE: _encode_params returns empty bytes unchanged"""
    from requests.models import RequestEncodingMixin
    data = b""
    result = RequestEncodingMixin._encode_params(data)
    return result == b""

def probe_09_empty_str_returns_empty_str():
    """PRESERVE: _encode_params returns empty string unchanged (after to_native_string)"""
    from requests.models import RequestEncodingMixin
    data = ""
    result = RequestEncodingMixin._encode_params(data)
    return result == ""

def probe_10_int_input_returns_int():
    """PRESERVE: _encode_params returns int input unchanged"""
    from requests.models import RequestEncodingMixin
    data = 42
    result = RequestEncodingMixin._encode_params(data)
    return result == 42

def probe_11_bool_input_returns_bool():
    """PRESERVE: _encode_params returns bool input unchanged"""
    from requests.models import RequestEncodingMixin
    data = True
    result = RequestEncodingMixin._encode_params(data)
    return result is True

def probe_12_binary_payload_with_unicode_chars():
    """O05: binary payload with unicode chars (like u'ööö'.encode('utf-8')) is handled without error"""
    from requests.models import RequestEncodingMixin
    data = u"ööö".encode("utf-8")
    result = RequestEncodingMixin._encode_params(data)
    return (result == data, type(result).__name__)

def probe_13_bytes_subclass_still_returns_unchanged():
    """O01: subclass of bytes is still returned unchanged"""
    from requests.models import RequestEncodingMixin
    class MyBytes(bytes):
        pass
    data = MyBytes(b"test")
    result = RequestEncodingMixin._encode_params(data)
    return (result is data, type(result).__name__)

def probe_14_str_subclass_calls_to_native_string():
    """O02: subclass of str still calls to_native_string"""
    from requests.models import RequestEncodingMixin
    from requests.utils import to_native_string
    class MyStr(str):
        pass
    data = MyStr("test")
    result = RequestEncodingMixin._encode_params(data)
    expected = to_native_string(data)
    return (result == expected, type(result).__name__)

def probe_15_bytes_with_null_bytes():
    """O01: bytes containing null bytes are returned unchanged"""
    from requests.models import RequestEncodingMixin
    data = b"hello\x00world"
    result = RequestEncodingMixin._encode_params(data)
    return result == data

def probe_16_bytes_with_control_chars():
    """O01: bytes with control characters are returned unchanged"""
    from requests.models import RequestEncodingMixin
    data = b"\x01\x02\x03\x04"
    result = RequestEncodingMixin._encode_params(data)
    return result == data

def probe_17_dict_with_bytes_values():
    """O03: dict with bytes values is urlencoded correctly"""
    from requests.models import RequestEncodingMixin
    data = {"key": b"value", "foo": b"bar"}
    result = RequestEncodingMixin._encode_params(data)
    return isinstance(result, str) and "key=value" in result and "foo=bar" in result

def probe_18_list_with_mixed_types():
    """O03: list with mixed types (str and bytes) is handled"""
    from requests.models import RequestEncodingMixin
    data = [("key", "value"), ("foo", b"bar")]
    result = RequestEncodingMixin._encode_params(data)
    return isinstance(result, str)

def probe_19_bytes_input_preserves_identity():
    """O01: bytes input identity is preserved (same object)"""
    from requests.models import RequestEncodingMixin
    data = b"test"
    result = RequestEncodingMixin._encode_params(data)
    return result is data

def probe_20_str_input_does_not_preserve_identity():
    """O02: str input identity is not preserved (new object created via to_native_string)"""
    from requests.models import RequestEncodingMixin
    data = "test"
    result = RequestEncodingMixin._encode_params(data)
    return result is not data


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
