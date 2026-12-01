import sys
import os

def probe_01_iso639_1_basic():
    """O01: format_languages should accept ISO-639-1 2-letter codes and map them to MARC codes.
    Tests basic ISO-639-1 input 'es' -> 'spa'.
    """
    # Import inside function to avoid issues when module doesn't exist yet
    try:
        from openlibrary.catalog.utils import format_languages
        return format_languages(["es"])
    except Exception as e:
        return str(type(e).__name__)

def probe_02_full_name_english():
    """O02: format_languages should accept full language names (English) and resolve to MARC codes.
    Tests 'German' -> 'ger'.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        return format_languages(["German"])
    except Exception as e:
        return str(type(e).__name__)

def probe_03_deduplication_order():
    """O03: format_languages should de-duplicate results while preserving order of first occurrence.
    Tests ['eng', 'eng'] -> single entry, and ['fre', 'eng', 'fre'] -> ['fre', 'eng'] order.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["fre", "eng", "fre"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_04_mixed_formats_dedup():
    """O03: Deduplication across different representations of same language.
    Tests ['eng', 'English'] -> single entry (should be 'eng').
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["eng", "English"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_05_case_insensitivity():
    """PRESERVE: format_languages should handle MARC codes case-insensitively (existing behavior).
    Tests ['ENG', 'Fre'] -> ['/languages/eng', '/languages/fre'].
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["ENG", "Fre"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_06_empty_input():
    """PRESERVE: format_languages should return empty list for empty input (existing behavior).
    """
    try:
        from openlibrary.catalog.utils import format_languages
        return format_languages([])
    except Exception as e:
        return str(type(e).__name__)

def probe_07_unknown_language():
    """PRESERVE: format_languages should raise InvalidLanguage for unknown tokens (existing behavior).
    Tests ['xyz'] -> InvalidLanguage.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["xyz"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_08_native_name():
    """O02: format_languages should accept native language names.
    Tests 'Deutsch' -> 'ger'.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        return format_languages(["Deutsch"])
    except Exception as e:
        return str(type(e).__name__)

def probe_09_iso639_1_case_variants():
    """O01: ISO-639-1 codes should be handled case-insensitively.
    Tests ['ES', 'es', 'Es'] -> all should normalize to 'spa'.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["ES", "es", "Es"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_10_duplicate_mixed_case():
    """O03: Deduplication should work across case variants.
    Tests ['ENG', 'eng'] -> single entry.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["ENG", "eng"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_11_multiple_languages_mixed_formats():
    """O01,O02,O03: Combined test of ISO-639-1, English name, and deduplication.
    Tests ['es', 'Spanish', 'spa'] -> single '/languages/spa'.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["es", "Spanish", "spa"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_12_invalid_iso639_1():
    """O01: Should raise InvalidLanguage for invalid ISO-639-1 codes.
    Tests ['xx'] -> InvalidLanguage.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["xx"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_13_none_input():
    """PRESERVE: Behavior with None input (if iterable handling is preserved).
    Note: format_languages expects Iterable, but we test how it handles None.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        # This may raise TypeError or other exception depending on implementation
        format_languages(None)
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_14_whitespace_handling():
    """O01,O02: Should handle whitespace in inputs gracefully.
    Tests [' es ', ' German '] -> normalized forms.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages([" es ", " German "])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_15_empty_string():
    """Edge case: empty string in input list.
    Tests [''] -> should raise InvalidLanguage or handle gracefully.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages([""])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_16_two_letter_code_not_in_mapping():
    """O01: Behavior for ISO-639-1 code that might not be in some patches' mappings.
    Tests 'zz' (non-existent code) -> InvalidLanguage.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["zz"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_17_full_name_not_in_mapping():
    """O02: Behavior for English language name not in some patches' mappings.
    Tests 'Klingon' -> InvalidLanguage.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["Klingon"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_18_marc_code_with_extra_chars():
    """PRESERVE: Existing behavior with MARC codes that have extra chars.
    Tests ['eng!'] -> should raise InvalidLanguage (since /languages/eng! doesn't exist).
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["eng!"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)

def probe_19_deduplication_preserves_first():
    """O03: Deduplication must preserve order of first occurrence, not last.
    Tests ['fre', 'eng', 'fre', 'deu', 'eng'] -> ['fre', 'eng', 'deu'].
    """
    try:
        from openlibrary.catalog.utils import format_languages
        result = format_languages(["fre", "eng", "fre", "deu", "eng"])
        return [item["key"] for item in result]
    except Exception as e:
        return str(type(e).__name__)

def probe_20_mixed_valid_invalid():
    """O01,O02,O03: Behavior when some inputs are valid and some invalid.
    Tests ['es', 'xyz', 'German'] -> should raise InvalidLanguage on 'xyz'.
    """
    try:
        from openlibrary.catalog.utils import format_languages
        format_languages(["es", "xyz", "German"])
        return "no_exception"
    except Exception as e:
        return str(type(e).__name__)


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
