"""Behaviour probes for FITS Card double single-quote management."""


def probe_01_trailing_dq_n64():
    """O07: Trailing '' at boundary n=64 - currently works correctly."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 64 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_02_trailing_dq_n65():
    """O03: Trailing '' at boundary n=65 - known failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_03_trailing_dq_n66():
    """O07: Trailing '' at n=66 - currently works per bug report."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 66 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_04_trailing_dq_n67():
    """O03: Trailing '' at n=67 - known failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 67 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_05_trailing_dq_n69():
    """O03: Trailing '' at n=69 - known failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 69 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_06_trailing_dq_short():
    """O07: Trailing '' in short string (n=5) - currently works."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 5 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_07_embedded_dq_n54():
    """O07: Embedded '' at boundary n=54 - currently works."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 54 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_08_embedded_dq_n55():
    """O04: Embedded '' at boundary n=55 - known failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_09_embedded_dq_n65():
    """O04: Embedded '' at n=65 - known failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return (len(card1.value), len(card2.value), card1.value == card2.value)


def probe_10_embedded_dq_short():
    """O07: Embedded '' in short string (n=5) - currently works."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 5 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_11_multiple_dq_pairs():
    """O01: Multiple '' pairs within a string value."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "a''b''c")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_12_dq_at_start():
    """O01: Double single-quote at the start of a string value."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''abc")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_13_single_quote_in_value():
    """O01: String value containing a single literal quote character."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "it's")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_14_plain_string_roundtrip():
    """PRESERVE: Plain string value roundtrip via fromstring."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', 'hello world')
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_15_boolean_roundtrip():
    """PRESERVE: Boolean value roundtrip via fromstring."""
    from astropy.io import fits
    card1 = fits.Card('FLAG', True)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_16_integer_roundtrip():
    """PRESERVE: Integer value roundtrip via fromstring."""
    from astropy.io import fits
    card1 = fits.Card('NUMBER', 42)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_17_float_roundtrip():
    """PRESERVE: Float value roundtrip via fromstring."""
    from astropy.io import fits
    card1 = fits.Card('FLOAT', 3.14)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


def probe_18_undefined_roundtrip():
    """PRESERVE: Undefined value roundtrip via fromstring."""
    from astropy.io import fits
    card1 = fits.Card('UNDEF')
    card2 = fits.Card.fromstring(str(card1))
    return (isinstance(card1.value, fits.Undefined), isinstance(card2.value, fits.Undefined))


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
