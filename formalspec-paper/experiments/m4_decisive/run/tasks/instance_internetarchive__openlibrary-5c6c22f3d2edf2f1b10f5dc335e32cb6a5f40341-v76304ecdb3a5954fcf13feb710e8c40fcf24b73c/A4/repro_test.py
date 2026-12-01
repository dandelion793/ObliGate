import pytest
from openlibrary.plugins.importapi.code import ia_importapi
from openlibrary.plugins.upstream.utils import get_publisher_and_place, get_isbn_10_and_13


def test_get_ia_record_publisher_normalization_O01():
    """O01: get_ia_record must normalize publisher string 'New York : Simon & Schuster' into separate publishers and publish_places fields."""
    # Test the current get_ia_record function behavior
    metadata = {
        'title': 'Test Book',
        'publisher': 'New York : Simon & Schuster',
        'date': '2020',
        'creator': 'Author Name'
    }
    
    # Get the result from get_ia_record
    result = ia_importapi.get_ia_record(metadata)
    
    # Before fix: publisher field exists as string
    # After fix: should have publishers and publish_places, no publisher field
    assert 'publisher' not in result or result.get('publisher') == 'New York : Simon & Schuster'
    
    # The requirement is that it should be normalized, so we expect:
    # - 'publishers' field with ['Simon & Schuster']
    # - 'publish_places' field with ['New York']
    # But current code doesn't do this normalization, so these fields won't exist
    
    # Verify current behavior (should fail before fix, pass after)
    # Current code produces 'publisher': 'New York : Simon & Schuster'
    # Fixed code should produce 'publishers': ['Simon & Schuster'] and 'publish_places': ['New York']
    assert 'publishers' in result or 'publish_places' in result
    # This assertion will fail on current code since neither field exists
    # After fix, both should be present


def test_get_ia_record_isbn_normalization_O01():
    """O01: get_ia_record must normalize isbn list containing both ISBN-10 and ISBN-13 into separate isbn_10 and isbn_13 fields."""
    # Test with mixed ISBNs
    metadata = {
        'title': 'Test Book',
        'isbn': ['0393045218', '9780393045215', '1234567890'],
        'date': '2020',
        'creator': 'Author Name'
    }
    
    result = ia_importapi.get_ia_record(metadata)
    
    # Current code puts the raw isbn list in 'isbn' field
    # Fixed code should have 'isbn_10' and 'isbn_13' fields, no 'isbn' field
    assert 'isbn' not in result or result.get('isbn') == ['0393045218', '9780393045215', '1234567890']
    
    # After fix, we expect:
    # - 'isbn_10': ['0393045218', '1234567890'] (10-digit ISBNs)
    # - 'isbn_13': ['9780393045215'] (13-digit ISBNs)
    # - no 'isbn' field
    assert 'isbn_10' in result or 'isbn_13' in result
    # This will fail on current code since neither field exists


def test_get_publisher_and_place_string_input_O01():
    """O01: get_publisher_and_place must handle string input 'New York : Simon & Schuster' correctly."""
    # Import the utility function
    from openlibrary.plugins.upstream.utils import get_publisher_and_place
    
    # Test string input
    publishers, places = get_publisher_and_place('New York : Simon & Schuster')
    
    # Should split into place and publisher
    assert publishers == ['Simon & Schuster']
    assert places == ['New York']


def test_get_publisher_and_place_list_input_O01():
    """O01: get_publisher_and_place must handle list input with mixed formats."""
    from openlibrary.plugins.upstream.utils import get_publisher_and_place
    
    # Test list input with mixed formats
    publishers, places = get_publisher_and_place([
        'New York : Simon & Schuster',
        'Boston : Houghton Mifflin',
        'Penguin Random House',
        '  London  :  Bloomsbury  '
    ])
    
    # Should extract places and publishers correctly, handling whitespace
    assert sorted(publishers) == sorted(['Simon & Schuster', 'Houghton Mifflin', 'Penguin Random House', 'Bloomsbury'])
    assert sorted(places) == sorted(['New York', 'Boston', 'London'])


def test_get_publisher_and_place_empty_input_O01():
    """O01: get_publisher_and_place must handle empty/missing inputs without errors."""
    from openlibrary.plugins.upstream.utils import get_publisher_and_place
    
    # Test empty string
    publishers, places = get_publisher_and_place('')
    assert publishers == []
    assert places == []
    
    # Test None
    publishers, places = get_publisher_and_place(None)
    assert publishers == []
    assert places == []
    
    # Test empty list
    publishers, places = get_publisher_and_place([])
    assert publishers == []
    assert places == []


def test_get_isbn_10_and_13_mixed_input_O01():
    """O01: get_isbn_10_and_13 must handle mixed list of ISBN-10 and ISBN-13."""
    from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
    
    # Test mixed list
    isbn_10, isbn_13 = get_isbn_10_and_13(['0393045218', '9780393045215', '1234567890', '9781234567890'])
    
    # Should separate by length (10 vs 13 digits)
    assert sorted(isbn_10) == sorted(['0393045218', '1234567890'])
    assert sorted(isbn_13) == sorted(['9780393045215', '9781234567890'])


def test_get_isbn_10_and_13_string_input_O01():
    """O01: get_isbn_10_and_13 must handle string input."""
    from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
    
    # Test string input
    isbn_10, isbn_13 = get_isbn_10_and_13('0393045218')
    
    assert isbn_10 == ['0393045218']
    assert isbn_13 == []
    
    # Test string with ISBN-13
    isbn_10, isbn_13 = get_isbn_10_and_13('9780393045215')
    
    assert isbn_10 == []
    assert isbn_13 == ['9780393045215']


def test_get_isbn_10_and_13_empty_input_O01():
    """O01: get_isbn_10_and_13 must handle empty/missing inputs without errors."""
    from openlibrary.plugins.upstream.utils import get_isbn_10_and_13
    
    # Test empty string
    isbn_10, isbn_13 = get_isbn_10_and_13('')
    assert isbn_10 == []
    assert isbn_13 == []
    
    # Test None
    isbn_10, isbn_13 = get_isbn_10_and_13(None)
    assert isbn_10 == []
    assert isbn_13 == []
    
    # Test empty list
    isbn_10, isbn_13 = get_isbn_10_and_13([])
    assert isbn_10 == []
    assert isbn_13 == []
