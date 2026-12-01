def probe_01_wikipedia_link_en_exists():
    """O01: _get_wikipedia_link returns English Wikipedia URL when 'en' is requested and enwiki exists.
    Uses a mock WikidataEntity with enwiki sitelink. No patch should break this basic case."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    # Try to call the method if it exists, otherwise return None (unchanged behavior)
    try:
        return entity._get_wikipedia_link('en')
    except AttributeError:
        return None

def probe_02_wikipedia_link_fr_fallback_to_en():
    """O01: _get_wikipedia_link returns English URL when 'fr' is requested but only enwiki exists.
    Tests fallback behavior. All correct patches must do this."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        return entity._get_wikipedia_link('fr')
    except AttributeError:
        return None

def probe_03_wikipedia_link_no_wiki_links():
    """O01: _get_wikipedia_link returns None when no sitelinks match language or 'enwiki'.
    Critical edge case for missing data handling."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    try:
        return entity._get_wikipedia_link('de')
    except AttributeError:
        return None

def probe_04_statement_values_missing_property():
    """O02: _get_statement_values returns empty list when property ID not in statements.
    Fundamental correctness test for absent properties."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    try:
        return entity._get_statement_values('P123')
    except AttributeError:
        return None

def probe_05_statement_values_single_valid_string():
    """O02: _get_statement_values extracts string value from single mainsnak with datavalue.
    Tests basic valid structure handling."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={
            'P123': [
                {
                    'mainsnak': {
                        'datavalue': {'value': 'abc123', 'type': 'string'}
                    }
                }
            ]
        },
        sitelinks={},
        _updated=None,
    )
    try:
        return entity._get_statement_values('P123')
    except AttributeError:
        return None

def probe_06_statement_values_multiple_strings():
    """O02: _get_statement_values returns list of all valid string values when multiple claims exist.
    Tests O04 requirement for multiple entries."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={
            'P123': [
                {'mainsnak': {'datavalue': {'value': 'abc123'}}},
                {'mainsnak': {'datavalue': {'value': 'def456'}}},
            ]
        },
        sitelinks={},
        _updated=None,
    )
    try:
        return entity._get_statement_values('P123')
    except AttributeError:
        return None

def probe_07_statement_values_malformed_datavalue():
    """O02: _get_statement_values skips malformed entries (e.g., datavalue without 'value').
    Tests robustness against invalid data."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={
            'P123': [
                {'mainsnak': {'datavalue': {}}},  # no 'value' key
                {'mainsnak': {'datavalue': {'value': 'valid'}}},
                {'mainsnak': {}},  # no datavalue
            ]
        },
        sitelinks={},
        _updated=None,
    )
    try:
        return entity._get_statement_values('P123')
    except AttributeError:
        return None

def probe_08_external_profiles_basic_structure():
    """O03: get_external_profiles returns list of dicts with url/icon_url/label keys.
    Tests basic output shape requirement."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        # Return just the keys of first item if list non-empty, else empty list
        if result and isinstance(result, list):
            if result[0] and isinstance(result[0], dict):
                return sorted(result[0].keys())
        return []
    except AttributeError:
        return None

def probe_09_external_profiles_wikidata_always_included():
    """O03: get_external_profiles always includes Wikidata entry regardless of other data.
    Tests invariant requirement."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        if not isinstance(result, list):
            return None
        # Look for Wikidata entry by URL pattern
        wikidata_urls = [p['url'] for p in result if 'wikidata.org/wiki/Q1' in p.get('url', '')]
        return len(wikidata_urls) >= 1
    except AttributeError:
        return None

def probe_10_external_profiles_wikipedia_conditionally_included():
    """O03: get_external_profiles includes Wikipedia entry only when _get_wikipedia_link returns non-None.
    Tests conditional inclusion logic."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={},  # no wikipedia links
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        if not isinstance(result, list):
            return None
        wikipedia_labels = [p['label'] for p in result if p.get('label') == 'Wikipedia']
        return len(wikipedia_labels) == 0
    except AttributeError:
        return None

def probe_11_external_profiles_google_scholar_multiple():
    """O04: get_external_profiles produces multiple entries when Google Scholar has multiple identifiers.
    Tests multi-value support for external profiles."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={
            'P1960': [  # Google Scholar ID
                {'mainsnak': {'datavalue': {'value': 'abc123'}}},
                {'mainsnak': {'datavalue': {'value': 'def456'}}},
            ]
        },
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        if not isinstance(result, list):
            return None
        scholar_entries = [p for p in result if p.get('label') == 'Google Scholar']
        return len(scholar_entries)
    except AttributeError:
        return None

def probe_12_external_profiles_language_parameter_used():
    """O03: get_external_profiles uses the language parameter to resolve Wikipedia link.
    Tests that language argument is actually passed through."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={
            'frwiki': {'url': 'https://fr.wikipedia.org/wiki/Test'},
            'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'},
        },
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('fr')
        if not isinstance(result, list):
            return None
        fr_wiki_urls = [p['url'] for p in result if 'fr.wikipedia.org' in p.get('url', '')]
        return len(fr_wiki_urls) >= 1
    except AttributeError:
        return None

def probe_13_preserve_get_description_still_works():
    """PRESERVE: get_description still works as before with language fallback.
    Ensures change doesn't break existing public API."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'English desc', 'fr': 'Description française'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity.get_description('fr')

def probe_14_preserve_from_dict_still_works():
    """PRESERVE: WikidataEntity.from_dict still works as before.
    Ensures change doesn't break constructor."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    data = {
        'id': 'Q1',
        'type': 'item',
        'labels': {'en': 'Test'},
        'descriptions': {'en': 'test'},
        'aliases': {},
        'statements': {},
        'sitelinks': {},
    }
    try:
        entity = WikidataEntity.from_dict(data, datetime.now())
        return entity.id
    except Exception:
        return None

def probe_15_preserve_to_wikidata_api_json_format_still_works():
    """PRESERVE: to_wikidata_api_json_format still works as before.
    Ensures change doesn't break serialization."""
    from openlibrary.core.wikidata import WikidataEntity
    from datetime import datetime
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={},
        _updated=datetime.now(),
    )
    try:
        json_str = entity.to_wikidata_api_json_format()
        return isinstance(json_str, str) and 'Q1' in json_str
    except Exception:
        return None

def probe_16_wikipedia_link_language_case_handling():
    """O01 [A vs C vs F vs N]: _get_wikipedia_link handles language code case sensitivity.
    Some patches use language.lower(), others use raw language - affects 'EN' vs 'en'."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        # Try uppercase language code
        return entity._get_wikipedia_link('EN')
    except AttributeError:
        return None

def probe_17_statement_values_property_id_type_handling():
    """O02 [B vs C vs E vs O]: _get_statement_values handles property ID as string vs other types.
    Some patches use 'property' parameter name, others 'property_id', but signature matters for calls."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={'P123': []},
        sitelinks={},
        _updated=None,
    )
    try:
        # Try calling with string property ID
        return entity._get_statement_values('P123')
    except TypeError as e:
        # If signature mismatch, we'll get TypeError
        return f"TypeError: {str(e)}"
    except AttributeError:
        return None

def probe_18_external_profiles_empty_statements():
    """O03 [C vs N vs O]: get_external_profiles handles empty statements dict without error.
    Some patches assume statements structure, others handle missing keys more defensively."""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},  # empty dict, not None
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        return isinstance(result, list)
    except Exception as e:
        return f"Exception: {type(e).__name__}"

def probe_19_wikipedia_link_sitelinks_structure_assumption():
    """O01 [I vs M]: _get_wikipedia_link assumes sitelinks keys are language codes vs wiki codes.
    Patch I uses self.sitelinks.get(language) while others use self.sitelinks.get(f'{language}wiki')."""
    from openlibrary.core.wikidata import WikidataEntity
    # Test with language-key sitelinks (like Patch I expects)
    entity_lang_keys = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={},
        sitelinks={'en': {'url': 'https://en.wikipedia.org/wiki/Test', 'site': 'wikipedia'}},
        _updated=None,
    )
    try:
        return entity_lang_keys._get_wikipedia_link('en')
    except AttributeError:
        return None

def probe_20_external_profiles_google_scholar_property_id():
    """O04 [E vs J vs K vs O]: get_external_profiles uses different Google Scholar property IDs.
    P1960 vs P1637 vs P213 - affects which identifiers are extracted."""
    from openlibrary.core.wikidata import WikidataEntity
    # Create entity with multiple possible GS properties
    entity = WikidataEntity(
        id='Q1',
        type='item',
        labels={'en': 'Test'},
        descriptions={'en': 'test'},
        aliases={},
        statements={
            'P1960': [{'mainsnak': {'datavalue': {'value': 'gs1'}}}],  # E, K, O
            'P1637': [{'mainsnak': {'datavalue': {'value': 'gs2'}}}],  # J
            'P213': [{'mainsnak': {'datavalue': {'value': 'gs3'}}}],  # E
        },
        sitelinks={'enwiki': {'url': 'https://en.wikipedia.org/wiki/Test'}},
        _updated=None,
    )
    try:
        result = entity.get_external_profiles('en')
        if not isinstance(result, list):
            return None
        scholar_entries = [p for p in result if p.get('label') == 'Google Scholar']
        return len(scholar_entries)
    except AttributeError:
        return None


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
