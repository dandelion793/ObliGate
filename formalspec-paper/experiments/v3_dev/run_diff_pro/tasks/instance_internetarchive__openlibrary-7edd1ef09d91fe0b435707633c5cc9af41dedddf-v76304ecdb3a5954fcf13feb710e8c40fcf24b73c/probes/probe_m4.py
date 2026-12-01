import json
import web

# PRESERVE probes for existing behavior that must remain unchanged
def probe_01_preserve_languages_autocomplete():
    """PRESERVE: languages_autocomplete endpoint must still exist and work as before."""
    # We can't instantiate web.ctx.site without full app context, but we can check if class exists
    from openlibrary.plugins.worksearch.autocomplete import languages_autocomplete
    return languages_autocomplete.path

def probe_02_preserve_utils_autocomplete_languages():
    """PRESERVE: utils.autocomplete_languages must still be importable and available."""
    from openlibrary.plugins.upstream import utils
    return hasattr(utils, 'autocomplete_languages')

def probe_03_preserve_find_author_olid_in_string():
    """PRESERVE: find_author_olid_in_string must still exist and work as before."""
    from openlibrary.utils import find_author_olid_in_string
    return find_author_olid_in_string("OL123A")

def probe_04_preserve_find_work_olid_in_string():
    """PRESERVE: find_work_olid_in_string must still exist and work as before."""
    from openlibrary.utils import find_work_olid_in_string
    return find_work_olid_in_string("OL456W")

# O01 probes for find_olid_in_string function behavior
def probe_05_find_olid_case_insensitive():
    """O01: find_olid_in_string must extract case-insensitive OLID and return uppercase."""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("ol123w")

def probe_06_find_olid_with_suffix_filter():
    """O01: find_olid_in_string with suffix='W' must only match W-suffixed OLIDs."""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("OL123W and OL456A", "W")

def probe_07_find_olid_suffix_mismatch():
    """O01: find_olid_in_string with suffix='A' must return None for W-suffixed OLID."""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("OL123W", "A")

def probe_08_find_olid_no_match():
    """O01: find_olid_in_string must return None when no OLID is found."""
    from openlibrary.utils import find_olid_in_string
    return find_olid_in_string("no olid here")

# O01 probes for olid_to_key function behavior
def probe_09_olid_to_key_work():
    """O01: olid_to_key must convert OL123W to /works/OL123W."""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123W")

def probe_10_olid_to_key_author():
    """O01: olid_to_key must convert OL123A to /authors/OL123A."""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123A")

def probe_11_olid_to_key_book():
    """O01: olid_to_key must convert OL123M to /books/OL123M."""
    from openlibrary.utils import olid_to_key
    return olid_to_key("OL123M")

def probe_12_olid_to_key_invalid_suffix():
    """O01: olid_to_key must raise ValueError for invalid suffixes like 'X'."""
    from openlibrary.utils import olid_to_key
    try:
        olid_to_key("OL123X")
        return "no_error"
    except ValueError:
        return "value_error"
    except Exception as e:
        return type(e).__name__

# Probes for autocomplete class existence and basic structure
def probe_13_autocomplete_class_exists():
    """O01: autocomplete class must be defined in autocomplete.py."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return hasattr(autocomplete, 'GET')
    except ImportError:
        return False

def probe_14_autocomplete_path_attribute():
    """O01: autocomplete class must have path attribute (even if None)."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return autocomplete.path is None or isinstance(autocomplete.path, str)
    except ImportError:
        return False

# Probes for db_fetch function existence and signature
def probe_15_db_fetch_exists():
    """O01: db_fetch function must be defined in autocomplete.py."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import db_fetch
        return callable(db_fetch)
    except ImportError:
        return False

def probe_16_db_fetch_signature():
    """O01: db_fetch must accept a string key parameter."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import db_fetch
        import inspect
        sig = inspect.signature(db_fetch)
        return list(sig.parameters.keys()) == ['key']
    except (ImportError, ValueError):
        return False

# Probes for doc_wrap method existence and signature
def probe_17_doc_wrap_method_exists():
    """O01: autocomplete class must have doc_wrap method."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return hasattr(autocomplete, 'doc_wrap') and callable(getattr(autocomplete, 'doc_wrap'))
    except ImportError:
        return False

def probe_18_doc_wrap_signature():
    """O01: doc_wrap must accept a dict parameter and return None."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        import inspect
        sig = inspect.signature(autocomplete.doc_wrap)
        params = list(sig.parameters.keys())
        return len(params) == 2 and params[0] == 'self' and params[1] == 'doc'
    except (ImportError, ValueError):
        return False

# Probes for fallback hook behavior (critical difference between patches)
def probe_19_fallback_hook_configurable():
    """O01 [A vs C vs E vs G vs K]: autocomplete must support patchable fallback hook."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        # Check if fallback hook mechanism exists (e.g., _db_fetch_hook, fallback_hook, etc.)
        # Since we can't instantiate without full context, check for common patterns
        attrs = [attr for attr in dir(autocomplete) if 'fallback' in attr.lower() or '_fetch' in attr]
        return len(attrs) > 0
    except ImportError:
        return False

def probe_20_olid_suffix_configuration():
    """O01 [C vs J vs K vs N]: autocomplete must support olid_suffix configuration."""
    try:
        from openlibrary.plugins.worksearch.autocomplete import autocomplete
        return hasattr(autocomplete, 'olid_suffix') or hasattr(autocomplete, 'solr_olid_suffix')
    except ImportError:
        return False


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
