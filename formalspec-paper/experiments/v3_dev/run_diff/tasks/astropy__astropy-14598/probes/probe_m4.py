def probe_01_double_quote_literal_roundtrip():
    """O03: Round-trip test with literal '' at boundary where bug occurs (n=65)"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_02_double_quote_literal_roundtrip_longer():
    """O03: Round-trip test with literal '' at n=67 where bug occurs"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 67 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_03_double_quote_literal_with_suffix():
    """O03: Round-trip test with literal '' followed by more content (n=55)"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "x"*10)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_04_escaped_quote_preservation():
    """O04: Preserve correct FITS escape sequence handling ('It''s' -> 'It's')"""
    from astropy.io import fits
    card1 = fits.Card('TEST', "It''s a test")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_05_empty_string_roundtrip():
    """O07: Empty string round-trip preservation ('' -> '')"""
    from astropy.io import fits
    card1 = fits.Card('EMPTY', "")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_06_single_quote_roundtrip():
    """O07: Single quote round-trip preservation ('x' -> 'x')"""
    from astropy.io import fits
    card1 = fits.Card('SINGLE', "'")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_07_boolean_roundtrip():
    """O05: Boolean value round-trip preservation"""
    from astropy.io import fits
    card1 = fits.Card('BOOL', True)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_08_number_roundtrip():
    """O05: Number value round-trip preservation"""
    from astropy.io import fits
    card1 = fits.Card('NUM', 42.5)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_09_commentary_card_preservation():
    """O06: COMMENT card value preservation"""
    from astropy.io import fits
    card1 = fits.Card('COMMENT', "This is a comment")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_10_history_card_preservation():
    """O06: HISTORY card value preservation"""
    from astropy.io import fits
    card1 = fits.Card('HISTORY', "This is history")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_11_double_quote_in_middle():
    """O03 [A vs B vs C vs D]: Round-trip with '' in middle of string"""
    from astropy.io import fits
    card1 = fits.Card('MIDDLE', "prefix''suffix")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_12_multiple_double_quotes():
    """O03 [A vs B vs C vs D]: Round-trip with multiple '' sequences"""
    from astropy.io import fits
    card1 = fits.Card('MULTI', "a''b''c")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_13_trailing_whitespace_handling():
    """O03 [A vs B vs C vs D]: Round-trip with trailing whitespace and ''"""
    from astropy.io import fits
    card1 = fits.Card('TRAIL', "text''   ")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_14_complex_string_with_quotes():
    """O03 [A vs B vs C vs D]: Round-trip with mixed quote patterns"""
    from astropy.io import fits
    card1 = fits.Card('COMPLEX', "a'b''c'd''e")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_15_null_string_only():
    """O07 [A vs B vs C vs D]: Round-trip with only '' (null string)"""
    from astropy.io import fits
    card1 = fits.Card('NULL', "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_16_escaped_quote_at_boundary():
    """O04 [B vs others]: Test escaped quote at boundary where regex changes matter"""
    from astropy.io import fits
    card1 = fits.Card('BOUNDARY', "x" * 64 + "''" + "y")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_17_comment_with_quotes():
    """O03 [B vs others]: Card with comment containing quotes"""
    from astropy.io import fits
    card1 = fits.Card('COMMENTED', "value", "comment with '' quotes")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value, card1.comment, card2.comment)

def probe_18_hierarch_card_preservation():
    """O06 [B vs others]: HIERARCH card with quotes preservation"""
    from astropy.io import fits
    card1 = fits.Card('HIERARCH TEST', "hierarch''value")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_19_continue_card_behavior():
    """O03 [B vs others]: CONTINUE card behavior with quotes (requires CONTINUE pattern)"""
    from astropy.io import fits
    # Create a card that would trigger CONTINUE parsing - use long string that gets split
    # We'll use a string that exceeds normal length to force CONTINUE-like behavior in parsing
    card1 = fits.Card('LONGSTR', "x" * 50 + "''" + "y" * 30)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_20_mixed_case_keyword():
    """O03 [B vs others]: Mixed case keyword with quotes (tests case handling)"""
    from astropy.io import fits
    card1 = fits.Card('mixedCase', "test''value")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)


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
