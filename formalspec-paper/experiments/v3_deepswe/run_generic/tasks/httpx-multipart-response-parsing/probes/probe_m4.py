import io
import sys
from unittest.mock import Mock, patch

def probe_01_iter_multipart_missing_interface():
    """PRESERVE: Response class does not have iter_multipart method in unchanged code."""
    from httpx._models import Response
    return hasattr(Response, 'iter_multipart')

def probe_02_aiter_multipart_missing_interface():
    """PRESERVE: Response class does not have aiter_multipart method in unchanged code."""
    from httpx._models import Response
    return hasattr(Response, 'aiter_multipart')

def probe_03_content_type_parsing_case_insensitive():
    """O03: Content-Type header parsing is case-insensitive for multipart detection."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"MULTIPART/FORM-DATA; boundary=abc123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_04_content_type_multiple_boundary_last_wins():
    """O04: When multiple boundary parameters exist, last one wins."""
    # This function tests the current behavior of get_multipart_boundary_from_content_type
    # which only looks for the first boundary= occurrence, so we expect it to NOT handle last-wins
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data; boundary=first; boundary=second"
    return get_multipart_boundary_from_content_type(content_type)

def probe_05_content_type_cr_lf_invalid():
    """O05: Content-Type containing CR or LF anywhere makes boundary invalid."""
    # Current implementation doesn't check for CR/LF in content-type, so this will return boundary
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data; boundary=abc\r123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_06_content_type_boundary_quotes():
    """O06: Boundary parsing allows optional quotes around boundary value."""
    # Current implementation strips quotes, so test with quoted boundary
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b'multipart/form-data; boundary="abc123"'
    return get_multipart_boundary_from_content_type(content_type)

def probe_07_content_type_empty_subtype():
    """O07: Reject multipart/ with empty subtype."""
    # Current implementation only checks for multipart/form-data prefix
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/; boundary=abc123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_08_decoding_error_import():
    """PRESERVE: DecodingError is importable from httpx._exceptions."""
    from httpx._exceptions import DecodingError
    return DecodingError.__name__

def probe_09_stream_consumed_import():
    """PRESERVE: StreamConsumed is importable from httpx._exceptions."""
    from httpx._exceptions import StreamConsumed
    return StreamConsumed.__name__

def probe_10_headers_class_exists():
    """PRESERVE: Headers class exists and is importable."""
    from httpx._models import Headers
    return Headers.__name__

def probe_11_response_class_exists():
    """PRESERVE: Response class exists and is importable."""
    from httpx._models import Response
    return Response.__name__

def probe_12_multipart_boundary_parsing():
    """O12: Boundary extraction from multipart content-type follows RFC rules."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    # Test various boundary formats that should work with the current implementation
    cases = [
        b"multipart/form-data; boundary=abc123",
        b"multipart/form-data; boundary=\"abc123\"",
        b"multipart/form-data; boundary=  abc123  ",
        b"multipart/form-data; boundary=\"  abc123  \"",
    ]
    results = []
    for case in cases:
        result = get_multipart_boundary_from_content_type(case)
        results.append(result)
    return results

def probe_13_non_multipart_content_type():
    """O13: Non-multipart content-type returns None for boundary."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"application/json; charset=utf-8"
    return get_multipart_boundary_from_content_type(content_type)

def probe_14_multipart_without_boundary():
    """O14: Multipart content-type without boundary parameter returns None."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data"
    return get_multipart_boundary_from_content_type(content_type)

def probe_15_multipart_other_subtype():
    """O15: Other multipart subtypes (not form-data) are handled by current code."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/mixed; boundary=abc123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_16_boundary_empty():
    """O16: Empty boundary value handling."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data; boundary="
    return get_multipart_boundary_from_content_type(content_type)

def probe_17_boundary_non_ascii():
    """O17: Non-ASCII boundary handling (current code doesn't validate this)."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    # Current implementation doesn't check for non-ASCII, so it will return the bytes
    content_type = b"multipart/form-data; boundary=\xc3\xa4bc123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_18_boundary_starts_with_equals():
    """O18: Boundary starting with '=' handling (current code doesn't validate this)."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data; boundary==abc123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_19_boundary_contains_nul():
    """O19: Boundary containing NUL byte handling (current code doesn't validate this)."""
    from httpx._multipart import get_multipart_boundary_from_content_type
    content_type = b"multipart/form-data; boundary=abc\x00123"
    return get_multipart_boundary_from_content_type(content_type)

def probe_20_multipart_preamble_epilogue():
    """O20: Current code doesn't handle preamble/epilogue - test that it's not implemented."""
    # This probes that there's no multipart parsing logic in the current Response class
    from httpx._models import Response
    # Check if Response has any multipart-related methods or attributes
    attrs = [attr for attr in dir(Response) if 'multipart' in attr.lower()]
    return attrs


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
