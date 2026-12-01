import re
import json
from unittest.mock import Mock, patch

def probe_01_find_olid_in_string_case_insensitive():
    """O01: find_olid_in_string extracts case-insensitive OLID and returns uppercase"""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("ol123w")

def probe_02_find_olid_in_string_suffix_filter_match():
    """O01: find_olid_in_string with suffix 'W' matches OL123W"""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("OL123W", olid_suffix='W')

def probe_03_find_olid_in_string_suffix_filter_mismatch():
    """O01: find_olid_in_string with suffix 'A' does not match OL123W"""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("OL123W", olid_suffix='A')

def probe_04_find_olid_in_string_no_match():
    """O01: find_olid_in_string returns None when no OLID found"""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("no olid here")

def probe_05_find_olid_in_string_multiple_matches():
    """O01: find_olid_in_string returns first match only (case-insensitive)"""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("OL123W and ol456A")

def probe_06_olid_to_key_work_suffix():
    """O01: olid_to_key converts OL123W to /works/OL123W"""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123W")

def probe_07_olid_to_key_author_suffix():
    """O01: olid_to_key converts OL123A to /authors/OL123A"""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123A")

def probe_08_olid_to_key_book_suffix():
    """O01: olid_to_key converts OL123M to /books/OL123M"""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123M")

def probe_09_olid_to_key_invalid_suffix():
    """O01: olid_to_key raises ValueError for invalid suffix"""
    from openlibrary.utils import olid_to_key
    try:
        olid_to_key("OL123X")
        return "no_exception"
    except ValueError as e:
        return str(type(e).__name__)

def probe_10_olid_to_key_mixed_case():
    """O01: olid_to_key handles mixed-case input but returns normalized path"""
    from openlibrary.utils import olid_to_key
    return olid_to_key("ol123w")

def probe_11_autocomplete_class_exists():
    """O01: autocomplete class is defined in autocomplete.py"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return type(autocomplete).__name__
    except ImportError:
        return None

def probe_12_works_autocomplete_inherits_autocomplete():
    """O01: works_autocomplete uses autocomplete as base class"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import works_autocomplete
        bases = [b.__name__ for b in works_autocomplete.__bases__]
        return 'autocomplete' in bases
    except ImportError:
        return None

def probe_13_authors_autocomplete_inherits_autocomplete():
    """O01: authors_autocomplete uses autocomplete as base class"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import authors_autocomplete
        bases = [b.__name__ for b in authors_autocomplete.__bases__]
        return 'autocomplete' in bases
    except ImportError:
        return None

def probe_14_subjects_autocomplete_inherits_autocomplete():
    """O01: subjects_autocomplete uses autocomplete as base class"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import subjects_autocomplete
        bases = [b.__name__ for b in subjects_autocomplete.__bases__]
        return 'autocomplete' in bases
    except ImportError:
        return None

def probe_15_db_fetch_exists():
    """O01: db_fetch function exists in autocomplete.py"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import db_fetch
        return callable(db_fetch)
    except ImportError:
        return None

def probe_16_doc_wrap_exists_in_autocomplete():
    """O01: doc_wrap method exists inside autocomplete class"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return hasattr(autocomplete, 'doc_wrap') and callable(getattr(autocomplete, 'doc_wrap'))
    except ImportError:
        return None

def probe_17_preserve_languages_autocomplete_still_exists():
    """PRESERVE: languages_autocomplete class remains unchanged and accessible"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import languages_autocomplete
        return languages_autocomplete.path
    except ImportError:
        return None

def probe_18_preserve_find_author_olid_in_string_still_exists():
    """PRESERVE: find_author_olid_in_string remains available (legacy compatibility)"""
    try:
        from openlibrary.utils import find_author_olid_in_string
        return find_author_olid_in_string("OL123A")
    except ImportError:
        return None

def probe_19_preserve_find_work_olid_in_string_still_exists():
    """PRESERVE: find_work_olid_in_string remains available (legacy compatibility)"""
    try:
        from openlibrary.utils import find_work_olid_in_string
        return find_work_olid_in_string("OL123W")
    except ImportError:
        return None

def probe_20_preserve_setup_function_still_exists():
    """PRESERVE: setup() function remains in autocomplete.py"""
    try:
        from openlibrary.plugins.worksearch.autocomplete import setup
        return callable(setup)
    except ImportError:
        return None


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
