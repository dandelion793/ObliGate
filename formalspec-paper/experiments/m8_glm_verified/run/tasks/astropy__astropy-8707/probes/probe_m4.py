"""
Behaviour probes for Header.fromstring / Card.fromstring bytes-acceptance change.
"""


def probe_01_header_bytes_simple():
    """O01: Header.fromstring accepts bytes data and decodes it to str before processing"""
    from astropy.io.fits import Header
    card = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    end = 'END' + ' ' * 77
    data = (card + end).encode('ascii')
    h = Header.fromstring(data)
    return {'SIMPLE': h['SIMPLE'], 'count': len(h)}


def probe_02_header_bytes_multiple():
    """O01: Header.fromstring with bytes containing multiple FITS cards"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'BITPIX  =                    8 / array data type'.ljust(80)
    c3 = 'NAXIS   =                    0 / number of axes'.ljust(80)
    end = 'END' + ' ' * 77
    data = (c1 + c2 + c3 + end).encode('ascii')
    h = Header.fromstring(data)
    return {'SIMPLE': h['SIMPLE'], 'BITPIX': h['BITPIX'], 'NAXIS': h['NAXIS'], 'count': len(h)}


def probe_03_header_str_simple():
    """O02: Header.fromstring continues to accept str input and produce same results"""
    from astropy.io.fits import Header
    card = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    end = 'END' + ' ' * 77
    data = card + end
    h = Header.fromstring(data)
    return {'SIMPLE': h['SIMPLE'], 'count': len(h)}


def probe_04_header_str_multiple():
    """PRESERVE: Header.fromstring with str and multiple cards produces correct header"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'BITPIX  =                    8 / array data type'.ljust(80)
    end = 'END' + ' ' * 77
    data = c1 + c2 + end
    h = Header.fromstring(data)
    return {'SIMPLE': h['SIMPLE'], 'BITPIX': h['BITPIX'], 'count': len(h)}


def probe_05_card_bytes_integer():
    """O03: Card.fromstring accepts bytes image with integer value and decodes it"""
    from astropy.io.fits import Card
    image = 'NAXIS   =                    0 / number of axes'.ljust(80)
    c = Card.fromstring(image.encode('ascii'))
    return {'keyword': c.keyword, 'value': c.value, 'comment': c.comment}


def probe_06_card_bytes_boolean():
    """O03: Card.fromstring accepts bytes image with boolean value"""
    from astropy.io.fits import Card
    image = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c = Card.fromstring(image.encode('ascii'))
    return {'keyword': c.keyword, 'value': c.value, 'comment': c.comment}


def probe_07_card_str_integer():
    """O04: Card.fromstring continues to accept str image with integer value"""
    from astropy.io.fits import Card
    image = 'NAXIS   =                    0 / number of axes'.ljust(80)
    c = Card.fromstring(image)
    return {'keyword': c.keyword, 'value': c.value, 'comment': c.comment}


def probe_08_card_str_boolean():
    """PRESERVE: Card.fromstring with str and boolean value still works correctly"""
    from astropy.io.fits import Card
    image = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c = Card.fromstring(image)
    return {'keyword': c.keyword, 'value': c.value, 'comment': c.comment}


def probe_09_header_bytes_with_sep():
    """O05: Header.fromstring with bytes data and str sep (newline) works correctly"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'BITPIX  =                    8 / array data type'.ljust(80)
    end = 'END' + ' ' * 77
    data = (c1 + '\n' + c2 + '\n' + end).encode('ascii')
    h = Header.fromstring(data, sep='\n')
    return {'SIMPLE': h['SIMPLE'], 'BITPIX': h['BITPIX'], 'count': len(h)}


def probe_10_header_str_with_sep():
    """PRESERVE: Header.fromstring with str data and str sep still works correctly"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'BITPIX  =                    8 / array data type'.ljust(80)
    end = 'END' + ' ' * 77
    data = c1 + '\n' + c2 + '\n' + end
    h = Header.fromstring(data, sep='\n')
    return {'SIMPLE': h['SIMPLE'], 'BITPIX': h['BITPIX'], 'count': len(h)}


def probe_11_pad_str_input():
    """O06: _pad helper continues to work correctly with str input"""
    from astropy.io.fits.card import _pad
    result = _pad('TEST')
    return {'length': len(result), 'stripped': result.strip()}


def probe_12_pad_str_longer():
    """PRESERVE: _pad helper with longer str input still works correctly"""
    from astropy.io.fits.card import _pad
    result = _pad('A' * 40)
    return {'length': len(result), 'stripped': result.strip()}


def probe_13_header_bytes_eq_str():
    """O01/O02: Header.fromstring with bytes produces same result as with str"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'BITPIX  =                    8 / array data type'.ljust(80)
    end = 'END' + ' ' * 77
    str_data = c1 + c2 + end
    h_str = Header.fromstring(str_data)
    h_bytes = Header.fromstring(str_data.encode('ascii'))
    return {
        'simple_eq': h_str['SIMPLE'] == h_bytes['SIMPLE'],
        'bitpix_eq': h_str['BITPIX'] == h_bytes['BITPIX'],
        'len_eq': len(h_str) == len(h_bytes),
    }


def probe_14_card_bytes_eq_str():
    """O03/O04: Card.fromstring with bytes produces same result as with str"""
    from astropy.io.fits import Card
    image = 'NAXIS   =                    0 / number of axes'.ljust(80)
    c_str = Card.fromstring(image)
    c_bytes = Card.fromstring(image.encode('ascii'))
    return {
        'keyword_eq': c_str.keyword == c_bytes.keyword,
        'value_eq': c_str.value == c_bytes.value,
        'comment_eq': c_str.comment == c_bytes.comment,
    }


def probe_15_header_bytes_non_ascii():
    """O01: Header.fromstring with non-ASCII bytes raises UnicodeDecodeError"""
    from astropy.io.fits import Header
    data = b'\xff' * 80 + b'END' + b' ' * 77
    h = Header.fromstring(data)
    return len(h)


def probe_16_card_bytes_non_ascii():
    """O03: Card.fromstring with non-ASCII bytes raises UnicodeDecodeError"""
    from astropy.io.fits import Card
    data = b'\xff' * 80
    c = Card.fromstring(data)
    return (c.keyword, c.value)


def probe_17_header_bytes_sep_eq_str():
    """O05: Header.fromstring with bytes+sep produces same result as str+sep"""
    from astropy.io.fits import Header
    c1 = 'SIMPLE  =                    T / conforms to FITS standard'.ljust(80)
    c2 = 'NAXIS   =                    0 / number of axes'.ljust(80)
    end = 'END' + ' ' * 77
    str_data = c1 + '\n' + c2 + '\n' + end
    h_str = Header.fromstring(str_data, sep='\n')
    h_bytes = Header.fromstring(str_data.encode('ascii'), sep='\n')
    return {
        'simple_eq': h_str['SIMPLE'] == h_bytes['SIMPLE'],
        'naxis_eq': h_str['NAXIS'] == h_bytes['NAXIS'],
        'len_eq': len(h_str) == len(h_bytes),
    }


def probe_18_pad_empty_str():
    """PRESERVE: _pad helper with empty str input still works correctly"""
    from astropy.io.fits.card import _pad
    result = _pad('')
    return {'length': len(result), 'stripped': result.strip()}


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
