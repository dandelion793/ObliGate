"""
PROBES for the change request: "Header.fromstring does not accept Python 3 bytes"
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_header_fromstring_bytes():
    """O01: Header.fromstring accepts bytes input on Python 3"""
    from astropy.io.fits.header import Header
    # Try to call fromstring with bytes - this should not raise TypeError in patched version
    try:
        # Use minimal valid FITS header bytes: END card padded to 80 chars
        data = b'END' + b' ' * 77
        header = Header.fromstring(data)
        return {'success': True, 'type': type(header).__name__}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_02_header_fromstring_unicode():
    """PRESERVE: Header.fromstring accepts unicode string (existing behavior)"""
    from astropy.io.fits.header import Header
    try:
        data = 'END' + ' ' * 77
        header = Header.fromstring(data)
        return {'success': True, 'type': type(header).__name__}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_03_header_fromstring_bytes_with_sep():
    """O02: Header.fromstring accepts bytes input with sep parameter"""
    from astropy.io.fits.header import Header
    try:
        data = b'KEYWORD =                    / comment\nEND' + b' ' * 65
        header = Header.fromstring(data, sep=b'\n')
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_04_header_fromstring_unicode_with_sep():
    """PRESERVE: Header.fromstring accepts unicode string with sep parameter"""
    from astropy.io.fits.header import Header
    try:
        data = 'KEYWORD =                    / comment\nEND' + ' ' * 65
        header = Header.fromstring(data, sep='\n')
        return {'success': True, 'len': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_05_card_fromstring_bytes():
    """O03: Card.fromstring accepts bytes input on Python 3"""
    from astropy.io.fits.card import Card
    try:
        # Valid card bytes: keyword=value format padded to 80
        data = b'SIMPLE  =                    T / conforms to FITS standard'
        card = Card.fromstring(data)
        return {'success': True, 'keyword': card.keyword, 'value': card.value}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_06_card_fromstring_unicode():
    """PRESERVE: Card.fromstring accepts unicode string (existing behavior)"""
    from astropy.io.fits.card import Card
    try:
        data = 'SIMPLE  =                    T / conforms to FITS standard'
        card = Card.fromstring(data)
        return {'success': True, 'keyword': card.keyword, 'value': card.value}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_07_header_fromstring_empty_bytes():
    """O04: Header.fromstring handles empty bytes input"""
    from astropy.io.fits.header import Header
    try:
        header = Header.fromstring(b'')
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_08_header_fromstring_empty_unicode():
    """PRESERVE: Header.fromstring handles empty unicode input"""
    from astropy.io.fits.header import Header
    try:
        header = Header.fromstring('')
        return {'success': True, 'len': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_09_header_fromstring_invalid_bytes():
    """O05: Header.fromstring raises appropriate error for invalid bytes"""
    from astropy.io.fits.header import Header
    try:
        # Invalid FITS header bytes (no END card)
        data = b'INVALID HEADER DATA'
        header = Header.fromstring(data)
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_10_header_fromstring_invalid_unicode():
    """PRESERVE: Header.fromstring raises appropriate error for invalid unicode"""
    from astropy.io.fits.header import Header
    try:
        data = 'INVALID HEADER DATA'
        header = Header.fromstring(data)
        return {'success': True, 'len': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_11_header_fromstring_mixed_encoding():
    """O06: Header.fromstring handles mixed encoding scenarios (bytes with unicode sep)"""
    from astropy.io.fits.header import Header
    try:
        data = b'KEYWORD = T / comment\nEND' + b' ' * 65
        # This should fail in original code but work in patched version
        header = Header.fromstring(data, sep='\n')
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_12_card_fromstring_mixed_encoding():
    """O07: Card.fromstring handles mixed encoding scenarios (bytes with unicode sep)"""
    from astropy.io.fits.card import Card
    try:
        # Card.fromstring doesn't take sep, so test with different encodings
        # Try bytes input that contains non-ASCII characters (should fail in original)
        data = b'SIMPLE  =                    T / c\xf3mment'
        card = Card.fromstring(data)
        return {'success': True, 'keyword': card.keyword}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_13_header_fromstring_ascii_bytes():
    """O08: Header.fromstring accepts ASCII-only bytes"""
    from astropy.io.fits.header import Header
    try:
        # Standard ASCII bytes header
        data = b'SIMPLE  =                    T / conforms to FITS standard\nBITPIX  =                   16 / array data type\nNAXIS   =                    2 / number of array dimensions\nNAXIS1  =                 1024 / length of dimension 1\nNAXIS2  =                 1024 / length of dimension 2\nEND' + b' ' * 29
        header = Header.fromstring(data)
        return {'success': True, 'len': len(header), 'simple': header.get('SIMPLE')}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_14_header_fromstring_nonascii_bytes():
    """O09: Header.fromstring rejects non-ASCII bytes (FITS standard compliance)"""
    from astropy.io.fits.header import Header
    try:
        # Bytes containing non-ASCII characters (should fail per FITS standard)
        data = b'SIMPLE  =                    T / c\xc3\xb3mment\nEND' + b' ' * 65
        header = Header.fromstring(data)
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_15_card_fromstring_ascii_bytes():
    """O10: Card.fromstring accepts ASCII-only bytes"""
    from astropy.io.fits.card import Card
    try:
        data = b'KEYWORD =                    42 / numeric value'
        card = Card.fromstring(data)
        return {'success': True, 'keyword': card.keyword, 'value': card.value}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_16_header_fromfile_bytes_mode():
    """PRESERVE: Header.fromfile works with bytes mode (existing behavior, for comparison)"""
    from astropy.io.fits.header import Header
    import io
    try:
        # Test that fromfile works with binary file objects (this should already work)
        data = b'SIMPLE  =                    T / conforms to FITS standard\nEND' + b' ' * 65
        f = io.BytesIO(data)
        header = Header.fromfile(f)
        return {'success': True, 'len': len(header)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_17_header_fromstring_none_input():
    """O11: Header.fromstring handles None input appropriately"""
    from astropy.io.fits.header import Header
    try:
        header = Header.fromstring(None)
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_18_card_fromstring_none_input():
    """O12: Card.fromstring handles None input appropriately"""
    from astropy.io.fits.card import Card
    try:
        card = Card.fromstring(None)
        return {'success': True, 'keyword': card.keyword if hasattr(card, 'keyword') else None}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_19_header_fromstring_short_bytes():
    """O13: Header.fromstring handles short bytes input (less than one card)"""
    from astropy.io.fits.header import Header
    try:
        # Very short bytes that can't form a complete card
        data = b'KEY'
        header = Header.fromstring(data)
        return {'success': True, 'len': len(header)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


def probe_20_card_fromstring_short_bytes():
    """O14: Card.fromstring handles short bytes input (less than one card)"""
    from astropy.io.fits.card import Card
    try:
        # Very short bytes that can't form a complete card
        data = b'KEY'
        card = Card.fromstring(data)
        return {'success': True, 'keyword': getattr(card, 'keyword', None)}
    except (TypeError, ValueError) as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__, 'error_str': str(e)}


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
