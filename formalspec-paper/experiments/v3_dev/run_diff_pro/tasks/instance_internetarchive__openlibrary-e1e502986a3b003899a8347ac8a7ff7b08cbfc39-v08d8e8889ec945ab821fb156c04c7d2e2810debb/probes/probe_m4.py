def probe_01_min_level_empty():
    """O01: TableOfContents.min_level returns 0 for empty entries list."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents(entries=[])
    return toc.min_level

def probe_02_min_level_single():
    """O01: TableOfContents.min_level returns correct min for single entry."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents(entries=[TocEntry(level=3, title="Chapter 1")])
    return toc.min_level

def probe_03_min_level_multiple():
    """O01: TableOfContents.min_level returns smallest level among multiple entries."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents(entries=[
        TocEntry(level=2, title="Section A"),
        TocEntry(level=1, title="Chapter 1"),
        TocEntry(level=4, title="Subsection")
    ])
    return toc.min_level

def probe_04_is_complex_false():
    """O01: TableOfContents.is_complex returns False when no extra fields present."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents(entries=[
        TocEntry(level=1, title="Chapter 1"),
        TocEntry(level=2, title="Section A")
    ])
    return toc.is_complex()

def probe_05_is_complex_true():
    """O01: TableOfContents.is_complex returns True when any entry has extra fields."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents(entries=[
        TocEntry(level=1, title="Chapter 1", subtitle="Intro"),
        TocEntry(level=2, title="Section A")
    ])
    return toc.is_complex()

def probe_06_extra_fields_empty():
    """O01: TocEntry.extra_fields returns empty dict when no extra fields."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1")
    return entry.extra_fields

def probe_07_extra_fields_subtitle():
    """O01: TocEntry.extra_fields includes subtitle when present."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1", subtitle="Intro")
    return entry.extra_fields

def probe_08_extra_fields_authors():
    """O01: TocEntry.extra_fields includes authors when present."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1", authors=[{"name": "A. Author"}])
    return entry.extra_fields

def probe_09_extra_fields_mixed():
    """O01: TocEntry.extra_fields includes multiple extra fields."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1", subtitle="Intro", description="Desc", authors=[{"name": "A. Author"}])
    return entry.extra_fields

def probe_10_to_markdown_basic():
    """O01: TocEntry.to_markdown produces correct basic format."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=2, label="2.1", title="Introduction", pagenum="5")
    return entry.to_markdown()

def probe_11_to_markdown_no_label():
    """O01: TocEntry.to_markdown handles None label correctly."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1", pagenum="10")
    return entry.to_markdown()

def probe_12_to_markdown_no_pagenum():
    """O01: TocEntry.to_markdown handles None pagenum correctly."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=3, label="3.1.1", title="Subsection")
    return entry.to_markdown()

def probe_13_to_markdown_extra_fields():
    """O01: TocEntry.to_markdown includes JSON of extra fields when present."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    import json
    entry = TocEntry(level=1, title="Chapter 1", subtitle="Intro", authors=[{"name": "A. Author"}])
    md = entry.to_markdown()
    # Check if JSON appears in output (exact format may vary by patch)
    return md

def probe_14_from_markdown_basic():
    """O01: TocEntry.from_markdown parses basic format correctly."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry.from_markdown("* 2.1 | Introduction | 5")
    return (entry.level, entry.label, entry.title, entry.pagenum)

def probe_15_from_markdown_four_segments():
    """O01: TocEntry.from_markdown handles four segments with JSON extra fields."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    # Test with JSON segment - this will fail on unchanged code but work on patches that implement it
    try:
        entry = TocEntry.from_markdown("* 2.1 | Introduction | 5 | {\"subtitle\": \"Intro\", \"authors\": [{\"name\": \"A. Author\"}]}")
        return (entry.level, entry.label, entry.title, entry.pagenum, entry.subtitle, len(entry.authors) if entry.authors else 0)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_to_markdown_indentation():
    """O01: TableOfContents.to_markdown applies correct indentation relative to min_level."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents(entries=[
        TocEntry(level=2, title="Section A"),
        TocEntry(level=1, title="Chapter 1"),
        TocEntry(level=3, title="Subsection")
    ])
    return toc.to_markdown()

def probe_17_from_db_extra_fields():
    """O01: TableOfContents.from_db preserves extra fields from dict input."""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    db_input = [
        {"level": 1, "title": "Chapter 1", "subtitle": "Intro", "authors": [{"name": "A. Author"}]},
        {"level": 2, "title": "Section A"}
    ]
    toc = TableOfContents.from_db(db_input)
    # Return extra_fields from first entry
    return toc.entries[0].extra_fields if toc.entries else {}

def probe_18_preserve_from_markdown_legacy():
    """PRESERVE: TocEntry.from_markdown still handles legacy plain string input."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry.from_markdown("Welcome to the real world!")
    return (entry.level, entry.label, entry.title, entry.pagenum)

def probe_19_preserve_to_dict():
    """PRESERVE: TocEntry.to_dict includes only non-None fields."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Chapter 1", subtitle="Intro")
    return entry.to_dict()

def probe_20_preserve_is_empty():
    """PRESERVE: TocEntry.is_empty works correctly."""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=0, title="Chapter 1")
    return entry.is_empty()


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
