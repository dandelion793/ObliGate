def probe_01_suspect_date_exempt_sources():
    """PRESERVE: SUSPECT_DATE_EXEMPT_SOURCES constant should be defined and contain ["wikisource"]"""
    from openlibrary.catalog.add_book import __init__ as add_book_init
    return getattr(add_book_init, 'SUSPECT_DATE_EXEMPT_SOURCES', None)


def probe_02_author_remote_id_conflict_error_exists():
    """PRESERVE: AuthorRemoteIdConflictError class should be importable from core.models"""
    try:
        from openlibrary.core.models import AuthorRemoteIdConflictError
        return True
    except ImportError:
        return False


def probe_03_merge_remote_ids_method_exists():
    """PRESERVE: Author class should have merge_remote_ids method"""
    try:
        from openlibrary.core.models import Author
        return hasattr(Author, 'merge_remote_ids')
    except ImportError:
        return False


def probe_04_find_entity_priority_order():
    """O02: find_entity should prioritize OL key matching before remote_ids before name/date"""
    # We'll observe the behavior by checking what methods are called in sequence
    # Since we can't patch or mock, we observe through the public interface's observable behavior
    # This probe will check if the function signature supports remote_ids parameter
    import inspect
    from openlibrary.catalog.add_book.load_book import find_entity
    sig = inspect.signature(find_entity)
    params = list(sig.parameters.keys())
    # The unchanged code has only 'author' parameter; patched versions may have more
    return params


def probe_05_find_author_signature():
    """O02: find_author should accept remote_ids parameter in some patches"""
    import inspect
    from openlibrary.catalog.add_book.load_book import find_author
    sig = inspect.signature(find_author)
    return list(sig.parameters.keys())


def probe_06_import_author_handles_remote_ids():
    """O01: import_author should handle remote_ids in author dict without error"""
    # Test with minimal author dict containing remote_ids
    try:
        from openlibrary.catalog.add_book.load_book import import_author
        author_with_ids = {"name": "Test Author", "remote_ids": {"viaf": "12345"}}
        result = import_author(author_with_ids)
        # Check if remote_ids is preserved in result
        if hasattr(result, 'get'):
            return {'has_remote_ids': 'remote_ids' in result}
        return {'result_type': type(result).__name__}
    except Exception as e:
        return {'error': str(e)}


def probe_07_merge_remote_ids_conflict_detection():
    """O03: merge_remote_ids should raise AuthorRemoteIdConflictError on conflicting IDs"""
    try:
        from openlibrary.core.models import Author, AuthorRemoteIdConflictError
        # Create a mock author with existing remote_ids
        author = Author()
        author.remote_ids = {"viaf": "12345"}
        # Try to merge with conflicting viaf
        result = author.merge_remote_ids({"viaf": "67890"})
        return {'merged': result}
    except AuthorRemoteIdConflictError as e:
        return {'conflict_error_raised': True, 'message': str(e)}
    except Exception as e:
        return {'other_error': str(e)}


def probe_08_merge_remote_ids_no_conflict():
    """O04: merge_remote_ids should merge non-conflicting IDs successfully"""
    try:
        from openlibrary.core.models import Author
        author = Author()
        author.remote_ids = {"viaf": "12345"}
        result = author.merge_remote_ids({"goodreads": "67890"})
        merged_ids, conflict_count = result
        return {'merged_ids': merged_ids, 'conflict_count': conflict_count}
    except Exception as e:
        return {'error': str(e)}


def probe_09_find_entity_with_key():
    """O02 [E vs G vs L]: find_entity should match by OL key when provided"""
    # We can't actually call web.ctx.site.get in probe, so we observe signature and behavior hints
    import inspect
    from openlibrary.catalog.add_book.load_book import find_entity
    sig = inspect.signature(find_entity)
    # Look for evidence of key handling logic in docstring
    doc = find_entity.__doc__ or ""
    has_key_logic = "key" in doc.lower() and ("ol" in doc.lower() or "open library" in doc.lower())
    return {'doc_mentions_key': has_key_logic, 'params': list(sig.parameters.keys())}


def probe_10_find_entity_with_remote_ids():
    """O02 [E vs G vs L]: find_entity should attempt remote_ids matching when present"""
    import inspect
    from openlibrary.catalog.add_book.load_book import find_entity
    doc = find_entity.__doc__ or ""
    has_remote_logic = "remote" in doc.lower() and ("id" in doc.lower() or "ids" in doc.lower())
    return {'doc_mentions_remote': has_remote_logic}


def probe_11_find_author_queries_order():
    """O02 [G vs L vs R]: find_author should build queries in priority order"""
    # Check if find_author has logic for building queries with remote_ids first
    import inspect
    from openlibrary.catalog.add_book.load_book import find_author
    source = inspect.getsource(find_author)
    # Look for patterns indicating priority ordering
    remote_first = "remote_ids" in source and ("query" in source or "queries" in source)
    key_first = "'key'" in source or "key:" in source
    return {'has_remote_in_source': remote_first, 'has_key_in_source': key_first}


def probe_12_suspect_date_exempt_sources_value():
    """PRESERVE: SUSPECT_DATE_EXEMPT_SOURCES should equal ["wikisource"]"""
    from openlibrary.catalog.add_book import __init__ as add_book_init
    val = getattr(add_book_init, 'SUSPECT_DATE_EXEMPT_SOURCES', [])
    return val


def probe_13_author_merge_remote_ids_return_type():
    """O03: merge_remote_ids should return tuple[dict, int]"""
    try:
        from openlibrary.core.models import Author
        author = Author()
        # Test with empty dict to see return structure
        result = author.merge_remote_ids({})
        return {'return_type': type(result).__name__, 'length': len(result) if isinstance(result, (tuple, list)) else None}
    except Exception as e:
        return {'error': str(e)}


def probe_14_find_entity_fallback_behavior():
    """O02: find_entity should fall back to traditional matching when no key/remote_ids match"""
    import inspect
    from openlibrary.catalog.add_book.load_book import find_entity
    doc = find_entity.__doc__ or ""
    fallback_mentioned = "fallback" in doc.lower() or "traditional" in doc.lower() or "name" in doc.lower()
    return {'fallback_documented': fallback_mentioned}


def probe_15_merge_remote_ids_empty_input():
    """O04: merge_remote_ids should handle empty incoming_ids gracefully"""
    try:
        from openlibrary.core.models import Author
        author = Author()
        author.remote_ids = {"viaf": "12345"}
        result = author.merge_remote_ids({})
        merged_ids, conflict_count = result
        return {'merged_ids': merged_ids, 'conflict_count': conflict_count}
    except Exception as e:
        return {'error': str(e)}


def probe_16_author_remote_id_conflict_error_attributes():
    """O03: AuthorRemoteIdConflictError should have appropriate attributes"""
    try:
        from openlibrary.core.models import AuthorRemoteIdConflictError
        # Check if it has expected attributes by trying to instantiate
        # We'll check the class attributes available
        attrs = [attr for attr in dir(AuthorRemoteIdConflictError) if not attr.startswith('_')]
        return {'attributes': attrs}
    except Exception as e:
        return {'error': str(e)}


def probe_17_find_author_remote_ids_parameter():
    """O02 [D vs E vs G]: find_author should accept remote_ids parameter in some patches"""
    import inspect
    from openlibrary.catalog.add_book.load_book import find_author
    sig = inspect.signature(find_author)
    params = list(sig.parameters.keys())
    return {'parameters': params}


def probe_18_merge_remote_ids_none_handling():
    """O04: merge_remote_ids should handle None remote_ids gracefully"""
    try:
        from openlibrary.core.models import Author
        author = Author()
        # Set remote_ids to None
        author.remote_ids = None
        result = author.merge_remote_ids({"viaf": "12345"})
        merged_ids, conflict_count = result
        return {'merged_ids': merged_ids, 'conflict_count': conflict_count}
    except Exception as e:
        return {'error': str(e)}


def probe_19_suspect_date_exempt_sources_in_validation():
    """PRESERVE: SUSPECT_DATE_EXEMPT_SOURCES should be used in validation logic"""
    # Check if normalize_import_record uses SUSPECT_DATE_EXEMPT_SOURCES
    import inspect
    from openlibrary.catalog.add_book import __init__ as add_book_init
    try:
        normalize_func = getattr(add_book_init, 'normalize_import_record', None)
        if normalize_func:
            source = inspect.getsource(normalize_func)
            return {'uses_exempt_sources': 'SUSPECT_DATE_EXEMPT_SOURCES' in source}
        return {'normalize_func_missing': True}
    except Exception as e:
        return {'error': str(e)}


def probe_20_author_merge_remote_ids_conflict_message():
    """O03: AuthorRemoteIdConflictError message should contain identifier type and values"""
    try:
        from openlibrary.core.models import Author, AuthorRemoteIdConflictError
        author = Author()
        author.remote_ids = {"viaf": "12345"}
        # This should raise the exception
        author.merge_remote_ids({"viaf": "67890"})
        return {'no_exception_raised': True}
    except AuthorRemoteIdConflictError as e:
        msg = str(e)
        return {'message_contains_viaf': 'viaf' in msg.lower(), 'message': msg}
    except Exception as e:
        return {'other_exception': str(e)}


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
