import tempfile
import os

def probe_01_header_bytes_acceptance():
    """
    O01: Header.fromstring should accept bytes objects as the data parameter.
    Replicates the scenario where bytes input is passed to Header.fromstring.
    """
    from astropy.io.fits.header import Header
    # Create a minimal valid FITS header as bytes (ASCII-compatible)
    header_bytes = b'SIMPLE  =                    T / file does conform to FITS standard\nEND     =                                                                                                          '
    header = Header.fromstring(header_bytes)
    return len(header)

def probe_02_card_bytes_acceptance():
    """
    O02: Card.fromstring should accept bytes objects as the image parameter.
    Replicates the scenario where bytes input is passed to Card.fromstring.
    """
    from astropy.io.fits.card import Card
    # Create a minimal valid FITS card as bytes (ASCII-compatible)
    card_bytes = b'KEYWORD =                    42 / comment'
    card = Card.fromstring(card_bytes)
    return card.keyword

def probe_03_header_str_preservation():
    """
    O03: Header.fromstring should preserve existing behavior for str input.
    This is the case that already works and must be preserved.
    """
    from astropy.io.fits.header import Header
    # Use str input as documented in the change request
    header_str = 'SIMPLE  =                    T / file does conform to FITS standard\nEND     =                                                                                                          '
    header = Header.fromstring(header_str)
    return len(header)

def probe_04_card_str_preservation():
    """
    O04: Card.fromstring should preserve existing behavior for str input.
    This is the case that already works and must be preserved.
    """
    from astropy.io.fits.card import Card
    # Use str input as would be expected
    card_str = 'KEYWORD =                    42 / comment'
    card = Card.fromstring(card_str)
    return card.keyword

def probe_05_header_bytes_utf8_conversion():
    """
    O05: Header.fromstring should convert bytes input to str using UTF-8 encoding.
    Tests that valid UTF-8 bytes are properly decoded.
    """
    from astropy.io.fits.header import Header
    # UTF-8 encoded header with ASCII content (valid UTF-8)
    header_bytes = b'SIMPLE  =                    T / file does conform to FITS standard\nEND     =                                                                                                          '
    header = Header.fromstring(header_bytes)
    # Check that it produces a valid header with expected content
    return header['SIMPLE']

def probe_06_card_bytes_utf8_conversion():
    """
    O06: Card.fromstring should convert bytes input to str using UTF-8 encoding.
    Tests that valid UTF-8 bytes are properly decoded.
    """
    from astropy.io.fits.card import Card
    # UTF-8 encoded card with ASCII content (valid UTF-8)
    card_bytes = b'KEYWORD =                    42 / comment'
    card = Card.fromstring(card_bytes)
    return card.value

def probe_07_header_bytes_unicode_decode_error():
    """
    O07: Header.fromstring should raise UnicodeDecodeError when bytes input cannot be decoded as UTF-8.
    Tests invalid UTF-8 bytes that should trigger the standard Python error handling.
    """
    from astropy.io.fits.header import Header
    # Invalid UTF-8 bytes (0xFF is not valid UTF-8)
    invalid_bytes = b'SIMPLE  =                    T / file does conform to FITS standard\xFF\nEND     =                                                                                                          '
    header = Header.fromstring(invalid_bytes)
    return len(header)

def probe_08_card_bytes_unicode_decode_error():
    """
    O08: Card.fromstring should raise UnicodeDecodeError when bytes input cannot be decoded as UTF-8.
    Tests invalid UTF-8 bytes that should trigger the standard Python error handling.
    """
    from astropy.io.fits.card import Card
    # Invalid UTF-8 bytes (0xFF is not valid UTF-8)
    invalid_bytes = b'KEYWORD =                    42 / comment\xFF'
    card = Card.fromstring(invalid_bytes)
    return card.keyword

def probe_09_header_bytes_with_sep():
    """
    PRESERVE: Header.fromstring with sep parameter should work with bytes input.
    The change request mentions sep parameter and states it should work with bytes too.
    """
    from astropy.io.fits.header import Header
    # Header with newline separator as bytes
    header_bytes = b'SIMPLE  =                    T / file does conform to FITS standard\nEND     =                                                                                                          '
    header = Header.fromstring(header_bytes, sep='\n')
    return len(header)

def probe_10_card_bytes_with_continue():
    """
    PRESERVE: Card.fromstring should handle CONTINUE cards correctly with bytes input.
    The change request implies CONTINUE handling should work with bytes too.
    """
    from astropy.io.fits.card import Card
    # CONTINUE card as bytes
    continue_bytes = b'KEYWORD = \'This is a very long string that needs to be continued with a CONTINUE card\'\nCONTINUE  \'and this is the continuation part\''
    # Note: Card.fromstring only processes one card at a time, so we test the first part
    card = Card.fromstring(b'KEYWORD = \'This is a very long string that needs to be continued with a CONTINUE card\'')
    return card.keyword

def probe_11_header_empty_bytes():
    """
    PRESERVE: Header.fromstring should handle empty bytes input gracefully.
    The change request doesn't specify this explicitly but it's implied by the requirement to accept bytes.
    """
    from astropy.io.fits.header import Header
    # Empty bytes
    header = Header.fromstring(b'')
    return len(header)

def probe_12_card_empty_bytes():
    """
    PRESERVE: Card.fromstring should handle empty bytes input gracefully.
    The change request doesn't specify this explicitly but it's implied by the requirement to accept bytes.
    """
    from astropy.io.fits.card import Card
    # Empty bytes - should raise appropriate error or handle gracefully
    try:
        card = Card.fromstring(b'')
        return card.keyword
    except Exception:
        # Return the exception type name for differentiation
        raise

def probe_13_header_mixed_ascii_bytes():
    """
    PRESERVE: Header.fromstring should handle bytes with mixed ASCII characters correctly.
    FITS headers are ASCII-compatible, so this tests basic ASCII bytes support.
    """
    from astropy.io.fits.header import Header
    # Bytes with various ASCII characters
    header_bytes = b'ABC123  =                    T / test with numbers and letters\nEND     =                                                                                                          '
    header = Header.fromstring(header_bytes)
    return header['ABC123']

def probe_14_card_mixed_ascii_bytes():
    """
    PRESERVE: Card.fromstring should handle bytes with mixed ASCII characters correctly.
    FITS headers are ASCII-compatible, so this tests basic ASCII bytes support.
    """
    from astropy.io.fits.card import Card
    # Bytes with various ASCII characters
    card_bytes = b'ABC123  =                    T / test with numbers and letters'
    card = Card.fromstring(card_bytes)
    return card.value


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
