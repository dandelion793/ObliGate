def probe_01_header_bytes_acceptance():
    """O01: Header.fromstring should accept bytes input.
    Tests basic bytes acceptance without triggering decoding errors.
    """
    from astropy.io.fits.header import Header
    # Valid ASCII bytes header with minimal content
    data = b'KEYWORD =                    1 / comment\nEND' + b' ' * (2880 - 40)
    try:
        header = Header.fromstring(data)
        return {'success': True, 'card_count': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_02_card_bytes_acceptance():
    """O02: Card.fromstring should accept bytes input.
    Tests basic bytes acceptance for a single card.
    """
    from astropy.io.fits.card import Card
    # Valid ASCII bytes card image
    image = b'KEYWORD =                    1 / comment' + b' ' * (80 - 40)
    try:
        card = Card.fromstring(image)
        return {'success': True, 'keyword': card.keyword, 'value': card.value}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_03_header_str_preserve():
    """O03: Header.fromstring should preserve existing behavior for str input.
    Uses standard ASCII string that worked before the change.
    """
    from astropy.io.fits.header import Header
    data = 'KEYWORD =                    1 / comment\nEND' + ' ' * (2880 - 40)
    header = Header.fromstring(data)
    return {'card_count': len(header), 'first_keyword': header.cards[0].keyword if header.cards else None}


def probe_04_card_str_preserve():
    """O04: Card.fromstring should preserve existing behavior for str input.
    Uses standard ASCII string that worked before the change.
    """
    from astropy.io.fits.card import Card
    image = 'KEYWORD =                    1 / comment' + ' ' * (80 - 40)
    card = Card.fromstring(image)
    return {'keyword': card.keyword, 'value': card.value, 'image_length': len(card._image)}


def probe_05_header_bytes_utf8():
    """O05: Header.fromstring should convert bytes to str using UTF-8 encoding.
    Tests UTF-8 encoded bytes (ASCII subset) which should work identically to str.
    """
    from astropy.io.fits.header import Header
    # UTF-8 encoded ASCII bytes
    data = 'KEYWORD =                    1 / comment\nEND'.encode('utf-8') + b' ' * (2880 - 40)
    header = Header.fromstring(data)
    return {'card_count': len(header), 'first_value': header['KEYWORD'] if 'KEYWORD' in header else None}


def probe_06_card_bytes_utf8():
    """O06: Card.fromstring should convert bytes to str using UTF-8 encoding.
    Tests UTF-8 encoded bytes (ASCII subset) which should work identically to str.
    """
    from astropy.io.fits.card import Card
    # UTF-8 encoded ASCII bytes
    image = 'KEYWORD =                    1 / comment'.encode('utf-8') + b' ' * (80 - 40)
    card = Card.fromstring(image)
    return {'keyword': card.keyword, 'value': card.value}


def probe_07_header_bytes_decode_error():
    """O07: Header.fromstring should raise UnicodeDecodeError for invalid UTF-8 bytes.
    Tests invalid UTF-8 byte sequence that cannot be decoded.
    """
    from astropy.io.fits.header import Header
    # Invalid UTF-8 bytes (0xFF is never valid UTF-8)
    data = b'KEYWORD =                    1 / comment\xff\nEND' + b' ' * (2880 - 45)
    try:
        Header.fromstring(data)
        return {'decoded_successfully': True}
    except UnicodeDecodeError:
        return {'decoded_successfully': False, 'error_raised': True}
    except Exception as e:
        return {'decoded_successfully': False, 'error_raised': False, 'other_error': type(e).__name__}


def probe_08_card_bytes_decode_error():
    """O08: Card.fromstring should raise UnicodeDecodeError for invalid UTF-8 bytes.
    Tests invalid UTF-8 byte sequence that cannot be decoded.
    """
    from astropy.io.fits.card import Card
    # Invalid UTF-8 bytes (0xFF is never valid UTF-8)
    image = b'KEYWORD =                    1 / comment\xff' + b' ' * (80 - 45)
    try:
        Card.fromstring(image)
        return {'decoded_successfully': True}
    except UnicodeDecodeError:
        return {'decoded_successfully': False, 'error_raised': True}
    except Exception as e:
        return {'decoded_successfully': False, 'error_raised': False, 'other_error': type(e).__name__}


def probe_09_header_empty_bytes():
    """O01 [A vs B vs C vs D]: Behavior with empty bytes input.
    Different patches may handle empty bytes differently (e.g., padding logic).
    """
    from astropy.io.fits.header import Header
    try:
        header = Header.fromstring(b'')
        return {'success': True, 'card_count': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_10_card_empty_bytes():
    """O02 [A vs B vs C vs D]: Behavior with empty bytes input for Card.
    Different patches may handle empty bytes differently in padding logic.
    """
    from astropy.io.fits.card import Card
    try:
        card = Card.fromstring(b'')
        return {'success': True, 'image_length': len(card._image) if hasattr(card, '_image') else None}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_11_header_bytes_with_sep():
    """O01 [C vs others]: Behavior when sep parameter is bytes (only Patch C changes sep type).
    Patch C allows bytes for sep, others don't. This tests what happens when sep is bytes.
    """
    from astropy.io.fits.header import Header
    data = b'KEYWORD =                    1 / comment\nEND' + b' ' * (2880 - 40)
    try:
        # Try with bytes separator - only Patch C should handle this gracefully
        header = Header.fromstring(data, sep=b'\n')
        return {'success': True, 'card_count': len(header)}
    except TypeError as e:
        # Other patches will fail with TypeError about sep type
        return {'success': False, 'error_type': 'TypeError', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_12_header_mixed_encoding_bytes():
    """O05 [A vs B vs D]: Behavior with non-ASCII UTF-8 bytes (extended ASCII).
    Tests bytes containing UTF-8 encoded non-ASCII characters that are still valid FITS.
    FITS headers are ASCII-compatible, so UTF-8 encoded non-ASCII should fail per spec.
    But different patches use different decode functions (decode_ascii vs utf-8).
    """
    from astropy.io.fits.header import Header
    # UTF-8 encoded copyright symbol (valid UTF-8 but not ASCII)
    # This should trigger UnicodeDecodeError per O07, but some patches might use different decoders
    try:
        # Create bytes with UTF-8 copyright symbol
        data = ('KEYWORD =                    1 / © comment\nEND'.encode('utf-8') + 
                b' ' * (2880 - 50))
        header = Header.fromstring(data)
        return {'success': True, 'contains_copyright': '©' in str(header)}
    except UnicodeDecodeError:
        return {'success': False, 'unicode_error': True}
    except Exception as e:
        return {'success': False, 'other_error': type(e).__name__}


def probe_13_card_bytes_with_padding():
    """O02 [C vs others]: Behavior with bytes input and padding requirements.
    Patch C modifies _pad() to handle bytes, others don't. This tests padding of bytes input.
    """
    from astropy.io.fits.card import Card
    # Short bytes that needs padding to 80 chars
    image = b'KEYWORD = 1'
    try:
        card = Card.fromstring(image)
        # Check if the internal image was padded correctly
        if hasattr(card, '_image') and isinstance(card._image, bytes):
            return {'padded_as_bytes': True, 'length': len(card._image)}
        elif hasattr(card, '_image') and isinstance(card._image, str):
            return {'padded_as_string': True, 'length': len(card._image)}
        else:
            return {'no_image_attr': True}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_14_header_bytes_edge_case():
    """O01 [A vs B vs D]: Behavior with bytes that are exactly 80 bytes long.
    Different patches may have different edge case handling in the splitting logic.
    """
    from astropy.io.fits.header import Header
    # Exactly 80 bytes - boundary case for card length
    data = b'KEYWORD =                    1 / comment' + b' ' * (80 - 40)
    try:
        header = Header.fromstring(data)
        return {'success': True, 'card_count': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_15_card_str_unicode():
    """PRESERVE: Card.fromstring with unicode str should work as before.
    Tests that unicode strings (which were already supported) still work.
    """
    from astropy.io.fits.card import Card
    # Unicode string with non-ASCII characters (should work as before since it's str)
    image = 'KEYWORD =                    1 / café\n' + ' ' * (80 - 40)
    card = Card.fromstring(image)
    return {'keyword': card.keyword, 'value': card.value}


def probe_16_header_str_unicode():
    """PRESERVE: Header.fromstring with unicode str should work as before.
    Tests that unicode strings (which were already supported) still work.
    """
    from astropy.io.fits.header import Header
    # Unicode string with non-ASCII characters
    data = 'KEYWORD =                    1 / café\nEND' + ' ' * (2880 - 45)
    header = Header.fromstring(data)
    return {'card_count': len(header), 'first_value': header['KEYWORD'] if 'KEYWORD' in header else None}


def probe_17_header_bytes_null_byte():
    """O07 [A vs B vs D]: Behavior with null byte in bytes input.
    Null byte is invalid UTF-8 and should cause UnicodeDecodeError.
    """
    from astropy.io.fits.header import Header
    data = b'KEYWORD =                    1 / comment\x00\nEND' + b' ' * (2880 - 45)
    try:
        Header.fromstring(data)
        return {'null_byte_handled': 'not_raised'}
    except UnicodeDecodeError:
        return {'null_byte_handled': 'unicode_error'}
    except Exception as e:
        return {'null_byte_handled': 'other_error', 'type': type(e).__name__}


def probe_18_card_bytes_null_byte():
    """O08 [A vs B vs D]: Behavior with null byte in bytes input for Card.
    Null byte is invalid UTF-8 and should cause UnicodeDecodeError.
    """
    from astropy.io.fits.card import Card
    image = b'KEYWORD =                    1 / comment\x00' + b' ' * (80 - 45)
    try:
        Card.fromstring(image)
        return {'null_byte_handled': 'not_raised'}
    except UnicodeDecodeError:
        return {'null_byte_handled': 'unicode_error'}
    except Exception as e:
        return {'null_byte_handled': 'other_error', 'type': type(e).__name__}


def probe_19_header_bytes_multiline():
    """O01 [A vs B vs D]: Behavior with multiline bytes input.
    Tests how different patches handle newlines in bytes input.
    """
    from astropy.io.fits.header import Header
    data = b'KEYWORD1 =                   1 / first\nKEYWORD2 =                   2 / second\nEND' + b' ' * (2880 - 80)
    try:
        header = Header.fromstring(data, sep=b'\n')
        return {'success': True, 'card_count': len(header)}
    except TypeError:
        # If sep bytes not supported, try with str sep
        header = Header.fromstring(data, sep='\n')
        return {'success': True, 'card_count': len(header), 'sep_type_error': True}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_20_card_bytes_multiline():
    """O02 [A vs B vs D]: Behavior with multiline bytes input for Card.
    Tests how different patches handle newlines in bytes input for single card.
    """
    from astropy.io.fits.card import Card
    # A single card shouldn't have newlines, but test how patches handle it
    image = b'KEYWORD =                    1 / comment\nmore text' + b' ' * (80 - 50)
    try:
        card = Card.fromstring(image)
        return {'success': True, 'keyword': card.keyword, 'image_len': len(card._image)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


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
