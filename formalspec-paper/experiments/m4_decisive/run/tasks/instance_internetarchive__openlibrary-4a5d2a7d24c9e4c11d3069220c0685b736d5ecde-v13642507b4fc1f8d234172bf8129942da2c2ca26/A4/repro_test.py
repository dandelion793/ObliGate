import pytest
from datetime import datetime
from openlibrary.core import wikidata


def createWikidataEntity(
    statements=None,
):
    """Helper to create a WikidataEntity with custom statements."""
    if statements is None:
        statements = {}
    
    return wikidata.WikidataEntity(
        id="Q42",
        type="item",
        labels={"en": "Douglas Adams"},
        descriptions={"en": "English writer and humorist"},
        aliases={"en": ["Douglas Noel Adams"]},
        statements=statements,
        sitelinks={},
        _updated=datetime.now(),
    )


def test_get_statement_values_O01():
    """O01: The WikidataEntity class should provide a method named get_statement_values that takes a property identifier as input and returns a list of string values."""
    entity = createWikidataEntity()
    
    # Verify the method exists and is callable
    assert hasattr(entity, 'get_statement_values')
    assert callable(getattr(entity, 'get_statement_values'))
    
    # Method should return a list (even if empty)
    result = entity.get_statement_values("P123")
    assert isinstance(result, list)


def test_get_statement_values_O02_valid_statements():
    """O02: The get_statement_values method should iterate over the statement objects of the requested property and collect the string in value.content, preserving the original order and skipping items missing the expected nested fields or with non-string/empty content."""
    statements = {
        "P123": [
            {"value": {"content": "first value"}},
            {"value": {"content": "second value"}},
            {"value": {"content": "third value"}},
        ]
    }
    entity = createWikidataEntity(statements)
    
    result = entity.get_statement_values("P123")
    assert result == ["first value", "second value", "third value"]


def test_get_statement_values_O02_skip_missing_value():
    """O02: The get_statement_values method should skip items missing the expected nested fields."""
    statements = {
        "P123": [
            {"value": {"content": "valid value"}},
            {},  # missing 'value' key
            {"value": {}},  # missing 'content' key
            {"value": {"content": ""}},  # empty content
            {"value": {"content": None}},  # None content
            {"value": {"content": 123}},  # non-string content
        ]
    }
    entity = createWikidataEntity(statements)
    
    result = entity.get_statement_values("P123")
    assert result == ["valid value"]


def test_get_statement_values_O02_preserve_order():
    """O02: The get_statement_values method should preserve the original order."""
    statements = {
        "P123": [
            {"value": {"content": "third"}},
            {"value": {"content": "first"}},
            {"value": {"content": "second"}},
        ]
    }
    entity = createWikidataEntity(statements)
    
    result = entity.get_statement_values("P123")
    assert result == ["third", "first", "second"]


def test_get_statement_values_O03_property_absent():
    """O03: get_statement_values should return an empty list when the property is absent."""
    statements = {
        "P456": [{"value": {"content": "some value"}}]
    }
    entity = createWikidataEntity(statements)
    
    result = entity.get_statement_values("P123")
    assert result == []


def test_get_statement_values_O03_no_valid_values():
    """O03: get_statement_values should return an empty list when no valid values are present."""
    statements = {
        "P123": [
            {},  # missing value
            {"value": {}},  # missing content
            {"value": {"content": ""}},  # empty string
            {"value": {"content": None}},  # None
            {"value": {"content": 42}},  # non-string
        ]
    }
    entity = createWikidataEntity(statements)
    
    result = entity.get_statement_values("P123")
    assert result == []


def test_get_statement_values_O04_statements_mapping():
    """O04: The statements field in the WikidataEntity class should represent a mapping from property IDs to a list of structured statement objects."""
    # This test verifies the structural expectation that statements is a dict mapping str->list
    # We'll test with a valid structure and verify get_statement_values works with it
    
    statements = {
        "P123": [
            {"value": {"content": "test value"}},
        ],
        "P456": [
            {"value": {"content": "another value"}},
        ],
    }
    entity = createWikidataEntity(statements)
    
    # Verify statements structure
    assert isinstance(entity.statements, dict)
    assert "P123" in entity.statements
    assert "P456" in entity.statements
    assert isinstance(entity.statements["P123"], list)
    assert isinstance(entity.statements["P456"], list)
    
    # Verify method works with this structure
    assert entity.get_statement_values("P123") == ["test value"]
    assert entity.get_statement_values("P456") == ["another value"]
    assert entity.get_statement_values("P789") == []
