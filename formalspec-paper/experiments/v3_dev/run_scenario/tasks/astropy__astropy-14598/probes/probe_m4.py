import tempfile
import os
from astropy.io import fits


def probe_01_roundtrip_null_string_at_65():
    """O03: Card round-trip with value containing 65 'x' chars followed by ''"""
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_02_roundtrip_null_string_at_67():
    """O03: Card round-trip with value containing 67 'x' chars followed by ''"""
    card1 = fits.Card('CONFIG', "x" * 67 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_03_roundtrip_null_string_at_68():
    """O03: Card round-trip with value containing 68 'x' chars followed by ''"""
    card1 = fits.Card('CONFIG', "x" * 68 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_04_roundtrip_null_string_at_69():
    """O03: Card round-trip with value containing 69 'x' chars followed by ''"""
    card1 = fits.Card('CONFIG', "x" * 69 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_05_roundtrip_null_string_at_64():
    """PRESERVE: Card round-trip with value containing 64 'x' chars followed by '' (known to work)"""
    card1 = fits.Card('CONFIG', "x" * 64 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_06_roundtrip_null_string_at_66():
    """PRESERVE: Card round-trip with value containing 66 'x' chars followed by '' (known to work)"""
    card1 = fits.Card('CONFIG', "x" * 66 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_07_roundtrip_with_suffix():
    """O03: Card round-trip with value containing 55 'x' chars, '', and 10 'x' chars"""
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_08_roundtrip_with_suffix_at_64():
    """PRESERVE: Card round-trip with value containing 64 'x' chars, '', and 10 'x' chars (known to work)"""
    card1 = fits.Card('CONFIG', "x" * 64 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_09_roundtrip_with_suffix_at_66():
    """PRESERVE: Card round-trip with value containing 66 'x' chars, '', and 10 'x' chars (known to work)"""
    card1 = fits.Card('CONFIG', "x" * 66 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_10_escape_sequence_preservation():
    """O04: Card round-trip with properly escaped FITS string 'It''s a test'"""
    card1 = fits.Card('CONFIG', "It''s a test")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_11_empty_string_preservation():
    """O07: Card round-trip with empty string value ''"""
    card1 = fits.Card('CONFIG', "")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_12_boolean_preservation():
    """O05: Card round-trip with boolean value True"""
    card1 = fits.Card('CONFIG', True)
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_13_number_preservation():
    """O05: Card round-trip with integer value 42"""
    card1 = fits.Card('CONFIG', 42)
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


def probe_14_commentary_card_preservation():
    """O06: Card round-trip with COMMENT keyword"""
    card1 = fits.Card('COMMENT', "This is a comment")
    card2 = fits.Card.fromstring(str(card1))
    return card1.value == card2.value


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
