def probe_01_iso639_1_lowercase():
    """O01: format_languages accepts lowercase ISO-639-1 two-letter code 'en'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["en"])


def probe_02_iso639_1_uppercase():
    """O01: format_languages accepts uppercase ISO-639-1 two-letter code 'ES'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["ES"])


def probe_03_iso639_1_mixed_case():
    """O01: format_languages accepts mixed-case ISO-639-1 two-letter code 'Fr'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["Fr"])


def probe_04_english_full_name():
    """O02: format_languages accepts English full language name 'English'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["English"])


def probe_05_native_full_name():
    """O02: format_languages accepts native language name 'Deutsch'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["Deutsch"])


def probe_06_mixed_language_forms():
    """O01,O02: format_languages handles mixed forms mapping to same language: ['en', 'English', 'Deutsch']"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["en", "English", "Deutsch"])


def probe_07_deduplication_preserves_first():
    """O03: format_languages deduplicates same-language inputs preserving first occurrence order"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["eng", "English", "en"])


def probe_08_deduplication_multiple_duplicates():
    """O03: format_languages deduplicates multiple duplicates of same language"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["eng", "eng", "ENG", "Eng"])


def probe_09_deduplication_across_forms():
    """O03: format_languages deduplicates across MARC, ISO, and English forms"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["eng", "en", "English", "eng"])


def probe_10_empty_input():
    """PRESERVE: format_languages returns empty list for empty input"""
    from openlibrary.catalog.utils import format_languages
    return format_languages([])


def probe_11_single_marc_code():
    """PRESERVE: format_languages handles single MARC three-letter code case-insensitively"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["ENG"])


def probe_12_unknown_token():
    """PRESERVE: format_languages raises InvalidLanguage for unknown token"""
    from openlibrary.catalog.utils import format_languages
    try:
        format_languages(["xyz"])
        return None
    except Exception as e:
        return type(e).__name__


def probe_13_marc_and_unknown_mixed():
    """PRESERVE: format_languages raises InvalidLanguage when any token is unknown (even if others are valid)"""
    from openlibrary.catalog.utils import format_languages
    try:
        format_languages(["eng", "xyz"])
        return None
    except Exception as e:
        return type(e).__name__


def probe_14_none_input():
    """PRESERVE: format_languages handles None input (if supported by current signature)"""
    from openlibrary.catalog.utils import format_languages
    try:
        format_languages(None)
        return None
    except Exception as e:
        return type(e).__name__


def probe_15_list_with_none_element():
    """PRESERVE: format_languages behavior with None as list element"""
    from openlibrary.catalog.utils import format_languages
    try:
        format_languages(["eng", None])
        return None
    except Exception as e:
        return type(e).__name__


def probe_16_two_distinct_languages():
    """PRESERVE: format_languages preserves distinct languages without deduplication"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["eng", "spa"])


def probe_17_marc_and_iso_distinct():
    """PRESERVE: format_languages preserves distinct languages when MARC and ISO map to different languages"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["eng", "fr"])


def probe_18_unicode_native_name():
    """O02: format_languages accepts Unicode native name 'Español'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["Español"])


def probe_19_case_insensitive_native_name():
    """O02: format_languages accepts case-insensitive native name 'español'"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["español"])


def probe_20_mixed_case_iso_and_native():
    """O01,O02: format_languages handles mixed-case ISO and native forms mapping to same language"""
    from openlibrary.catalog.utils import format_languages
    return format_languages(["ES", "español"])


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
