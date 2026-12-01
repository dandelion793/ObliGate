def probe_01_bytes_identity():
    """O01: _encode_params returns bytes unchanged when input is bytes.
    Tests that bytes input is returned as-is without conversion.
    """
    from requests.models import RequestEncodingMixin
    data = b"hello world"
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_same_object": result is data, "is_bytes": isinstance(result, bytes), "equals_input": result == data}

def probe_02_str_to_native_string():
    """O02: _encode_params calls to_native_string on str input.
    Tests that str input is passed through to_native_string.
    """
    from requests.models import RequestEncodingMixin
    from requests.utils import to_native_string
    data = "hello world"
    result = RequestEncodingMixin._encode_params(data)
    expected = to_native_string(data)
    return {"input": data, "output": result, "expected": expected, "matches_to_native_string": result == expected}

def probe_03_file_like_preserved():
    """O03: _encode_params preserves file-like objects unchanged.
    Tests that objects with 'read' attribute are returned as-is.
    """
    from requests.models import RequestEncodingMixin
    class FakeFile:
        def read(self):
            return b"data"
    fake_file = FakeFile()
    result = RequestEncodingMixin._encode_params(fake_file)
    return {"input_type": type(fake_file).__name__, "output": result, "is_same_object": result is fake_file, "has_read_attr": hasattr(result, 'read')}

def probe_04_iterable_encoding():
    """O03: _encode_params encodes iterables using urlencode.
    Tests that dict input produces urlencoded string.
    """
    from requests.models import RequestEncodingMixin
    data = {"key": "value", "foo": "bar"}
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_string": isinstance(result, str) or isinstance(result, bytes), "contains_key": "key=" in (result if isinstance(result, str) else result.decode('utf-8', 'ignore'))}

def probe_05_none_input():
    """O03: _encode_params preserves None input unchanged.
    Tests that None is returned as None.
    """
    from requests.models import RequestEncodingMixin
    result = RequestEncodingMixin._encode_params(None)
    return {"input": None, "output": result, "is_none": result is None}

def probe_06_empty_bytes():
    """O01 [B vs C]: _encode_params behavior with empty bytes.
    Patch B has explicit elif for bytes, patch C has nested if inside (str,bytes) check.
    Both should return b'' unchanged, but structure differs.
    """
    from requests.models import RequestEncodingMixin
    data = b""
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_bytes": isinstance(result, bytes), "length": len(result)}

def probe_07_unicode_encoded_bytes():
    """O01 [B vs C]: _encode_params with utf-8 encoded unicode bytes containing non-ascii.
    The original failing case: u"ööö".encode("utf-8")
    """
    from requests.models import RequestEncodingMixin
    data = "ööö".encode("utf-8")
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_bytes": isinstance(result, bytes), "equals_input": result == data, "length": len(result)}

def probe_08_str_with_non_ascii():
    """O02 [B vs C]: _encode_params with str containing non-ascii chars.
    Should go through to_native_string and produce native string.
    """
    from requests.models import RequestEncodingMixin
    data = "ööö"
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_string": isinstance(result, str), "contains_non_ascii": "ö" in result if isinstance(result, str) else False}

def probe_09_list_of_tuples():
    """O03 [B vs C]: _encode_params with list of tuples (iterable case).
    Both patches should handle this identically via the __iter__ branch.
    """
    from requests.models import RequestEncodingMixin
    data = [("key", "value"), ("foo", "bar")]
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_string": isinstance(result, str) or isinstance(result, bytes), "starts_with_key": result.startswith(b"key=") if isinstance(result, bytes) else result.startswith("key=")}

def probe_10_mixed_iterable_types():
    """O03 [B vs C]: _encode_params with mixed types in iterable (str and bytes keys/values).
    Tests robustness of the iterable encoding path.
    """
    from requests.models import RequestEncodingMixin
    data = [("key", b"value"), (b"foo", "bar")]
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_string": isinstance(result, str) or isinstance(result, bytes)}

def probe_11_prepare_request_bytes_payload():
    """O05: Binary payload request succeeds without encoding errors.
    Uses public API: Session.prepare_request with bytes data.
    """
    from requests import Session
    from requests.models import Request
    data = "ööö".encode("utf-8")
    req = Request('PUT', 'http://httpbin.org/put', data=data)
    session = Session()
    prepared = session.prepare_request(req)
    return {"data_input": data, "prepared_body": prepared.body, "body_type": type(prepared.body).__name__, "body_equals_data": prepared.body == data}

def probe_12_prepare_request_str_payload():
    """PRESERVE: Text payload request behavior unchanged.
    Ensures str data still works as before.
    """
    from requests import Session
    from requests.models import Request
    data = "hello world"
    req = Request('POST', 'http://httpbin.org/post', data=data)
    session = Session()
    prepared = session.prepare_request(req)
    return {"data_input": data, "prepared_body": prepared.body, "body_type": type(prepared.body).__name__, "body_is_string": isinstance(prepared.body, str) or isinstance(prepared.body, bytes)}

def probe_13_prepare_request_none_data():
    """PRESERVE: None data handling unchanged.
    Ensures None data still produces None body.
    """
    from requests import Session
    from requests.models import Request
    req = Request('GET', 'http://httpbin.org/get', data=None)
    session = Session()
    prepared = session.prepare_request(req)
    return {"data_input": None, "prepared_body": prepared.body, "body_is_none": prepared.body is None}

def probe_14_prepare_request_dict_data():
    """PRESERVE: Dict data encoding unchanged.
    Ensures form encoding still works for dictionaries.
    """
    from requests import Session
    from requests.models import Request
    data = {"key": "value"}
    req = Request('POST', 'http://httpbin.org/post', data=data)
    session = Session()
    prepared = session.prepare_request(req)
    return {"data_input": data, "prepared_body": prepared.body, "body_type": type(prepared.body).__name__, "body_contains_key": b"key=" in prepared.body if isinstance(prepared.body, bytes) else "key=" in prepared.body}

def probe_15_to_native_string_encoding_default():
    """PRESERVE: to_native_string default encoding behavior.
    Checks that default encoding is still 'ascii' in unchanged code,
    but note that Patch D changes it to 'utf-8'.
    This probe observes the actual default used.
    """
    from requests.utils import to_native_string
    # Test with a non-ascii byte string to see what encoding is used by default
    try:
        # This will fail with ascii codec if default is ascii, succeed with utf-8
        result = to_native_string(b"\xc3\xb6")  # utf-8 encoded ö
        return {"default_encoding_works": True, "result": result, "type": type(result).__name__}
    except (UnicodeDecodeError, TypeError):
        return {"default_encoding_works": False, "exception_type": "UnicodeDecodeError"}

def probe_16_bytes_vs_str_discrimination():
    """O01/O02 [B vs C]: Clear discrimination between bytes and str inputs.
    Tests that both types are handled in separate branches.
    """
    from requests.models import RequestEncodingMixin
    bytes_result = RequestEncodingMixin._encode_params(b"test")
    str_result = RequestEncodingMixin._encode_params("test")
    return {
        "bytes_input_result": bytes_result,
        "str_input_result": str_result,
        "bytes_result_is_bytes": isinstance(bytes_result, bytes),
        "str_result_is_string": isinstance(str_result, str) or isinstance(str_result, bytes),
        "results_differ": bytes_result != str_result
    }

def probe_17_empty_str():
    """O02 [B vs C]: _encode_params with empty string.
    Should go through to_native_string and produce empty native string.
    """
    from requests.models import RequestEncodingMixin
    data = ""
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_string": isinstance(result, str), "length": len(result)}

def probe_18_numeric_input():
    """O03 [B vs C]: _encode_params with numeric input (not str/bytes/file/iterable).
    Should return input unchanged.
    """
    from requests.models import RequestEncodingMixin
    data = 42
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_unchanged": result is data}

def probe_19_boolean_input():
    """O03 [B vs C]: _encode_params with boolean input.
    Should return input unchanged.
    """
    from requests.models import RequestEncodingMixin
    data = True
    result = RequestEncodingMixin._encode_params(data)
    return {"input": data, "output": result, "is_unchanged": result is data}

def probe_20_none_iterable():
    """O03 [B vs C]: _encode_params with None in iterable context (edge case).
    Tests robustness of the iterable handling.
    """
    from requests.models import RequestEncodingMixin
    # Create an iterable that yields None
    class NoneIterable:
        def __iter__(self):
            return iter([None])
    data = NoneIterable()
    result = RequestEncodingMixin._encode_params(data)
    return {"input_type": type(data).__name__, "output": result, "output_type": type(result).__name__}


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
