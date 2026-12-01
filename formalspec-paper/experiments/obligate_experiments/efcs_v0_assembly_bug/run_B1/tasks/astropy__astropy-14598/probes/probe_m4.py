def probe_b1g0_01_double_quote_literal_roundtrip():
    """O03: Round-trip test with literal double single-quotes at boundary length where bug occurs.
    Original report shows failure at n=65 for "x"*65 + "''". Tests exact failing case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_02_double_quote_literal_longer():
    """O03: Round-trip test with longer literal double single-quotes that should work.
    Original report shows n=66 works, so test boundary case."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 66 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_03_double_quote_in_middle():
    """O03 [A vs C]: Round-trip test with double single-quotes in middle of string.
    Original report shows different failure pattern when '' is not at end."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "x"*10)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_04_escaped_quote_preservation():
    """O04: Test that valid FITS escape sequences are still properly unescaped.
    'It''s a test' should become 'It's a test'."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "It''s a test")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_05_empty_string_preservation():
    """O07: Test empty string preservation - '' should remain empty string, not become single quote."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_06_null_string_preservation():
    """O07: Test null string (two single quotes) as standalone value - should remain empty string."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_07_boolean_preservation():
    """PRESERVE: Boolean values must be preserved unchanged through round-trip."""
    from astropy.io import fits
    card1 = fits.Card('TEST', True)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_08_number_preservation():
    """PRESERVE: Numeric values must be preserved unchanged through round-trip."""
    from astropy.io import fits
    card1 = fits.Card('TEST', 42)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_09_complex_preservation():
    """PRESERVE: Complex numbers must be preserved unchanged through round-trip."""
    from astropy.io import fits
    card1 = fits.Card('TEST', 3+4j)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_10_commentary_card_preservation():
    """PRESERVE: COMMENT cards must be preserved unchanged through round-trip."""
    from astropy.io import fits
    card1 = fits.Card('COMMENT', "This is a comment")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_11_history_card_preservation():
    """PRESERVE: HISTORY cards must be preserved unchanged through round-trip."""
    from astropy.io import fits
    card1 = fits.Card('HISTORY', "This is history")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_12_double_quote_at_start():
    """O03 [B vs D]: Round-trip test with double single-quotes at start of string.
    Tests if regex change in Patch B affects parsing of leading quotes."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''xxxx")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_13_double_quote_multiple():
    """O03: Round-trip test with multiple double single-quote sequences."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "a''b''c")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_14_double_quote_adjacent():
    """O03 [A vs C]: Round-trip test with adjacent double single-quotes ('''' -> two single quotes).
    Tests edge case of four consecutive quotes."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_15_mixed_escape_and_literal():
    """O04 & O03: Test mixed case - escaped quote in context with literal double quotes."""
    from astropy.io import fits
    # This should parse as: "It's a ''test''" where '' in middle is literal
    card1 = fits.Card('CONFIG', "It''s a ''test''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_16_single_quote_only():
    """O03: Round-trip test with single quote only (not double) to ensure no regression."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "'")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_17_trailing_whitespace():
    """O03: Round-trip test with trailing whitespace in string containing double quotes."""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "test''   ")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_18_unicode_safe():
    """PRESERVE: Ensure non-ASCII strings (though FITS requires ASCII) don't break parsing."""
    from astropy.io import fits
    # FITS requires ASCII, but test that basic ASCII handling remains intact
    card1 = fits.Card('CONFIG', "abc")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_19_end_card_handling():
    """PRESERVE: Ensure END card parsing is not affected by changes to string parsing."""
    from astropy.io import fits
    # Create a minimal header with END card
    header_str = "END" + " " * 77
    # Card.fromstring expects a full card line, so use a simple keyword card
    card1 = fits.Card('SIMPLE', True)
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_b1g0_20_hierarch_card():
    """PRESERVE: Ensure HIERARCH card parsing is not affected."""
    from astropy.io import fits
    card1 = fits.Card('HIERARCH TEST KEY', "value''test")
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
