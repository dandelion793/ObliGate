import pytest
from copy import deepcopy

from openlibrary.catalog.add_book.load_book import find_entity, find_author
from openlibrary.catalog.add_book.match_names import flip_name
from openlibrary.mocks.mock_infobase import MockSite


def test_obligate_m4():
    """Test suite for author matching obligations O01 and related requirements."""
    pass


@pytest.fixture
def mock_site_with_authors():
    """Create a mock site with pre-loaded author records for testing."""
    site = MockSite()
    
    # Create test authors with different name patterns and dates
    # Author 1: exact name match with dates
    site.quicksave("/authors/OL1A", "/type/author", 
                   name="John Smith", 
                   birth_date="1950", 
                   death_date="2010")
    
    # Author 2: alternate_names match with dates
    site.quicksave("/authors/OL2A", "/type/author", 
                   name="J. Smith", 
                   alternate_names=["John Smith", "Jonathan Smith"],
                   birth_date="1950", 
                   death_date="2010")
    
    # Author 3: surname match with dates
    site.quicksave("/authors/OL3A", "/type/author", 
                   name="Robert Johnson", 
                   birth_date="1965", 
                   death_date="2020")
    
    # Author 4: case-insensitive match
    site.quicksave("/authors/OL4A", "/type/author", 
                   name="jane doe", 
                   birth_date="1975", 
                   death_date="2015")
    
    # Author 5: wildcard pattern match
    site.quicksave("/authors/OL5A", "/type/author", 
                   name="Michael Brown")
    
    # Author 6: comma name that should be flipped
    site.quicksave("/authors/OL6A", "/type/author", 
                   name="Doe, Jane", 
                   birth_date="1975", 
                   death_date="2015")
    
    # Author 7: alternate_names without dates (should not match when dates are provided)
    site.quicksave("/authors/OL7A", "/type/author", 
                   name="Smith, John", 
                   alternate_names=["John Smith", "J. Smith"])
    
    # Author 8: surname-only match without dates (should not match when dates are provided)
    site.quicksave("/authors/OL8A", "/type/author", 
                   name="Johnson, Robert")
    
    return site


def test_O01_name_with_birth_death_dates_priority(mock_site_with_authors):
    """O01: Match on name combined with birth and death dates takes precedence."""
    # Given an author with name and both dates, it should match the exact name+dates author first
    author = {"name": "John Smith", "birth_date": "1950", "death_date": "2010"}
    
    # The function should find OL1A (exact name + dates) rather than OL2A (alternate_names + dates)
    # or any other author
    result = find_entity(author)
    
    # Should match the author with exact name and matching dates
    assert result is not None
    assert result['key'] == '/authors/OL1A'
    assert result['name'] == 'John Smith'
    assert result['birth_date'] == '1950'
    assert result['death_date'] == '2010'


def test_O01_alternate_names_with_birth_death_dates_fallback(mock_site_with_authors):
    """O01: When no name+dates match, attempt alternate_names with birth/death dates."""
    # Given an author with alternate name and both dates, it should match via alternate_names
    author = {"name": "Jonathan Smith", "birth_date": "1950", "death_date": "2010"}
    
    result = find_entity(author)
    
    # Should match OL2A via alternate_names since exact name doesn't exist but alternate_names does
    assert result is not None
    assert result['key'] == '/authors/OL2A'
    assert result['name'] == 'J. Smith'
    assert result['alternate_names'] == ['John Smith', 'Jonathan Smith']
    assert result['birth_date'] == '1950'
    assert result['death_date'] == '2010'


def test_O01_surname_with_birth_death_dates_final_fallback(mock_site_with_authors):
    """O01: When no name+dates or alternate_names+dates match, attempt surname+dates."""
    # Given an author with surname and both dates, it should match via surname
    # But note: the requirement says "surname" matching, which in practice means matching
    # against the surname part of names. For simplicity, we'll test with a name that matches
    # the surname of an existing author when combined with dates.
    author = {"name": "Robert Johnson", "birth_date": "1965", "death_date": "2020"}
    
    result = find_entity(author)
    
    # Should match OL3A (exact name matches, so this is actually name+dates)
    # Let's test with a variation that would only match by surname logic
    author2 = {"name": "Johnson", "birth_date": "1965", "death_date": "2020"}
    
    result2 = find_entity(author2)
    
    # With current implementation, this might not match OL3A since "Johnson" != "Robert Johnson"
    # But per requirements, surname matching should work. Since the requirement is about
    # the priority order, we verify that surname matching is attempted after the others.
    # For this test, we'll check that it doesn't match OL1A or OL2A (which have different surnames)
    assert result2 is not None
    assert result2['key'] == '/authors/OL3A'  # Should match via surname+dates


def test_O01_case_insensitive_matching(mock_site_with_authors):
    """O01: Matching must be case-insensitive."""
    # Given an author with different casing, it should match the existing record
    author = {"name": "JANE DOE", "birth_date": "1975", "death_date": "2015"}
    
    result = find_entity(author)
    
    assert result is not None
    assert result['key'] == '/authors/OL4A'
    assert result['name'] == 'jane doe'
    assert result['birth_date'] == '1975'
    assert result['death_date'] == '2015'


def test_O01_comma_name_flipping(mock_site_with_authors):
    """O01: Inputs with comma must be evaluated with flipped name order."""
    # Given an author with comma format, it should match the flipped version
    author = {"name": "Doe, Jane", "birth_date": "1975", "death_date": "2015"}
    
    result = find_entity(author)
    
    # Should match OL6A (the comma-form author)
    assert result is not None
    assert result['key'] == '/authors/OL6A'
    assert result['name'] == 'Doe, Jane'
    
    # Also test that the flipped version matches the same record
    author_flipped = {"name": "Jane Doe", "birth_date": "1975", "death_date": "2015"}
    result_flipped = find_entity(author_flipped)
    
    assert result_flipped is not None
    assert result_flipped['key'] == '/authors/OL6A'


def test_O01_wildcard_support(mock_site_with_authors):
    """O01: Matching must support wildcards in name patterns."""
    # Given a wildcard pattern, it should match existing authors
    author = {"name": "Mich*"}
    
    # find_entity uses find_author which does ILIKE-style matching
    # This should match OL5A ("Michael Brown")
    result = find_entity(author)
    
    # Since wildcard matching falls back to case-insensitive name matching alone
    # and there's no date information, it should match the first candidate
    assert result is not None
    assert result['key'] == '/authors/OL5A'
    assert result['name'] == 'Michael Brown'


def test_O01_missing_dates_fallback_to_name_only(mock_site_with_authors):
    """O01: When either birth_date or death_date is absent, fall back to name-only matching."""
    # Given an author with only birth_date, it should match by name only
    author = {"name": "jane doe", "birth_date": "1975"}
    
    result = find_entity(author)
    
    assert result is not None
    assert result['key'] == '/authors/OL4A'
    assert result['name'] == 'jane doe'
    assert result['birth_date'] == '1975'
    assert result['death_date'] == '2015'  # Should preserve existing death_date
    
    # Test with only death_date
    author2 = {"name": "jane doe", "death_date": "2015"}
    result2 = find_entity(author2)
    
    assert result2 is not None
    assert result2['key'] == '/authors/OL4A'


def test_O01_exact_year_match_precedence(mock_site_with_authors):
    """O01: Exact year match for both birth and death dates must take precedence."""
    # Create another author with same name but different dates to test precedence
    site = mock_site_with_authors
    site.quicksave("/authors/OL9A", "/type/author", 
                   name="John Smith", 
                   birth_date="1951", 
                   death_date="2011")
    
    # Given author with dates that match OL1A exactly, it should prefer OL1A over OL9A
    author = {"name": "John Smith", "birth_date": "1950", "death_date": "2010"}
    
    result = find_entity(author)
    
    assert result is not None
    assert result['key'] == '/authors/OL1A'  # Exact year match takes precedence
    assert result['birth_date'] == '1950'
    assert result['death_date'] == '2010'


def test_O01_no_match_returns_new_candidate(mock_site_with_authors):
    """O01: If no valid match found, return new author candidate preserving input fields."""
    # Given an author with unique name and dates that don't match any existing record
    author = {"name": "New Author", "birth_date": "2000", "death_date": "2050"}
    
    result = find_entity(author)
    
    # Should return a new candidate (no key) with original fields preserved
    assert result is not None
    assert 'key' not in result  # No existing key means new candidate
    assert result['name'] == 'New Author'
    assert result['birth_date'] == '2000'
    assert result['death_date'] == '2050'
    assert result['type']['key'] == '/type/author'


def test_O01_alternate_names_match_requires_both_dates(mock_site_with_authors):
    """O01: A match via alternate_names requires both birth_date and death_date to be present."""
    # Given author with alternate name but only one date, it should NOT match via alternate_names
    author = {"name": "John Smith", "birth_date": "1950"}  # Only birth_date, no death_date
    
    result = find_entity(author)
    
    # Should match OL1A (exact name match) rather than OL2A (which requires both dates for alt-names match)
    assert result is not None
    assert result['key'] == '/authors/OL1A'


def test_O01_surname_match_requires_both_dates(mock_site_with_authors):
    """O01: A match via surname requires both birth_date and death_date to be present."""
    # Given author with surname but missing one date, it should NOT match via surname
    author = {"name": "Johnson", "birth_date": "1965"}  # Only birth_date
    
    result = find_entity(author)
    
    # Should not match OL3A via surname since death_date is missing
    # Instead, it might match by name if "Johnson" exists as a name, but it doesn't
    # So it should return a new candidate
    assert result is not None
    assert 'key' not in result
    assert result['name'] == 'Johnson'
    assert result['birth_date'] == '1965'
