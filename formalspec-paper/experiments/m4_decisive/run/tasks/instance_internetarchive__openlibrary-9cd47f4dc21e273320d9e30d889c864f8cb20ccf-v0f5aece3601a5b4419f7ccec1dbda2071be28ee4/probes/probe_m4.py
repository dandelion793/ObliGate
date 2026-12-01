"""PROBES for Book import cover URL validation change request."""

def probe_01_missing_cover_key():
    """O07: cover key missing → returns None and unchanged dict"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test Book"}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "edition_unchanged": edition == updated}


def probe_02_none_cover_value():
    """O07: cover key present with None value → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test", "cover": None}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "edition_has_title": "title" in updated}


def probe_03_empty_string_cover():
    """O07: cover key present with empty string → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test", "cover": ""}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "edition_has_title": "title" in updated}


def probe_04_valid_http_cover():
    """O01,O02,O04: valid HTTP cover URL with allowed host → returns URL and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    # Use first allowed host (assume non-empty) and construct http URL
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0]
        cover_url = f"http://{host}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "matches_input": url == cover_url}
    return {"error": "no_allowed_hosts"}


def probe_05_valid_https_cover():
    """O02,O04: valid HTTPS cover URL with allowed host → returns URL and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0]
        cover_url = f"https://{host}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "matches_input": url == cover_url}
    return {"error": "no_allowed_hosts"}


def probe_06_case_insensitive_host():
    """O02: hostname comparison is case-insensitive → accepts uppercase host"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0].lower()
        cover_url = f"https://{host.upper()}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "url_extracted": url is not None}
    return {"error": "no_allowed_hosts"}


def probe_07_invalid_scheme():
    """O02: invalid scheme (ftp) → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0]
        cover_url = f"ftp://{host}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "url_is_none": url is None}
    return {"error": "no_allowed_hosts"}


def probe_08_malformed_url():
    """O07: malformed URL (no scheme, no host) → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test", "cover": "not-a-url"}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "url_is_none": url is None}


def probe_09_unsupported_host():
    """O01,O03: unsupported host → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    # Use a host guaranteed not to be in ALLOWED_COVER_HOSTS
    fake_host = "example.invalid"
    if fake_host.lower() not in [h.lower() for h in ALLOWED_COVER_HOSTS]:
        cover_url = f"https://{fake_host}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "url_is_none": url is None}
    return {"error": "fake_host_in_allowed"}


def probe_10_no_scheme_no_netloc():
    """O07: URL without scheme or netloc (relative path) → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test", "cover": "/images/cover.jpg"}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "url_is_none": url is None}


def probe_11_unicode_host():
    """O02: unicode host (IDN) → should parse and compare case-insensitively"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    # Try with a simple unicode host that might be in allowed list or not
    # If not, we expect None; if yes, we expect extraction
    edition = {"title": "Test", "cover": "https://café.example.com/cover.jpg"}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "type": type(url).__name__}


def probe_12_port_in_url():
    """O02: URL with port number → should extract host correctly"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0]
        cover_url = f"https://{host}:8080/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "url_matches": url == cover_url}
    return {"error": "no_allowed_hosts"}


def probe_13_subdomain_matching():
    """O01: subdomain must match exactly (not wildcard) → www.example.com ≠ example.com"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    # Check if any allowed host has a subdomain-free version
    # If 'www.example.com' is allowed but 'example.com' is not, then 'example.com' should fail
    # We'll test with 'www.' prefix on an allowed host and see if it matches
    if ALLOWED_COVER_HOSTS:
        base_host = list(ALLOWED_COVER_HOSTS)[0]
        # Construct www version
        www_host = f"www.{base_host}"
        # If www version is NOT in allowed list, then www URL should be rejected
        www_in_allowed = any(h.lower() == www_host.lower() for h in ALLOWED_COVER_HOSTS)
        cover_url = f"https://{www_host}/cover.jpg"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {
            "url": url,
            "cover_removed": "cover" not in updated,
            "www_in_allowed": www_in_allowed,
            "url_is_none": url is None
        }
    return {"error": "no_allowed_hosts"}


def probe_14_path_only_url():
    """O07: URL with only path (no host) → returns None and removes key"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    edition = {"title": "Test", "cover": "/path/to/cover.jpg"}
    url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
    return {"url": url, "cover_removed": "cover" not in updated, "url_is_none": url is None}


def probe_15_query_fragment_url():
    """O02: URL with query and fragment → should still extract host correctly"""
    try:
        from openlibrary.catalog.add_book.__init__ import process_cover_url
        from openlibrary.catalog.add_book.__init__ import ALLOWED_COVER_HOSTS
    except ImportError:
        return {"error": "process_cover_url_not_found"}
    
    if ALLOWED_COVER_HOSTS:
        host = list(ALLOWED_COVER_HOSTS)[0]
        cover_url = f"https://{host}/cover.jpg?size=large#section1"
        edition = {"title": "Test", "cover": cover_url}
        url, updated = process_cover_url(edition, ALLOWED_COVER_HOSTS)
        return {"url": url, "cover_removed": "cover" not in updated, "url_matches": url == cover_url}
    return {"error": "no_allowed_hosts"}


def probe_16_preserve_existing_behavior_no_coverstore_import():
    """PRESERVE: add_cover function signature and basic behavior unchanged"""
    try:
        from openlibrary.catalog.add_book.__init__ import add_cover
    except ImportError:
        return {"error": "add_cover_not_found"}
    
    # We can't call add_cover without network, but we can check signature exists
    # Return signature info as observation
    import inspect
    sig = inspect.signature(add_cover)
    params = list(sig.parameters.keys())
    return {
        "function_exists": True,
        "params": params,
        "has_cover_url": "cover_url" in params,
        "has_ekey": "ekey" in params,
        "has_account_key": "account_key" in params
    }


def probe_17_preserve_existing_behavior_build_query():
    """PRESERVE: build_query function signature and basic behavior unchanged"""
    try:
        from openlibrary.catalog.add_book.load_book import build_query
    except ImportError:
        return {"error": "build_query_not_found"}
    
    import inspect
    sig = inspect.signature(build_query)
    params = list(sig.parameters.keys())
    return {
        "function_exists": True,
        "params": params,
        "takes_rec": "rec" in params
    }


def probe_18_preserve_existing_behavior_import_author():
    """PRESERVE: import_author function signature and basic behavior unchanged"""
    try:
        from openlibrary.catalog.add_book.load_book import import_author
    except ImportError:
        return {"error": "import_author_not_found"}
    
    import inspect
    sig = inspect.signature(import_author)
    params = list(sig.parameters.keys())
    return {
        "function_exists": True,
        "params": params,
        "takes_author": "author" in params,
        "takes_eastern": "eastern" in params
    }


def probe_19_preserve_existing_behavior_add_cover_function():
    """PRESERVE: add_cover function does not change its error handling pattern"""
    try:
        from openlibrary.catalog.add_book.__init__ import add_cover
    except ImportError:
        return {"error": "add_cover_not_found"}
    
    # Check if CoverNotSaved exception is still defined
    try:
        from openlibrary.catalog.add_book.__init__ import CoverNotSaved
        has_exception = True
    except ImportError:
        has_exception = False
    
    return {
        "CoverNotSaved_defined": has_exception,
        "add_cover_exists": True
    }


def probe_20_preserve_existing_behavior_load_function_exists():
    """PRESERVE: load function exists and has expected signature"""
    try:
        from openlibrary.catalog.add_book.__init__ import load
    except ImportError:
        return {"error": "load_function_not_found"}
    
    import inspect
    sig = inspect.signature(load)
    params = list(sig.parameters.keys())
    return {
        "function_exists": True,
        "params": params,
        "takes_record": "record" in params or "rec" in params
    }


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
