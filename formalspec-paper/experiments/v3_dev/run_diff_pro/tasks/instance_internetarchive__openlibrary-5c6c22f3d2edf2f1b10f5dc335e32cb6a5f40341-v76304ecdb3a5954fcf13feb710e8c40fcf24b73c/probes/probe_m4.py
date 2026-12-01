def probe_01_isbn_string_input():
    """O01: get_ia_record handles single ISBN string and produces isbn_10/isbn_13, not isbn field.
    Tests basic ISBN-10 string input.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {'title': 'Test', 'isbn': '034545324X'}
    result = ia_importapi.get_ia_record(metadata)
    # Observe presence/absence of isbn field and presence of isbn_10/isbn_13
    return {
        'has_isbn_field': 'isbn' in result,
        'isbn_10': result.get('isbn_10'),
        'isbn_13': result.get('isbn_13'),
        'title': result.get('title')
    }

def probe_02_isbn_list_input():
    """O01: get_ia_record handles ISBN list with mixed types and produces separate lists.
    Tests mixed ISBN-10 and ISBN-13 list.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {'title': 'Test', 'isbn': ['034545324X', '9780345453240']}
    result = ia_importapi.get_ia_record(metadata)
    return {
        'has_isbn_field': 'isbn' in result,
        'isbn_10': result.get('isbn_10'),
        'isbn_13': result.get('isbn_13'),
        'title': result.get('title')
    }

def probe_03_isbn_empty_input():
    """O01: get_ia_record handles empty/None ISBN input without error and omits fields.
    Tests None and empty string inputs.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    results = []
    for isbn_val in [None, '', []]:
        metadata = {'title': 'Test', 'isbn': isbn_val}
        result = ia_importapi.get_ia_record(metadata)
        results.append({
            'isbn_input': repr(isbn_val),
            'has_isbn_field': 'isbn' in result,
            'isbn_10': result.get('isbn_10'),
            'isbn_13': result.get('isbn_13')
        })
    return results

def probe_04_publisher_string_colon():
    """O01: get_ia_record handles publisher string with colon and separates place/publisher.
    Tests "New York : Simon & Schuster" format.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {'title': 'Test', 'publisher': 'New York : Simon & Schuster'}
    result = ia_importapi.get_ia_record(metadata)
    return {
        'has_publisher_field': 'publisher' in result,
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
        'title': result.get('title')
    }

def probe_05_publisher_list_mixed():
    """O01: get_ia_record handles publisher list with mixed simple and colon strings.
    Tests ['Penguin', 'London : Faber'].
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {'title': 'Test', 'publisher': ['Penguin', 'London : Faber']}
    result = ia_importapi.get_ia_record(metadata)
    return {
        'has_publisher_field': 'publisher' in result,
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
        'title': result.get('title')
    }

def probe_06_publisher_whitespace():
    """O01: get_ia_record handles publisher input with extra whitespace robustly.
    Tests "  New York  :  Simon & Schuster  ".
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {'title': 'Test', 'publisher': '  New York  :  Simon & Schuster  '}
    result = ia_importapi.get_ia_record(metadata)
    return {
        'has_publisher_field': 'publisher' in result,
        'publishers': result.get('publishers'),
        'publish_places': result.get('publish_places'),
        'title': result.get('title')
    }

def probe_07_publisher_empty_input():
    """O01: get_ia_record handles empty/None publisher input without error and omits fields.
    Tests None, empty string, empty list.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    results = []
    for pub_val in [None, '', []]:
        metadata = {'title': 'Test', 'publisher': pub_val}
        result = ia_importapi.get_ia_record(metadata)
        results.append({
            'publisher_input': repr(pub_val),
            'has_publisher_field': 'publisher' in result,
            'publishers': result.get('publishers'),
            'publish_places': result.get('publish_places')
        })
    return results

def probe_08_isbn_util_exists_and_importable():
    """O01: Public utilities exist in utils.py and are importable from openlibrary.plugins.upstream.utils.
    Tests import success (no exception) and basic signature.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13, get_publisher_and_place
        # Check they are callable and have expected signature by inspecting __annotations__ if available
        has_isbn_ann = hasattr(get_isbn_10_and_13, '__annotations__')
        has_pub_ann = hasattr(get_publisher_and_place, '__annotations__')
        return {
            'get_isbn_10_and_13_exists': True,
            'get_publisher_and_place_exists': True,
            'has_isbn_annotations': has_isbn_ann,
            'has_pub_annotations': has_pub_ann
        }
    except ImportError:
        return {
            'get_isbn_10_and_13_exists': False,
            'get_publisher_and_place_exists': False,
            'has_isbn_annotations': False,
            'has_pub_annotations': False
        }

def probe_09_isbn_util_basic_functionality():
    """O01: get_isbn_10_and_13 utility separates ISBNs correctly.
    Tests basic functionality if importable.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        # Test with simple cases
        result1 = get_isbn_10_and_13("034545324X")
        result2 = get_isbn_10_and_13(["9780345453240", "034545324X"])
        return {
            'single_isbn_10': result1,
            'mixed_list': result2
        }
    except ImportError:
        return {'error': 'import failed'}

def probe_10_publisher_util_basic_functionality():
    """O01: get_publisher_and_place utility separates publisher/place correctly.
    Tests basic functionality if importable.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        result1 = get_publisher_and_place("New York : Simon & Schuster")
        result2 = get_publisher_and_place(["Penguin", "London : Faber"])
        return {
            'colon_string': result1,
            'mixed_list': result2
        }
    except ImportError:
        return {'error': 'import failed'}

def probe_11_preserve_title_authors_date():
    """PRESERVE: get_ia_record preserves existing behavior for title, authors, publish_date.
    Tests that these fields are present and computed as before.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {
        'title': 'The Great Gatsby',
        'creator': 'F. Scott Fitzgerald',
        'date': '1925'
    }
    result = ia_importapi.get_ia_record(metadata)
    return {
        'title': result.get('title'),
        'authors': result.get('authors'),
        'publish_date': result.get('publish_date')
    }

def probe_12_preserve_description_languages():
    """PRESERVE: get_ia_record preserves existing behavior for description and languages.
    Tests description handling and language conversion.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {
        'title': 'Test',
        'description': 'A test book',
        'language': 'English'
    }
    result = ia_importapi.get_ia_record(metadata)
    return {
        'description': result.get('description'),
        'languages': result.get('languages')
    }

def probe_13_preserve_lccn_oclc_subjects():
    """PRESERVE: get_ia_record preserves existing behavior for lccn, oclc, subjects.
    Tests these fields are passed through unchanged.
    """
    from openlibrary.plugins.importapi.code import ia_importapi
    metadata = {
        'title': 'Test',
        'lccn': '12345678',
        'oclc-id': '987654321',
        'subject': ['Fiction', 'Adventure']
    }
    result = ia_importapi.get_ia_record(metadata)
    return {
        'lccn': result.get('lccn'),
        'oclc': result.get('oclc'),
        'subjects': result.get('subjects')
    }

def probe_14_isbn_util_none_input():
    """O01: get_isbn_10_and_13 handles None input gracefully.
    Tests robustness to None input.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        result = get_isbn_10_and_13(None)
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_15_publisher_util_none_input():
    """O01: get_publisher_and_place handles None input gracefully.
    Tests robustness to None input.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        result = get_publisher_and_place(None)
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_16_isbn_util_empty_string():
    """O01: get_isbn_10_and_13 handles empty string input.
    Tests edge case of empty string.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        result = get_isbn_10_and_13("")
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_17_publisher_util_empty_string():
    """O01: get_publisher_and_place handles empty string input.
    Tests edge case of empty string.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        result = get_publisher_and_place("")
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_18_isbn_util_whitespace_string():
    """O01: get_isbn_10_and_13 handles whitespace-only string.
    Tests robustness to whitespace.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        result = get_isbn_10_and_13("   ")
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_19_publisher_util_whitespace_string():
    """O01: get_publisher_and_place handles whitespace-only string.
    Tests robustness to whitespace.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_publisher_and_place
        result = get_publisher_and_place("   ")
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}

def probe_20_isbn_util_non_string_list():
    """O01: get_isbn_10_and_13 handles list containing non-string items.
    Tests robustness to mixed-type list.
    """
    try:
        from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
        # Some patches may crash on non-string; others may filter or convert
        result = get_isbn_10_and_13(["034545324X", 123, None, "9780345453240"])
        return {'result': result}
    except Exception as e:
        return {'error': str(e)}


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
