"""Behaviour probes for the toctree special document names change."""

from unittest.mock import MagicMock

from sphinx import addnodes
from sphinx.directives.other import TocTree
from sphinx.util import docname_join
import sphinx.directives.other as other_module


def _make_toctree(docname='index', glob=False):
    """Create a fresh toctree node for testing."""
    node = addnodes.toctree()
    node['parent'] = docname
    node['entries'] = []
    node['includefiles'] = []
    node['maxdepth'] = -1
    node['caption'] = None
    node['glob'] = glob
    node['hidden'] = False
    node['includehidden'] = False
    node['numbered'] = 0
    node['titlesonly'] = False
    return node


def _make_directive(content, found_docs, docname='index',
                    source_suffix=None, exclude_patterns=None,
                    options=None):
    """Create a mock TocTree directive with the real parse_content method bound."""
    if source_suffix is None:
        source_suffix = {'.rst': 'restructuredtext'}
    if exclude_patterns is None:
        exclude_patterns = []
    if options is None:
        options = {}

    directive = MagicMock()
    directive.config = MagicMock()
    directive.config.source_suffix = source_suffix
    directive.config.exclude_patterns = exclude_patterns
    directive.env = MagicMock()
    directive.env.found_docs = set(found_docs)
    directive.env.docname = docname
    directive.env.doc2path = lambda dn, base=False: dn + '.rst'
    directive.env.note_reread = MagicMock()
    directive.content = content
    directive.options = options

    directive.parse_content = TocTree.parse_content.__get__(directive, TocTree)
    return directive


def _run(content, found_docs, docname='index',
         source_suffix=None, exclude_patterns=None,
         options=None):
    """Run parse_content and return structured observations."""
    glob = options is not None and 'glob' in options
    directive = _make_directive(content, found_docs, docname,
                               source_suffix, exclude_patterns, options)
    toctree = _make_toctree(docname, glob=glob)

    captured = []
    orig = other_module.logger.warning

    def mock_warning(*args, **kwargs):
        captured.append({
            'msg': str(args[0]) if args else '',
            'docname_arg': str(args[1]) if len(args) > 1 else None,
            'subtype': kwargs.get('subtype', ''),
        })

    other_module.logger.warning = mock_warning
    try:
        directive.parse_content(toctree)
    finally:
        other_module.logger.warning = orig

    return {
        'entries': list(toctree['entries']),
        'includefiles': list(toctree['includefiles']),
        'warnings': captured,
        'note_reread_called': directive.env.note_reread.called,
    }


def probe_01_special_no_nonexisting_warning():
    """O01: No 'nonexisting document' warning for genindex, modindex, search."""
    result = _run(
        content=['genindex', 'modindex', 'search'],
        found_docs={'index'},
        docname='index',
    )
    nonexisting = [w for w in result['warnings'] if w['subtype'] == 'not_readable']
    return {
        'nonexisting_warning_count': len(nonexisting),
        'entry_docnames': [e[1] for e in result['entries']],
        'entry_count': len(result['entries']),
    }


def probe_02_special_entries_added():
    """O02: Entries for genindex, modindex, search appear in toctree entries with titles."""
    result = _run(
        content=['genindex', 'modindex', 'search'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'entry_docnames': [e[1] for e in result['entries']],
    }


def probe_03_special_not_in_includefiles():
    """O03: genindex, modindex, search are NOT added to includefiles."""
    result = _run(
        content=['genindex', 'modindex', 'search'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'includefiles': result['includefiles'],
        'genindex_in_includefiles': 'genindex' in result['includefiles'],
        'modindex_in_includefiles': 'modindex' in result['includefiles'],
        'search_in_includefiles': 'search' in result['includefiles'],
    }


def probe_04_other_nonexisting_warning():
    """O04: Warning emitted for non-existing docname that is not a special name."""
    result = _run(
        content=['nonexistent_page'],
        found_docs={'index'},
        docname='index',
    )
    nonexisting = [w for w in result['warnings'] if w['subtype'] == 'not_readable']
    return {
        'nonexisting_warning_count': len(nonexisting),
        'warning_docname': nonexisting[0]['docname_arg'] if nonexisting else None,
        'entry_count': len(result['entries']),
        'includefile_count': len(result['includefiles']),
        'note_reread_called': result['note_reread_called'],
    }


def probe_05_excluded_warning():
    """O05: 'excluded document' warning for excluded doc that is not a special name."""
    result = _run(
        content=['excluded_page'],
        found_docs={'index'},
        docname='index',
        exclude_patterns=['excluded_page*'],
    )
    excluded = [w for w in result['warnings'] if w['subtype'] == 'excluded']
    return {
        'excluded_warning_count': len(excluded),
        'warning_docname': excluded[0]['docname_arg'] if excluded else None,
    }


def probe_06a_url_reference():
    """PRESERVE: URL references in toctree still work unchanged."""
    result = _run(
        content=['https://www.example.com/docs'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_06b_self_reference():
    """PRESERVE: 'self' reference in toctree still works unchanged."""
    result = _run(
        content=['self'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_06c_glob_pattern():
    """PRESERVE: Glob patterns in toctree still work unchanged."""
    result = _run(
        content=['chap*'],
        found_docs={'index', 'chapter1', 'chapter2'},
        docname='index',
        options={'glob': None},
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_06d_explicit_title_regular():
    """PRESERVE: Explicit titles for regular documents still work unchanged."""
    result = _run(
        content=['My Chapter <chapter1>'],
        found_docs={'index', 'chapter1'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_06e_regular_document():
    """PRESERVE: Regular document references in toctree still work unchanged."""
    result = _run(
        content=['chapter1'],
        found_docs={'index', 'chapter1'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_07a_root_level_special():
    """O07: Special name 'genindex' recognized after absolutization from root-level doc."""
    result = _run(
        content=['genindex'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
        'note_reread_called': result['note_reread_called'],
    }


def probe_07b_subdir_relative_special():
    """O07: Special name recognized via ../genindex from subdirectory (absolutizes to 'genindex')."""
    result = _run(
        content=['../genindex'],
        found_docs={'subdir/doc'},
        docname='subdir/doc',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_08_special_with_explicit_title():
    """O02: Special names with explicit titles are added to entries with that title."""
    result = _run(
        content=['General Index <genindex>', 'Module Index <modindex>'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_09_special_with_suffix():
    """Edge case: 'genindex.rst' entry recognized after suffix stripping to 'genindex'."""
    result = _run(
        content=['genindex.rst'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_10_mixed_entries():
    """O02+O03+O04: Mix of special names, regular docs, and non-existing docs."""
    result = _run(
        content=['genindex', 'chapter1', 'nonexistent', 'search'],
        found_docs={'index', 'chapter1'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_subtypes': [w['subtype'] for w in result['warnings']],
    }


def probe_11_reversed_with_special():
    """PRESERVE: Reversed option works correctly with special names present."""
    result = _run(
        content=['genindex', 'chapter1'],
        found_docs={'index', 'chapter1'},
        docname='index',
        options={'reversed': None},
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
    }


def probe_12_special_not_excluded():
    """O05: Special name should not trigger 'excluded document' warning even if pattern matches."""
    result = _run(
        content=['genindex'],
        found_docs={'index'},
        docname='index',
        exclude_patterns=['genindex*'],
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
        'warning_subtypes': [w['subtype'] for w in result['warnings']],
    }


def probe_13_duplicated_entry():
    """PRESERVE: Duplicated entry warning still works for regular documents."""
    result = _run(
        content=['chapter1', 'chapter1'],
        found_docs={'index', 'chapter1'},
        docname='index',
    )
    dup_warnings = [w for w in result['warnings'] if 'duplicated' in w['msg']]
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'duplicated_warning_count': len(dup_warnings),
    }


def probe_14_subdir_direct_not_special():
    """O07: Direct 'genindex' from subdirectory absolutizes to 'subdir/genindex', not special."""
    result = _run(
        content=['genindex'],
        found_docs={'subdir/doc'},
        docname='subdir/doc',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
        'warning_subtypes': [w['subtype'] for w in result['warnings']],
    }


def probe_15_special_name_in_found_docs():
    """Edge case: If 'genindex' exists as a real source document, treat as regular doc."""
    result = _run(
        content=['genindex'],
        found_docs={'index', 'genindex'},
        docname='index',
    )
    return {
        'entries': result['entries'],
        'includefiles': result['includefiles'],
        'genindex_in_includefiles': 'genindex' in result['includefiles'],
        'warning_count': len(result['warnings']),
    }


def probe_16_note_reread_not_called_for_special():
    """O01: note_reread should NOT be called for special document names."""
    result = _run(
        content=['genindex', 'modindex', 'search'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'note_reread_called': result['note_reread_called'],
        'warning_count': len(result['warnings']),
    }


def probe_17_note_reread_called_for_nonexisting():
    """O04: note_reread IS called for genuinely non-existing documents."""
    result = _run(
        content=['missing_doc'],
        found_docs={'index'},
        docname='index',
    )
    return {
        'note_reread_called': result['note_reread_called'],
        'warning_count': len(result['warnings']),
    }


def probe_18_all_three_special_with_regular():
    """O02+O03: All three special names alongside a regular doc; only regular in includefiles."""
    result = _run(
        content=['genindex', 'modindex', 'search', 'chapter1'],
        found_docs={'index', 'chapter1'},
        docname='index',
    )
    return {
        'entry_docnames': [e[1] for e in result['entries']],
        'includefiles': result['includefiles'],
        'warning_count': len(result['warnings']),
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
