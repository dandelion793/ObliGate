def probe_01_dict_access():
    """O01: map_data accepts dictionary parameter and accesses data using key notation.
    Tests that attribute access fails but dict access succeeds on a minimal dictionary entry.
    """
    from scripts.import_standard_ebooks import map_data
    # Simulate dictionary-based feed entry
    entry = {
        'id': 'https://standardebooks.org/ebooks/emma-austen',
        'title': 'Emma',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'A novel by Jane Austen'}],
        'tags': [],
        'authors': [{'name': 'Jane Austen'}],
        'dc_issued': '2021-01-01T00:00:00Z',
        'publisher': 'Standard Ebooks'
    }
    result = map_data(entry)
    return {
        'title': result.get('title'),
        'source_records': result.get('source_records'),
        'publishers': result.get('publishers'),
        'languages': result.get('languages')
    }

def probe_02_publishers_standard_ebooks():
    """O01: publishers field contains ["Standard Ebooks"] (hardcoded, not from entry.publisher).
    Tests that publishers is always ["Standard Ebooks"] regardless of entry.publisher value.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z',
        'publisher': 'Some Other Publisher'  # Should be ignored
    }
    result = map_data(entry)
    return result.get('publishers')

def probe_03_languages_eng_only():
    """O01: languages field is always ["eng"], rejecting non-en- language codes.
    Tests rejection of non-English language code.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'fr-FR',  # Should cause ValueError
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    try:
        map_data(entry)
        return "no_error"
    except ValueError as e:
        return str(e)

def probe_04_cover_https_only():
    """O01: cover field only set when valid HTTPS URL is present in links with IMAGE_REL.
    Tests that relative or HTTP URLs are ignored, only HTTPS is accepted.
    """
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [
            {'rel': IMAGE_REL, 'href': '/covers/test.jpg'},  # relative - should be ignored
            {'rel': IMAGE_REL, 'href': 'http://example.com/test.jpg'},  # HTTP - should be ignored
            {'rel': IMAGE_REL, 'href': 'https://example.com/test.jpg'},  # HTTPS - should be used
        ],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('cover')

def probe_05_cover_absent_when_no_https():
    """O01: cover field omitted when no absolute HTTPS cover image is present.
    Tests that cover is absent when only relative or HTTP URLs exist.
    """
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [
            {'rel': IMAGE_REL, 'href': '/covers/test.jpg'},
            {'rel': IMAGE_REL, 'href': 'http://example.com/test.jpg'},
        ],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return 'cover' in result

def probe_06_publish_date_four_char_year():
    """O01: publish_date field is four-character year string from published timestamp.
    Tests extraction from dc_issued field (original behavior) and published field (some patches).
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z',  # Original field
        'published': '2022-05-15T10:30:00Z'  # Alternative field used by some patches
    }
    result = map_data(entry)
    return result.get('publish_date')

def probe_07_authors_name_list():
    """O01: authors field is list of objects with 'name' key from feed's authors.
    Tests handling of empty authors list and malformed author entries.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [],  # Empty list
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('authors')

def probe_08_identifiers_standard_ebooks():
    """O01: identifiers field includes ID under 'standard_ebooks' key, source_records has one value.
    Tests normalization of ID from entry['id'] and formatting of source_records.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/pride-and-prejudice-jane-austen',
        'title': 'Pride and Prejudice',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Jane Austen'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return {
        'source_records': result.get('source_records'),
        'identifiers': result.get('identifiers')
    }

def probe_09_description_first_content_value():
    """O01: description reflects textual value of first content element.
    Tests handling of missing content, empty content list, and missing value key.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [],  # Empty content list
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('description')

def probe_10_subjects_from_tags():
    """O01: subjects list subject terms from feed entry's tags.
    Tests handling of empty tags and tags without 'term' key.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [{'term': 'Fiction'}, {'category': 'Novel'}],  # Second has no term
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('subjects')

def probe_11_missing_language_key():
    """O01: handles missing 'language' key gracefully (some patches use .get() with default).
    Tests behavior when 'language' key is absent from dictionary.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
        # 'language' key omitted
    }
    try:
        result = map_data(entry)
        return result.get('languages')
    except (KeyError, ValueError) as e:
        return type(e).__name__

def probe_12_cover_relative_url_handling():
    """O01: cover URL handling - some patches prepend BASE_SE_URL to relative URLs, others don't.
    Tests behavior with relative cover URL to see if it gets converted to absolute.
    """
    from scripts.import_standard_ebooks import map_data, IMAGE_REL, BASE_SE_URL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [
            {'rel': IMAGE_REL, 'href': '/covers/test.jpg'}
        ],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    cover = result.get('cover', '')
    # Check if it starts with BASE_SE_URL (some patches do this conversion)
    return cover.startswith(BASE_SE_URL) if cover else False

def probe_13_preserve_attribute_access_failure():
    """PRESERVE: unchanged code raises AttributeError when given dictionary (original bug).
    This probes the baseline behavior before any patch.
    """
    from scripts.import_standard_ebooks import map_data
    # Try to pass a dictionary to original function - should raise AttributeError
    entry = {'id': 'test', 'title': 'test'}
    try:
        map_data(entry)
        return "no_error"
    except AttributeError:
        return "attribute_error"
    except Exception as e:
        return type(e).__name__

def probe_14_preserve_dc_issued_fallback():
    """PRESERVE: unchanged code uses dc_issued for publish_date, not published.
    Tests that original behavior uses dc_issued field specifically.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z',
        'published': '2022-01-01T00:00:00Z'  # Different value
    }
    # Original code uses dc_issued, so should return '2021'
    result = map_data(entry)
    return result.get('publish_date')

def probe_15_preserve_publisher_field():
    """PRESERVE: unchanged code uses entry.publisher for publishers field.
    Tests baseline behavior before patches change it to hardcoded value.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z',
        'publisher': 'Original Publisher'
    }
    # Original code uses entry.publisher, so should return ['Original Publisher']
    result = map_data(entry)
    return result.get('publishers')

def probe_16_en_dash_language_validation():
    """O01: language validation requires 'en-' prefix, not just 'en'.
    Tests that 'en' alone (without dash) is rejected.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en',  # Should be rejected - needs en-
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    try:
        map_data(entry)
        return "no_error"
    except ValueError as e:
        return "rejected"

def probe_17_multiple_image_links():
    """O01: cover selection picks first valid HTTPS URL from links.
    Tests that when multiple image links exist, only the first HTTPS one is used.
    """
    from scripts.import_standard_ebooks import map_data, IMAGE_REL
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [
            {'rel': IMAGE_REL, 'href': 'http://example.com/first.jpg'},  # HTTP - skip
            {'rel': IMAGE_REL, 'href': 'https://example.com/second.jpg'},  # HTTPS - use this
            {'rel': IMAGE_REL, 'href': 'https://example.com/third.jpg'},  # Should be ignored
        ],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('cover')

def probe_18_empty_links_list():
    """O01: handles empty links list gracefully without crashing.
    Tests behavior when 'links' key exists but is empty list.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],  # Empty list
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return 'cover' in result

def probe_19_malformed_authors_list():
    """O01: handles malformed authors list (not list of dicts) gracefully.
    Tests behavior when authors is not a list or contains non-dict items.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{'value': 'test'}],
        'tags': [],
        'authors': 'Not a list',  # Malformed
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    try:
        result = map_data(entry)
        return result.get('authors')
    except (TypeError, AttributeError, KeyError) as e:
        return type(e).__name__

def probe_20_content_without_value():
    """O01: handles content element without 'value' key gracefully.
    Tests behavior when content[0] exists but has no 'value' key.
    """
    from scripts.import_standard_ebooks import map_data
    entry = {
        'id': 'https://standardebooks.org/ebooks/test',
        'title': 'Test',
        'language': 'en-US',
        'links': [],
        'content': [{}],  # Empty dict instead of {'value': ...}
        'tags': [],
        'authors': [{'name': 'Author'}],
        'dc_issued': '2021-01-01T00:00:00Z'
    }
    result = map_data(entry)
    return result.get('description')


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
