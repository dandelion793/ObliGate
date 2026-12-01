import re

def probe_01_double_quote_at_boundary():
    """PRESERVE: Double single quotes at boundary (length 65) should round-trip correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_02_double_quote_at_boundary_plus_one():
    """PRESERVE: Double single quotes at boundary+1 (length 66) should round-trip correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 66 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_03_double_quote_in_middle():
    """O03: Double single quotes in middle of string (55 chars prefix) should round-trip correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_04_double_quote_in_middle_boundary():
    """O03: Double single quotes in middle at boundary (64 chars prefix) should round-trip correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 64 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_05_double_quote_in_middle_boundary_plus_one():
    """O03: Double single quotes in middle at boundary+1 (65 chars prefix) should round-trip correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 65 + "''" + "x" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_06_empty_string_with_double_quotes():
    """O03: Empty string with double single quotes should be handled correctly"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_07_single_quote_only():
    """PRESERVE: Single quote only should be handled as invalid or preserved"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "'")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_08_triple_quotes():
    """O03: Triple single quotes should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "'''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_09_four_quotes():
    """O03: Four single quotes should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_10_double_quotes_with_spaces():
    """O03: Double single quotes with surrounding spaces should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', " x '' y ")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_11_double_quotes_at_start():
    """O03: Double single quotes at start of string should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "''xxxx")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_12_double_quotes_at_end():
    """O03: Double single quotes at end of string should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "xxxx''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_13_long_string_with_double_quotes():
    """O03: Long string (100 chars) with double single quotes should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "x" * 98 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_14_mixed_quotes_and_numbers():
    """O03: Mixed content with double single quotes and numbers should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "test123''456")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_15_double_quotes_in_commentary_card():
    """PRESERVE: Double single quotes in COMMENT card should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('COMMENT', "test''value")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_16_hierarch_card_with_double_quotes():
    """PRESERVE: Double single quotes in HIERARCH card should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('HIERARCH TEST VALUE', "test''value")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_17_unicode_string_with_double_quotes():
    """PRESERVE: Unicode string with double single quotes should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "café''test")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_18_null_string_only():
    """O03: Null string (empty string) should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_19_double_quotes_with_special_chars():
    """O03: Double single quotes with special characters should be handled consistently"""
    from astropy.io import fits
    card1 = fits.Card('CONFIG', "test@#$%''^&*()")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value)
    }

def probe_20_regex_pattern_check():
    """PRESERVE: Verify the regex pattern used for string parsing contains expected patterns"""
    from astropy.io.fits.card import Card
    # Check if the _strg pattern is present and contains the expected components
    pattern_str = Card._strg
    has_double_quote = "''" in pattern_str
    has_non_greedy = "?" in pattern_str
    return {
        'pattern': pattern_str,
        'has_double_quote': has_double_quote,
        'has_non_greedy': has_non_greedy,
        'pattern_length': len(pattern_str)
    }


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
