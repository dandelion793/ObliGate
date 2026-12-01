import json
from typing import Dict, Any, List, Optional

def probe_01_min_level_single_entry() -> int:
    """O01: TableOfContents.min_level returns smallest level among all entries"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents([TocEntry(level=3, title="Chapter 1")])
    return toc.min_level

def probe_02_min_level_multiple_levels() -> int:
    """O01: TableOfContents.min_level with mixed levels returns minimum"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents([
        TocEntry(level=2, title="Section"),
        TocEntry(level=4, title="Subsection"),
        TocEntry(level=1, title="Part")
    ])
    return toc.min_level

def probe_03_min_level_empty_entries() -> int:
    """O01: TableOfContents.min_level with empty entries list returns 0 (or min of empty set)"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents([])
    # If min_level is implemented as min() over empty list, it would raise, so observe behavior
    try:
        return toc.min_level
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_04_extra_fields_basic() -> Dict[str, Any]:
    """O01: TocEntry.extra_fields returns non-null optional fields not in required set"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Intro", subtitle="First Chapter", authors=[{"name": "A"}])
    return entry.extra_fields

def probe_05_extra_fields_none_present() -> Dict[str, Any]:
    """O01: TocEntry.extra_fields returns empty dict when no extra fields present"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Intro")
    return entry.extra_fields

def probe_06_extra_fields_mixed_null() -> Dict[str, Any]:
    """O01: TocEntry.extra_fields excludes null optional fields"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Intro", subtitle=None, description="Desc", authors=None)
    return entry.extra_fields

def probe_07_to_markdown_basic() -> str:
    """O01: TocEntry.to_markdown begins with stars * level, space, label if present"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=2, label="2.1", title="Introduction")
    return entry.to_markdown()

def probe_08_to_markdown_no_label() -> str:
    """O01: TocEntry.to_markdown uses single space when no label given"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=3, title="Conclusion")
    return entry.to_markdown()

def probe_09_to_markdown_with_extra() -> str:
    """O01: TocEntry.to_markdown appends JSON of extra_fields as fourth segment when present"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Preface", subtitle="Foreword", authors=[{"name": "B"}])
    md = entry.to_markdown()
    # Extract fourth segment if exists
    parts = md.split(" | ", 3)
    return md if len(parts) == 4 else f"segments: {len(parts)}"

def probe_10_from_markdown_four_segments() -> Dict[str, Any]:
    """O01: TocEntry.from_markdown supports four | separated segments including JSON extra"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    line = "* | Preface | 1 | {\"subtitle\": \"Foreword\", \"authors\": [{\"name\": \"C\"}]}"
    entry = TocEntry.from_markdown(line)
    return {
        "level": entry.level,
        "label": entry.label,
        "title": entry.title,
        "pagenum": entry.pagenum,
        "subtitle": entry.subtitle,
        "authors": entry.authors,
        "extra_fields": entry.extra_fields
    }

def probe_11_from_markdown_unknown_extra_keys() -> Dict[str, Any]:
    """O01: TocEntry.from_markdown preserves unknown keys in extra_fields"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    line = "* | Ch1 | 5 | {\"unknown_field\": \"value\", \"subtitle\": \"Test\"}"
    entry = TocEntry.from_markdown(line)
    return {
        "subtitle": entry.subtitle,
        "extra_fields": entry.extra_fields
    }

def probe_12_from_markdown_no_extra_segment() -> Dict[str, Any]:
    """O01: TocEntry.from_markdown handles three-segment input without extra JSON"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    line = "** | Section | 10"
    entry = TocEntry.from_markdown(line)
    return {
        "level": entry.level,
        "label": entry.label,
        "title": entry.title,
        "pagenum": entry.pagenum,
        "extra_fields": entry.extra_fields
    }

def probe_13_from_db_populates_extra() -> Dict[str, Any]:
    """O01: TableOfContents.from_db populates authors/subtitle/description from dict"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    db_data = [{"level": 1, "title": "Intro", "subtitle": "First Steps", "authors": [{"name": "D"}]}]
    toc = TableOfContents.from_db(db_data)
    entry = toc.entries[0]
    return {
        "subtitle": entry.subtitle,
        "authors": entry.authors,
        "extra_fields": entry.extra_fields
    }

def probe_14_to_markdown_indentation_relative() -> str:
    """O01: TableOfContents.to_markdown serializes with indentation relative to min_level"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
    toc = TableOfContents([
        TocEntry(level=2, title="Section"),
        TocEntry(level=4, title="Subsubsection")
    ])
    md = toc.to_markdown()
    lines = md.split("\n")
    # Observe leading spaces on each line
    return [line[:len(line) - len(line.lstrip())] for line in lines]

def probe_15_to_markdown_extra_json_serialized() -> str:
    """O01: TocEntry.to_markdown containing extra fields serializes them as JSON"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Ch1", description="Important chapter")
    md = entry.to_markdown()
    parts = md.split(" | ", 3)
    if len(parts) == 4:
        try:
            json.loads(parts[3])
            return "valid_json"
        except json.JSONDecodeError:
            return "invalid_json"
    return "no_extra_segment"

def probe_16_is_complex_true() -> bool:
    """PRESERVE: TableOfContents.is_complex() should exist and return True when complex"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
        toc = TableOfContents([TocEntry(level=1, title="Ch1", subtitle="Test")])
        return toc.is_complex()
    except AttributeError:
        return "missing_method"

def probe_17_is_complex_false() -> bool:
    """PRESERVE: TableOfContents.is_complex() should return False when no extra fields"""
    try:
        from openlibrary.plugins.upstream.table_of_contents import TableOfContents, TocEntry
        toc = TableOfContents([TocEntry(level=1, title="Ch1")])
        return toc.is_complex()
    except AttributeError:
        return "missing_method"

def probe_18_from_markdown_legacy_string() -> Dict[str, Any]:
    """PRESERVE: TableOfContents.from_markdown handles legacy string-only input"""
    from openlibrary.plugins.upstream.table_of_contents import TableOfContents
    toc = TableOfContents.from_markdown("Chapter One\n* Section One")
    return {"entry_count": len(toc.entries), "first_level": toc.entries[0].level}

def probe_19_from_dict_handles_nulls() -> Dict[str, Any]:
    """PRESERVE: TocEntry.from_dict handles None values gracefully"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    d = {"level": 1, "title": "Test", "subtitle": None, "authors": None}
    entry = TocEntry.from_dict(d)
    return {
        "subtitle": entry.subtitle,
        "authors": entry.authors,
        "extra_fields": entry.extra_fields
    }

def probe_20_to_dict_excludes_none() -> Dict[str, Any]:
    """PRESERVE: TocEntry.to_dict excludes None values"""
    from openlibrary.plugins.upstream.table_of_contents import TocEntry
    entry = TocEntry(level=1, title="Test", subtitle=None, description="Desc")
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
