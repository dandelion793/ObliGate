"""PROBES for Internet Archive metadata import normalization change request."""

def probe_01_isbn_string_input():
    """O01: get_ia_record with metadata['isbn'] as string produces isbn_10/isbn_13, no 'isbn' field."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'isbn': '039304002X'}
    result = get_ia_record(metadata)
    return {
        'has_isbn_field': 'isbn' in result,
        'isbn_10': result.get('isbn_10'),
        'isbn_13': result.get('isbn_13'),
    }

def probe_02_isbn_list_input():
    """O01: get_ia_record with metadata['isbn'] as list produces isbn_10/isbn_13, no 'isbn' field."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'isbn': ['039304002X', '9780393040029']}
    result = get_ia_record(metadata)
    return {
        'has_isbn_field': 'isbn' in result,
        'isbn_10': result.get('isbn_10'),
        'isbn_13': result.get('isbn_13'),
    }

def probe_03_isbn_mixed_list():
    """O01: get_ia_record with mixed ISBN-10/ISBN-13 list separates correctly."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'isbn': ['039304002X', '9780393040029', '1234567890', '9781234567890']}
    result = get_ia_record(metadata)
    return {
        'isbn_10': result.get('isbn_10', []),
        'isbn_13': result.get('isbn_13', []),
    }

def probe_04_isbn_empty_input():
    """O01: get_ia_record with empty isbn input omits isbn_10 and isbn_13 fields."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'isbn': []}
    result = get_ia_record(metadata)
    return {
        'has_isbn_10': 'isbn_10' in result,
        'has_isbn_13': 'isbn_13' in result,
        'result_keys': list(result.keys()),
    }

def probe_05_isbn_none_input():
    """O01: get_ia_record with None isbn input omits isbn_10 and isbn_13 fields."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'isbn': None}
    result = get_ia_record(metadata)
    return {
        'has_isbn_10': 'isbn_10' in result,
        'has_isbn_13': 'isbn_13' in result,
        'result_keys': list(result.keys()),
    }

def probe_06_publisher_string_place_colon():
    """O01: get_ia_record with publisher string 'Place : Publisher' splits into publishers/publish_places."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': 'New York : Simon & Schuster'}
    result = get_ia_record(metadata)
    return {
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
        'publisher_field_present': 'publisher' in result,
    }

def probe_07_publisher_string_no_colon():
    """O01: get_ia_record with publisher string without colon goes to publishers only."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': 'Simon & Schuster'}
    result = get_ia_record(metadata)
    return {
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
    }

def probe_08_publisher_list_mixed():
    """O01: get_ia_record with publisher list containing both simple and colon strings."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': ['New York : Simon & Schuster', 'Penguin Books', 'London : Faber & Faber']}
    result = get_ia_record(metadata)
    return {
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
    }

def probe_09_publisher_list_whitespace():
    """O01: get_ia_record with publisher list containing extra whitespace handles robustly."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': ['  New York  :  Simon & Schuster  ', '  Penguin  ']}
    result = get_ia_record(metadata)
    return {
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
    }

def probe_10_publisher_empty_list():
    """O01: get_ia_record with empty publisher list omits publishers and publish_places."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': []}
    result = get_ia_record(metadata)
    return {
        'has_publishers': 'publishers' in result,
        'has_publish_places': 'publish_places' in result,
        'result_keys': list(result.keys()),
    }

def probe_11_publisher_none_input():
    """O01: get_ia_record with None publisher input omits publishers and publish_places."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'publisher': None}
    result = get_ia_record(metadata)
    return {
        'has_publishers': 'publishers' in result,
        'has_publish_places': 'publish_places' in result,
        'result_keys': list(result.keys()),
    }

def probe_12_get_isbn_utility_exists():
    """O01: get_isbn_10_and_13 utility exists and is importable from utils module."""
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        return {'exists': True, 'callable': callable(get_isbn_10_and_13)}
    except ImportError:
        return {'exists': False}

def probe_13_get_publisher_utility_exists():
    """O01: get_publisher_and_place utility exists and is importable from utils module."""
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        return {'exists': True, 'callable': callable(get_publisher_and_place)}
    except ImportError:
        return {'exists': False}

def probe_14_isbn_utility_string_input():
    """O01: get_isbn_10_and_13 accepts string input and returns tuple of lists."""
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        isbn_10, isbn_13 = get_isbn_10_and_13('039304002X')
        return {'isbn_10': isbn_10, 'isbn_13': isbn_13}
    except ImportError:
        return {'error': 'utility_not_found'}

def probe_15_isbn_utility_list_input():
    """O01: get_isbn_10_and_13 accepts list input and returns tuple of lists."""
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        isbn_10, isbn_13 = get_isbn_10_and_13(['039304002X', '9780393040029'])
        return {'isbn_10': isbn_10, 'isbn_13': isbn_13}
    except ImportError:
        return {'error': 'utility_not_found'}

def probe_16_publisher_utility_string_input():
    """O01: get_publisher_and_place accepts string input and returns tuple of lists."""
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        publishers, places = get_publisher_and_place('New York : Simon & Schuster')
        return {'publishers': publishers, 'publish_places': places}
    except ImportError:
        return {'error': 'utility_not_found'}

def probe_17_publisher_utility_list_input():
    """O01: get_publisher_and_place accepts list input and returns tuple of lists."""
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        publishers, places = get_publisher_and_place(['New York : Simon & Schuster', 'Penguin'])
        return {'publishers': publishers, 'publish_places': places}
    except ImportError:
        return {'error': 'utility_not_found'}

def probe_18_preserve_title_field():
    """PRESERVE: get_ia_record preserves title field from metadata['title'] unchanged."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'title': 'The Great Gatsby'}
    result = get_ia_record(metadata)
    return {'title': result.get('title')}

def probe_19_preserve_authors_field():
    """PRESERVE: get_ia_record preserves authors field derived from metadata['creator']."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'creator': 'F. Scott Fitzgerald; Zelda Fitzgerald'}
    result = get_ia_record(metadata)
    return {'authors': result.get('authors')}

def probe_20_preserve_publish_date_field():
    """PRESERVE: get_ia_record preserves publish_date field from metadata['date']."""
    from openlibrary.plugins.importapi.code import get_ia_record
    metadata = {'date': '1925'}
    result = get_ia_record(metadata)
    return {'publish_date': result.get('publish_date')}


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
