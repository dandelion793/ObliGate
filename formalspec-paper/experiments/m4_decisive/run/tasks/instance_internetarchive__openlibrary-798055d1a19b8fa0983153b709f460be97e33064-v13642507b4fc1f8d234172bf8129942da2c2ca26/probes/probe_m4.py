#!/usr/bin/env python
"""
PROBES for the Standard Ebooks map_data change request.
Each probe observes behavior without asserting. Returns plain data.
"""

def probe_01_dict_access():
    """O01: map_data accepts dictionary parameter and accesses using key notation (not attribute access)."""
    # Simulate minimal dictionary feed entry that would fail with attribute access
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/emma-austen',
        'title': 'Emma',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'A novel by Jane Austen.'}],
        'tags': [{'term': 'fiction'}, {'term': 'romance'}],
        'authors': [{'name': 'Jane Austen'}],
        'links': []
    }
    result = map_data(entry)
    return {'has_title': 'title' in result, 'title_value': result.get('title')}

def probe_02_publishers_field():
    """O01: publishers field contains exactly ['Standard Ebooks']"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Fake Publisher',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-GB',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('publishers')

def probe_03_languages_field_en_us():
    """O01: languages field is ['eng'] when language starts with 'en-'"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('languages')

def probe_04_languages_field_en_gb():
    """O01: languages field is ['eng'] when language is 'en-GB'"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-GB',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('languages')

def probe_05_languages_reject_non_en():
    """O01: raises ValueError when language does not start with 'en-'"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'fr-FR',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    try:
        map_data(entry)
        return 'no_error'
    except ValueError as e:
        return str(e)
    except Exception as e:
        return f'unexpected_{type(e).__name__}'

def probe_06_cover_https_only():
    """O01: cover field only set for https:// links with rel == IMAGE_REL"""
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': [
            {'rel': IMAGE_REL, 'href': 'http://standardebooks.org/cover.jpg'},
            {'rel': IMAGE_REL, 'href': 'https://standardebooks.org/cover.jpg'}
        ]
    }
    result = map_data(entry)
    return result.get('cover')

def probe_07_cover_missing_rel():
    """O01: no cover field when no link has rel == IMAGE_REL"""
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': [
            {'rel': 'alternate', 'href': 'https://standardebooks.org/cover.jpg'}
        ]
    }
    result = map_data(entry)
    return 'cover' in result

def probe_08_cover_empty_links():
    """O01: no cover field when links list is empty"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return 'cover' in result

def probe_09_publish_date_four_char():
    """O01: publish_date is four-character year string from dc_issued"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2023-05-15T12:34:56Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('publish_date')

def probe_10_subjects_list_terms():
    """O01: subjects field is list of tag terms"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [{'term': 'poetry'}, {'term': '19th century'}],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('subjects')

def probe_11_authors_name_objects():
    """O01: authors field is list of dicts with 'name' key"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Jane Austen'}, {'name': 'Charlotte Brontë'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('authors')

def probe_12_identifiers_standard_ebooks_key():
    """O01: identifiers contains standard_ebooks key with normalized ID"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/emma-austen',
        'title': 'Emma',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('identifiers', {}).get('standard_ebooks')

def probe_13_source_records_format():
    """O01: source_records contains exactly one value in form 'standard_ebooks:{ID}'"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/emma-austen',
        'title': 'Emma',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('source_records')

def probe_14_description_first_content():
    """O01: description reflects textual value of first content element"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'First content'}, {'value': 'Second content'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('description')

def probe_15_required_fields_present():
    """O01: resulting dict includes all required fields (except cover when absent)"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    required = ["title", "source_records", "publishers", "publish_date", "authors",
                "description", "subjects", "identifiers", "languages"]
    missing = [f for f in required if f not in result]
    return {'missing_fields': missing, 'has_cover': 'cover' in result}

def probe_16_cover_https_prefix():
    """O01: cover URL must start with 'https://'"""
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': [
            {'rel': IMAGE_REL, 'href': 'https://standardebooks.org/cover.jpg'}
        ]
    }
    result = map_data(entry)
    cover = result.get('cover')
    return cover.startswith('https://') if cover else False

def probe_17_id_normalization():
    """O01: normalized ID derived from entry['id'] by removing prefix"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/pride-and-prejudice-jane-austen',
        'title': 'Pride and Prejudice',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    source_records = result.get('source_records', [])
    identifiers = result.get('identifiers', {}).get('standard_ebooks', [])
    return {
        'source_record': source_records[0] if source_records else None,
        'identifier': identifiers[0] if identifiers else None
    }

def probe_18_empty_content_list():
    """PRESERVE: map_data handles empty content list gracefully (should raise or handle)"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    try:
        result = map_data(entry)
        return {'description': result.get('description')}
    except Exception as e:
        return f'error_{type(e).__name__}'

def probe_19_no_authors():
    """PRESERVE: map_data handles empty authors list"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [],
        'links': []
    }
    result = map_data(entry)
    return result.get('authors')

def probe_20_no_tags():
    """PRESERVE: map_data handles empty tags list"""
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'publisher': 'Standard Ebooks',
        'dc_issued': '2020-01-01T00:00:00Z',
        'language': 'en-US',
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'links': []
    }
    result = map_data(entry)
    return result.get('subjects')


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
