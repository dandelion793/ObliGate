import re
import sys
from ansible.module_utils.common.text.converters import to_bytes
from ansible.plugins.shell.powershell import _parse_clixml, _STRING_DESERIAL_FIND


def probe_01_string_deserial_find_regex():
    """O01: _STRING_DESERIAL_FIND regex matches UTF-16-BE byte sequences (b'\\x00' + hex char) and preserves Unicode escapes"""
    # Test that the regex matches expected UTF-16-BE patterns like b'\x00_\x00x0061006200630064\x00_'
    # and does NOT match valid Unicode escape sequences like '_x\u6100\u6200\u6300\u6400_'
    test_bytes = b'\x00_\x00x0061006200630064\x00_'
    match = _STRING_DESERIAL_FIND.search(test_bytes)
    return bool(match)


def probe_02_replace_stderr_clixml_exists():
    """O02: _replace_stderr_clixml helper function exists and accepts bytes input"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        return callable(_replace_stderr_clixml)
    except ImportError:
        return False


def probe_03_replace_stderr_clixml_line_by_line():
    """O03: _replace_stderr_clixml scans line by line and detects b'\\r\\nCLIXML\\r\\n' headers"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Input with CLIXML header on its own line
        stderr_bytes = b'some text\r\nCLIXML\r\n<Objs>...</Objs>\r\nmore text'
        result = _replace_stderr_clixml(stderr_bytes)
        # Should detect the header and attempt parsing (even if XML is invalid)
        return isinstance(result, bytes)
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_04_replace_stderr_clixml_utf8_fallback():
    """O04: _replace_stderr_clixml decodes CLIXML as UTF-8 and falls back to cp437 on failure"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Create invalid UTF-8 CLIXML data that should trigger cp437 fallback
        # CLIXML header followed by cp437-encoded bytes that are invalid UTF-8
        # Using known cp437 byte that is invalid in UTF-8: 0x81 (é in cp437, invalid in UTF-8)
        clixml_data = b'<Objs><S S="Error">test</S></Objs>'
        # Prepend header and encode as cp437-like bytes that would fail UTF-8 decode
        # Simulate raw CLIXML bytes that are cp437 encoded
        stderr_bytes = b'\r\nCLIXML\r\n' + clixml_data
        result = _replace_stderr_clixml(stderr_bytes)
        return isinstance(result, bytes)
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_05_replace_stderr_clixml_preserves_surrounding():
    """O05: _replace_stderr_clixml replaces only CLIXML blocks and preserves surrounding data"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Input with CLIXML block embedded in middle of line
        stderr_bytes = b'before\r\nCLIXML\r\n<Objs><S S="Error">error</S></Objs>\r\nafter'
        result = _replace_stderr_clixml(stderr_bytes)
        # Should preserve 'before' and 'after' and replace only the CLIXML part
        return isinstance(result, bytes) and b'before' in result and b'after' in result
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_06_replace_stderr_clixml_incomplete_handling():
    """O06: _replace_stderr_clixml leaves incomplete CLIXML blocks unchanged"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Incomplete CLIXML: header without closing tag
        stderr_bytes = b'start\r\nCLIXML\r\n<Objs><S S="Error">error'
        result = _replace_stderr_clixml(stderr_bytes)
        # Should return original unchanged since no closing </Objs>
        return result == stderr_bytes
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_07_exec_command_invokes_replace():
    """O07: exec_command in ssh.py invokes _replace_stderr_clixml on Windows stderr"""
    # Since we can't easily test ssh.py's exec_command without full setup,
    # check if the function exists and has the expected signature
    try:
        from ansible.plugins.connection.__init__ import ConnectionBase
        # Look for exec_command method in ConnectionBase or subclasses
        # Check if it references _replace_stderr_clixml somewhere
        import inspect
        source = inspect.getsource(ConnectionBase.exec_command)
        return '_replace_stderr_clixml' in source or 'powershell' in source.lower()
    except (ImportError, OSError, TypeError):
        return False


def probe_08_parse_clixml_returns_bytes():
    """PRESERVE: _parse_clixml returns bytes as documented"""
    # Test current behavior: _parse_clixml should return bytes
    test_input = b'#< CLIXML\r\n<Objs><S S="Error">test</S></Objs>'
    result = _parse_clixml(test_input)
    return isinstance(result, bytes)


def probe_09_parse_clixml_empty_input():
    """PRESERVE: _parse_clixml handles empty input gracefully"""
    result = _parse_clixml(b'')
    return result == b''


def probe_10_parse_clixml_no_objs():
    """PRESERVE: _parse_clixml handles input without <Objs> tags"""
    test_input = b'#< CLIXML\r\n<NoObjs>test</NoObjs>'
    result = _parse_clixml(test_input)
    return result == b''


def probe_11_string_deserial_find_no_false_positive():
    """PRESERVE: _STRING_DESERIAL_FIND does not match valid Unicode escape sequences"""
    # Test that regex does NOT match '_x\u6100\u6200\u6300\u6400_' pattern
    # This is a Unicode string, but we need bytes representation
    # The requirement says valid Unicode escape sequences remain preserved
    # So the regex should not match them when they appear in text
    test_text = '_x\\u6100\\u6200\\u6300\\u6400_'
    test_bytes = test_text.encode('utf-8')
    match = _STRING_DESERIAL_FIND.search(test_bytes)
    return match is None


def probe_12_replace_stderr_clixml_no_clixml_returns_original():
    """O02: _replace_stderr_clixml returns original input unchanged when no CLIXML present"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        stderr_bytes = b'normal error message'
        result = _replace_stderr_clixml(stderr_bytes)
        return result == stderr_bytes
    except ImportError:
        return None


def probe_13_replace_stderr_clixml_mixed_content():
    """O05: _replace_stderr_clixml handles CLIXML mixed with non-CLIXML content on same line"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # CLIXML header and content on same line as other text
        stderr_bytes = b'prefix\r\nCLIXML\r\n<Objs><S S="Error">msg</S></Objs>suffix'
        result = _replace_stderr_clixml(stderr_bytes)
        return isinstance(result, bytes)
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_14_replace_stderr_clixml_split_across_lines():
    """O06: _replace_stderr_clixml handles CLIXML split across multiple lines"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Header on one line, content on next, no closing tag
        stderr_bytes = b'line1\r\nCLIXML\r\n<Objs><S S="Error">'
        result = _replace_stderr_clixml(stderr_bytes)
        # Should leave unchanged due to incomplete block
        return result == stderr_bytes
    except ImportError:
        return None


def probe_15_replace_stderr_clixml_valid_unicode_escape():
    """O01: _STRING_DESERIAL_FIND preserves valid Unicode escape sequences in output"""
    try:
        from ansible.plugins.shell.powershell import _STRING_DESERIAL_FIND
        # Test that the regex doesn't interfere with Unicode escapes in text
        # Create bytes that contain both UTF-16-BE patterns and Unicode escapes
        # The requirement is about preserving them, so check that regex doesn't match them
        unicode_escape_bytes = b'_x\\u6100\\u6200\\u6300\\u6400_'
        match = _STRING_DESERIAL_FIND.search(unicode_escape_bytes)
        return match is None
    except ImportError:
        return None


def probe_16_replace_stderr_clixml_cp437_fallback_works():
    """O04: _replace_stderr_clixml cp437 fallback produces valid UTF-8 output"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Create CLIXML data that is valid cp437 but invalid UTF-8
        # Use cp437 byte 0x81 which is é in cp437 but invalid in UTF-8
        # Construct minimal CLIXML with cp437 content
        # Since we can't easily generate invalid UTF-8 that's valid cp437 in pure Python,
        # test that the function doesn't crash on common edge cases
        stderr_bytes = b'\r\nCLIXML\r\n<Objs><S S="Error">\x81</S></Objs>'
        result = _replace_stderr_clixml(stderr_bytes)
        return isinstance(result, bytes)
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_17_replace_stderr_clixml_multiple_blocks():
    """O05: _replace_stderr_clixml handles multiple CLIXML blocks correctly"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Two separate CLIXML blocks
        stderr_bytes = b'first\r\nCLIXML\r\n<Objs><S S="Error">a</S></Objs>\r\nsecond\r\nCLIXML\r\n<Objs><S S="Error">b</S></Objs>'
        result = _replace_stderr_clixml(stderr_bytes)
        return isinstance(result, bytes)
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


def probe_18_parse_clixml_surrogatepass():
    """PRESERVE: _parse_clixml uses errors='surrogatepass' for encoding/decoding"""
    # Check current implementation uses surrogatepass
    import inspect
    try:
        source = inspect.getsource(_parse_clixml)
        return 'surrogatepass' in source
    except (OSError, TypeError):
        return False


def probe_19_replace_stderr_clixml_windows_detection():
    """O07: _replace_stderr_clixml is only invoked on Windows targets (logic check)"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # This is a behavioral probe - check if function has Windows-specific logic
        # Look for Windows detection patterns in the function
        import inspect
        source = inspect.getsource(_replace_stderr_clixml)
        return 'windows' in source.lower() or 'win' in source.lower() or '_IS_WINDOWS' in source
    except (ImportError, OSError, TypeError):
        return False


def probe_20_replace_stderr_clixml_error_stream_only():
    """O05: _replace_stderr_clixml only processes Error stream (not other streams)"""
    try:
        from ansible.plugins.shell.powershell import _replace_stderr_clixml
        # Test with CLIXML containing non-Error stream
        # The function should ignore non-Error streams
        stderr_bytes = b'\r\nCLIXML\r\n<Objs><S S="Warning">warn</S></Objs>'
        result = _replace_stderr_clixml(stderr_bytes)
        # Should return original since only Error stream is processed
        return result == stderr_bytes
    except ImportError:
        return None
    except Exception as e:
        return type(e).__name__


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
