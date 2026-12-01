def probe_01_complete_book_class_exists():
    """O01: CompleteBook class is importable and exists as a public interface."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        return type(CompleteBook).__name__ == "type"
    except ImportError:
        return False


def probe_02_strong_identifier_book_class_exists():
    """O02: StrongIdentifierBook class is importable and exists as a public interface."""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        return type(StrongIdentifierBook).__name__ == "type"
    except ImportError:
        return False


def probe_03_remove_invalid_dates_function_exists():
    """O07: remove_invalid_dates function is importable and exists as a public interface."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        return callable(remove_invalid_dates)
    except ImportError:
        return False


def probe_04_remove_invalid_authors_function_exists():
    """O08: remove_invalid_authors function is importable and exists as a public interface."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        return callable(remove_invalid_authors)
    except ImportError:
        return False


def probe_05_empty_title_validation():
    """O02: Empty title raises ValidationError in StrongIdentifierBook (preserves existing behavior)."""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {"title": "", "source_records": ["test:1"], "isbn_13": ["9780123456789"]}
        StrongIdentifierBook.model_validate(data)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_06_none_publish_date_validation():
    """O02: None publish_date raises ValidationError in StrongIdentifierBook (preserves existing behavior)."""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        data = {"title": "Test", "source_records": ["test:1"], "isbn_13": ["9780123456789"], "publish_date": None}
        StrongIdentifierBook.model_validate(data)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_07_empty_authors_list_validation():
    """O03: Empty authors list raises ValidationError in CompleteBook (preserves existing behavior)."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "source_records": ["test:1"],
            "authors": [],
            "publishers": ["Pub"],
            "publish_date": "2020"
        }
        CompleteBook.model_validate(data)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_08_empty_source_records_list_validation():
    """O03: Empty source_records list raises ValidationError in CompleteBook (preserves existing behavior)."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        data = {
            "title": "Test",
            "source_records": [],
            "authors": [{"name": "Author"}],
            "publishers": ["Pub"],
            "publish_date": "2020"
        }
        CompleteBook.model_validate(data)
        return "no_error"
    except Exception as e:
        return type(e).__name__


def probe_09_author_without_name_key():
    """O04: Author without 'name' key is removed before validation [A vs B vs C vs D vs F vs G vs H vs I vs J vs M vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook, remove_invalid_authors
        # Test raw function behavior first
        data = {"authors": [{"full_name": "Unknown"}, {"name": "Good"}]}
        result = remove_invalid_authors(data.copy())
        if "authors" not in result:
            return "authors_field_removed"
        elif len(result["authors"]) == 1 and result["authors"][0].get("name") == "Good":
            return "author_without_name_removed"
        else:
            return "unexpected"
    except Exception:
        return "error"


def probe_10_invalid_date_removal_case_insensitive():
    """O07: Invalid date strings are compared case-insensitively [L vs others]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        # L does case-lower comparison; most others do exact match
        data = {"publish_date": "?????"}  # Note extra ? — only Q has this in INVALID_DATES
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_11_unknown_author_removal_case_insensitive():
    """O08: 'UNKNOWN' (uppercase) author name is removed [A vs B vs C vs D vs F vs G vs H vs I vs J vs M vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        data = {"authors": [{"name": "UNKNOWN"}]}
        result = remove_invalid_authors(data.copy())
        if "authors" not in result or len(result.get("authors", [])) == 0:
            return "removed"
        else:
            return "not_removed"
    except Exception:
        return "error"


def probe_12_n_a_author_removal_case_insensitive():
    """O08: 'N/A' author name is removed [A vs B vs C vs D vs F vs G vs H vs I vs J vs M vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        data = {"authors": [{"name": "N/A"}]}
        result = remove_invalid_authors(data.copy())
        if "authors" not in result or len(result.get("authors", [])) == 0:
            return "removed"
        else:
            return "not_removed"
    except Exception:
        return "error"


def probe_13_publish_date_1900_removal():
    """O07: '1900' publish_date is removed [all patches should do this, but verify]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        data = {"publish_date": "1900"}
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_14_publish_date_1900_01_01_removal():
    """O07: '1900-01-01' publish_date is removed."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        data = {"publish_date": "1900-01-01"}
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_15_publish_date_january_1_1900_removal():
    """O07: 'January 1, 1900' publish_date is removed."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        data = {"publish_date": "January 1, 1900"}
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_16_publish_date_01_01_1900_removal():
    """O07: '01-01-1900' publish_date is removed."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        data = {"publish_date": "01-01-1900"}
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_17_publish_date_question_marks_removal():
    """O07: '????' publish_date is removed."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        data = {"publish_date": "????"}
        result = remove_invalid_dates(data.copy())
        if "publish_date" in result:
            return "not_removed"
        else:
            return "removed"
    except Exception:
        return "error"


def probe_18_author_empty_string_handling():
    """O03: Author with empty string name is handled correctly [A vs G vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        data = {"authors": [{"name": ""}]}
        result = remove_invalid_authors(data.copy())
        if "authors" not in result:
            return "field_removed"
        elif len(result["authors"]) == 0:
            return "empty_author_removed"
        else:
            return "empty_author_kept"
    except Exception:
        return "error"


def probe_19_author_none_name_handling():
    """O04: Author with None name is handled correctly [A vs G vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        data = {"authors": [{"name": None}]}
        result = remove_invalid_authors(data.copy())
        if "authors" not in result:
            return "field_removed"
        elif len(result["authors"]) == 0:
            return "none_author_removed"
        else:
            return "none_author_kept"
    except Exception:
        return "error"


def probe_20_mixed_valid_invalid_authors():
    """O08: Mixed valid/invalid authors results in only valid ones remaining [A vs B vs C vs D vs F vs G vs H vs I vs J vs M vs N vs O vs Q vs R vs S vs T vs U vs V]."""
    try:
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        data = {
            "authors": [
                {"name": "unknown"},
                {"name": "John Doe"},
                {"name": "N/A"},
                {"name": "Jane Smith"}
            ]
        }
        result = remove_invalid_authors(data.copy())
        if "authors" not in result:
            return "all_removed"
        names = [a["name"] for a in result["authors"]]
        if set(names) == {"John Doe", "Jane Smith"}:
            return "only_valid_remaining"
        else:
            return f"unexpected_names_{names}"
    except Exception:
        return "error"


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
