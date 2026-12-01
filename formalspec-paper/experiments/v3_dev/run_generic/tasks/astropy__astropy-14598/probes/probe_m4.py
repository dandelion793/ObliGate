import re
from astropy.io import fits


def probe_01_double_quotes_at_boundary():
    """O01: _parse_value should preserve double single-quotes ('') as literal content when they appear in FITS string values, not convert them to single single-quotes (') when parsing from string representation.
    Test case with 65 x's followed by '' - the failing case from the report."""
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_02_double_quotes_longer_string():
    """O01: _parse_value should preserve double single-quotes ('') as literal content when they appear in FITS string values.
    Test case with 68 x's followed by '' - another failing case from the report."""
    card1 = fits.Card('CONFIG', "x" * 68 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_03_roundtrip_consistency():
    """O03: Card.fromstring should produce a card with identical .value property as the original card when round-tripping through str(card) and Card.fromstring(str(card)), including cases where the value contains '' as literal content.
    Test case with 64 x's followed by '' - the passing case from the report."""
    card1 = fits.Card('CONFIG', "x" * 64 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_04_escaped_quote_preservation():
    """O04: The existing behavior for valid FITS string escape sequences must be preserved: when '' appears as part of a properly formatted FITS string (e.g., 'It''s a test'), it should be converted to 'It's a test'.
    Test proper escaping behavior."""
    card1 = fits.Card('TEST', "It''s a test")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_05_escaped_quote_multiple():
    """O04: The existing behavior for valid FITS string escape sequences must be preserved.
    Test multiple escaped quotes in one string."""
    card1 = fits.Card('TEST', "a''b''c")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_06_empty_string_preservation():
    """O07: The existing behavior for empty strings and null strings must be preserved; specifically, a FITS string value of '' (empty string) should remain an empty string after parsing, not become a single quote character.
    Test empty string handling."""
    card1 = fits.Card('EMPTY', "")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'is_empty': len(card1.value) == 0 and len(card2.value) == 0
    }


def probe_07_double_quote_only():
    """O07: The existing behavior for empty strings and null strings must be preserved.
    Test string containing only two single quotes."""
    card1 = fits.Card('NULL', "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'length': len(card1.value)
    }


def probe_08_commentary_card_preservation():
    """PRESERVE: The existing behavior for commentary cards (COMMENT, HISTORY, etc.) must be preserved.
    Test COMMENT card with double quotes."""
    card1 = fits.Card('COMMENT', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'keyword': card1.keyword,
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_09_boolean_preservation():
    """PRESERVE: The existing behavior for non-string values (booleans, numbers, complex numbers) must be preserved.
    Test boolean value."""
    card1 = fits.Card('TEST', True)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'type': type(card1.value).__name__
    }


def probe_10_number_preservation():
    """PRESERVE: The existing behavior for non-string values (booleans, numbers, complex numbers) must be preserved.
    Test integer value."""
    card1 = fits.Card('TEST', 42)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'type': type(card1.value).__name__
    }


def probe_11_complex_preservation():
    """PRESERVE: The existing behavior for non-string values (booleans, numbers, complex numbers) must be preserved.
    Test complex number value."""
    card1 = fits.Card('TEST', 3+4j)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'type': type(card1.value).__name__
    }


def probe_12_mixed_content_with_quotes():
    """O02: _parse_value should correctly handle the FITS string escape sequence where '' represents a single quote character within a string, but only for escaped quotes, not for literal '' sequences.
    Test string with both literal '' and escaped '' patterns."""
    card1 = fits.Card('MIXED', "prefix''suffix''and''more''content")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value,
        'original_count': card1.value.count("''"),
        'parsed_count': card2.value.count("'")
    }


def probe_13_boundary_length_effect():
    """O01: _parse_value should preserve double single-quotes ('') as literal content.
    Test boundary case around the problematic length range (55-65) with appended content."""
    card1 = fits.Card('CONFIG', "x" * 55 + "''" + "y" * 10)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_length': len(card1.value),
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_14_hierarch_card_preservation():
    """PRESERVE: The existing behavior for commentary cards (COMMENT, HISTORY, etc.) must be preserved.
    Test HIERARCH card with double quotes."""
    card1 = fits.Card('HIERARCH TEST KEY', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'keyword': card1.keyword,
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_15_string_with_trailing_spaces():
    """O01: _parse_value should preserve double single-quotes ('') as literal content.
    Test string with trailing spaces and double quotes."""
    card1 = fits.Card('TEST', "hello''   ")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': repr(card1.value),
        'parsed_value': repr(card2.value),
        'equal': card1.value == card2.value
    }


def probe_16_string_with_leading_spaces():
    """O01: _parse_value should preserve double single-quotes ('') as literal content.
    Test string with leading spaces and double quotes."""
    card1 = fits.Card('TEST', "   ''world")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': repr(card1.value),
        'parsed_value': repr(card2.value),
        'equal': card1.value == card2.value
    }


def probe_17_nested_quotes_pattern():
    """O02: _parse_value should correctly handle the FITS string escape sequence where '' represents a single quote character within a string, but only for escaped quotes, not for literal '' sequences.
    Test pattern with alternating escaped and literal quotes."""
    card1 = fits.Card('TEST', "a''b''c''d")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'original_single_quotes': card1.value.count("'"),
        'parsed_single_quotes': card2.value.count("'")
    }


def probe_18_unicode_safe_string():
    """PRESERVE: The existing behavior for non-string values must be preserved.
    Test string with ASCII-only content (no unicode) to ensure basic functionality."""
    card1 = fits.Card('TEST', "normal string without quotes")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_19_end_card_handling():
    """PRESERVE: The existing behavior for commentary cards must be preserved.
    Test END card (should not be affected by quote parsing)."""
    # Create a minimal header with END card
    header = fits.Header()
    header['TEST'] = 'value'
    # Convert to string and parse back
    header_str = header.tostring()
    # Extract first card string (not full header parsing)
    # Since we need to test Card.fromstring specifically, create a simple card
    card1 = fits.Card('END', '')
    # But END is special, so test with regular card instead
    card1 = fits.Card('SIMPLE', True)
    card2 = fits.Card.fromstring(str(card1))
    return {
        'keyword': card1.keyword,
        'original_value': card1.value,
        'parsed_value': card2.value,
        'equal': card1.value == card2.value
    }


def probe_20_null_string_edge_case():
    """O07: The existing behavior for empty strings and null strings must be preserved.
    Test edge case: string with just two single quotes (the literal null string representation)."""
    card1 = fits.Card('NULL', "''")
    card2 = fits.Card.fromstring(str(card1))
    return {
        'original_value': card1.value,
        'parsed_value': card2.value,
        'original_len': len(card1.value),
        'parsed_len': len(card2.value),
        'is_empty_string': card1.value == "" and card2.value == ""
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
