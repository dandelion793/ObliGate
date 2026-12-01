"""PROBES for 'Only apply “too-old” publication-year limits to Amazon/BWB sources' change request."""

def probe_01_amazon_source_year_1399():
    """O01: Amazon source triggers stricter year check; O02: raises PublicationYearTooOld for 1399"""
    from openlibrary.catalog.add_book import __init__ as mod
    from openlibrary.catalog.utils import publication_year_too_old
    record = {
        "title": "Old Book",
        "source_records": ["amazon:123"],
        "publish_date": "1399"
    }
    # publication_year_too_old takes (record, year); we must extract year first
    from openlibrary.catalog.utils import get_publication_year
    year = get_publication_year(record)
    try:
        result = publication_year_too_old(record, year)
        return {"raised_exception": False, "result": result}
    except mod.PublicationYearTooOld as e:
        return {"raised_exception": True, "year": e.year, "message": str(e)}

def probe_02_bwb_source_year_1399():
    """O01: BWB source triggers stricter year check; O02: raises PublicationYearTooOld for 1399"""
    from openlibrary.catalog.add_book import __init__ as mod
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["bwb:456"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    try:
        result = publication_year_too_old(record, year)
        return {"raised_exception": False, "result": result}
    except mod.PublicationYearTooOld as e:
        return {"raised_exception": True, "year": e.year, "message": str(e)}

def probe_03_ia_source_year_1399():
    """O03: IA source bypasses minimum threshold; returns False for 1399"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["ia:oldbook00"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_04_internet_archive_source_year_1399():
    """O03: 'internetarchive' prefix (alternative form) bypasses threshold"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["internetarchive:oldbook00"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_05_mixed_sources_amazon_and_ia_year_1399():
    """O01: Mixed sources — amazon triggers check, so overall should raise"""
    from openlibrary.catalog.add_book import __init__ as mod
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["ia:oldbook00", "amazon:123"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    try:
        result = publication_year_too_old(record, year)
        return {"raised_exception": False, "result": result}
    except mod.PublicationYearTooOld as e:
        return {"raised_exception": True, "year": e.year, "message": str(e)}

def probe_06_no_source_records_year_1399():
    """O01: No source_records → no seller prefix → should not trigger (bypass)"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_07_empty_source_records_year_1399():
    """O01: Empty source_records list → no seller prefix → should bypass"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": [],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_08_amazon_source_year_1400():
    """O02: Amazon source at exact threshold (1400) should NOT raise"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "New Enough",
        "source_records": ["amazon:123"],
        "publish_date": "1400"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_09_amazon_source_year_1401():
    """O02: Amazon source above threshold (1401) should NOT raise"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "New Enough",
        "source_records": ["amazon:123"],
        "publish_date": "1401"
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result}

def probe_10_centralized_seller_prefixes():
    """O04: Confirm seller prefixes are centralized and accessible"""
    from openlibrary.catalog.utils import SELLER_SOURCES, EARLIEST_PUBLISH_YEAR
    return {
        "SELLER_SOURCES": sorted(SELLER_SOURCES),
        "EARLIEST_PUBLISH_YEAR": EARLIEST_PUBLISH_YEAR
    }

def probe_11_centralized_seller_prefixes_consistency():
    """O06: ISBN logic uses same SELLER_SOURCES constant"""
    from openlibrary.catalog.utils import SELLER_SOURCES, needs_isbn_and_lacks_one
    # We can't call needs_isbn_and_lacks_one without a full record,
    # but we verify the constant is imported and used in that function's module.
    # Instead, inspect that the constant exists and matches expectation.
    return {
        "SELLER_SOURCES_in_needs_isbn": "SELLER_SOURCES" in needs_isbn_and_lacks_one.__code__.co_names
        if hasattr(needs_isbn_and_lacks_one, '__code__') else False,
        "SELLER_SOURCES_value": sorted(SELLER_SOURCES)
    }

def probe_12_validate_record_passes_full_record():
    """O05: validate_record passes full record to year check (observable via signature)"""
    from openlibrary.catalog.add_book.__init__ import validate_record
    import inspect
    sig = inspect.signature(validate_record)
    # We expect validate_record to accept one arg: `rec`
    params = list(sig.parameters.keys())
    return {"validate_record_params": params}

def probe_13_preserve_publication_year_too_old_exception_structure():
    """PRESERVE: PublicationYearTooOld exception retains original structure and message format"""
    from openlibrary.catalog.add_book.__init__ import PublicationYearTooOld
    try:
        exc = PublicationYearTooOld(1234)
        return {
            "exception_type": type(exc).__name__,
            "year_attr": getattr(exc, 'year', None),
            "str_output": str(exc)
        }
    except Exception as e:
        return {"exception_raised_during_construction": str(e)}

def probe_14_preserve_get_publication_year_behavior():
    """PRESERVE: get_publication_year still extracts year from various date formats"""
    from openlibrary.catalog.utils import get_publication_year
    # Test common cases that must remain unchanged
    cases = [
        {"publish_date": "2020", "expected": 2020},
        {"publish_date": "c2020", "expected": 2020},
        {"publish_date": "2020-05", "expected": 2020},
        {"publish_date": "2020-05-15", "expected": 2020},
        {"publish_date": "", "expected": None},
        {"publish_date": None, "expected": None},
    ]
    results = []
    for case in cases:
        rec = {"title": "Test", **case}
        year = get_publication_year(rec)
        results.append({"input": case["publish_date"], "output": year})
    return {"results": results}

def probe_15_preserve_published_in_future_year_exception():
    """PRESERVE: PublishedInFutureYear exception remains unchanged"""
    from openlibrary.catalog.add_book.__init__ import PublishedInFutureYear
    try:
        exc = PublishedInFutureYear(2500)
        return {
            "exception_type": type(exc).__name__,
            "year_attr": getattr(exc, 'year', None),
            "str_output": str(exc)
        }
    except Exception as e:
        return {"exception_raised_during_construction": str(e)}

def probe_16_source_records_prefix_matching_case_insensitive():
    """O01: Prefix matching is case-insensitive (e.g., 'AMAZON' should match)"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["AMAZON:123"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    try:
        publication_year_too_old(record, year)
        return {"raised_exception": False}
    except Exception as e:
        return {"raised_exception": True, "exception_type": type(e).__name__}

def probe_17_source_records_with_colon_in_id():
    """O01: Source ID containing colon (e.g., 'bwb:123:abc') still matches prefix"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["bwb:123:abc"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    try:
        publication_year_too_old(record, year)
        return {"raised_exception": False}
    except Exception as e:
        return {"raised_exception": True, "exception_type": type(e).__name__}

def probe_18_multiple_amazon_entries():
    """O01: Multiple amazon entries in source_records still triggers check"""
    from openlibrary.catalog.add_book import __init__ as mod
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Old Book",
        "source_records": ["amazon:1", "amazon:2", "ia:3"],
        "publish_date": "1399"
    }
    year = get_publication_year(record)
    try:
        publication_year_too_old(record, year)
        return {"raised_exception": False}
    except mod.PublicationYearTooOld as e:
        return {"raised_exception": True, "year": e.year}

def probe_19_none_publish_date():
    """O03: None publish_date with IA source should not raise (bypass)"""
    from openlibrary.catalog.utils import publication_year_too_old
    record = {
        "title": "No Date",
        "source_records": ["ia:xyz"],
        "publish_date": None
    }
    # get_publication_year(record) will return None, and publication_year_too_old should handle it safely
    from openlibrary.catalog.utils import get_publication_year
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result, "year_extracted": year}

def probe_20_empty_string_publish_date():
    """O03: Empty string publish_date with IA source should not raise"""
    from openlibrary.catalog.utils import publication_year_too_old, get_publication_year
    record = {
        "title": "Empty Date",
        "source_records": ["ia:xyz"],
        "publish_date": ""
    }
    year = get_publication_year(record)
    result = publication_year_too_old(record, year)
    return {"result": result, "year_extracted": year}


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
