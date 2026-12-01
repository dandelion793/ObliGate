"""Test suite for Standard Ebooks map_data function obligations.

Tests cover the O01 obligation ledger requirements for handling dictionary-based feed entries.
Each test starts with its obligation ID as specified in the requirements.
"""

import pytest

from scripts.import_standard_ebooks import map_data


@pytest.fixture()
def standard_ebooks_entry_dict():
    """A minimal dictionary-based Standard Ebooks feed entry that satisfies all requirements."""
    return {
        'id': 'https://standardebooks.org/ebooks/author-title',
        'title': 'Test Title',
        'publisher': 'Standard Ebooks',
        'language': 'en-US',
        'dc_issued': '2021-05-15T12:34:56Z',
        'authors': [{'name': 'Author One'}, {'name': 'Author Two'}],
        'content': [{'value': 'Test description content.'}],
        'tags': [{'term': 'Fiction'}, {'term': 'Classics'}],
        'links': [
            {'rel': 'http://opds-spec.org/image', 'href': '/covers/author-title.jpg'},
            {'rel': 'alternate', 'href': '/ebooks/author-title'}
        ]
    }


@pytest.fixture()
def standard_ebooks_entry_dict_with_https_cover():
    """A dictionary-based entry with an HTTPS cover URL."""
    entry = standard_ebooks_entry_dict()
    entry['links'] = [
        {'rel': 'http://opds-spec.org/image', 'href': 'https://standardebooks.org/covers/author-title.jpg'},
        {'rel': 'alternate', 'href': '/ebooks/author-title'}
    ]
    return entry


@pytest.fixture()
def standard_ebooks_entry_dict_non_en_language():
    """A dictionary-based entry with non-English language."""
    entry = standard_ebooks_entry_dict()
    entry['language'] = 'fr-FR'
    return entry


@pytest.fixture()
def standard_ebooks_entry_dict_no_image_link():
    """A dictionary-based entry without any image link."""
    entry = standard_ebooks_entry_dict()
    entry['links'] = [
        {'rel': 'alternate', 'href': '/ebooks/author-title'}
    ]
    return entry


def test_O01_dictionary_access(standard_ebooks_entry_dict):
    """O01: The `map_data` function should accept a dictionary parameter instead of an object with attributes, and access its data using key notation."""
    # This should not raise AttributeError when accessing dictionary keys
    result = map_data(standard_ebooks_entry_dict)
    assert isinstance(result, dict)
    assert result['title'] == 'Test Title'


def test_O01_publishers_and_languages(standard_ebooks_entry_dict):
    """O01: The `publishers` field in the returned import record should contain the list `["Standard Ebooks"]`, and the `languages` field must always be `["eng"]`."""
    result = map_data(standard_ebooks_entry_dict)
    assert result['publishers'] == ['Standard Ebooks']
    assert result['languages'] == ['eng']


def test_O01_reject_non_en_languages(standard_ebooks_entry_dict_non_en_language):
    """O01: Reject entries that do not use a language code starting with `"en-"`."""
    with pytest.raises(ValueError, match='Feed entry language fr-FR is not supported.'):
        map_data(standard_ebooks_entry_dict_non_en_language)


def test_O01_cover_field_with_https_image(standard_ebooks_entry_dict_with_https_cover):
    """O01: When a cover exists, the `cover` field must be set with the first URL found in the `links` list whose `rel` is equal to `IMAGE_REL`, and this URL must start with `"https://"`."""
    result = map_data(standard_ebooks_entry_dict_with_https_cover)
    assert 'cover' in result
    assert result['cover'] == 'https://standardebooks.org/covers/author-title.jpg'


def test_O01_no_cover_field_without_https_image(standard_ebooks_entry_dict_no_image_link):
    """O01: If no absolute HTTPS cover image is present under the image relation in the links, the `cover` field should be omitted."""
    result = map_data(standard_ebooks_entry_dict_no_image_link)
    assert 'cover' not in result


def test_O01_required_fields_present(standard_ebooks_entry_dict):
    """O01: The resulting dictionary must include the fields `title`, `source_records`, `publishers`, `publish_date`, `authors`, `description`, `subjects`, `identifiers`, `languages`, and `cover` (only when a valid cover URL is available)."""
    result = map_data(standard_ebooks_entry_dict)
    
    # Check required fields are present (cover is optional, so not required here)
    required_fields = ['title', 'source_records', 'publishers', 'publish_date', 'authors', 
                      'description', 'subjects', 'identifiers', 'languages']
    for field in required_fields:
        assert field in result
    
    # Check cover is not present in this case (no https cover)
    assert 'cover' not in result


def test_O01_publish_date_extraction(standard_ebooks_entry_dict):
    """O01: The "publish_date" field must be a four-character year string derived from the feed entry's published timestamp."""
    result = map_data(standard_ebooks_entry_dict)
    assert result['publish_date'] == '2021'


def test_O01_authors_format(standard_ebooks_entry_dict):
    """O01: The "authors" field must be a list of objects where each object has a "name" key taken from the corresponding author entry in the feed."""
    result = map_data(standard_ebooks_entry_dict)
    assert result['authors'] == [{'name': 'Author One'}, {'name': 'Author Two'}]


def test_O01_identifiers_format(standard_ebooks_entry_dict):
    """O01: The identifier fields must reflect a normalized Standard Ebooks ID derived from entry['id'], "source_records" should contain exactly one value in the form "standard_ebooks:{ID}", and "identifiers" must include the same {ID} under the "standard_ebooks" key."""
    result = map_data(standard_ebooks_entry_dict)
    assert result['source_records'] == ['standard_ebooks:author-title']
    assert result['identifiers'] == {'standard_ebooks': ['author-title']}
