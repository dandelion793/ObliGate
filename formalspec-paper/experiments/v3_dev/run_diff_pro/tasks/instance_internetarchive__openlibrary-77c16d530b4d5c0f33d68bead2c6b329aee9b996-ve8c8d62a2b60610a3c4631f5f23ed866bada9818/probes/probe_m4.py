def probe_01_accepts_none():
    """O01: Edition.table_of_contents must accept None"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = None
    return edition.table_of_contents

def probe_01_accepts_list_dict():
    """O01: Edition.table_of_contents must accept list[dict]"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = [{"level": 0, "title": "Intro"}]
    return edition.table_of_contents

def probe_01_accepts_list_str():
    """O01: Edition.table_of_contents must accept list[str]"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = ["Chapter 1", "Chapter 2"]
    return edition.table_of_contents

def probe_01_accepts_mixed():
    """O01: Edition.table_of_contents must accept mixed list[str | dict]"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = ["Chapter 1", {"level": 1, "title": "Section A"}]
    return edition.table_of_contents

def probe_02_addbook_empty_form():
    """O02 [A vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P]: In addbook.py, when table_of_contents field is empty from form, set_toc_text(None) must be called"""
    # Simulate the form data handling in SaveBookHelper
    from openlibrary.plugins.upstream.addbook import SaveBookHelper
    # We can't instantiate SaveBookHelper without web.ctx, so we test the behavior by checking what set_toc_text receives
    # Instead, test the Edition.set_toc_text behavior with None vs empty string
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.set_toc_text(None)
    return edition.table_of_contents

def probe_03_from_markdown_empty_line():
    """O03: TableOfContents.from_markdown must ignore empty lines after strip(" |")"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
        toc = TableOfContents.from_markdown("\n\n | \n")
        return len(toc.entries)
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_03_from_markdown_level_count():
    """O03: TableOfContents.from_markdown must calculate level by counting * at beginning"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
        toc = TableOfContents.from_markdown("** | Chapter 1 | 5")
        return toc.entries[0].level if toc.entries else None
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_03_from_markdown_pipe_split():
    """O03: TableOfContents.from_markdown must split on | into at most three tokens and map empty to None"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
        toc = TableOfContents.from_markdown("* | Title | ")
        entry = toc.entries[0]
        return {"label": entry.label, "title": entry.title, "pagenum": entry.pagenum}
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_04_tocentry_to_markdown_examples():
    """O04: TocEntry.to_markdown must render exact spacing and piping for examples"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TocEntry
        e1 = TocEntry(level=0, title="Chapter 1", pagenum="1")
        e2 = TocEntry(level=2, title="Chapter 1", pagenum="1")
        e3 = TocEntry(level=0, title="Just title")
        return [e1.to_markdown(), e2.to_markdown(), e3.to_markdown()]
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_05_tocentry_to_dict_none_exclusion():
    """O05: TocEntry.to_dict must exclude keys whose values are None"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TocEntry
        entry = TocEntry(level=0, title="Test", label=None, pagenum="123")
        d = entry.to_dict()
        return {"keys": list(d.keys()), "label_in_dict": "label" in d}
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_05_tocentry_to_dict_empty_string_preservation():
    """O05: TocEntry.to_dict must preserve keys whose values are empty strings"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TocEntry
        entry = TocEntry(level=0, title="", label="test")
        d = entry.to_dict()
        return {"title_in_dict": "title" in d, "title_value": d.get("title")}
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_06_from_db_mixed_format():
    """O06: TableOfContents.from_db must accept mixed list[str | dict] and convert str to level=0 entries"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents
        toc = TableOfContents.from_db(["Chapter 1", {"level": 1, "title": "Section A"}])
        return [{"level": e.level, "title": e.title} for e in toc.entries]
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_06_from_db_empty_entry_filtering():
    """O06: TableOfContents.from_db must filter empty entries based on TocEntry.is_empty()"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
        # Create an entry that should be filtered (all optional fields None)
        empty_entry = TocEntry(level=0)
        toc = TableOfContents.from_db([{"level": 0}, "non-empty", {"level": 0, "title": None}])
        return len(toc.entries)
    except (ImportError, AttributeError):
        return "not_implemented"

def probe_07_get_table_of_contents_none():
    """O07: Edition.get_table_of_contents() should return None when no TOC exists"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = None
    result = edition.get_table_of_contents()
    return result is None

def probe_07_get_toc_text_none():
    """O07: Edition.get_toc_text() should return "" when no TOC exists"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.table_of_contents = None
    return edition.get_toc_text()

def probe_07_set_toc_text_none_persistence():
    """O07: Edition.set_toc_text(None) should persist None"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.set_toc_text(None)
    return edition.table_of_contents

def probe_07_set_toc_text_empty_string_persistence():
    """O07: Edition.set_toc_text("") should persist None (not empty list)"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.set_toc_text("")
    return edition.table_of_contents

def probe_preserve_edition_get_links():
    """PRESERVE: Edition.get_links() should continue to work as before (unchanged method)"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    try:
        return hasattr(edition, 'get_links') and callable(getattr(edition, 'get_links'))
    except Exception:
        return False

def probe_preserve_edition_set_weight():
    """PRESERVE: Edition.set_weight() should continue to work as before (unchanged method)"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    try:
        edition.set_weight("1.5 kg")
        return True
    except Exception:
        return False

def probe_preserve_edition_title_access():
    """PRESERVE: Edition.title should remain accessible as before"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    edition.title = "Test Book"
    return edition.title

def probe_preserve_tocentry_is_empty():
    """PRESERVE: TocEntry.is_empty() should behave as defined in unchanged code"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    # From unchanged code: is_empty returns True when all non-level fields are None
    entry = TocEntry(level=0)
    return entry.is_empty()

def probe_preserve_edition_authors_access():
    """PRESERVE: Edition.authors should remain accessible as before"""
    from openlibrary.plugins.upstream.models import Edition
    edition = Edition()
    try:
        return hasattr(edition, 'authors')
    except Exception:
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
