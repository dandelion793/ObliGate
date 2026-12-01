def probe_01_empty_input():
    """O05: get_isbn_or_asin("") returns ("", "")"""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("")

def probe_02_uppercase_asin():
    """O01, O02, O03: get_isbn_or_asin("B06XYHVXVJ") returns ("", "B06XYHVXVJ") and is_valid_identifier("", "B06XYHVXVJ") returns True"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("B06XYHVXVJ")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_03_lowercase_asin():
    """O01, O02, O03: get_isbn_or_asin("b06xyhvxvj") returns ("", "B06XYHVXVJ") and is_valid_identifier("", "B06XYHVXVJ") returns True"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("b06xyhvxvj")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_04_isbn10():
    """O01, O03: get_isbn_or_asin("0307594467") returns ("0307594467", "") and is_valid_identifier("0307594467", "") returns True"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("0307594467")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_05_isbn13():
    """O01, O03: get_isbn_or_asin("9780307594467") returns ("9780307594467", "") and is_valid_identifier("9780307594467", "") returns True"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("9780307594467")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_06_short_asin():
    """O03: get_isbn_or_asin("B123") returns ("", "B123") and is_valid_identifier("", "B123") returns False [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("B123")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_07_long_asin():
    """O03: get_isbn_or_asin("B06XYHVXVJ123") returns ("", "B06XYHVXVJ123") and is_valid_identifier("", "B06XYHVXVJ123") returns False [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("B06XYHVXVJ123")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_08_non_b_asin():
    """O03: get_isbn_or_asin("X06XYHVXVJ") returns ("X06XYHVXVJ", "") and is_valid_identifier("X06XYHVXVJ", "") returns False [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier
    isbn, asin = get_isbn_or_asin("X06XYHVXVJ")
    valid = is_valid_identifier(isbn, asin)
    return (isbn, asin, valid)

def probe_09_isbn10_with_hyphens():
    """O01: get_isbn_or_asin("0-307-59446-7") returns ("0307594467", "") [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_isbn_or_asin
    isbn, asin = get_isbn_or_asin("0-307-59446-7")
    return (isbn, asin)

def probe_10_get_identifier_forms_asin():
    """O04, O07: get_identifier_forms("", "B06XYHVXVJ") returns ["B06XYHVXVJ"] [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("", "B06XYHVXVJ")

def probe_11_get_identifier_forms_isbn10():
    """O04, O06: get_identifier_forms("0307594467", "") returns ["0307594467", "9780307594467"] [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("0307594467", "")

def probe_12_get_identifier_forms_isbn13():
    """O04, O06: get_identifier_forms("9780307594467", "") returns ["0307594467", "9780307594467"] [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("9780307594467", "")

def probe_13_get_identifier_forms_empty():
    """O05: get_identifier_forms("", "") returns []"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("", "")

def probe_14_get_identifier_forms_invalid_isbn():
    """O08: get_identifier_forms("invalid", "") returns [] [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("invalid", "")

def probe_15_get_identifier_forms_mixed():
    """O04: get_identifier_forms("0307594467", "B06XYHVXVJ") returns ["0307594467", "9780307594467", "B06XYHVXVJ"] [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("0307594467", "B06XYHVXVJ")

def probe_16_preserve_canonical_import():
    """PRESERVE: canonical function still available and works on ISBNs"""
    from openlibrary.utils.isbn import canonical
    return canonical("0-307-59446-7")

def probe_17_preserve_to_isbn_13_import():
    """PRESERVE: to_isbn_13 function still available and works"""
    from openlibrary.utils.isbn import to_isbn_13
    return to_isbn_13("0307594467")

def probe_18_preserve_isbn_13_to_isbn_10_import():
    """PRESERVE: isbn_13_to_isbn_10 function still available and works"""
    from openlibrary.utils.isbn import isbn_13_to_isbn_10
    return isbn_13_to_isbn_10("9780307594467")

def probe_19_from_isbn_asin_call():
    """O01, O02, O03, O04, O06, O07, O08: Edition.from_isbn("B06XYHVXVJ") should not crash and should use ASIN logic [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import Edition
    # We can't actually call the full method without database setup, but we can observe the identifier parsing logic it uses
    # Since the change request says the method now uses the new helpers, we test the helpers that would be called
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier, get_identifier_forms
    isbn, asin = get_isbn_or_asin("B06XYHVXVJ")
    valid = is_valid_identifier(isbn, asin)
    forms = get_identifier_forms(isbn, asin)
    return (isbn, asin, valid, forms)

def probe_20_from_isbn_isbn10_call():
    """O01, O03, O04, O06, O08: Edition.from_isbn("0307594467") should not crash and should use ISBN logic [A vs C vs D vs E vs F vs G vs H vs J vs L vs M vs N vs O vs P vs S vs U vs V]"""
    from openlibrary.core.models import get_isbn_or_asin, is_valid_identifier, get_identifier_forms
    isbn, asin = get_isbn_or_asin("0307594467")
    valid = is_valid_identifier(isbn, asin)
    forms = get_identifier_forms(isbn, asin)
    return (isbn, asin, valid, forms)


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
