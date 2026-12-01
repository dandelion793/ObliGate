"""PROBES for source-aware publication year validation change request."""

def probe_01_amazon_1399():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Amazon source with year 1399 should trigger stricter check.
    O02 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Should raise PublicationYearTooOld with year 1399 and min 1400.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    # Simulate record with amazon source and old year
    rec = {
        "publish_date": "1399",
        "source_records": ["amazon:abc123"]
    }
    publication_year = get_publication_year(rec.get('publish_date'))
    # We'll try to validate and catch exception
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_02_ia_1000():
    """O03 [A vs B vs D vs G vs I vs K vs M vs R vs U]: IA source with year 1000 should bypass minimum check.
    PRESERVE: Future year check still works for IA.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1000",
        "source_records": ["ia:ocaid123"]
    }
    publication_year = get_publication_year(rec.get('publish_date'))
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld:
        return "blocked"
    except add_book.PublishedInFutureYear:
        return "future_blocked"
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_03_mixed_sources_amazon_1399():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Mixed sources (IA + Amazon) with year 1399 should trigger check.
    O02 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Should raise with min 1400.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": ["ia:ocaid123", "amazon:abc123"]
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_04_amazon_1400():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Amazon source with year 1400 should be allowed.
    O02 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Should not raise PublicationYearTooOld.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1400",
        "source_records": ["amazon:abc123"]
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_05_no_source_records():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Record with no source_records should use fallback behavior.
    PRESERVE: Should not crash on missing source_records.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        # no source_records key
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_06_empty_source_records():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Record with empty source_records list.
    PRESERVE: Should not crash on empty list.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": []
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_07_bwb_1399():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: BWB source with year 1399 should trigger stricter check.
    O02 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Should raise with min 1400.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": ["bwb:xyz789"]
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_08_ia_1500():
    """PRESERVE: IA source with year 1500 should be allowed (no change to global threshold for archival).
    O03 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Should not raise PublicationYearTooOld.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1500",
        "source_records": ["ia:ocaid123"]
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld:
        return "blocked"
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_09_future_year_ia():
    """PRESERVE: Future year check applies to all sources including IA.
    O02: Future year should still raise PublishedInFutureYear regardless of source.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    import datetime
    future_year = str(datetime.datetime.now().year + 1)
    rec = {
        "publish_date": future_year,
        "source_records": ["ia:ocaid123"]
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublishedInFutureYear as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_10_no_publish_date():
    """PRESERVE: Record without publish_date should not trigger year validation.
    O05: validate_record should handle missing publish_date gracefully.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    rec = {
        "title": "Test",
        "source_records": ["ia:ocaid123"]
        # no publish_date
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_11_amazon_malformed_source():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Amazon source with malformed prefix (no colon).
    O05: Should still detect amazon prefix correctly.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": ["amazon"]  # no colon, just prefix
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_12_bwb_with_colon_in_id():
    """O01 [A vs B vs D vs G vs I vs K vs M vs R vs U]: BWB source with colon in ID should still parse prefix correctly.
    O05: Source prefix extraction should handle colons in source IDs robustly.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": ["bwb:abc:def:123"]  # multiple colons
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        return {"year": e.year, "message": str(e)}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_13_error_message_contains_1400():
    """O02 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Error message should contain '1400' for seller sources.
    O04: Centralized constant should be used in error message.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1399",
        "source_records": ["amazon:abc123"]
    }
    try:
        add_book.validate_record(rec)
        return "no_exception"
    except add_book.PublicationYearTooOld as e:
        msg = str(e)
        return {"message": msg, "contains_1400": "1400" in msg}

def probe_14_error_message_contains_1500_for_ia():
    """O03 [A vs B vs D vs G vs I vs K vs M vs R vs U]: Error message for IA should contain '1500' if fallback is used.
    But per requirements, IA should not trigger the check at all, so this should not occur.
    However, some patches might incorrectly apply fallback.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    from openlibrary.catalog.utils import get_publication_year
    rec = {
        "publish_date": "1499",
        "source_records": ["ia:ocaid123"]
    }
    try:
        add_book.validate_record(rec)
        return "allowed"
    except add_book.PublicationYearTooOld as e:
        msg = str(e)
        return {"message": msg, "contains_1500": "1500" in msg, "contains_1400": "1400" in msg}
    except Exception as e:
        return {"error_type": type(e).__name__}

def probe_15_isbn_consistency_check():
    """O06 [A vs B vs D vs G vs I vs K vs M vs R vs U]: ISBN requirement logic should use same seller list.
    We can't directly test ISBN logic here, but we can check if the constants exist and match.
    Since we can only use public names, we'll try to import and compare.
    """
    try:
        from openlibrary.catalog.utils import SELLER_PREFIXES, SELLER_SOURCES, SELLERS, BOOKSELLERS_WITH_ADDITIONAL_VALIDATION, SELLER_SOURCE_PREFIXES
        # Try to get one that appears in multiple patches
        prefixes = None
        if hasattr(__import__('openlibrary.catalog.utils'), 'SELLER_PREFIXES'):
            prefixes = __import__('openlibrary.catalog.utils').SELLER_PREFIXES
        elif hasattr(__import__('openlibrary.catalog.utils'), 'SELLER_SOURCES'):
            prefixes = __import__('openlibrary.catalog.utils').SELLER_SOURCES
        elif hasattr(__import__('openlibrary.catalog.utils'), 'SELLERS'):
            prefixes = __import__('openlibrary.catalog.utils').SELLERS
        elif hasattr(__import__('openlibrary.catalog.utils'), 'BOOKSELLERS_WITH_ADDITIONAL_VALIDATION'):
            prefixes = __import__('openlibrary.catalog.utils').BOOKSELLERS_WITH_ADDITIONAL_VALIDATION
        elif hasattr(__import__('openlibrary.catalog.utils'), 'SELLER_SOURCE_PREFIXES'):
            prefixes = __import__('openlibrary.catalog.utils').SELLER_SOURCE_PREFIXES
        
        if prefixes is not None:
            # Convert to set for comparison
            if hasattr(prefixes, '__iter__') and not isinstance(prefixes, (str, bytes)):
                as_set = set(prefixes)
                return {"prefixes": sorted(list(as_set))}
            else:
                return {"prefixes": [str(prefixes)]}
        else:
            return {"prefixes": "not_found"}
    except ImportError:
        return {"prefixes": "import_error"}
    except Exception as e:
        return {"error": str(e)}

def probe_16_validate_publication_year_direct():
    """O05: Direct call to validate_publication_year should work with record parameter if patch supports it.
    Some patches change signature to take record, others keep int. This will reveal differences.
    """
    from openlibrary.catalog.add_book import __init__ as add_book
    try:
        # Try calling with record first (new signature)
        rec = {"publish_date": "1399", "source_records": ["amazon:abc"]}
        # We need publication year separately
        from openlibrary.catalog.utils import get_publication_year
        pub_year = get_publication_year(rec.get('publish_date'))
        # Try both signatures
        try:
            add_book.validate_publication_year(pub_year, rec=rec)
            return "record_signature_works"
        except TypeError:
            # Try old signature
            add_book.validate_publication_year(pub_year)
            return "int_signature_works"
    except Exception as e:
        return {"error_type": type(e).__name__, "args": str(e)}

def probe_17_centralized_constants_exist():
    """O04: Centralized constants should exist and be importable.
    Check for existence of MINIMUM_YEAR, MIN_PUBLISH_YEAR, SELLER_MIN_PUBLISH_YEAR, etc.
    """
    constants_found = []
    try:
        utils = __import__('openlibrary.catalog.utils')
        for const_name in ['MINIMUM_YEAR', 'MIN_PUBLISH_YEAR', 'SELLER_MIN_PUBLISH_YEAR', 'EARLIEST_PUBLISH_YEAR_SELLERS', 'SELLER_MIN_YEAR', 'SELLER_MIN_PUBLISH_YEAR']:
            if hasattr(utils, const_name):
                val = getattr(utils, const_name)
                constants_found.append((const_name, val))
    except ImportError:
        pass
    
    return {"constants_found": constants_found}

def probe_18_source_aware_function_exists():
    """O05: publication_year_too_old should accept record dict in patched versions.
    This probes the function signature and behavior.
    """
    try:
        from openlibrary.catalog.utils import publication_year_too_old
        # Try calling with record
        rec = {"source_records": ["amazon:abc"], "publish_date": "1399"}
        from openlibrary.catalog.utils import get_publication_year
        pub_year = get_publication_year(rec.get('publish_date'))
        # Some patches take rec, some take (year, rec), some take (year, source_records)
        try:
            result = publication_year_too_old(rec)
            return {"takes_rec": True, "result": result}
        except TypeError as e:
            # Try (year, rec)
            try:
                result = publication_year_too_old(pub_year, rec)
                return {"takes_year_rec": True, "result": result}
            except TypeError:
                # Try (year, source_records)
                try:
                    result = publication_year_too_old(pub_year, rec.get('source_records'))
                    return {"takes_year_sources": True, "result": result}
                except Exception:
                    return {"error": "all_signatures_failed"}
    except ImportError:
        return {"error": "import_failed"}
    except Exception as e:
        return {"error": str(e)}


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
