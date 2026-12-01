def probe_01_missing_cover():
    """PRESERVE: When 'cover' key is absent, edition remains unchanged and None is returned.
    O07 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: All patches must handle missing 'cover' key consistently."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    # Try to import process_cover_url; if not present (unchanged code), return baseline behavior
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test'})
        edition = {'title': 'test'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test'})


def probe_02_none_cover():
    """PRESERVE: When 'cover' value is None, edition has key removed and None is returned.
    O07 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: All patches must handle None cover value consistently."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': None})
        edition = {'title': 'test', 'cover': None}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': None})


def probe_03_empty_string_cover():
    """O07 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Behavior with empty string cover URL."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': ''})
        edition = {'title': 'test', 'cover': ''}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': ''})


def probe_04_http_cover_allowed():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: HTTP URL with allowed host should return URL and remove key."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'http://covers.openlibrary.org/b/id/123-S.jpg'})
        edition = {'title': 'test', 'cover': 'http://covers.openlibrary.org/b/id/123-S.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'http://covers.openlibrary.org/b/id/123-S.jpg'})


def probe_05_https_cover_allowed():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: HTTPS URL with allowed host should return URL and remove key."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'})
        edition = {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'})


def probe_06_mixed_case_host():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Case-insensitive hostname matching."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://COVERS.OPENLIBRARY.ORG/b/id/123-S.jpg'})
        edition = {'title': 'test', 'cover': 'https://COVERS.OPENLIBRARY.ORG/b/id/123-S.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://COVERS.OPENLIBRARY.ORG/b/id/123-S.jpg'})


def probe_07_unsupported_host():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Unsupported host returns None and removes key."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://example.com/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://example.com/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://example.com/image.jpg'})


def probe_08_no_protocol_cover():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: URL without protocol (e.g., 'covers.org/path') parsing behavior."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'covers.openlibrary.org/b/id/123-S.jpg'})
        edition = {'title': 'test', 'cover': 'covers.openlibrary.org/b/id/123-S.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'covers.openlibrary.org/b/id/123-S.jpg'})


def probe_09_www_prefix_handling():
    """O02 [B vs G vs H vs L vs U]: How patches handle 'www.' prefix in hostname (strip vs exact match)."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://www.covers.org/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://www.covers.org/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://www.covers.org/image.jpg'})


def probe_10_subdomain_matching():
    """O02 [G vs K vs U]: Whether subdomain matching is supported (e.g., 'm.media-amazon.com' matches 'media-amazon.com')."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://m.media-amazon.com/images/I/123.jpg'})
        edition = {'title': 'test', 'cover': 'https://m.media-amazon.com/images/I/123.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://m.media-amazon.com/images/I/123.jpg'})


def probe_11_port_in_hostname():
    """O02 [G vs L]: Behavior when hostname includes port (e.g., 'example.com:8080')."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://covers.org:8080/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://covers.org:8080/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://covers.org:8080/image.jpg'})


def probe_12_invalid_url():
    """O07 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Invalid URL parsing (e.g., malformed) should not crash and return None."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'htp:/invalid'})
        edition = {'title': 'test', 'cover': 'htp:/invalid'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'htp:/invalid'})


def probe_13_allowed_hosts_constant():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Observe the actual ALLOWED_COVER_HOSTS constant value."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        hosts = getattr(add_book_module, 'ALLOWED_COVER_HOSTS', None)
        if hosts is None:
            return None
        # Return sorted list of normalized hosts for comparison
        return sorted([h.lower() for h in hosts])
    except ImportError:
        return None


def probe_14_cover_key_removal():
    """O03 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Confirm 'cover' key is always removed regardless of validity."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            edition = {'title': 'test', 'cover': 'https://example.com/image.jpg'}
            return 'cover' in edition
        edition = {'title': 'test', 'cover': 'https://example.com/image.jpg'}
        func(edition)
        return 'cover' in edition
    except ImportError:
        edition = {'title': 'test', 'cover': 'https://example.com/image.jpg'}
        return 'cover' in edition


def probe_15_multiple_allowed_hosts():
    """O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Test with a host that appears in some patches' allow-list but not others."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://archive.org/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://archive.org/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://archive.org/image.jpg'})


def probe_16_https_with_userinfo():
    """O02 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: URL with userinfo (e.g., 'https://user:pass@host.com') hostname extraction."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://user:pass@covers.org/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://user:pass@covers.org/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://user:pass@covers.org/image.jpg'})


def probe_17_none_allowed_hosts_arg():
    """O05 [E vs F vs N vs P vs Q vs R vs S vs T vs U vs V]: Behavior when allowed_cover_hosts=None is passed explicitly."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'})
        edition = {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'}
        result = func(edition, allowed_cover_hosts=None)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://covers.openlibrary.org/b/id/123-S.jpg'})


def probe_18_iterable_vs_string_allowed_hosts():
    """O05 [H vs L]: Behavior when allowed_cover_hosts is passed as a string instead of iterable."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://covers.org/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://covers.org/image.jpg'}
        # Some patches accept string, others don't
        result = func(edition, allowed_cover_hosts='covers.org')
        return result
    except (ImportError, TypeError, ValueError):
        # If it fails, that's an observation too
        return "error"


def probe_19_frozenset_hosts():
    """O06 [O vs P]: Behavior when ALLOWED_COVER_HOSTS is a frozenset vs tuple/list."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        hosts = getattr(add_book_module, 'ALLOWED_COVER_HOSTS', None)
        if hosts is None:
            return None
        return type(hosts).__name__
    except ImportError:
        return None


def probe_20_urlparse_vs_urlsplit():
    """O02 [T vs others]: Use of urlsplit vs urlparse affects hostname extraction for edge cases."""
    from openlibrary.catalog.add_book import __init__ as add_book_module
    try:
        func = getattr(add_book_module, 'process_cover_url', None)
        if func is None:
            return (None, {'title': 'test', 'cover': 'https://covers.org:443/image.jpg'})
        edition = {'title': 'test', 'cover': 'https://covers.org:443/image.jpg'}
        result = func(edition)
        return result
    except ImportError:
        return (None, {'title': 'test', 'cover': 'https://covers.org:443/image.jpg'})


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
