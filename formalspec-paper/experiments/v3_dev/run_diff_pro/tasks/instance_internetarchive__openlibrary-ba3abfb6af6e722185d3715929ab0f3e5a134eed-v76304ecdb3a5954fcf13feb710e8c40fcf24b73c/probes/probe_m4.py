def probe_01_validate_record_signature():
    """O01: validate_record must accept override_validation boolean arg with default False.
    Check signature by attempting to call with and without the parameter on unchanged code.
    """
    from openlibrary.catalog.add_book import validate_record
    # This will succeed in patched versions, fail with TypeError in unchanged code
    # But we can only observe what happens when called - so we try both forms
    # Since we can't inspect signature directly without importlib, we test call behavior
    # We'll try calling with the parameter and see if it's accepted
    # But note: in unchanged code this will raise TypeError, which is observable
    try:
        # Try calling with override_validation=True - this should work in patched versions
        # We need a minimal record that won't trigger other validation errors
        test_rec = {'title': 'Test', 'source_records': ['test:1']}
        validate_record(test_rec, override_validation=True)
        return "accepts_override_param"
    except TypeError as e:
        if "unexpected keyword argument" in str(e) or "takes 1 positional argument" in str(e):
            return "no_override_param"
        else:
            return f"other_type_error_{str(e)}"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


def probe_02_load_signature():
    """O01: load must accept override_validation boolean arg with default False.
    Check by attempting to call load with override_validation parameter.
    """
    from openlibrary.catalog.add_book import load
    try:
        test_rec = {'title': 'Test', 'source_records': ['test:1']}
        load(test_rec, override_validation=True)
        return "load_accepts_override"
    except TypeError as e:
        if "unexpected keyword argument" in str(e) or "takes" in str(e) and "override" in str(e):
            return "load_no_override_param"
        else:
            return f"other_type_error_{str(e)}"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


def probe_03_publication_year_override():
    """O02: When override_validation=True, skip publication year validation.
    Test with a future year record that would normally fail.
    """
    from openlibrary.catalog.add_book import validate_record
    # Create record with future publish_date that would normally raise PublishedInFutureYear
    future_rec = {
        'title': 'Future Book',
        'source_records': ['test:1'],
        'publish_date': '2500-01-01'
    }
    try:
        validate_record(future_rec, override_validation=True)
        return "future_year_skipped"
    except Exception as e:
        return f"future_year_not_skipped_{type(e).__name__}"


def probe_04_publication_year_no_override():
    """O02: When override_validation=False, preserve original validation logic.
    Test with a future year record that should still fail.
    """
    from openlibrary.catalog.add_book import validate_record
    future_rec = {
        'title': 'Future Book',
        'source_records': ['test:1'],
        'publish_date': '2500-01-01'
    }
    try:
        validate_record(future_rec, override_validation=False)
        return "future_year_not_caught"
    except Exception as e:
        if "PublishedInFutureYear" in str(type(e)):
            return "future_year_caught"
        else:
            return f"other_error_{type(e).__name__}"


def probe_05_independently_published_override():
    """O03: When override_validation=True, skip independently published validation.
    Test with record having 'Independently Published' publisher.
    """
    from openlibrary.catalog.add_book import validate_record
    ip_rec = {
        'title': 'IP Book',
        'source_records': ['test:1'],
        'publishers': ['Independently Published']
    }
    try:
        validate_record(ip_rec, override_validation=True)
        return "ip_skipped"
    except Exception as e:
        return f"ip_not_skipped_{type(e).__name__}"


def probe_06_independently_published_no_override():
    """O03: When override_validation=False, preserve independently published validation.
    Test with record having 'Independently Published' publisher.
    """
    from openlibrary.catalog.add_book import validate_record
    ip_rec = {
        'title': 'IP Book',
        'source_records': ['test:1'],
        'publishers': ['Independently Published']
    }
    try:
        validate_record(ip_rec, override_validation=False)
        return "ip_not_caught"
    except Exception as e:
        if "IndependentlyPublished" in str(type(e)):
            return "ip_caught"
        else:
            return f"other_error_{type(e).__name__}"


def probe_07_isbn_requirement_override():
    """O04: When override_validation=True, skip missing ISBN validation.
    Test with source that requires ISBN but record lacks one.
    """
    from openlibrary.catalog.add_book import validate_record
    # Use amazon source which requires ISBN according to needs_isbn_and_lacks_one logic
    no_isbn_rec = {
        'title': 'No ISBN Book',
        'source_records': ['amazon:test'],
        'publishers': ['Test Publisher']
    }
    try:
        validate_record(no_isbn_rec, override_validation=True)
        return "isbn_requirement_skipped"
    except Exception as e:
        return f"isbn_requirement_not_skipped_{type(e).__name__}"


def probe_08_isbn_requirement_no_override():
    """O04: When override_validation=False, preserve missing ISBN validation.
    Test with source that requires ISBN but record lacks one.
    """
    from openlibrary.catalog.add_book import validate_record
    no_isbn_rec = {
        'title': 'No ISBN Book',
        'source_records': ['amazon:test'],
        'publishers': ['Test Publisher']
    }
    try:
        validate_record(no_isbn_rec, override_validation=False)
        return "isbn_requirement_not_caught"
    except Exception as e:
        if "SourceNeedsISBN" in str(type(e)):
            return "isbn_requirement_caught"
        else:
            return f"other_error_{type(e).__name__}"


def probe_09_required_fields_preserved():
    """PRESERVE: Required field validation must still work when override_validation=True.
    Test that missing title still raises RequiredField even with override.
    """
    from openlibrary.catalog.add_book import validate_record
    try:
        validate_record({'source_records': ['test:1']}, override_validation=True)
        return "required_field_missing"
    except Exception as e:
        if "RequiredField" in str(type(e)) and "title" in str(e):
            return "required_field_enforced"
        else:
            return f"other_error_{type(e).__name__}"


def probe_10_old_publication_year_override():
    """O02: When override_validation=True, skip too-old publication year validation.
    Test with year < 1500.
    """
    from openlibrary.catalog.add_book import validate_record
    old_rec = {
        'title': 'Old Book',
        'source_records': ['test:1'],
        'publish_date': '1200-01-01'
    }
    try:
        validate_record(old_rec, override_validation=True)
        return "old_year_skipped"
    except Exception as e:
        return f"old_year_not_skipped_{type(e).__name__}"


def probe_11_old_publication_year_no_override():
    """O02: When override_validation=False, preserve too-old publication year validation.
    Test with year < 1500.
    """
    from openlibrary.catalog.add_book import validate_record
    old_rec = {
        'title': 'Old Book',
        'source_records': ['test:1'],
        'publish_date': '1200-01-01'
    }
    try:
        validate_record(old_rec, override_validation=False)
        return "old_year_not_caught"
    except Exception as e:
        if "PublicationYearTooOld" in str(type(e)):
            return "old_year_caught"
        else:
            return f"other_error_{type(e).__name__}"


def probe_12_is_promise_item_exists():
    """O05: is_promise_item function must be added to openlibrary/catalog/utils/__init__.py.
    Check if the function exists and can be imported.
    """
    try:
        from openlibrary.catalog.utils import is_promise_item
        return "is_promise_item_exists"
    except ImportError:
        return "is_promise_item_missing"
    except Exception as e:
        return f"other_import_error_{type(e).__name__}"


def probe_13_is_promise_item_true():
    """O05: is_promise_item returns True when source_records contains promise: prefix.
    Test case-sensitive and case-insensitive matching.
    """
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec1 = {'source_records': ['promise:abc']}
        rec2 = {'source_records': ['PROMISE:def']}
        rec3 = {'source_records': ['Promise:ghi']}
        result1 = is_promise_item(rec1)
        result2 = is_promise_item(rec2)
        result3 = is_promise_item(rec3)
        return [result1, result2, result3]
    except ImportError:
        return "is_promise_item_missing"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


def probe_14_is_promise_item_false():
    """O05: is_promise_item returns False when no source_records entries start with promise:.
    Test with various non-matching cases.
    """
    try:
        from openlibrary.catalog.utils import is_promise_item
        rec1 = {'source_records': ['ia:test']}
        rec2 = {'source_records': []}
        rec3 = {'source_records': ['test:promise']}
        rec4 = {}
        result1 = is_promise_item(rec1)
        result2 = is_promise_item(rec2)
        result3 = is_promise_item(rec3)
        result4 = is_promise_item(rec4)
        return [result1, result2, result3, result4]
    except ImportError:
        return "is_promise_item_missing"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


def probe_15_load_calls_validate_with_override():
    """O01: load must forward override_validation to validate_record.
    Test by checking if load with override_validation=True avoids validation errors.
    """
    from openlibrary.catalog.add_book import load
    # Use a record that would fail validation without override
    future_rec = {
        'title': 'Future Book',
        'source_records': ['test:1'],
        'publish_date': '2500-01-01'
    }
    try:
        load(future_rec, override_validation=True)
        return "load_passes_with_override"
    except Exception as e:
        if "PublishedInFutureYear" in str(type(e)):
            return "load_still_validates_without_override"
        else:
            return f"other_load_error_{type(e).__name__}"


def probe_16_importapi_post_parses_override():
    """O01: POST method must extract override-validation query parameter.
    This tests the importapi endpoint behavior - we need to simulate the web.input() behavior.
    Since we can't easily test the full web stack, we test the parsing logic indirectly.
    """
    # We'll check if the importapi class has the expected structure to handle the parameter
    try:
        from openlibrary.plugins.importapi.code import importapi
        # Check if the POST method has logic to handle override-validation
        # We can't easily test the web.input() call, so we test the function signature instead
        # But the requirement is about behavior, not signature
        # Instead, we'll test if the importapi class can be instantiated and has POST method
        ia = importapi()
        if hasattr(ia, 'POST'):
            return "importapi_has_post"
        else:
            return "importapi_no_post"
    except Exception as e:
        return f"importapi_error_{type(e).__name__}"


def probe_17_validate_publication_year_override_signature():
    """O02: validate_publication_year must accept override parameter.
    Check if the helper function accepts the override parameter.
    """
    from openlibrary.catalog.add_book import validate_publication_year
    try:
        # Try calling with override=True - should not raise TypeError
        validate_publication_year(2025, override=True)
        return "validate_publication_year_accepts_override"
    except TypeError as e:
        if "unexpected keyword argument" in str(e):
            return "validate_publication_year_no_override"
        else:
            return f"other_type_error_{str(e)}"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


def probe_18_empty_source_records():
    """PRESERVE: Behavior with empty source_records list should be preserved.
    Test that validation still works correctly with empty source_records.
    """
    from openlibrary.catalog.add_book import validate_record
    try:
        # Record with empty source_records should still validate required fields
        rec = {'title': 'Test', 'source_records': []}
        validate_record(rec, override_validation=False)
        return "empty_source_records_ok"
    except Exception as e:
        if "RequiredField" in str(type(e)):
            return "required_field_missing"
        else:
            return f"other_error_{type(e).__name__}"


def probe_19_none_publish_date():
    """PRESERVE: Behavior with None publish_date should be preserved.
    Test that publication year validation handles None gracefully.
    """
    from openlibrary.catalog.add_book import validate_record
    try:
        rec = {'title': 'Test', 'source_records': ['test:1'], 'publish_date': None}
        validate_record(rec, override_validation=False)
        return "none_publish_date_ok"
    except Exception as e:
        return f"none_publish_date_error_{type(e).__name__}"


def probe_20_mixed_case_promise():
    """O05: is_promise_item must handle case-insensitive promise: prefix.
    Test with various mixed case scenarios.
    """
    try:
        from openlibrary.catalog.utils import is_promise_item
        test_cases = [
            {'source_records': ['Promise:abc']},
            {'source_records': ['PROMISE:def']},
            {'source_records': ['pRoMiSe:ghi']},
            {'source_records': ['promise:abc', 'ia:test']},
        ]
        results = [is_promise_item(tc) for tc in test_cases]
        return results
    except ImportError:
        return "is_promise_item_missing"
    except Exception as e:
        return f"other_error_{type(e).__name__}"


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
