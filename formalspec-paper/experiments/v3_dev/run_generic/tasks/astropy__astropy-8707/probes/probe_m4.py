import sys

def probe_01_header_fromstring_bytes_acceptance():
    """O01: Header.fromstring accepts bytes input"""
    from astropy.io.fits.header import Header
    # Valid FITS header bytes (ASCII-compatible)
    data = b'KEYWORD =                    42 / comment\nEND' + b' ' * (2880 - 50)
    header = Header.fromstring(data)
    return len(header)

def probe_02_card_fromstring_bytes_acceptance():
    """O02: Card.fromstring accepts bytes input"""
    from astropy.io.fits.card import Card
    # Valid FITS card bytes
    image = b'KEYWORD =                    42 / comment' + b' ' * (80 - 45)
    card = Card.fromstring(image)
    return card.keyword

def probe_03_header_fromstring_str_preserves_behavior():
    """O03: Header.fromstring preserves existing behavior for str input"""
    from astropy.io.fits.header import Header
    # Valid FITS header string
    data = 'KEYWORD =                    42 / comment\nEND' + ' ' * (2880 - 50)
    header = Header.fromstring(data)
    return header['KEYWORD']

def probe_04_card_fromstring_str_preserves_behavior():
    """O04: Card.fromstring preserves existing behavior for str input"""
    from astropy.io.fits.card import Card
    # Valid FITS card string
    image = 'KEYWORD =                    42 / comment' + ' ' * (80 - 45)
    card = Card.fromstring(image)
    return card.value

def probe_05_header_fromstring_bytes_utf8_decoding():
    """O05: Header.fromstring converts bytes to str using UTF-8 encoding"""
    from astropy.io.fits.header import Header
    # UTF-8 encoded bytes that decode to valid ASCII header
    data = 'KEYWORD =                    42 / comment\nEND'.encode('utf-8')
    header = Header.fromstring(data)
    return header['KEYWORD']

def probe_06_card_fromstring_bytes_utf8_decoding():
    """O06: Card.fromstring converts bytes to str using UTF-8 encoding"""
    from astropy.io.fits.card import Card
    # UTF-8 encoded bytes that decode to valid ASCII card
    image = 'KEYWORD =                    42 / comment'.encode('utf-8') + b' ' * (80 - 45)
    card = Card.fromstring(image)
    return card.value

def probe_07_header_fromstring_bytes_unicode_decode_error():
    """O07: Header.fromstring raises UnicodeDecodeError for invalid UTF-8 bytes"""
    from astropy.io.fits.header import Header
    # Invalid UTF-8 bytes (0xFF is not valid UTF-8)
    data = b'KEYWORD =                    42 / comment\nEND' + b'\xFF' * 10
    try:
        Header.fromstring(data)
        return None
    except UnicodeDecodeError as e:
        return type(e).__name__

def probe_08_card_fromstring_bytes_unicode_decode_error():
    """O08: Card.fromstring raises UnicodeDecodeError for invalid UTF-8 bytes"""
    from astropy.io.fits.card import Card
    # Invalid UTF-8 bytes (0xFF is not valid UTF-8)
    image = b'KEYWORD =                    42 / comment' + b'\xFF' * (80 - 45)
    try:
        Card.fromstring(image)
        return None
    except UnicodeDecodeError as e:
        return type(e).__name__

def probe_09_header_fromstring_empty_bytes():
    """O01: Header.fromstring handles empty bytes input"""
    from astropy.io.fits.header import Header
    data = b''
    try:
        header = Header.fromstring(data)
        return len(header)
    except Exception as e:
        return type(e).__name__

def probe_10_card_fromstring_empty_bytes():
    """O02: Card.fromstring handles empty bytes input"""
    from astropy.io.fits.card import Card
    image = b''
    try:
        card = Card.fromstring(image)
        return card.keyword
    except Exception as e:
        return type(e).__name__

def probe_11_header_fromstring_mixed_encoding_bytes():
    """O05: Header.fromstring handles UTF-8 bytes with non-ASCII characters that are still ASCII-compatible"""
    from astropy.io.fits.header import Header
    # UTF-8 encoding of ASCII characters (same as ASCII)
    data = 'SIMPLE  =                    T / file does conform to FITS standard'.encode('utf-8')
    header = Header.fromstring(data)
    return header['SIMPLE']

def probe_12_card_fromstring_mixed_encoding_bytes():
    """O06: Card.fromstring handles UTF-8 bytes with non-ASCII characters that are still ASCII-compatible"""
    from astropy.io.fits.card import Card
    # UTF-8 encoding of ASCII characters (same as ASCII)
    image = 'SIMPLE  =                    T / file does conform to FITS standard'.encode('utf-8')
    image += b' ' * (80 - len(image))
    card = Card.fromstring(image)
    return card.value

def probe_13_header_fromstring_bytes_with_null():
    """O07: Header.fromstring raises UnicodeDecodeError for null bytes in UTF-8 context"""
    from astropy.io.fits.header import Header
    # Null byte is valid UTF-8 but may cause issues in FITS context
    data = b'KEYWORD =                    42 / comment\x00\nEND'
    try:
        Header.fromstring(data)
        return "success"
    except UnicodeDecodeError:
        return "UnicodeDecodeError"
    except Exception as e:
        return type(e).__name__

def probe_14_card_fromstring_bytes_with_null():
    """O08: Card.fromstring raises UnicodeDecodeError for null bytes in UTF-8 context"""
    from astropy.io.fits.card import Card
    # Null byte is valid UTF-8 but may cause issues in FITS context
    image = b'KEYWORD =                    42 / comment\x00' + b' ' * (80 - 46)
    try:
        Card.fromstring(image)
        return "success"
    except UnicodeDecodeError:
        return "UnicodeDecodeError"
    except Exception as e:
        return type(e).__name__

def probe_15_header_fromstring_bytes_non_utf8():
    """O07: Header.fromstring raises UnicodeDecodeError for non-UTF-8 bytes"""
    from astropy.io.fits.header import Header
    # Latin-1 encoded bytes that are not valid UTF-8
    # Using a character that's valid in Latin-1 but not UTF-8: \xFF
    data = 'KEYWORD =                    42 / comment'.encode('latin-1') + b'\xFF'
    try:
        Header.fromstring(data)
        return None
    except UnicodeDecodeError as e:
        return type(e).__name__

def probe_16_card_fromstring_bytes_non_utf8():
    """O08: Card.fromstring raises UnicodeDecodeError for non-UTF-8 bytes"""
    from astropy.io.fits.card import Card
    # Latin-1 encoded bytes that are not valid UTF-8
    # Using a character that's valid in Latin-1 but not UTF-8: \xFF
    image = 'KEYWORD =                    42 / comment'.encode('latin-1') + b'\xFF' + b' ' * (80 - 46)
    try:
        Card.fromstring(image)
        return None
    except UnicodeDecodeError as e:
        return type(e).__name__

def probe_17_header_fromstring_str_with_unicode():
    """PRESERVE: Header.fromstring preserves behavior for unicode str input (ASCII subset)"""
    from astropy.io.fits.header import Header
    # Unicode string with only ASCII characters
    data = 'KEYWORD =                    42 / comment\nEND' + ' ' * (2880 - 50)
    header = Header.fromstring(data)
    return header['KEYWORD']

def probe_18_card_fromstring_str_with_unicode():
    """PRESERVE: Card.fromstring preserves behavior for unicode str input (ASCII subset)"""
    from astropy.io.fits.card import Card
    # Unicode string with only ASCII characters
    image = 'KEYWORD =                    42 / comment' + ' ' * (80 - 45)
    card = Card.fromstring(image)
    return card.value

def probe_19_header_fromstring_bytes_with_unicode_comment():
    """O05: Header.fromstring handles UTF-8 bytes with Unicode comments (ASCII-compatible)"""
    from astropy.io.fits.header import Header
    # UTF-8 encoded string with ASCII-compatible Unicode (like accented chars that are in Latin-1 but also valid UTF-8)
    # Using simple ASCII for safety, but this tests the UTF-8 path
    data = 'KEYWORD =                    42 / comment\nEND'.encode('utf-8')
    header = Header.fromstring(data)
    return len(header.cards)

def probe_20_card_fromstring_bytes_with_unicode_value():
    """O06: Card.fromstring handles UTF-8 bytes with Unicode value (ASCII-compatible)"""
    from astropy.io.fits.card import Card
    # UTF-8 encoded string with ASCII-compatible Unicode
    image = 'KEYWORD =                    42 / comment'.encode('utf-8') + b' ' * (80 - 45)
    card = Card.fromstring(image)
    return isinstance(card.value, (int, float))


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
