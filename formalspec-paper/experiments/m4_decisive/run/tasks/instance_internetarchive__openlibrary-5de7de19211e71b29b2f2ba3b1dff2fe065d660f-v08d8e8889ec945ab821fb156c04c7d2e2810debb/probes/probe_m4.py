"""PROBES for the ISBN/ASIN identifier handling change request."""

def probe_01_get_isbn_or_asin_empty():
    """O01: get_isbn_or_asin returns tuple with one non-empty string or both empty.
    O05: Empty string input returns ("", "")"""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("")

def probe_02_get_isbn_or_asin_isbn10():
    """O01: get_isbn_or_asin returns tuple with ISBN in index 0 and ASIN in index 1.
    O06: ISBN-10 input produces normalized ISBN in first position."""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("0345391802")

def probe_03_get_isbn_or_asin_isbn13():
    """O01: get_isbn_or_asin returns tuple with ISBN in index 0 and ASIN in index 1.
    O06: ISBN-13 input produces normalized ISBN in first position."""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("9780345391803")

def probe_04_get_isbn_or_asin_asin_lowercase():
    """O01: get_isbn_or_asin returns tuple with ISBN in index 0 and ASIN in index 1.
    O02: ASIN input converted to uppercase regardless of case."""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("b06xyhvxvj")

def probe_05_get_isbn_or_asin_asin_mixedcase():
    """O01: get_isbn_or_asin returns tuple with ISBN in index 0 and ASIN in index 1.
    O02: ASIN input converted to uppercase regardless of case."""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("B06XyHvXvJ")

def probe_06_get_isbn_or_asin_asin_uppercase():
    """O01: get_isbn_or_asin returns tuple with ISBN in index 0 and ASIN in index 1.
    O02: ASIN input converted to uppercase (already uppercase)."""
    from openlibrary.core.models import get_isbn_or_asin
    return get_isbn_or_asin("B06XYHVXVJ")

def probe_07_is_valid_identifier_isbn10():
    """O03: is_valid_identifier returns True for ISBN length 10."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("0345391802", "")

def probe_08_is_valid_identifier_isbn13():
    """O03: is_valid_identifier returns True for ISBN length 13."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("9780345391803", "")

def probe_09_is_valid_identifier_asin10():
    """O03: is_valid_identifier returns True for ASIN length 10."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("", "B06XYHVXVJ")

def probe_10_is_valid_identifier_isbn9():
    """O03: is_valid_identifier returns False for ISBN length 9."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("034539180", "")

def probe_11_is_valid_identifier_isbn11():
    """O03: is_valid_identifier returns False for ISBN length 11."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("03453918022", "")

def probe_12_is_valid_identifier_asin9():
    """O03: is_valid_identifier returns False for ASIN length 9."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("", "B06XYHVXV")

def probe_13_is_valid_identifier_asin11():
    """O03: is_valid_identifier returns False for ASIN length 11."""
    from openlibrary.core.models import is_valid_identifier
    return is_valid_identifier("", "B06XYHVXVJJ")

def probe_14_get_identifier_forms_isbn10():
    """O04: get_identifier_forms returns [isbn10, isbn13, asin] with valid identifiers only.
    O06: ISBN-10 input derives ISBN-13 form."""
    from openlibrary.core.models import get_identifier_forms, get_isbn_or_asin
    isbn, asin = get_isbn_or_asin("0345391802")
    return get_identifier_forms(isbn, asin)

def probe_15_get_identifier_forms_isbn13():
    """O04: get_identifier_forms returns [isbn10, isbn13, asin] with valid identifiers only.
    O06: ISBN-13 input derives ISBN-10 form if possible."""
    from openlibrary.core.models import get_identifier_forms, get_isbn_or_asin
    isbn, asin = get_isbn_or_asin("9780345391803")
    return get_identifier_forms(isbn, asin)

def probe_16_get_identifier_forms_asin():
    """O04: get_identifier_forms returns [isbn10, isbn13, asin] with valid identifiers only.
    O07: ASIN preserved as normalized uppercase."""
    from openlibrary.core.models import get_identifier_forms, get_isbn_or_asin
    isbn, asin = get_isbn_or_asin("b06xyhvxvj")
    return get_identifier_forms(isbn, asin)

def probe_17_get_identifier_forms_empty():
    """O04: get_identifier_forms returns list with only valid identifiers.
    O05: Empty inputs return empty list."""
    from openlibrary.core.models import get_identifier_forms
    return get_identifier_forms("", "")

def probe_18_get_identifier_forms_isbn10_no_isbn13():
    """O04: get_identifier_forms excludes invalid forms.
    O08: Excludes None or empty entries."""
    from openlibrary.core.models import get_identifier_forms, get_isbn_or_asin
    # Use an ISBN-10 that doesn't convert to ISBN-13 (non-978 prefix)
    isbn, asin = get_isbn_or_asin("097608910X")
    return get_identifier_forms(isbn, asin)

def probe_19_preserve_canonical_isbn():
    """PRESERVE: canonical() function still works as before on ISBN inputs."""
    from openlibrary.utils.isbn import canonical
    return canonical("0-345-39180-2")

def probe_20_preserve_to_isbn_13():
    """PRESERVE: to_isbn_13 function still works as before."""
    from openlibrary.utils.isbn import to_isbn_13
    return to_isbn_13("0345391802")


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
