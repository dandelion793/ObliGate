"""
PROBES for WikidataEntity.get_statement_values change request.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_has_method():
    """O01: Check that WikidataEntity class has get_statement_values method."""
    from openlibrary.core.wikidata import WikidataEntity
    return hasattr(WikidataEntity, 'get_statement_values')

def probe_02_method_callable():
    """O01: Check that get_statement_values is callable on a WikidataEntity instance."""
    from openlibrary.core.wikidata import WikidataEntity
    # Create minimal valid instance (bypassing __init__ validation for probe)
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return callable(getattr(entity, 'get_statement_values', None))

def probe_03_empty_statements_no_property():
    """O03: get_statement_values returns empty list when property is absent in empty statements."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_04_missing_property_key():
    """O03: get_statement_values returns empty list when property ID not present in statements dict."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements={'P18': []},
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_05_property_with_empty_list():
    """O03: get_statement_values returns empty list when property exists but value list is empty."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements={'P17': []},
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_06_single_valid_value():
    """O02: get_statement_values extracts string content from single valid statement with value.content."""
    from openlibrary.core.wikidata import WikidataEntity
    # Simulate a statement object with nested value.content
    statements = {
        'P17': [
            {'value': {'content': 'United States of America'}}
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_07_multiple_valid_values():
    """O02: get_statement_values preserves order and extracts multiple string contents."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'Canada'}},
            {'value': {'content': 'Mexico'}},
            {'value': {'content': 'United States of America'}}
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_08_skip_missing_value_key():
    """O02: get_statement_values skips statement objects missing 'value' key."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'Canada'}},
            {'no_value_here': True},
            {'value': {'content': 'Mexico'}}
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_09_skip_missing_content_key():
    """O02: get_statement_values skips statement objects with value but no 'content' key."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'Canada'}},
            {'value': {'no_content': 'ignored'}},
            {'value': {'content': 'Mexico'}}
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_10_skip_non_string_content():
    """O02: get_statement_values skips statement objects where content is not a string or is empty."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'Canada'}},
            {'value': {'content': ''}},
            {'value': {'content': None}},
            {'value': {'content': 123}},
            {'value': {'content': ['list']}},
            {'value': {'content': 'Mexico'}}
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_11_preserve_existing_get_description():
    """PRESERVE: get_description method still works as before with language fallback."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={'en': 'English desc', 'fr': 'Description française'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity.get_description('fr')

def probe_12_preserve_existing_get_wikipedia_link():
    """PRESERVE: get_wikipedia_link method still works as before with fallback logic."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements={},
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}, 'frwiki': {'url': 'https://fr.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    return entity.get_wikipedia_link('fr')

def probe_13_preserve_from_dict_roundtrip():
    """PRESERVE: from_dict creates instance with same fields as before."""
    from openlibrary.core.wikidata import WikidataEntity
    data = {
        'id': 'Q1',
        'type': 'item',
        'labels': {},
        'descriptions': {},
        'aliases': {},
        'statements': {},
        'sitelinks': {},
    }
    entity = WikidataEntity.from_dict(data, updated=None)
    return {
        'id': entity.id,
        'type': entity.type,
        'statements': entity.statements,
    }

def probe_14_preserve_to_wikidata_api_json_format():
    """PRESERVE: to_wikidata_api_json_format produces expected JSON structure."""
    from openlibrary.core.wikidata import WikidataEntity
    import json
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={},
        aliases={},
        statements={'P17': []},
        sitelinks={},
        _updated=None,
    )
    result = entity.to_wikidata_api_json_format()
    parsed = json.loads(result)
    return {
        'id': parsed.get('id'),
        'type': parsed.get('type'),
        'statements': parsed.get('statements', {}),
    }

def probe_15_property_with_malformed_nested_value():
    """O02: get_statement_values skips deeply malformed value structures (e.g., value is not dict)."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'Canada'}},
            {'value': 'not a dict'},
            {'value': {'content': 'Mexico'}},
            {'value': None},
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_16_property_with_none_statements_dict():
    """O04: Observe behavior when statements is None (edge case not required but reveals robustness)."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=None,
        sitelinks={},
        _updated=None,
    )
    try:
        return entity.get_statement_values('P17')
    except Exception as e:
        return type(e).__name__

def probe_17_property_with_non_dict_statements():
    """O04: Observe behavior when statements is not a dict (e.g., list or str)."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=['not', 'a', 'dict'],
        sitelinks={},
        _updated=None,
    )
    try:
        return entity.get_statement_values('P17')
    except Exception as e:
        return type(e).__name__

def probe_18_empty_string_content_skipped():
    """O02: Confirm empty string content ('') is skipped."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': ''}},
            {'value': {'content': 'Valid'}},
            {'value': {'content': '   '}},  # whitespace-only
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_19_whitespace_content_preserved_if_nonempty():
    """O02: Confirm non-empty whitespace content is preserved as-is (not stripped)."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': '  Canada  '}},
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')

def probe_20_unicode_content_handled():
    """O02: Confirm unicode string content is returned unchanged."""
    from openlibrary.core.wikidata import WikidataEntity
    statements = {
        'P17': [
            {'value': {'content': 'España'}},
            {'value': {'content': '日本'}},
        ]
    }
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={},
        descriptions={},
        aliases={},
        statements=statements,
        sitelinks={},
        _updated=None,
    )
    return entity.get_statement_values('P17')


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
