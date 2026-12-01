"""
Behaviour probes for the glossary duplicate-term-different-case change request.
Each probe observes; it never asserts.
"""

import logging as _logging


def _make_std_domain():
    """Helper: create a StandardDomain with a minimal mock BuildEnvironment."""
    from unittest.mock import MagicMock
    from sphinx.domains.std import StandardDomain

    env = MagicMock()
    env.domaindata = {}
    env.docname = 'testdoc'
    std = StandardDomain(env)
    env.get_domain.return_value = std
    return env, std


def _capture_warnings(func, *args, **kwargs):
    """Run *func* and collect any Sphinx/std-domain warnings emitted."""
    from sphinx.domains.std import logger as std_logger

    records = []
    handler = _logging.Handler()
    handler.emit = lambda rec: records.append(rec)
    underlying = std_logger.logger if hasattr(std_logger, 'logger') else std_logger
    underlying.addHandler(handler)
    prev = underlying.level
    underlying.setLevel(_logging.WARNING)
    try:
        result = func(*args, **kwargs)
    finally:
        underlying.removeHandler(handler)
        underlying.setLevel(prev)
    msgs = [r.getMessage() for r in records]
    return result, msgs


# ---------------------------------------------------------------------------
# O01 / O02 probes – case-preservation in make_glossary_term / note_object
# ---------------------------------------------------------------------------

def probe_01_make_glossary_term_key_case():
    """O02: make_glossary_term registers the term key – observe whether it
    preserves original case or lowercases it."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    textnodes = [nodes.Text('MySQL')]
    make_glossary_term(env, textnodes, None, 'test.rst', 1, node_id='term-mysql-1')

    objects = std.data['objects']
    term_keys = sorted([k for k in objects if k[0] == 'term'])
    return {'term_keys': term_keys}


def probe_02_two_terms_different_case():
    """O01: Registering 'MySQL' and 'mysql' as separate glossary terms –
    observe whether both keys exist independently in the objects dict."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                       node_id='term-mysql-upper')
    make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 2,
                       node_id='term-mysql-lower')

    objects = std.data['objects']
    term_keys = sorted([k for k in objects if k[0] == 'term'])
    return {'term_keys': term_keys, 'count': len(term_keys)}


def probe_03_note_object_preserves_case():
    """O02: note_object stores whatever name string is passed – observe
    that ('term','MySQL') and ('term','mysql') are distinct keys."""
    env, std = _make_std_domain()
    std.note_object('term', 'MySQL', 'id-upper', location=None)
    std.note_object('term', 'mysql', 'id-lower', location=None)

    objects = std.data['objects']
    has_upper = ('term', 'MySQL') in objects
    has_lower = ('term', 'mysql') in objects
    return {'has_MySQL': has_upper, 'has_mysql': has_lower}


# ---------------------------------------------------------------------------
# O03 probes – same-case duplicate should still warn
# ---------------------------------------------------------------------------

def probe_04_same_case_duplicate_warning():
    """O03: Registering the same term (same case) twice via note_object
    should emit a duplicate warning."""
    env, std = _make_std_domain()

    def do():
        std.note_object('term', 'mysql', 'id-1', location=None)
        std.note_object('term', 'mysql', 'id-2', location=None)

    _, warnings = _capture_warnings(do)
    dup_warnings = [w for w in warnings if 'duplicate' in w.lower()]
    return {'duplicate_warning_count': len(dup_warnings),
            'has_duplicate_warning': len(dup_warnings) > 0}


def probe_05_same_case_duplicate_via_make_glossary():
    """O03: Registering the same term (same case) twice via
    make_glossary_term should emit a duplicate warning."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()

    def do():
        make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 1,
                           node_id='id-1')
        make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 2,
                           node_id='id-2')

    _, warnings = _capture_warnings(do)
    dup_warnings = [w for w in warnings if 'duplicate' in w.lower()]
    return {'duplicate_warning_count': len(dup_warnings),
            'has_duplicate_warning': len(dup_warnings) > 0}


def probe_06_same_case_duplicate_overwrite():
    """O03: After registering the same term twice, observe which node_id
    is stored (the second registration should overwrite)."""
    env, std = _make_std_domain()
    std.note_object('term', 'mysql', 'id-first', location=None)
    std.note_object('term', 'mysql', 'id-second', location=None)

    stored = std.data['objects'].get(('term', 'mysql'))
    return {'stored_value': stored}


# ---------------------------------------------------------------------------
# O01 probes – different-case terms should NOT warn
# ---------------------------------------------------------------------------

def probe_07_different_case_no_warning():
    """O01: Registering 'MySQL' then 'mysql' via make_glossary_term –
    observe whether a duplicate warning is emitted (it should not be)."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()

    def do():
        make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                           node_id='id-upper')
        make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 2,
                           node_id='id-lower')

    _, warnings = _capture_warnings(do)
    dup_warnings = [w for w in warnings if 'duplicate' in w.lower()]
    return {'duplicate_warning_count': len(dup_warnings),
            'has_duplicate_warning': len(dup_warnings) > 0}


def probe_08_different_case_no_warning_note_object():
    """O01: Registering 'MySQL' then 'mysql' via note_object directly –
    observe whether a duplicate warning is emitted (it should not be)."""
    env, std = _make_std_domain()

    def do():
        std.note_object('term', 'MySQL', 'id-upper', location=None)
        std.note_object('term', 'mysql', 'id-lower', location=None)

    _, warnings = _capture_warnings(do)
    dup_warnings = [w for w in warnings if 'duplicate' in w.lower()]
    return {'duplicate_warning_count': len(dup_warnings),
            'has_duplicate_warning': len(dup_warnings) > 0}


# ---------------------------------------------------------------------------
# O04 probes – case-insensitive cross-reference resolution
# ---------------------------------------------------------------------------

def probe_09_term_xref_case_insensitive_lookup():
    """O04: After registering 'MySQL', observe whether a case-insensitive
    lookup for 'mysql' can find it in the objects dict."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                       node_id='id-mysql')

    objects = std.data['objects']
    # Direct lookup (exact key)
    exact = ('term', 'MySQL') in objects
    # Case-insensitive scan
    ci_match = None
    for (otype, oname), val in objects.items():
        if otype == 'term' and oname.lower() == 'mysql':
            ci_match = val
            break
    return {'exact_key_found': exact,
            'ci_scan_found': ci_match is not None,
            'ci_scan_value': ci_match}


def probe_10_term_xref_lowercase_target_lookup():
    """O04: After registering 'MySQL', observe whether looking up
    ('term', 'mysql') directly finds it (current buggy behaviour where
    key is lowercased) or not (fixed behaviour where key preserves case)."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                       node_id='id-mysql')

    objects = std.data['objects']
    direct_lower = ('term', 'mysql') in objects
    return {'lowercase_key_exists': direct_lower}


def probe_11_term_xref_ambiguous_case():
    """O04: When both 'MySQL' and 'mysql' are registered, observe how
    a case-insensitive scan resolves 'mysql' – which entry is found first."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                       node_id='id-upper')
    make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 2,
                       node_id='id-lower')

    objects = std.data['objects']
    # Case-insensitive scan for 'mysql'
    ci_matches = []
    for (otype, oname), val in objects.items():
        if otype == 'term' and oname.lower() == 'mysql':
            ci_matches.append((oname, val))
    return {'ci_matches': sorted(ci_matches), 'match_count': len(ci_matches)}


# ---------------------------------------------------------------------------
# PRESERVE probes – existing glossary functionality
# ---------------------------------------------------------------------------

def probe_12_make_glossary_term_return_type():
    """PRESERVE: make_glossary_term returns a nodes.term node."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    term = make_glossary_term(env, [nodes.Text('example')], None,
                              'test.rst', 10, node_id='term-example')
    return {'tagname': term.tagname, 'astext': term.astext()}


def probe_13_make_glossary_term_node_id():
    """PRESERVE: make_glossary_term assigns the given node_id to the
    term node's ids list."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    term = make_glossary_term(env, [nodes.Text('example')], None,
                              'test.rst', 10, node_id='my-custom-id')
    return {'ids': list(term.get('ids', []))}


def probe_14_make_glossary_term_index_entry():
    """PRESERVE: make_glossary_term appends an index node with the
    original-case termtext (not lowercased) as the index entry text."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    term = make_glossary_term(env, [nodes.Text('MySQL')], 'database',
                              'test.rst', 1, node_id='id-mysql')
    # The last child should be the index node
    idx_children = [c for c in term.children if hasattr(c, 'get') and 'entries' in c]
    entries = []
    for idx in idx_children:
        for e in idx.get('entries', []):
            entries.append({'type': e[0], 'target': e[1], 'node_id': e[2],
                            'subtype': e[3], 'index_key': e[4]})
    return {'index_entries': entries}


def probe_15_multi_word_term():
    """PRESERVE: Multi-word glossary terms are registered correctly."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    term = make_glossary_term(env, [nodes.Text('relational database')], None,
                              'test.rst', 1, node_id='term-rel-db')
    objects = std.data['objects']
    term_keys = sorted([k for k in objects if k[0] == 'term'])
    return {'term_keys': term_keys, 'astext': term.astext()}


def probe_16_split_term_classifiers():
    """PRESERVE: split_term_classifiers correctly splits term text from
    classifiers."""
    from sphinx.domains.std import split_term_classifiers

    result1 = split_term_classifiers('myterm : classifier1 : classifier2')
    result2 = split_term_classifiers('plain term no classifiers')
    result3 = split_term_classifiers('term with :class')
    return {'with_classifiers': result1,
            'without_classifiers': result2,
            'colon_no_space': result3}


def probe_17_term_with_unicode():
    """PRESERVE: Unicode glossary terms are handled correctly."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    term = make_glossary_term(env, [nodes.Text('Données')], None,
                              'test.rst', 1, node_id='term-donnees')
    objects = std.data['objects']
    term_keys = sorted([k for k in objects if k[0] == 'term'])
    return {'term_keys': term_keys, 'astext': term.astext()}


def probe_18_three_case_variants():
    """O01: Registering three case variants of the same word – observe
    that all three exist as distinct entries."""
    from docutils import nodes
    from sphinx.domains.std import make_glossary_term

    env, std = _make_std_domain()
    make_glossary_term(env, [nodes.Text('MySQL')], None, 'test.rst', 1,
                       node_id='id-1')
    make_glossary_term(env, [nodes.Text('mysql')], None, 'test.rst', 2,
                       node_id='id-2')
    make_glossary_term(env, [nodes.Text('MYSQL')], None, 'test.rst', 3,
                       node_id='id-3')

    objects = std.data['objects']
    term_keys = sorted([k for k in objects if k[0] == 'term'])
    return {'term_keys': term_keys, 'count': len(term_keys)}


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
