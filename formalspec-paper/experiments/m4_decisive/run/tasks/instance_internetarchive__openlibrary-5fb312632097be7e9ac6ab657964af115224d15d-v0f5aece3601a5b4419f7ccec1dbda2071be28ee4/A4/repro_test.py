import pytest
from datetime import datetime
from openlibrary.core.wikidata import WikidataEntity


def test_get_wikipedia_link_O01_en_available():
    """O01: _get_wikipedia_link returns Wikipedia URL in requested language when available"""
    # Create a WikidataEntity with English Wikipedia sitelink
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={},
        sitelinks={
            "enwiki": {"title": "Test_Author", "url": "https://en.wikipedia.org/wiki/Test_Author"}
        },
        _updated=datetime.now()
    )
    
    # Test that _get_wikipedia_link method exists and works
    assert hasattr(entity, '_get_wikipedia_link')
    result = entity._get_wikipedia_link('en')
    assert result == "https://en.wikipedia.org/wiki/Test_Author"


def test_get_wikipedia_link_O01_fallback_to_en():
    """O01: _get_wikipedia_link falls back to English when requested language is unavailable"""
    # Create a WikidataEntity with only English Wikipedia sitelink
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={},
        sitelinks={
            "enwiki": {"title": "Test_Author", "url": "https://en.wikipedia.org/wiki/Test_Author"}
        },
        _updated=datetime.now()
    )
    
    # Request French Wikipedia link (not available), should fall back to English
    result = entity._get_wikipedia_link('fr')
    assert result == "https://en.wikipedia.org/wiki/Test_Author"


def test_get_wikipedia_link_O01_no_links_available():
    """O01: _get_wikipedia_link returns None when neither requested nor English Wikipedia links exist"""
    # Create a WikidataEntity with no Wikipedia sitelinks
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={},
        sitelinks={},
        _updated=datetime.now()
    )
    
    # Request any language - should return None since no Wikipedia links exist
    result = entity._get_wikipedia_link('fr')
    assert result is None


def test_get_statement_values_O02_single_value():
    """O02: _get_statement_values returns list with single value when property has one value"""
    # Create a WikidataEntity with a single statement value
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={
            "P123": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": {"id": "Q456"}}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=datetime.now()
    )
    
    assert hasattr(entity, '_get_statement_values')
    result = entity._get_statement_values('P123')
    assert result == ["Q456"]


def test_get_statement_values_O02_multiple_values():
    """O02: _get_statement_values returns list with multiple values when property has multiple values"""
    # Create a WikidataEntity with multiple statement values
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={
            "P123": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": {"id": "Q456"}}
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {"value": {"id": "Q789"}}
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=datetime.now()
    )
    
    result = entity._get_statement_values('P123')
    assert result == ["Q456", "Q789"]


def test_get_statement_values_O02_property_absent():
    """O02: _get_statement_values returns empty list when property is absent"""
    # Create a WikidataEntity without the requested property
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={},
        sitelinks={},
        _updated=datetime.now()
    )
    
    result = entity._get_statement_values('P123')
    assert result == []


def test_get_statement_values_O02_malformed_entries():
    """O02: _get_statement_values handles malformed entries by only returning valid values"""
    # Create a WikidataEntity with malformed claims (missing datavalue, missing value, etc.)
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={
            "P123": {
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": {"id": "Q456"}}
                        }
                    },
                    {
                        "mainsnak": {
                            # Missing datavalue entirely
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {
                                # Missing value key
                            }
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {"value": "invalid_format"}  # Not a dict with id
                        }
                    }
                ]
            }
        },
        sitelinks={},
        _updated=datetime.now()
    )
    
    result = entity._get_statement_values('P123')
    assert result == ["Q456"]


def test_get_external_profiles_O03_and_O04_basic_structure():
    """O03: get_external_profiles returns list of dicts with url, icon_url, label keys; O04: produces multiple entries for multiple identifiers"""
    # Create a WikidataEntity with Wikipedia and Google Scholar identifiers
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={
            "P123": {  # Google Scholar property ID
                "claims": [
                    {
                        "mainsnak": {
                            "datavalue": {"value": "author123"}
                        }
                    },
                    {
                        "mainsnak": {
                            "datavalue": {"value": "author456"}
                        }
                    }
                ]
            }
        },
        sitelinks={
            "enwiki": {"title": "Test_Author", "url": "https://en.wikipedia.org/wiki/Test_Author"}
        },
        _updated=datetime.now()
    )
    
    # Test that get_external_profiles method exists and returns structured data
    assert hasattr(entity, 'get_external_profiles')
    profiles = entity.get_external_profiles('en')
    
    # Should include Wikipedia profile
    wikipedia_profiles = [p for p in profiles if p.get('label') == 'Wikipedia']
    assert len(wikipedia_profiles) == 1
    assert wikipedia_profiles[0]['url'] == 'https://en.wikipedia.org/wiki/Test_Author'
    assert 'icon_url' in wikipedia_profiles[0]
    assert 'label' in wikipedia_profiles[0]
    
    # Should include Wikidata profile
    wikidata_profiles = [p for p in profiles if p.get('label') == 'Wikidata']
    assert len(wikidata_profiles) == 1
    assert wikidata_profiles[0]['url'] == 'https://www.wikidata.org/wiki/Q123'
    assert 'icon_url' in wikidata_profiles[0]
    assert 'label' in wikidata_profiles[0]
    
    # Should include two Google Scholar profiles (O04)
    scholar_profiles = [p for p in profiles if p.get('label') == 'Google Scholar']
    assert len(scholar_profiles) == 2
    assert scholar_profiles[0]['url'] == 'https://scholar.google.com/citations?user=author123'
    assert scholar_profiles[1]['url'] == 'https://scholar.google.com/citations?user=author456'
    for profile in scholar_profiles:
        assert 'icon_url' in profile
        assert 'label' in profile
        assert profile['label'] == 'Google Scholar'


def test_get_external_profiles_O03_no_wikipedia():
    """O03: get_external_profiles omits Wikipedia profile when neither requested nor English Wikipedia links exist"""
    # Create a WikidataEntity with no Wikipedia sitelinks
    entity = WikidataEntity(
        id="Q123",
        type="item",
        labels={"en": "Test Author"},
        descriptions={"en": "Author description"},
        aliases={"en": ["Test"]},
        statements={},
        sitelinks={},
        _updated=datetime.now()
    )
    
    profiles = entity.get_external_profiles('fr')
    
    # Should not include Wikipedia profile
    wikipedia_profiles = [p for p in profiles if p.get('label') == 'Wikipedia']
    assert len(wikipedia_profiles) == 0
    
    # Should still include Wikidata profile
    wikidata_profiles = [p for p in profiles if p.get('label') == 'Wikidata']
    assert len(wikidata_profiles) == 1
    assert wikidata_profiles[0]['url'] == 'https://www.wikidata.org/wiki/Q123'
