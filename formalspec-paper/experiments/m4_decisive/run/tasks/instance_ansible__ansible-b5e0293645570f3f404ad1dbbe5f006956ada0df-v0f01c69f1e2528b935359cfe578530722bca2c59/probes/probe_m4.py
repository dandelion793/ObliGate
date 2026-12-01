def probe_01_type_annotations():
    """O01: _parse_clixml should be updated to include type annotations, accepting data: bytes and stream: str = "Error", and returning bytes."""
    try:
        import inspect
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        sig = inspect.signature(_parse_clixml)
        params = list(sig.parameters.values())
        return {
            'data_annotation': str(params[0].annotation),
            'stream_annotation': str(params[1].annotation),
            'return_annotation': str(sig.return_annotation),
        }
    except (ImportError, AttributeError):
        return None


def probe_02_stream_filtering():
    """O01: _parse_clixml should only include text from <S> elements whose S attribute equals the stream argument."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Input with two S elements: one matching "Error", one matching "Warning"
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">error_msg</S><S S="Warning">warn_msg</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        return result.decode('utf-8') if isinstance(result, bytes) else str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_03_multiple_objs_blocks():
    """O01: _parse_clixml should process all <Objs> blocks in order and concatenate results without separators within same block."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Two Objs blocks, each with one S element
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">first</S></Objs><Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">second</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        return result.decode('utf-8') if isinstance(result, bytes) else str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_04_objs_separator():
    """O01: _parse_clixml should insert \\r\\n between results from different <Objs> blocks."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Two Objs blocks, each with one S element
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">a</S></Objs><Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">b</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            # Check for \r\n between a and b, and no trailing \r\n
            return {
                'contains_crlf': '\\r\\n' in repr(decoded) or '\r\n' in decoded,
                'ends_with_crlf': decoded.endswith('\r\n'),
                'content': decoded,
            }
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_05_hex_escape_decoding():
    """O01: _parse_clixml should treat each _xDDDD_ token as UTF-16 code unit and decode it."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # _x0041_ is 'A', _x0042_ is 'B'
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_x0041__x0042_</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            return {'decoded': decoded, 'len': len(decoded), 'repr': repr(decoded)}
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_06_surrogate_pair_decoding():
    """O01: _parse_clixml should combine valid UTF-16 surrogate pairs into Unicode scalar value."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Surrogate pair for emoji U+1F600 (GRINNING FACE): 0xD83D 0xDE00
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_xD83D__xDE00_</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            # Should be one character (the emoji), not two surrogates
            return {'decoded': decoded, 'len': len(decoded), 'ordinals': [ord(c) for c in decoded]}
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_07_invalid_escape_unchanged():
    """O01: _parse_clixml should leave invalid or incomplete escape sequences unchanged."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Invalid hex: _x005G_ (G is not hex digit)
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">before_x005G_after</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            return {'decoded': decoded, 'contains_invalid': '_x005G_' in decoded}
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_lowercase_hex_support():
    """O01: _parse_clixml should support lower-case hexadecimal digits."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # _x005f_ is underscore in lowercase
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_x005f_</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            return {'decoded': decoded, 'is_underscore': decoded == '_'}
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_09_underscore_special_case():
    """O01: _parse_clixml should treat _x005F_ specially: decode when followed by another escape, otherwise leave literal."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Case 1: _x005F_ followed by _x000A_
        data1 = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_x005F__x000A_</S></Objs>'
        result1 = _parse_clixml(data1, stream="Error")
        # Case 2: standalone _x005F_
        data2 = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_x005F_</S></Objs>'
        result2 = _parse_clixml(data2, stream="Error")
        
        def decode_if_bytes(b):
            return b.decode('utf-8') if isinstance(b, bytes) else str(b)
        
        return {
            'followed_by_escape': decode_if_bytes(result1),
            'standalone': decode_if_bytes(result2),
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_10_control_character_preservation():
    """O01: _parse_clixml should preserve control characters produced by decoding."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # _x000D_ is \r, _x000A_ is \n
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_x000D__x000A_</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            decoded = result.decode('utf-8')
            return {
                'decoded': decoded,
                'has_cr': '\r' in decoded,
                'has_lf': '\n' in decoded,
                'repr': repr(decoded),
            }
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_11_unpaired_surrogate_roundtrip():
    """O01: _parse_clixml should preserve unpaired surrogate code units without raising encoding error."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Unpaired high surrogate: _xD800_
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">_xD800_</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            # Try to decode with surrogatepass to verify round-trip
            try:
                decoded = result.decode('utf-8', errors='surrogatepass')
                return {'decoded': decoded, 'has_surrogate': '\ud800' in decoded}
            except Exception as e2:
                return f"DECODE_ERROR: {type(e2).__name__}"
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_12_empty_input():
    """PRESERVE: _parse_clixml should handle empty input gracefully (existing behavior)."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        result = _parse_clixml(b'', stream="Error")
        return {'result_type': type(result).__name__, 'result_len': len(result) if hasattr(result, '__len__') else None}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_13_no_matching_stream():
    """PRESERVE: _parse_clixml should return empty result when no <S> elements match stream (existing behavior)."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Warning">msg</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        return {'result_type': type(result).__name__, 'result_len': len(result) if hasattr(result, '__len__') else None}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_no_objs_tag():
    """PRESERVE: _parse_clixml should handle input without <Objs> tags gracefully (existing behavior)."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        data = b'#< CLIXML\r\n<NotObjs><S S="Error">msg</S></NotObjs>'
        result = _parse_clixml(data, stream="Error")
        return {'result_type': type(result).__name__, 'result_len': len(result) if hasattr(result, '__len__') else None}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_malformed_xml():
    """PRESERVE: _parse_clixml should handle malformed XML gracefully (existing behavior)."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">msg</S>'
        result = _parse_clixml(data, stream="Error")
        return {'result_type': type(result).__name__, 'result_len': len(result) if hasattr(result, '__len__') else None}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_16_unicode_in_text():
    """PRESERVE: _parse_clixml should preserve non-escaped unicode text (existing behavior)."""
    try:
        from lib.ansible.plugins.shell.powershell import _parse_clixml
        # Contains actual UTF-8 bytes for café and ñ
        data = b'#< CLIXML\r\n<Objs Version="1.1.0.1" xmlns="http://schemas.microsoft.com/powershell/2004/04"><S S="Error">caf\xc3\xa9_\xc3\xb1</S></Objs>'
        result = _parse_clixml(data, stream="Error")
        if isinstance(result, bytes):
            return {'decoded': result.decode('utf-8', errors='replace')}
        return str(result)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
