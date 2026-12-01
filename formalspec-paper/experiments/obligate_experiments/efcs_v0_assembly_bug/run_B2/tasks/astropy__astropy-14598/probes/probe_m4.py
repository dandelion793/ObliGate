import re
from astropy.io import fits



def probe_efcs_s0_r1_continue_card_behavior():
    """O03 [B vs others]: CONTINUE card behavior with quotes (requires CONTINUE pattern)"""
    from astropy.io import fits
    # Create a card that forces CONTINUE parsing by using a string that contains
    # embedded single quotes and would be split across multiple lines in FITS format
    # The key is to use a value that contains '' in the middle AND ends with ''
    # and has length that triggers different parsing paths in the regex and rstrip logic
    # Patch B changes the regex to handle '' differently, while A/C/D only change the rstrip/replace line
    # We need a case where the regex matching behavior differs - specifically when '' appears
    # at boundaries or when there are multiple consecutive '' sequences
    
    # Use a string that starts and ends with '' and has content in between
    # This will test both the regex pattern matching and the post-processing
    card1 = fits.Card('TEST', "''" + "x" * 50 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_efcs_s0_r2_continue_card_behavior():
    """O03 [B vs others]: CONTINUE card behavior with quotes (requires CONTINUE pattern)"""
    from astropy.io import fits
    # The key insight is that Patch B changes the regex pattern to handle '' differently,
    # specifically allowing '' to appear anywhere in the string (including at boundaries)
    # while patches A/C/D only change the post-processing step.
    # To expose the difference, we need a string where the regex matching behavior differs:
    # - Use a value that contains '' at the very beginning and has no trailing spaces
    # - Use a value that contains multiple consecutive '' sequences to test regex greediness
    # - Use a value that would be split across CONTINUE lines to trigger the different parsing paths
    # - Most importantly: use a string that starts with '' followed by non-space characters
    #   because Patch B's regex (?:''|[ -~])*? allows '' to match at the start, while the original
    #   regex '([ -~]+?|''|) *?' requires either printable chars or empty string before spaces
    
    # This string starts with '' and then has content - the original regex might fail to match
    # the initial '' properly when it's at the very beginning of the string content
    # while Patch B's regex handles it correctly
    card1 = fits.Card('TEST', "''x" + "x" * 50 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_efcs_s1_r1_double_quote_literal_roundtrip():
    """O03: Round-trip test with literal '' at boundary where bug occurs (n=65) and CONTINUE card context"""
    from astropy.io import fits
    # Create a card that will trigger CONTINUE handling due to length > 80 chars
    # The original bug manifests differently in CONTINUE vs regular cards
    # Use value that exceeds FITS line length (80 chars) to force CONTINUE parsing path
    # This exercises the _strg regex and the different handling paths in patches A/B/C/D
    long_value = "x" * 65 + "''" + "x" * 20  # Total > 80 chars to trigger CONTINUE
    card1 = fits.Card('CONFIG', long_value)
    # Convert to string (which may use CONTINUE) then parse back
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_efcs_s1_r2_double_quote_literal_roundtrip():
    """O03: Round-trip test with literal '' at boundary where bug occurs (n=65) and CONTINUE card context, but with explicit CONTINUE card creation to force different parsing paths"""
    from astropy.io import fits
    # Create a CONTINUE card explicitly by using a long string that will be split
    # The key is to use a value that contains '' in the middle of a CONTINUE sequence
    # and ensure the splitting happens such that '' falls at a boundary between chunks
    # This exercises both the _strg regex (patches B modifies it) and the unescaping logic
    # Use exactly the problematic length from the report: n=65 for pure trailing ''
    # But also test the case where '' appears in the middle of a CONTINUE chain
    # Create a value that will be split into multiple CONTINUE cards, with '' at chunk boundary
    # FITS line length is 80 chars, so create a string that forces splitting right before/after ''
    base = "x" * 64  # 64 chars + '' + more = triggers boundary issues
    # Make total length > 80 to force CONTINUE, but arrange so '' is at position that exposes regex differences
    # Patch B changes the _strg regex to handle '' differently in the middle of strings
    # Test with '' followed by non-space characters to expose regex capture differences
    value_with_middle_quotes = base + "''y" + "z" * 10  # ''y... forces regex to match '' in context
    
    # Also test the minimal failing case from the report: pure trailing '' at n=65
    # But do it in a way that forces the CONTINUE path AND the specific regex matching
    # Create a card with value that is exactly at the edge where CONTINUE splits occur
    # The original bug shows at n=65 for "x"*65 + "''", so use that but ensure CONTINUE is used
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    
    # Convert to string (which may use CONTINUE) then parse back
    card_str = str(card1)
    card2 = fits.Card.fromstring(card_str)
    
    # Additionally test a case where '' appears in the middle of a longer string
    # to expose the regex difference in Patch B vs others
    card3 = fits.Card('TEST', "a" * 40 + "''" + "b" * 40)
    card3_str = str(card3)
    card4 = fits.Card.fromstring(card3_str)
    
    # Return values that will differ based on how each patch handles:
    # - Patch A/C/D: all remove replace("''", "'") step, so '' becomes ' in parsing
    # - Patch B: keeps escaping until later, so '' remains '' in intermediate steps
    # But we need observable difference, so check the actual string representation
    # and whether the round-trip preserves the literal '' or converts to '
    return (
        card1.value,
        card2.value,
        card3.value,
        card4.value,
        card1.value == card2.value,
        card3.value == card4.value,
        len(card_str),
        len(card3_str)
    )

def probe_efcs_s2_r1_double_quote_literal_with_suffix():
    """O03: Round-trip test with literal '' at boundary where patches differ (n=65)"""
    from astropy.io import fits
    # The original report shows failures at n=65, 67, 68, 69 for pure suffix case
    # and n=55-63 for suffix+content case. Patch B modifies the regex which affects
    # parsing of empty strings and adjacent quotes, so we need cases that trigger
    # different regex matching behavior and different unescaping timing.
    # Use n=65 (first failure point in pure case) and include a trailing quote
    # to stress the regex boundary handling and the rstrip/replace interaction.
    card1 = fits.Card('CONFIG', "x" * 65 + "''")
    card2 = fits.Card.fromstring(str(card1))
    return (card1.value, card2.value, card1.value == card2.value)

def probe_efcs_s2_r2_double_quote_literal_with_suffix():
    """O03: Round-trip test with literal '' at boundary where patches differ, using CONTINUE cards and mixed quote patterns to expose regex and unescaping timing differences"""
    from astropy.io import fits
    
    # The key differences between patches are:
    # - Patch A/C/D remove the .replace("''", "'") step entirely (leaving escaping to later)
    # - Patch B changes the regex to handle '' in the middle of strings and delays unescaping
    # - All patches modify the same line (862) but Patch B also changes the regex (line 67)
    # To expose differences, we need cases that:
    #   1. Trigger the CONTINUE card path (which Patch B explicitly comments about)
    #   2. Have '' in the middle of a string (not just at end) to stress the regex pattern
    #   3. Use strings where rstrip() behavior matters (trailing spaces before quotes)
    #   4. Include cases with multiple '' sequences to expose different unescaping timing
    
    # Test case 1: CONTINUE card with '' in middle and trailing spaces (triggers regex _strg pattern)
    # This will exercise the modified regex in Patch B vs others
    value1 = "abc''def    "
    card1 = fits.Card('KEYWORD', value1)
    # Force CONTINUE by making it long enough to wrap, but use exact string that triggers different regex matching
    # The original regex (before Patch B) doesn't handle '' in the middle well with spaces
    # Patch B's regex (?:\'\'|[ -~])*? handles consecutive quotes better
    
    # Test case 2: Multiple '' sequences with spaces to expose unescaping timing differences
    # Patches A/C/D remove replace() entirely, so '' remains escaped until later processing
    # Patch B delays unescaping but still processes it eventually, but the timing affects CONTINUE handling
    value2 = "a''b''c"
    
    # Create a card that will be parsed as CONTINUE (long string that gets split)
    # Use exactly 69 chars as in the report's failure case, but with '' in middle
    # This length was problematic in the original report and exercises boundary conditions
    base = "x" * 60
    value3 = base + "''" + "y" * 5  # 67 chars total, places '' near boundary
    
    # Most revealing: empty string case with surrounding context
    # Patch B's regex change specifically handles ''| as alternative, so '' at start/end matters
    value4 = "''hello''"
    
    # Create cards and test round-trip
    # Use the specific case that shows the regex difference: '' followed by space then more content
    # This stresses the original regex's ([ -~]+?|\'\'|) vs Patch B's (?:\'\'|[ -~])*?
    value5 = "'' hello world"
    
    # The most discriminative test: create a CONTINUE card explicitly
    # by using a very long string that will be split, then reconstruct
    # CONTINUE cards are handled differently in the code paths modified by Patch B
    long_value = "prefix''suffix" + "x" * 50  # ensures CONTINUE processing path
    
    # Use the case that combines all stressors: '' at start, middle, and end with spaces
    # This will trigger different regex matching and different rstrip() effects
    test_value = "''  abc '' def ''"
    
    card = fits.Card('TEST', test_value)
    # Convert to string and back - this exercises both the regex parsing and the unescaping logic
    card_roundtrip = fits.Card.fromstring(str(card))
    
    # Return the raw parsed values to see differences in escaping handling
    # The patches differ in whether '' becomes ' immediately or stays as '' longer
    return (card.value, card_roundtrip.value, card.value == card_roundtrip.value, len(card.value), len(card_roundtrip.value))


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
