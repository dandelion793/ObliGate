def probe_01_edition_toc_accepts_none():
    """O01: Edition.table_of_contents must accept None"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.table_of_contents = None
    return e.table_of_contents

def probe_02_edition_toc_accepts_list_dict():
    """O01: Edition.table_of_contents must accept list[dict]"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.table_of_contents = [{"level": 0, "title": "Intro"}]
    return e.table_of_contents

def probe_03_edition_toc_accepts_list_str():
    """O01: Edition.table_of_contents must accept list[str]"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.table_of_contents = ["Chapter 1", "Chapter 2"]
    return e.table_of_contents

def probe_04_edition_toc_accepts_mixed():
    """O01: Edition.table_of_contents must accept mixed list[str|dict]"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.table_of_contents = ["Preface", {"level": 1, "title": "Chapter 1"}]
    return e.table_of_contents

def probe_05_edition_toc_canonical_persistence():
    """O01: canonical persistence representation must be list of dicts"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.table_of_contents = ["Chapter 1"]
    # Observe what gets persisted (should be normalized to list of dicts)
    return type(e.table_of_contents).__name__, len(e.table_of_contents), isinstance(e.table_of_contents[0], dict) if e.table_of_contents else None

def probe_06_addbook_set_toc_text_none_on_empty():
    """O02: In addbook.py, when table_of_contents field is empty, set_toc_text(None) must be called"""
    # Since we can't run the full web handler, we probe the behavior by checking if the method exists and signature
    from openlibrary.plugins.upstream.addbook import addbook
    # We'll simulate the condition by checking if Edition.set_toc_text accepts None
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    try:
        e.set_toc_text(None)
        return "set_toc_text_accepts_none"
    except Exception as exc:
        return f"set_toc_text_rejects_none_{type(exc).__name__}"

def probe_07_tableofcontents_from_markdown_empty_string():
    """O03: TableOfContents.from_markdown must ignore empty lines after strip(" |")"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_markdown("")
    return len(toc.entries)

def probe_08_tableofcontents_from_markdown_whitespace_only():
    """O03: TableOfContents.from_markdown must ignore lines that become empty after strip(" |")"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_markdown(" | \n  \n|  ")
    return len(toc.entries)

def probe_09_tableofcontents_from_markdown_level_counting():
    """O03: TableOfContents.from_markdown must calculate level by counting * at beginning"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_markdown("** | Chapter 1 | 5")
    return toc.entries[0].level if toc.entries else None

def probe_10_tableofcontents_from_markdown_pipe_splitting():
    """O03: TableOfContents.from_markdown must split on | into up to 3 tokens, strip each, map empty to None"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_markdown("* | Label | Title | 123")
    entry = toc.entries[0] if toc.entries else None
    return {
        "label": entry.label if entry else None,
        "title": entry.title if entry else None,
        "pagenum": entry.pagenum if entry else None
    }

def probe_11_tocentry_to_markdown_level0_chapter1_pagenum1():
    """O04: TocEntry.to_markdown() for level=0, title='Chapter 1', pagenum='1' ⇒ ' | Chapter 1 | 1'"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title="Chapter 1", pagenum="1")
    return entry.to_markdown()

def probe_12_tocentry_to_markdown_level2_chapter1_pagenum1():
    """O04: TocEntry.to_markdown() for level=2, title='Chapter 1', pagenum='1' ⇒ '** | Chapter 1 | 1'"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=2, title="Chapter 1", pagenum="1")
    return entry.to_markdown()

def probe_13_tocentry_to_markdown_level0_just_title():
    """O04: TocEntry.to_markdown() for level=0, title='Just title' ⇒ ' | Just title | '"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title="Just title")
    return entry.to_markdown()

def probe_14_tocentry_to_dict_excludes_none():
    """O05: TocEntry.to_dict() must exclude keys whose values are None"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title="Test", label=None, pagenum=None)
    return entry.to_dict()

def probe_15_tocentry_to_dict_preserves_empty_string():
    """O05: TocEntry.to_dict() must preserve keys whose values are empty strings"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title="", label="A", pagenum=None)
    return entry.to_dict()

def probe_16_tableofcontents_from_db_list_str():
    """O06: TableOfContents.from_db must convert str to entries with level=0 and title=<string>"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_db(["Chapter 1", "Chapter 2"])
    return [{"level": e.level, "title": e.title} for e in toc.entries]

def probe_17_tableofcontents_from_db_mixed():
    """O06: TableOfContents.from_db must accept mixed list[str|dict] and filter empty entries"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_db([
        "Chapter 1",
        {"level": 1, "title": "Section A"},
        {"level": 0, "title": None}  # should be filtered as empty
    ])
    return len(toc.entries)

def probe_18_edition_get_table_of_contents_none():
    """O07: Edition.get_table_of_contents() should return None when no TOC exists"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    return e.get_table_of_contents()

def probe_19_edition_get_toc_text_empty_when_none():
    """O07: Edition.get_toc_text() should return '' when no TOC exists"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    return e.get_toc_text()

def probe_20_edition_set_toc_text_none_persists_none():
    """O07: Edition.set_toc_text(None) should persist None"""
    from openlibrary.plugins.upstream.models import Edition
    e = Edition()
    e.set_toc_text(None)
    return e.table_of_contents

def probe_21_preserve_edition_get_toc_text_with_content():
    """PRESERVE: Edition.get_toc_text() returns Markdown from to_markdown() when present"""
    from openlibrary.plugins.upstream.models import Edition
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    e = Edition()
    toc_obj = TableOfContents([TocEntry(level=0, title="Intro")])
    e.table_of_contents = toc_obj.to_db()
    return e.get_toc_text()

def probe_22_preserve_tocentry_is_empty_semantics():
    """PRESERVE: TocEntry.is_empty() behavior (all non-level fields None)"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title=None, label=None, pagenum=None, authors=None, subtitle=None, description=None)
    return entry.is_empty()

def probe_23_preserve_tocentry_from_dict_roundtrip():
    """PRESERVE: TocEntry.from_dict preserves input structure for roundtrips"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    d = {"level": 1, "title": "Test", "label": "lbl"}
    entry = TocEntry.from_dict(d)
    return entry.to_dict()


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
