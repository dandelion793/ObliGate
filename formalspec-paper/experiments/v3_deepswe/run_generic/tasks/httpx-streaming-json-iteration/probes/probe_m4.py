import json
import io
from httpx._models import Response
from httpx._exceptions import DecodingError, StreamConsumed
from httpx._content import ByteStream, IteratorByteStream, AsyncIteratorByteStream
from httpx._utils import to_bytes


def probe_01_json_content_type():
    """O01: iter_json() must raise DecodingError for non-JSON content types"""
    response = Response(200, headers={"Content-Type": "text/plain"}, content=b'{"a":1}')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_02_application_json():
    """O01: iter_json() accepts application/json"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_03_application_json_uppercase():
    """O01: iter_json() accepts uppercase application/json"""
    response = Response(200, headers={"Content-Type": "APPLICATION/JSON"}, content=b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_04_application_json_with_charset():
    """O01: iter_json() accepts application/json with charset"""
    response = Response(200, headers={"Content-Type": "application/json; charset=utf-8"}, content=b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_05_application_json_invalid_charset():
    """O01: iter_json() raises DecodingError for invalid charset"""
    response = Response(200, headers={"Content-Type": "application/json; charset=invalid-encoding"}, content=b'{"a":1}')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_06_application_json_plus_json():
    """O01: iter_json() accepts application/vnd.api+json"""
    response = Response(200, headers={"Content-Type": "application/vnd.api+json"}, content=b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_07_image_svg_plus_json():
    """O01: iter_json() rejects image/svg+json (non-application tree)"""
    response = Response(200, headers={"Content-Type": "image/svg+json"}, content=b'{"a":1}')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_08_ndjson():
    """O01: iter_json() accepts application/ndjson"""
    response = Response(200, headers={"Content-Type": "application/ndjson"}, content=b'{"a":1}\n{"b":2}\n')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_09_json_seq():
    """O01: iter_json() accepts application/json-seq"""
    response = Response(200, headers={"Content-Type": "application/json-seq"}, content=b'\x1e{"a":1}\x1e{"b":2}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_10_json_array_single_value():
    """O02: application/json array yields each element"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'[{"a":1},{"b":2}]')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_11_json_object_single_value():
    """O02: application/json object yields single value"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_json_trailing_data():
    """O02: application/json with trailing data raises DecodingError"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'{"a":1} extra')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_13_json_whitespace_only():
    """O02: application/json whitespace-only raises DecodingError"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'   \t\n  ')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_14_ndjson_blank_lines():
    """O03: NDJSON ignores blank lines"""
    response = Response(200, headers={"Content-Type": "application/ndjson"}, content=b'{"a":1}\n\n{"b":2}\n  \n{"c":3}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_15_ndjson_crlf():
    """O03: NDJSON handles CRLF line endings"""
    response = Response(200, headers={"Content-Type": "application/ndjson"}, content=b'{"a":1}\r\n{"b":2}\r\n')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_16_json_seq_empty():
    """O04: JSON-seq empty payload yields nothing"""
    response = Response(200, headers={"Content-Type": "application/json-seq"}, content=b'   \t\n  ')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_17_json_seq_rs_only():
    """O04: JSON-seq with only RS raises DecodingError"""
    response = Response(200, headers={"Content-Type": "application/json-seq"}, content=b'\x1e')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_18_json_seq_rs_lf():
    """O04: JSON-seq with RS+LF raises DecodingError"""
    response = Response(200, headers={"Content-Type": "application/json-seq"}, content=b'\x1e\n')
    try:
        list(response.iter_json())
        return "no_exception"
    except DecodingError as e:
        return f"DecodingError: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_19_stream_consumed():
    """O05: Second iter_json() on streaming response raises StreamConsumed"""
    # Create a streaming response
    stream = IteratorByteStream([b'{"a":1}', b'{"b":2}'])
    response = Response(200, headers={"Content-Type": "application/ndjson"}, content=stream)
    
    try:
        # First iteration
        list(response.iter_json())
        # Second iteration
        list(response.iter_json())
        return "no_exception"
    except StreamConsumed as e:
        return f"StreamConsumed: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"


def probe_20_in_memory_repeatable():
    """PRESERVE: In-memory response iter_json() is repeatable"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'{"a":1}')
    try:
        first = list(response.iter_json())
        second = list(response.iter_json())
        return {"first": first, "second": second, "equal": first == second}
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_21_aiter_json_exists():
    """O01: aiter_json() method exists on Response"""
    response = Response(200, headers={"Content-Type": "application/json"}, content=b'{"a":1}')
    try:
        if hasattr(response, 'aiter_json'):
            return "has_method"
        else:
            return "missing_method"
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_22_utf8_bom():
    """O01: iter_json() handles UTF-8 BOM in application/json"""
    bom = b'\xef\xbb\xbf'
    response = Response(200, headers={"Content-Type": "application/json"}, content=bom + b'{"a":1}')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_23_json_seq_multiple_rs():
    """O04: JSON-seq with multiple RS separators"""
    response = Response(200, headers={"Content-Type": "application/json-seq"}, content=b'\x1e{"a":1}\x1e\x1e{"b":2}\x1e')
    try:
        result = list(response.iter_json())
        return result
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
