def probe_01_make_author_signature():
    """O01: make_author should declare key and name as strings and return type Author.
    Check that the function signature is present and correct by attempting to import and inspect.
    Since we can't inspect annotations at runtime without __annotations__ access and we must avoid private inspection,
    we instead test that calling with string args works and returns something (we'll check type later in other probes).
    But the obligation is about declaration, so we rely on the fact that if it's declared correctly, it won't crash on valid use.
    We'll call it with strings and observe no exception."""
    from openlibrary.plugins.upstream.addbook import make_work
    # We can't call make_author directly because it's nested/defined inside make_work in original code.
    # So we must trigger it via make_work with author data. But that's for later probes.
    # Instead, we note that all patches that move make_author out will allow direct import.
    # However, the requirement says "existing function make_author should be updated", meaning it must be callable.
    # Since we can't assume it's top-level in unchanged code, we skip direct signature probe and rely on behavior.
    # This probe is not feasible without private inspection. So we skip and cover via behavior.
    # Instead, we do a PRESERVE probe for basic functionality.
    return "signature_not_directly_testable"


def probe_02_make_author_path_and_call():
    """O02: make_author should build path using '/authors/' prefix concatenated with key and call web.ctx.site.new with that path.
    We'll trigger make_author via make_work with author data and observe whether the call to web.ctx.site.new receives the expected path.
    But we can't observe internal calls. So we must rely on side effects or return values.
    The requirement says it should return exactly the object created by web.ctx.site.new (O03), so if we get back an object with key starting with /authors/,
    that suggests the path was built correctly.
    We'll use a mock-friendly approach: but we can't mock here. So we look at the returned author's key attribute if available.
    However, the unchanged code doesn't expose make_author. So we must use make_work to create an author and inspect the result.
    We'll create a doc with author_key=['OL123A'] and author_name=['Jane Doe'] and check the author's key."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A"], "author_name": ["Jane Doe"]}
    work = make_work(doc)
    # The authors list should have one author object
    if work.authors and len(work.authors) > 0:
        author = work.authors[0]
        # Check if author has a 'key' attribute and it starts with '/authors/'
        if hasattr(author, 'key') and isinstance(author.key, str):
            return author.key.startswith("/authors/")
        else:
            return False
    return False


def probe_03_make_author_returns_new_object():
    """O03: make_author should return exactly the object created by web.ctx.site.new.
    We can't observe the identity, but we can check that the returned author object is not a dict or list but a proper object.
    In the unchanged code, web.ctx.site.new returns a Thing-like object. We'll check for common attributes.
    We'll create an author via make_work and see if it has 'type' and 'key' attributes."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A"], "author_name": ["Jane Doe"]}
    work = make_work(doc)
    if work.authors and len(work.authors) > 0:
        author = work.authors[0]
        # Check for presence of typical Thing attributes
        has_key = hasattr(author, 'key')
        has_type = hasattr(author, 'type')
        # Also check that type is a dict with 'key' == '/type/author'
        if has_type and hasattr(author.type, 'key'):
            type_key = getattr(author.type, 'key', None)
            return has_key and has_type and type_key == "/type/author"
        return has_key and has_type
    return False


def probe_04_make_work_input_type():
    """O04: make_work should accept a dictionary as input and declare return type web.Storage.
    We'll call it with a dict and check the return type is web.Storage (or has expected behavior).
    In unchanged code, web.storage returns a Storage object which behaves like a dict but has attribute access.
    We'll check that the result supports both dict-style and attribute access."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test"}
    result = make_work(doc)
    # Check it has both __getitem__ and attribute access
    has_getitem = hasattr(result, '__getitem__')
    has_title_attr = hasattr(result, 'title')
    return has_getitem and has_title_attr


def probe_05_make_work_authors_with_data():
    """O05: make_work should populate 'authors' field by iterating over author keys and names, creating each author using make_author.
    Test with a document that has both author_key and author_name lists of same length."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A", "OL456B"], "author_name": ["Jane Doe", "John Smith"]}
    work = make_work(doc)
    # Should have 2 authors
    return len(work.authors) if hasattr(work, 'authors') else 0


def probe_06_make_work_authors_empty_when_missing():
    """O06: make_work should set 'authors' field to empty list when input lacks matching author keys and names.
    Test with document missing both author_key and author_name."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book"}
    work = make_work(doc)
    authors = getattr(work, 'authors', [])
    return len(authors) == 0


def probe_07_make_work_authors_empty_when_only_one_field():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    make_work should set 'authors' to empty list when input lacks matching author keys and names.
    Test with document having only author_key but not author_name."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A"], "title": "Test"}
    work = make_work(doc)
    authors = getattr(work, 'authors', [])
    return len(authors) == 0


def probe_08_make_work_authors_empty_when_author_name_only():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Test with document having only author_name but not author_key."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_name": ["Jane Doe"], "title": "Test"}
    work = make_work(doc)
    authors = getattr(work, 'authors', [])
    return len(authors) == 0


def probe_09_make_work_cover_url_default():
    """O07: make_work should ensure 'cover_url' is set to '/images/icons/avatar_book-sm.png' when not present.
    Test with document missing cover_url."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book"}
    work = make_work(doc)
    cover_url = getattr(work, 'cover_url', None)
    return cover_url == "/images/icons/avatar_book-sm.png"


def probe_10_make_work_cover_url_preserved():
    """PRESERVE: make_work should preserve cover_url when provided.
    Test with document having cover_url."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book", "cover_url": "/custom/cover.jpg"}
    work = make_work(doc)
    cover_url = getattr(work, 'cover_url', None)
    return cover_url == "/custom/cover.jpg"


def probe_11_make_work_ia_default():
    """O08: make_work should ensure 'ia' is included, defaulting to empty list when not provided.
    Test with document missing ia."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book"}
    work = make_work(doc)
    ia = getattr(work, 'ia', None)
    return ia == []


def probe_12_make_work_first_publish_year_default():
    """O08: make_work should ensure 'first_publish_year' is included, defaulting to None when not provided.
    Test with document missing first_publish_year."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book"}
    work = make_work(doc)
    fp = getattr(work, 'first_publish_year', "NOT_PRESENT")
    return fp is None


def probe_13_make_work_ia_preserved():
    """PRESERVE: make_work should preserve 'ia' when provided.
    Test with document having ia."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book", "ia": ["test123"]}
    work = make_work(doc)
    ia = getattr(work, 'ia', None)
    return ia == ["test123"]


def probe_14_make_work_first_publish_year_preserved():
    """PRESERVE: make_work should preserve 'first_publish_year' when provided.
    Test with document having first_publish_year."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test Book", "first_publish_year": 1999}
    work = make_work(doc)
    fp = getattr(work, 'first_publish_year', None)
    return fp == 1999


def probe_15_make_work_authors_empty_for_empty_lists():
    """O06 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Test with document having empty author_key and author_name lists."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": [], "author_name": [], "title": "Test"}
    work = make_work(doc)
    authors = getattr(work, 'authors', [])
    return len(authors) == 0


def probe_16_make_work_authors_created_for_nonempty_lists():
    """O05 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: 
    Test with document having non-empty author_key and author_name lists of same length."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A"], "author_name": ["Jane Doe"], "title": "Test"}
    work = make_work(doc)
    authors = getattr(work, 'authors', [])
    return len(authors) == 1


def probe_17_make_work_authors_empty_for_mismatched_lengths():
    """O06 [R]: Patch R adds explicit length check and sets authors to [] if lengths differ.
    Test with document having author_key and author_name of different lengths."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": ["OL123A", "OL456B"], "author_name": ["Jane Doe"], "title": "Test"}
    try:
        work = make_work(doc)
        authors = getattr(work, 'authors', [])
        return len(authors) == 0
    except Exception:
        return "exception"


def probe_18_make_work_returns_web_storage():
    """O09: make_work should return fully constructed web.Storage object.
    Check that result has web.Storage behavior: supports .get(), .keys(), etc."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test"}
    result = make_work(doc)
    # Check for Storage-like methods
    has_get = hasattr(result, 'get')
    has_keys = hasattr(result, 'keys')
    return has_get and has_keys


def probe_19_make_work_authors_none_handling():
    """O06 [V]: Patch V uses `if author_key and author_name:` which treats [] as falsy, so empty lists would yield [] authors.
    But also test None values explicitly."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"author_key": None, "author_name": None, "title": "Test"}
    try:
        work = make_work(doc)
        authors = getattr(work, 'authors', [])
        return len(authors) == 0
    except Exception:
        return "exception"


def probe_20_make_work_cover_url_setdefault_vs_direct():
    """O07 [D vs P vs S vs V]: Some patches use w.setdefault('cover_url', ...) while others use direct assignment with get.
    This affects behavior when cover_url is set to None or falsy value.
    Test with document having cover_url=None."""
    from openlibrary.plugins.upstream.addbook import make_work
    doc = {"title": "Test", "cover_url": None}
    work = make_work(doc)
    cover_url = getattr(work, 'cover_url', None)
    # If setdefault is used, it won't override None (since None is falsy but setdefault only triggers on missing key).
    # But if they use doc.get('cover_url', default), then None would be replaced.
    # So if cover_url remains None, they used setdefault; if it becomes the default string, they used get.
    # We return the actual value to distinguish.
    return cover_url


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
