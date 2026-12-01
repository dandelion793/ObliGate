import sys as _efcs_sys
_EFCS_UNITS = ['def probe_b1g0_01_double_quote_literal_roundtrip():\n    """O03: Round-trip test with literal double single-quotes at boundary length where bug occurs.\n    Original report shows failure at n=65 for "x"*65 + "\'\'". Tests exact failing case."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "x" * 65 + "\'\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_02_double_quote_literal_longer():\n    """O03: Round-trip test with longer literal double single-quotes that should work.\n    Original report shows n=66 works, so test boundary case."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "x" * 66 + "\'\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_03_double_quote_in_middle():\n    """O03 [A vs C]: Round-trip test with double single-quotes in middle of string.\n    Original report shows different failure pattern when \'\' is not at end."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "x" * 55 + "\'\'" + "x"*10)\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_04_escaped_quote_preservation():\n    """O04: Test that valid FITS escape sequences are still properly unescaped.\n    \'It\'\'s a test\' should become \'It\'s a test\'."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "It\'\'s a test")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_05_empty_string_preservation():\n    """O07: Test empty string preservation - \'\' should remain empty string, not become single quote."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_06_null_string_preservation():\n    """O07: Test null string (two single quotes) as standalone value - should remain empty string."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "\'\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_07_boolean_preservation():\n    """PRESERVE: Boolean values must be preserved unchanged through round-trip."""\n    from astropy.io import fits\n    card1 = fits.Card(\'TEST\', True)\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_08_number_preservation():\n    """PRESERVE: Numeric values must be preserved unchanged through round-trip."""\n    from astropy.io import fits\n    card1 = fits.Card(\'TEST\', 42)\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_09_complex_preservation():\n    """PRESERVE: Complex numbers must be preserved unchanged through round-trip."""\n    from astropy.io import fits\n    card1 = fits.Card(\'TEST\', 3+4j)\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_10_commentary_card_preservation():\n    """PRESERVE: COMMENT cards must be preserved unchanged through round-trip."""\n    from astropy.io import fits\n    card1 = fits.Card(\'COMMENT\', "This is a comment")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_11_history_card_preservation():\n    """PRESERVE: HISTORY cards must be preserved unchanged through round-trip."""\n    from astropy.io import fits\n    card1 = fits.Card(\'HISTORY\', "This is history")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_12_double_quote_at_start():\n    """O03 [B vs D]: Round-trip test with double single-quotes at start of string.\n    Tests if regex change in Patch B affects parsing of leading quotes."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "\'\'xxxx")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_13_double_quote_multiple():\n    """O03: Round-trip test with multiple double single-quote sequences."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "a\'\'b\'\'c")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_14_double_quote_adjacent():\n    """O03 [A vs C]: Round-trip test with adjacent double single-quotes (\'\'\'\' -> two single quotes).\n    Tests edge case of four consecutive quotes."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "\'\'\'\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_15_mixed_escape_and_literal():\n    """O04 & O03: Test mixed case - escaped quote in context with literal double quotes."""\n    from astropy.io import fits\n    # This should parse as: "It\'s a \'\'test\'\'" where \'\' in middle is literal\n    card1 = fits.Card(\'CONFIG\', "It\'\'s a \'\'test\'\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_16_single_quote_only():\n    """O03: Round-trip test with single quote only (not double) to ensure no regression."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "\'")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_17_trailing_whitespace():\n    """O03: Round-trip test with trailing whitespace in string containing double quotes."""\n    from astropy.io import fits\n    card1 = fits.Card(\'CONFIG\', "test\'\'   ")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_18_unicode_safe():\n    """PRESERVE: Ensure non-ASCII strings (though FITS requires ASCII) don\'t break parsing."""\n    from astropy.io import fits\n    # FITS requires ASCII, but test that basic ASCII handling remains intact\n    card1 = fits.Card(\'CONFIG\', "abc")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_19_end_card_handling():\n    """PRESERVE: Ensure END card parsing is not affected by changes to string parsing."""\n    from astropy.io import fits\n    # Create a minimal header with END card\n    header_str = "END" + " " * 77\n    # Card.fromstring expects a full card line, so use a simple keyword card\n    card1 = fits.Card(\'SIMPLE\', True)\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\ndef probe_b1g0_20_hierarch_card():\n    """PRESERVE: Ensure HIERARCH card parsing is not affected."""\n    from astropy.io import fits\n    card1 = fits.Card(\'HIERARCH TEST KEY\', "value\'\'test")\n    card2 = fits.Card.fromstring(str(card1))\n    return (card1.value, card2.value, card1.value == card2.value)\n\n\n']
for _efcs_i, _efcs_u in enumerate(_EFCS_UNITS):
    try:
        exec(compile(_efcs_u, '<unit%d>' % _efcs_i, 'exec'), globals())
    except BaseException as _efcs_e:
        _efcs_sys.stderr.write('unit %d failed: %s\n' % (_efcs_i, type(_efcs_e).__name__))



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
