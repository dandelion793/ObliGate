"""PROBES for Author Import System External Identifiers Change Request"""

def probe_01_suspect_date_exempt_sources_defined():
    """PRESERVE: SUSPECT_DATE_EXEMPT_SOURCES constant is defined and contains 'wikisource'"""
    from openlibrary.catalog.add_book import __init__ as add_book_init
    return getattr(add_book_init, 'SUSPECT_DATE_EXEMPT_SOURCES', None)

def probe_02_import_author_accepts_remote_ids():
    """O01: import_author accepts remote_ids in author dict"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "Jane Doe", "remote_ids": {"viaf": "123456"}}
    result = import_author(author)
    # Observe whether remote_ids is preserved or processed
    if hasattr(result, 'remote_ids'):
        return {'has_remote_ids_attr': True, 'remote_ids': getattr(result, 'remote_ids', None)}
    elif isinstance(result, dict) and 'remote_ids' in result:
        return {'has_remote_ids_key': True, 'remote_ids': result['remote_ids']}
    else:
        return {'has_remote_ids': False}

def probe_03_import_author_with_olid_key():
    """O02: import_author prioritizes Open Library key matching first"""
    from openlibrary.catalog.add_book.load_book import import_author
    # Simulate author with OL key - should match by key without searching
    author = {"name": "John Smith", "key": "/authors/OL123A"}
    result = import_author(author)
    return {'key_in_result': result.get('key') if isinstance(result, dict) else getattr(result, 'key', None)}

def probe_04_import_author_with_viaf_id():
    """O02: import_author attempts external identifier matching when no OL key"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "John Smith", "remote_ids": {"viaf": "987654321"}}
    result = import_author(author)
    return {'result_type': type(result).__name__, 'result_has_key': hasattr(result, 'key') or (isinstance(result, dict) and 'key' in result)}

def probe_05_import_author_with_conflicting_viaf():
    """O03: import_author raises AuthorRemoteIdConflictError on conflicting identifiers"""
    from openlibrary.catalog.add_book.load_book import import_author
    try:
        # This would require the exception to exist and be triggered
        # We'll test the exception class existence separately
        return {'exception_test_skipped': 'requires mock site'}
    except Exception as e:
        return {'exception_raised': type(e).__name__, 'exception_str': str(e)}
    return {'no_exception': True}

def probe_06_author_merge_remote_ids_method_exists():
    """O04: Author class has merge_remote_ids method"""
    try:
        from openlibrary.core.models import Author
        # Check if method exists on class
        has_method = hasattr(Author, 'merge_remote_ids')
        if has_method:
            return {'has_merge_method': True, 'method_signature': str(Author.merge_remote_ids)}
        else:
            return {'has_merge_method': False}
    except ImportError:
        return {'author_class_not_found': True}

def probe_07_author_merge_remote_ids_returns_tuple():
    """O04: merge_remote_ids returns tuple[dict, int]"""
    try:
        from openlibrary.core.models import Author
        if hasattr(Author, 'merge_remote_ids'):
            # Get signature or test with minimal args
            import inspect
            sig = inspect.signature(Author.merge_remote_ids)
            return {'signature': str(sig)}
        else:
            return {'method_missing': True}
    except Exception as e:
        return {'error': str(e)}
    return {'test_incomplete': True}

def probe_08_author_remote_id_conflict_exception_exists():
    """O03: AuthorRemoteIdConflictError exception class exists"""
    try:
        from openlibrary.core.models import AuthorRemoteIdConflictError
        return {'exception_exists': True, 'inherits_valueerror': issubclass(AuthorRemoteIdConflictError, ValueError)}
    except ImportError:
        return {'exception_not_found': True}
    except Exception as e:
        return {'exception_error': str(e)}

def probe_09_import_author_empty_remote_ids():
    """O01: import_author handles empty remote_ids dict gracefully"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "Empty Remote IDs", "remote_ids": {}}
    result = import_author(author)
    return {'result_type': type(result).__name__}

def probe_10_import_author_none_remote_ids():
    """O01: import_author handles None remote_ids gracefully"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "None Remote IDs", "remote_ids": None}
    result = import_author(author)
    return {'result_type': type(result).__name__}

def probe_11_import_author_multiple_identifiers():
    """O01: import_author accepts multiple external identifier types"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {
        "name": "Multi-ID Author",
        "remote_ids": {
            "viaf": "123456",
            "goodreads": "7890",
            "amazon": "A123456789",
            "librivox": "LV9876"
        }
    }
    result = import_author(author)
    return {
        'result_type': type(result).__name__,
        'has_remote_ids': hasattr(result, 'remote_ids') or (isinstance(result, dict) and 'remote_ids' in result)
    }

def probe_12_import_author_conflict_detection():
    """O03: Conflict detection logic is present in author matching"""
    from openlibrary.catalog.add_book.load_book import import_author
    # Test with author that would trigger conflict detection if implemented
    author = {"name": "Conflict Test", "remote_ids": {"viaf": "conflict-test-123"}}
    try:
        result = import_author(author)
        return {'conflict_detection_active': False, 'result': type(result).__name__}
    except Exception as e:
        return {'conflict_detection_active': True, 'exception': type(e).__name__}

def probe_13_import_author_deterministic_tie_breaking():
    """O06: import_author provides deterministic results with tie-breaking"""
    from openlibrary.catalog.add_book.load_book import import_author, find_entity
    # This tests the pick_from_matches function which implements tie-breaking
    try:
        # Create mock authors list that would trigger tie-breaking
        # Since we can't create real site objects, observe the function behavior
        from openlibrary.catalog.add_book.load_book import pick_from_matches
        # We'll test the function signature and basic behavior
        import inspect
        sig = inspect.signature(pick_from_matches)
        return {'tie_breaker_signature': str(sig)}
    except Exception as e:
        return {'tie_breaker_error': str(e)}
    return {'tie_breaker_tested': True}

def probe_14_import_author_creates_new_with_ids():
    """O05: import_author creates new author records preserving identifier information"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "New Author With IDs", "remote_ids": {"viaf": "new-123"}}
    result = import_author(author)
    # Observe if remote_ids is preserved in new author
    if isinstance(result, dict):
        return {
            'is_new_author': 'key' not in result,
            'has_remote_ids': 'remote_ids' in result,
            'remote_ids': result.get('remote_ids')
        }
    else:
        return {
            'is_new_author': not hasattr(result, 'key'),
            'has_remote_ids': hasattr(result, 'remote_ids'),
            'remote_ids': getattr(result, 'remote_ids', None)
        }

def probe_15_find_entity_returns_none_for_no_match():
    """PRESERVE: find_entity returns None when no matches found"""
    from openlibrary.catalog.add_book.load_book import find_entity
    author = {"name": "Nonexistent Author That Should Not Match"}
    result = find_entity(author)
    return {'result_is_none': result is None}

def probe_16_find_entity_handles_dates_correctly():
    """PRESERVE: find_entity correctly handles birth/death date matching"""
    from openlibrary.catalog.add_book.load_book import find_entity
    author = {"name": "Date Test Author", "birth_date": "1900", "death_date": "1950"}
    result = find_entity(author)
    return {'result_type': type(result).__name__ if result is not None else 'None'}

def probe_17_import_author_flips_names_correctly():
    """PRESERVE: import_author maintains existing name flipping behavior"""
    from openlibrary.catalog.add_book.load_book import import_author
    author = {"name": "Smith, John"}
    result = import_author(author)
    return {'result_type': type(result).__name__}

def probe_18_author_remote_ids_merging_logic():
    """O04: merge_remote_ids handles non-conflicting merges correctly"""
    try:
        from openlibrary.core.models import Author
        if hasattr(Author, 'merge_remote_ids'):
            # Test the method signature and expected return
            import inspect
            sig = inspect.signature(Author.merge_remote_ids)
            params = list(sig.parameters.keys())
            return {
                'has_self_param': len(params) >= 1 and params[0] == 'self',
                'has_incoming_ids_param': len(params) >= 2 and params[1] == 'incoming_ids',
                'return_annotation': str(sig.return_annotation)
            }
        else:
            return {'method_not_found': True}
    except Exception as e:
        return {'error': str(e)}
    return {'test_complete': True}

def probe_19_import_author_priority_order_verification():
    """O02: Verify priority order: OL key > external IDs > name/date"""
    from openlibrary.catalog.add_book.load_book import import_author
    # Test with author having all three: key, remote_ids, and name/date
    author = {
        "name": "Priority Test",
        "birth_date": "1900",
        "key": "/authors/OL999A",
        "remote_ids": {"viaf": "priority-test-123"}
    }
    result = import_author(author)
    return {
        'used_key_matching': hasattr(result, 'key') and result.key == '/authors/OL999A',
        'result_key': getattr(result, 'key', result.get('key') if isinstance(result, dict) else None)
    }

def probe_20_author_remote_id_conflict_error_message():
    """O03: AuthorRemoteIdConflictError has appropriate error message format"""
    try:
        from openlibrary.core.models import AuthorRemoteIdConflictError
        # Try to instantiate with a message
        try:
            err = AuthorRemoteIdConflictError("test conflict")
            return {'error_instance_created': True, 'message': str(err)}
        except Exception as e:
            return {'error_instantiation_failed': str(e)}
    except ImportError:
        return {'exception_class_not_found': True}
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
