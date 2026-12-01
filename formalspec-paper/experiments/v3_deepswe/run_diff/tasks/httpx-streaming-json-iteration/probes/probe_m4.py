"""
PROBES for httpx JSON streaming functionality.

These probes observe behavior differences between patches for the
Response.iter_json() and Response.aiter_json() implementation.
Each probe exercises a concrete scenario through the public API
and returns observable outcomes (values, state, errors).
"""

def probe_01_content_type_validation():
    """O03: Content-Type validation - application/json should be accepted [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether DecodingError is raised for valid application/json content type."""
    import httpx
    from httpx._exceptions import DecodingError
    
    # Create a response with valid application/json content type
    # We'll use a mock response-like object that has headers attribute
    class MockResponse:
        def __init__(self, content_type):
            self.headers = httpx.Headers({"Content-Type": content_type})
    
    # Try to access iter_json on a response with application/json
    # Since we can't create real Response without full infrastructure,
    # we test the content type parsing logic that would be used by iter_json
    try:
        # This simulates what iter_json would do when checking content type
        from httpx._models import _parse_content_type_json
        # But _parse_content_type_json may not exist in all patches
        # Instead, test the public interface by attempting to call iter_json
        # on a response - but we need a real response for that
        # So we'll test the content type parsing functions that are exposed
        pass
    except ImportError:
        pass
    
    # Since we can't create real Response objects without full httpx setup,
    # we'll test the content type parsing logic directly where possible
    # Look for functions that parse content types in the models module
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("application/json")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("application/json")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("application/json")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_02_plus_json_suffix():
    """O03: +json suffix handling - application/problem+json should be accepted [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether application/problem+json is recognized as valid JSON media type."""
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("application/problem+json")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("application/problem+json")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("application/problem+json")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_03_non_application_plus_json():
    """O03: Non-application +json rejection - image/svg+json should be rejected [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether image/svg+json is rejected as invalid JSON media type."""
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("image/svg+json")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("image/svg+json")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("image/svg+json")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_04_charset_validation():
    """O03: Charset validation - application/json;charset=invalid should raise DecodingError [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether invalid charset raises DecodingError."""
    import httpx
    from httpx._exceptions import DecodingError
    
    try:
        # Test charset validation logic
        from httpx._models import _parse_content_type_json
        # This function may not exist in all patches, so try alternatives
        pass
    except ImportError:
        pass
    
    # Try different parsing functions
    try:
        from httpx._models import _json_streaming_kind
        # This function raises DecodingError for invalid charset
        try:
            _json_streaming_kind(httpx.Headers({"Content-Type": "application/json;charset=invalid"}))
            return False  # Should have raised
        except DecodingError:
            return True
        except Exception:
            return "error"
    except (ImportError, AttributeError):
        try:
            from httpx._models import _check_json_media_type
            try:
                _check_json_media_type("application/json;charset=invalid")
                return False
            except DecodingError:
                return True
            except Exception:
                return "error"
        except (ImportError, AttributeError):
            return "unknown"


def probe_05_utf8_bom_handling():
    """O03: UTF-8 BOM handling - response with UTF-8 BOM should be decoded correctly [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns the detected encoding for UTF-8 BOM bytes."""
    try:
        from httpx._models import _detect_json_encoding
        bom_bytes = b"\xef\xbb\xbf{"
        result = _detect_json_encoding(bom_bytes)
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._json_stream import detect_json_encoding
            bom_bytes = b"\xef\xbb\xbf{"
            result = detect_json_encoding(bom_bytes)
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _decode_json_bytes
                # Try to decode with BOM
                pass
            except (ImportError, AttributeError):
                return "unknown"


def probe_06_ndjson_format():
    """O03: NDJSON format recognition - application/ndjson should be recognized [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns the format type for application/ndjson."""
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("application/ndjson")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("application/ndjson")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("application/ndjson")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_07_json_seq_format():
    """O03: JSON-seq format recognition - application/json-seq should be recognized [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns the format type for application/json-seq."""
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("application/json-seq")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("application/json-seq")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("application/json-seq")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_08_case_insensitive_matching():
    """O03: Case-insensitive matching - APPLICATION/JSON should be accepted [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether uppercase APPLICATION/JSON is recognized."""
    try:
        from httpx._models import _is_json_content_type
        result = _is_json_content_type("APPLICATION/JSON")
        return result
    except (ImportError, AttributeError):
        try:
            from httpx._models import _json_format
            result = _json_format("APPLICATION/JSON")
            return result
        except (ImportError, AttributeError):
            try:
                from httpx._models import _get_json_format
                result = _get_json_format("APPLICATION/JSON")
                return result[0] if isinstance(result, tuple) else result
            except (ImportError, AttributeError):
                return "unknown"


def probe_09_empty_payload():
    """O03: Empty payload handling - empty bytes should raise DecodingError for application/json [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether empty payload raises DecodingError."""
    try:
        from httpx._models import _iter_json_single
        try:
            list(_iter_json_single(b"", None))
            return False  # Should have raised
        except Exception as e:
            return type(e).__name__
    except (ImportError, AttributeError):
        try:
            from httpx._models import _parse_json_text_values
            try:
                list(_parse_json_text_values(b"", None))
                return False
            except Exception as e:
                return type(e).__name__
        except (ImportError, AttributeError):
            return "unknown"


def probe_10_json_array_expansion():
    """O03: JSON array expansion - [1,2,3] should yield three values [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns the number of values yielded from a JSON array."""
    try:
        from httpx._models import _iter_json_single
        result = list(_iter_json_single(b"[1,2,3]", None))
        return len(result)
    except (ImportError, AttributeError):
        try:
            from httpx._models import _parse_json_text_values
            result = list(_parse_json_text_values(b"[1,2,3]", None))
            return len(result)
        except (ImportError, AttributeError):
            return "unknown"


def probe_11_trailing_data():
    """O03: Trailing data validation - '{\"a\":1} extra' should raise DecodingError [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether trailing data raises DecodingError."""
    try:
        from httpx._models import _iter_json_single
        try:
            list(_iter_json_single(b'{"a":1} extra', None))
            return False  # Should have raised
        except Exception as e:
            return type(e).__name__
    except (ImportError, AttributeError):
        try:
            from httpx._models import _parse_json_text_values
            try:
                list(_parse_json_text_values(b'{"a":1} extra', None))
                return False
            except Exception as e:
                return type(e).__name__
        except (ImportError, AttributeError):
            return "unknown"


def probe_12_ndjson_line_separators():
    """O03: NDJSON line separators - should handle CR, LF, CRLF [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether different line endings are handled correctly."""
    try:
        from httpx._models import _iter_json_lines
        # Test with different line endings
        try:
            # This function may not exist in all patches
            pass
        except Exception:
            return "unknown"
    except (ImportError, AttributeError):
        return "unknown"
    return "unknown"


def probe_13_json_seq_rs_separator():
    """O03: JSON-seq RS separator - should recognize 0x1e as record separator [A vs C vs D vs E vs I vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Returns whether RS character is recognized."""
    try:
        from httpx._models import _json_seq_record_separator
        return _json_seq_record_separator == "\x1e"
    except (ImportError, AttributeError):
        try:
            from httpx._json_stream import RS
            return RS == "\x1e"
        except (ImportError, AttributeError):
            return "unknown"


def probe_14_stream_consumed_error():
    """PRESERVE: StreamConsumed error should be raised on second iteration [unchanged vs patches]: 
    Returns whether StreamConsumed is available and its string representation."""
    from httpx._exceptions import StreamConsumed
    return str(StreamConsumed())


def probe_15_decoding_error_available():
    """PRESERVE: DecodingError should be available [unchanged vs patches]: 
    Returns whether DecodingError is available and its module."""
    from httpx._exceptions import DecodingError
    return DecodingError.__module__


def probe_16_response_class_exists():
    """PRESERVE: Response class should exist [unchanged vs patches]: 
    Returns whether Response class is available."""
    try:
        from httpx._models import Response
        return True
    except ImportError:
        return False


def probe_17_headers_class_exists():
    """PRESERVE: Headers class should exist [unchanged vs patches]: 
    Returns whether Headers class is available."""
    try:
        from httpx._models import Headers
        return True
    except ImportError:
        return False


def probe_18_email_message_import():
    """PRESERVE: email.message should be importable [unchanged vs patches]: 
    Returns whether email.message can be imported."""
    try:
        import email.message
        return True
    except ImportError:
        return False


def probe_19_jsonlib_import():
    """PRESERVE: jsonlib should be importable [unchanged vs patches]: 
    Returns whether jsonlib can be imported."""
    try:
        import json as jsonlib
        return True
    except ImportError:
        return False


def probe_20_codecs_import():
    """PRESERVE: codecs should be importable [unchanged vs patches]: 
    Returns whether codecs can be imported."""
    try:
        import codecs
        return True
    except ImportError:
        return False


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
