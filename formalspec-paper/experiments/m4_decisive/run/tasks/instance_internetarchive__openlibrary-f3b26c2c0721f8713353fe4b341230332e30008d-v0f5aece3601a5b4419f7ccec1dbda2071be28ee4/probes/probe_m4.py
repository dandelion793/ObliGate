def probe_01_complete_book_class_exists():
    """O01: CompleteBook class is defined in import_validator module"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        return type(CompleteBook).__name__ == "type"
    except ImportError:
        return False


def probe_02_strong_identifier_book_class_exists():
    """O02: StrongIdentifierBook class is defined in import_validator module"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        return type(StrongIdentifierBook).__name__ == "type"
    except ImportError:
        return False


def probe_03_empty_authors_list_validation():
    """O03: Non-empty authors list required - empty list should fail validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        CompleteBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_04_empty_source_records_list_validation():
    """O03: Non-empty source_records list required - empty list should fail validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "Author"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": []
        }
        CompleteBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_05_author_name_empty_string():
    """O03: Author name must be non-empty string - empty string should fail validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": ""}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        CompleteBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_06_source_record_empty_string():
    """O03: Source record must be non-empty string - empty string should fail validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "Author"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["", "src1"]
        }
        CompleteBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_07_author_not_dict_structure():
    """O04: Author must be dict with 'name' key - non-dict author should be removed pre-validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": ["not a dict", {"name": "Valid"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        # If pre-validation removal works, this should validate (only valid author remains)
        obj = CompleteBook.model_validate(data)
        return len(obj.authors)
    except Exception as e:
        return type(e).__name__


def probe_08_author_missing_name_key():
    """O04: Author must have 'name' key - dict without 'name' should be removed pre-validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"no_name": "Invalid"}, {"name": "Valid"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        obj = CompleteBook.model_validate(data)
        return len(obj.authors)
    except Exception as e:
        return type(e).__name__


def probe_09_invalid_publish_date_removed():
    """O07: Invalid publish_date like '1900-01-01' should be removed before validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "Author"}],
            "publishers": ["Pub"],
            "publish_date": "1900-01-01",
            "source_records": ["src1"]
        }
        obj = CompleteBook.model_validate(data)
        return obj.publish_date if hasattr(obj, 'publish_date') else None
    except Exception as e:
        return type(e).__name__


def probe_10_invalid_publish_date_variants():
    """O07: All invalid publish_date variants should be removed: ['1900', 'January 1, 1900', '01-01-1900', '????']"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        results = {}
        for date_val in ["1900", "January 1, 1900", "01-01-1900", "????"]:
            data = {
                "title": "Test",
                "authors": [{"name": "Author"}],
                "publishers": ["Pub"],
                "publish_date": date_val,
                "source_records": ["src1"]
            }
            try:
                obj = CompleteBook.model_validate(data)
                results[date_val] = obj.publish_date if hasattr(obj, 'publish_date') else "missing"
            except Exception:
                results[date_val] = "invalid"
        return results
    except Exception as e:
        return type(e).__name__


def probe_11_unknown_author_removed():
    """O08: Author name 'unknown' (case-insensitive) should be removed pre-validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "unknown"}, {"name": "Valid"}, {"name": "UNKNOWN"}, {"name": "n/a"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        obj = CompleteBook.model_validate(data)
        return [a.name for a in obj.authors]
    except Exception as e:
        return type(e).__name__


def probe_12_n_a_author_removed():
    """O08: Author name 'n/a' (case-insensitive) should be removed pre-validation"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "n/a"}, {"name": "N/A"}, {"name": "Valid"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        obj = CompleteBook.model_validate(data)
        return [a.name for a in obj.authors]
    except Exception as e:
        return type(e).__name__


def probe_13_minimal_complete_record_fields():
    """O05: Minimal complete record requires title, authors, publishers, publish_date, source_records"""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "authors": [{"name": "Author"}],
            "publishers": ["Pub"],
            "publish_date": "2020",
            "source_records": ["src1"]
        }
        obj = CompleteBook.model_validate(data)
        return sorted([f for f in obj.model_fields.keys() if hasattr(obj, f)])
    except Exception as e:
        return type(e).__name__


def probe_14_minimal_strong_record_fields():
    """O06: Minimal strong record requires title, source_records, and at least one strong identifier"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {
            "title": "Test",
            "source_records": ["src1"],
            "isbn_13": ["9780123456789"]
        }
        obj = StrongIdentifierBook.model_validate(data)
        return {
            "title": obj.title,
            "source_records": obj.source_records,
            "has_isbn_13": bool(obj.isbn_13)
        }
    except Exception as e:
        return type(e).__name__


def probe_15_strong_identifier_required():
    """O06: StrongIdentifierBook fails validation without any strong identifier"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {
            "title": "Test",
            "source_records": ["src1"]
        }
        StrongIdentifierBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_16_title_must_be_nonempty():
    """O02: StrongIdentifierBook title must be non-empty string"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {
            "title": "",
            "source_records": ["src1"],
            "isbn_13": ["9780123456789"]
        }
        StrongIdentifierBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_17_publish_date_must_be_string():
    """O02: StrongIdentifierBook publish_date must be string (if present), not int/None"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {
            "title": "Test",
            "source_records": ["src1"],
            "isbn_13": ["9780123456789"],
            "publish_date": 2020
        }
        StrongIdentifierBook.model_validate(data)
        return "valid"
    except Exception as e:
        return type(e).__name__


def probe_18_remove_invalid_dates_function_exists():
    """PRESERVE: remove_invalid_dates function exists and accepts dict"""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        test_input = {"publish_date": "1900-01-01"}
        result = remove_invalid_dates(test_input)
        return "exists" if isinstance(result, dict) else "wrong_return"
    except ImportError:
        return False
    except Exception as e:
        return type(e).__name__


def probe_19_remove_invalid_authors_function_exists():
    """PRESERVE: remove_invalid_authors function exists and accepts dict"""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        test_input = {"authors": [{"name": "unknown"}]}
        result = remove_invalid_authors(test_input)
        return "exists" if isinstance(result, dict) else "wrong_return"
    except ImportError:
        return False
    except Exception as e:
        return type(e).__name__


def probe_20_at_least_one_valid_strong_identifier_method_exists():
    """PRESERVE: at_least_one_valid_strong_identifier method exists on StrongIdentifierBook"""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        # Check if the method is accessible
        method = getattr(StrongIdentifierBook, "at_least_one_valid_strong_identifier", None)
        return method is not None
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
