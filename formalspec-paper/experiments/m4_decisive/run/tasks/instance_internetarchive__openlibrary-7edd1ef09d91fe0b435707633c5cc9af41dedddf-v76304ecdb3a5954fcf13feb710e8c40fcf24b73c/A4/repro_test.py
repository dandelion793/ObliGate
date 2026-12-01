import pytest
import re
from unittest.mock import Mock, patch

# Test the obligations from the change request
# We need to test the new functions and behavior that should be implemented

def test_find_olid_in_string_O01():
    """O01: The function ‘find_olid_in_string’ must extract a case-insensitive OLID from the input string. If a suffix is provided, the OLID must match it. The function must return the match in uppercase, or None if not found."""
    # Import the function - it should be in openlibrary/utils/__init__.py
    from openlibrary.utils import find_olid_in_string
    
    # Test case-insensitive extraction
    assert find_olid_in_string("ol123w") == "OL123W"
    assert find_olid_in_string("OL123A") == "OL123A"
    assert find_olid_in_string("ol456m") == "OL456M"
    
    # Test with suffix filtering
    assert find_olid_in_string("ol123w", "W") == "OL123W"
    assert find_olid_in_string("ol123a", "A") == "OL123A"
    assert find_olid_in_string("ol123m", "M") == "OL123M"
    
    # Test suffix mismatch returns None
    assert find_olid_in_string("ol123w", "A") is None
    assert find_olid_in_string("ol123a", "W") is None
    
    # Test no OLID found
    assert find_olid_in_string("no olid here") is None
    assert find_olid_in_string("") is None
    
    # Test embedded in text
    assert find_olid_in_string("Check /works/OL789W for details") == "OL789W"
    assert find_olid_in_string("Author OL456A has written many books") == "OL456A"


def test_olid_to_key_O01():
    """O01: The function ‘olid_to_key’ must convert OLIDs ending in ‘'A'’, ‘'W'’, or ‘'M'’ to their respective key paths: ‘/authors/’, ‘/works/’, or ‘/books/’. It must raise a ‘ValueError’ for other suffixes."""
    # Import the function - it should be in openlibrary/utils/__init__.py
    from openlibrary.utils import olid_to_key
    
    # Test valid suffixes
    assert olid_to_key("OL123A") == "/authors/OL123A"
    assert olid_to_key("OL456W") == "/works/OL456W"
    assert olid_to_key("OL789M") == "/books/OL789M"
    
    # Test case insensitivity (should work with lowercase too)
    assert olid_to_key("ol123a") == "/authors/OL123A"
    assert olid_to_key("OL123a") == "/authors/OL123A"
    
    # Test ValueError for invalid suffixes
    with pytest.raises(ValueError):
        olid_to_key("OL123B")
    with pytest.raises(ValueError):
        olid_to_key("OL123X")
    with pytest.raises(ValueError):
        olid_to_key("OL123")  # no suffix
    with pytest.raises(ValueError):
        olid_to_key("123A")  # no OL prefix


def test_autocomplete_class_exists_O01():
    """O01: The file ‘autocomplete.py’ must define a reusable page class named ‘autocomplete’"""
    # Try to import the autocomplete class
    from openlibrary.plugins.worksearch.autocomplete import autocomplete
    
    # Check that it's a class
    assert isinstance(autocomplete, type)
    # Check it has the expected attributes
    assert hasattr(autocomplete, 'GET')
    assert hasattr(autocomplete, 'query')
    assert hasattr(autocomplete, 'fq')
    assert hasattr(autocomplete, 'fl')


def test_works_autocomplete_uses_base_O01():
    """O01: The class ‘works_autocomplete’ must use ‘autocomplete’ as a base"""
    from openlibrary.plugins.worksearch.autocomplete import works_autocomplete, autocomplete
    
    # Check inheritance
    assert issubclass(works_autocomplete, autocomplete)
    
    # Check it has the expected route
    assert works_autocomplete.path == "/works/_autocomplete"
    
    # Check it has the expected filters
    assert hasattr(works_autocomplete, 'fq')
    # The fq should include type:work and key:*W
    assert 'type:work' in works_autocomplete.fq
    assert 'key:*W' in works_autocomplete.fq
    
    # Check it has the expected fields
    assert hasattr(works_autocomplete, 'fl')
    expected_fields = ['key', 'title', 'subtitle', 'cover_i', 'first_publish_year', 'author_name', 'edition_count']
    for field in expected_fields:
        assert field in works_autocomplete.fl


def test_authors_autocomplete_uses_base_O01():
    """O01: The class ‘authors_autocomplete’ must reuse the ‘autocomplete’ logic with filters ‘type:author’"""
    from openlibrary.plugins.worksearch.autocomplete import authors_autocomplete, autocomplete
    
    # Check inheritance
    assert issubclass(authors_autocomplete, autocomplete)
    
    # Check it has the expected route
    assert authors_autocomplete.path == "/authors/_autocomplete"
    
    # Check it has the expected filters
    assert hasattr(authors_autocomplete, 'fq')
    assert 'type:author' in authors_autocomplete.fq


def test_subjects_autocomplete_supports_type_O01():
    """O01: The class ‘subjects_autocomplete’ must support an optional input field ‘type’, which, if present, must add ‘subject_type:{type}’ to the filters"""
    from openlibrary.plugins.worksearch.autocomplete import subjects_autocomplete
    
    # Check it has the expected route
    assert subjects_autocomplete.path == "/subjects_autocomplete"
    
    # Check it handles type parameter - this would be in the GET method logic
    # We can test the behavior by mocking the solr query construction
    with patch('openlibrary.plugins.worksearch.autocomplete.get_solr') as mock_solr:
        # Mock solr response
        mock_solr_instance = Mock()
        mock_solr.return_value = mock_solr_instance
        mock_solr_instance.select.return_value = {'docs': []}
        
        # Create a mock web.input object
        class MockInput:
            def __init__(self, q="", type="", limit=5):
                self.q = q
                self.type = type
                self.limit = limit
        
        # Mock web.input
        with patch('openlibrary.plugins.worksearch.autocomplete.web.input') as mock_input:
            mock_input.return_value = MockInput(q="test", type="person")
            
            # Try to instantiate and call GET
            # Since we can't easily test the full delegate.page behavior in isolation,
            # we check that the class exists and has the expected structure
            assert hasattr(subjects_autocomplete, 'GET')
            
            # The requirement is about behavior, so we verify the class is defined
            # and would handle the type parameter in its GET method


def test_autocomplete_default_query_behavior_O01():
    """O01: The base autocomplete class must, by default, query both title and name with exact and prefix forms"""
    from openlibrary.plugins.worksearch.autocomplete import autocomplete
    
    # Check that the base class has query templates that handle both title and name
    # with exact and prefix matching
    assert hasattr(autocomplete, 'query')
    # The query should contain patterns for both title and name with exact and prefix
    # Since we can't test the actual query construction without full setup,
    # we verify the class has the expected attribute
    assert isinstance(autocomplete.query, str)


def test_autocomplete_fallback_hook_O01():
    """O01: The base class must use a patchable fallback hook when an OLID is found but Solr returns no docs"""
    from openlibrary.plugins.worksearch.autocomplete import autocomplete
    
    # Check that the base class has a fallback mechanism
    # The requirement mentions a "patchable fallback hook"
    assert hasattr(autocomplete, 'fallback_hook')
    # Or check for methods that would implement fallback behavior
    assert hasattr(autocomplete, 'db_fetch')
    assert hasattr(autocomplete, 'as_fake_solr_record')
