"""
PROBES for WikidataEntity external profiles change request.
Each probe observes; none assert. Probes run on unchanged code and all patches.
"""

def probe_01_get_wikipedia_link_en_exists():
    """O01: _get_wikipedia_link returns English Wikipedia URL when en exists and requested language is 'en'"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity._get_wikipedia_link("en")

def probe_02_get_wikipedia_link_fr_missing_en_fallback():
    """O01: _get_wikipedia_link returns English Wikipedia URL when fr is missing but en exists"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity._get_wikipedia_link("fr")

def probe_03_get_wikipedia_link_de_and_en_both_missing():
    """O01: _get_wikipedia_link returns None when neither de nor en Wikipedia sitelink exists"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"fawiki": {"title": "البرت_آینشتاین", "url": "https://fa.wikipedia.org/wiki/البرت_آینشتاین"}},
        _updated=None,
    )
    return entity._get_wikipedia_link("de")

def probe_04_get_statement_values_single_string_value():
    """O02: _get_statement_values returns list with single string value when property has one string value"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=abc123"}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=None,
    )
    return entity._get_statement_values("P1018")

def probe_05_get_statement_values_multiple_string_values():
    """O02: _get_statement_values returns list with multiple string values when property has several"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=abc123"}
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=def456"}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=None,
    )
    return entity._get_statement_values("P1018")

def probe_06_get_statement_values_property_absent():
    """O02: _get_statement_values returns empty list when property key is absent from statements"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity._get_statement_values("P1018")

def probe_07_get_statement_values_malformed_claim_no_datavalue():
    """O02: _get_statement_values returns empty list when claim lacks datavalue"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {"no_datavalue": True}
                    }
                ]
            }
        },
        sitelinks={},
        _updated=None,
    )
    return entity._get_statement_values("P1018")

def probe_08_get_statement_values_malformed_datavalue_no_value():
    """O02: _get_statement_values returns empty list when datavalue exists but has no 'value' key"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"type": "string"}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=None,
    )
    return entity._get_statement_values("P1018")

def probe_09_get_external_profiles_wikipedia_and_wikidata_only():
    """O03: get_external_profiles returns Wikipedia and Wikidata entries when no external identifiers present"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity.get_external_profiles("en")

def probe_10_get_external_profiles_google_scholar_single():
    """O03, O04: get_external_profiles returns one Google Scholar entry when one identifier present"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=abc123"}
                        }
                    }
                ]
            }
        },
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity.get_external_profiles("en")

def probe_11_get_external_profiles_google_scholar_multiple():
    """O03, O04: get_external_profiles returns two Google Scholar entries when two identifiers present"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=abc123"}
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=def456"}
                        }
                    }
                ]
            }
        },
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity.get_external_profiles("en")

def probe_12_get_external_profiles_language_fallback_to_en():
    """O03: get_external_profiles includes Wikipedia link using fallback to English when requested language missing"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity.get_external_profiles("fr")

def probe_13_get_external_profiles_no_wikipedia_sitelink():
    """O03: get_external_profiles omits Wikipedia entry when no sitelink exists for any language"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={
            "P1018": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "https://scholar.google.com/citations?user=abc123"}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=None,
    )
    return entity.get_external_profiles("en")

def probe_14_get_external_profiles_empty_statements():
    """O03: get_external_profiles handles empty statements dict without error"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={"enwiki": {"title": "Albert_Einstein", "url": "https://en.wikipedia.org/wiki/Albert_Einstein"}},
        _updated=None,
    )
    return entity.get_external_profiles("en")

def probe_15_preserve_get_description_fallback():
    """PRESERVE: get_description still falls back to English when language not available"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity.get_description("fr")

def probe_16_preserve_from_dict_roundtrip():
    """PRESERVE: from_dict produces instance with same attributes as input dict"""
    from openlibrary.core.wikidata import WikidataEntity
    import json
    data = {
        "id": "Q123",
        "type": "item",
        "labels": {"en": "Albert Einstein"},
        "descriptions": {"en": "physicist"},
        "aliases": {"en": ["Einstein"]},
        "statements": {},
        "sitelinks": {}
    }
    entity = WikidataEntity.from_dict(data, updated=None)
    return {
        "id": entity.id,
        "type": entity.type,
        "labels": entity.labels,
        "descriptions": entity.descriptions,
        "aliases": entity.aliases,
        "statements": entity.statements,
        "sitelinks": entity.sitelinks,
    }

def probe_17_preserve_to_wikidata_api_json_format():
    """PRESERVE: to_wikidata_api_json_format produces JSON matching original API shape"""
    from openlibrary.core.wikidata import WikidataEntity
    import json
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={"en": "physicist"},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={},
        _updated=None,
    )
    result = json.loads(entity.to_wikidata_api_json_format())
    return {
        "id": result["id"],
        "type": result["type"],
        "labels": result["labels"],
        "descriptions": result["descriptions"],
        "aliases": result["aliases"],
        "statements": result["statements"],
        "sitelinks": result["sitelinks"],
    }

def probe_18_preserve_get_description_none_when_en_missing():
    """PRESERVE: get_description returns None when neither requested language nor English description exists"""
    from openlibrary.core.wikidata import WikidataEntity
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Albert Einstein"},
        descriptions={},
        aliases={"en": ["Einstein"]},
        statements={},
        sitelinks={},
        _updated=None,
    )
    return entity.get_description("fr")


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
