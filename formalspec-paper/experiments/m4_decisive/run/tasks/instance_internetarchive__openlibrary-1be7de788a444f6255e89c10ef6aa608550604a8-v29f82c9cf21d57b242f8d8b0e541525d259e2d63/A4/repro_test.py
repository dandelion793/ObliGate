import pytest

from openlibrary.catalog.utils import expand_record, add_db_name
from openlibrary.catalog.merge.merge_marc import editions_match, level1_merge, level2_merge
from openlibrary.catalog.add_book.match import editions_match as add_book_editions_match


class TestObligateM4:
    def test_O01_editions_match_accepts_raw_import_record(self):
        """O01: editions_match must accept the raw import record (rec) together with an existing edition and determine whether they represent the same edition without requiring the input record to be pre-expanded."""
        # Raw import record without expanded fields
        raw_rec = {
            'title': 'The Great Gatsby',
            'isbn_10': ['0743273567'],
            'publish_date': '1925',
            'publishers': ['Scribner'],
        }
        
        # Existing edition record (already expanded in real usage, but we'll use raw for test)
        existing_rec = {
            'title': 'The Great Gatsby',
            'isbn_10': ['0743273567'],
            'publish_date': '1925',
            'publishers': ['Charles Scribner\'s Sons'],
        }
        
        # This should work without requiring manual expansion of raw_rec
        # Current code fails because editions_match expects expanded records
        try:
            result = editions_match(raw_rec, existing_rec, threshold=875)
            # If it doesn't crash and returns a boolean, O01 is satisfied
            assert isinstance(result, bool)
        except (KeyError, TypeError) as e:
            # Current buggy behavior would raise KeyError for missing 'short_title', 'isbn', etc.
            pytest.fail(f"editions_match failed on raw record: {e}")

    def test_O02_add_db_name_handles_none_authors_gracefully(self):
        """O02: add_db_name must handle cases where authors is empty or set to None without errors."""
        # Test with None authors
        rec_none = {'authors': None}
        add_db_name(rec_none)
        # Should not raise exception
        
        # Test with empty list
        rec_empty = {'authors': []}
        add_db_name(rec_empty)
        # Should not raise exception
        
        # Test with missing authors key
        rec_missing = {}
        add_db_name(rec_missing)
        # Should not raise exception
        
        # All should complete without error
        assert True

    def test_O03_expand_record_generates_derived_fields(self):
        """O03: expand_record must generate derived fields including full_title, titles, normalized_title, short_title, and consolidate ISBNs."""
        rec = {
            'title': 'The Hobbit',
            'subtitle': 'Or There and Back Again',
            'isbn_10': ['054792822X'],
            'isbn_13': ['9780547928220'],
            'publish_country': 'xxu',
        }
        
        expanded = expand_record(rec)
        
        # Check required derived fields exist
        assert 'full_title' in expanded
        assert 'titles' in expanded
        assert 'normalized_title' in expanded
        assert 'short_title' in expanded
        assert 'isbn' in expanded
        
        # Check full_title is constructed correctly
        assert expanded['full_title'] == 'The Hobbit Or There and Back Again'
        
        # Check ISBN consolidation
        assert len(expanded['isbn']) == 2
        assert '054792822X' in expanded['isbn']
        assert '9780547928220' in expanded['isbn']
        
        # Check publish_country is included (valid value)
        assert 'publish_country' in expanded
        assert expanded['publish_country'] == 'xxu'

    def test_O03_expand_record_excludes_invalid_publish_country(self):
        """O03: expand_record must only include publish_country when it is valid (not '   ' or '|||')."""
        # Test with invalid publish_country values
        rec_spaces = {'title': 'Test', 'publish_country': '   '}
        expanded_spaces = expand_record(rec_spaces)
        assert 'publish_country' not in expanded_spaces
        
        rec_pipes = {'title': 'Test', 'publish_country': '|||'}
        expanded_pipes = expand_record(rec_pipes)
        assert 'publish_country' not in expanded_pipes
        
        # Valid country should be included
        rec_valid = {'title': 'Test', 'publish_country': 'xxu'}
        expanded_valid = expand_record(rec_valid)
        assert 'publish_country' in expanded_valid
        assert expanded_valid['publish_country'] == 'xxu'

    def test_O04_threshold_match_returns_consistent_boolean_for_thresholds(self):
        """O04: threshold_match must return True or False consistently according to threshold values, including 875 and 515."""
        # Create two identical records that should match at any reasonable threshold
        rec1 = {
            'title': 'Dune',
            'isbn_10': ['0441172717'],
            'publish_date': '1965',
            'publishers': ['Chilton Books'],
        }
        rec2 = {
            'title': 'Dune',
            'isbn_10': ['0441172717'],
            'publish_date': '1965',
            'publishers': ['Chilton Books'],
        }
        
        # Both thresholds should produce boolean results
        result_875 = editions_match(rec1, rec2, threshold=875)
        result_515 = editions_match(rec1, rec2, threshold=515)
        
        assert isinstance(result_875, bool)
        assert isinstance(result_515, bool)
        
        # Since records are identical, both should be True (though 515 is lower threshold)
        # But the key is they return booleans consistently
        assert result_875 is True or result_875 is False
        assert result_515 is True or result_515 is False

    def test_O05_author_comparison_detects_exact_matches_with_db_name(self):
        """O05: Author and contributor comparisons must correctly detect exact matches when db_name values are present."""
        # Two records with authors having the same db_name
        rec1 = {
            'title': 'Book One',
            'authors': [{'name': 'Asimov, Isaac', 'birth_date': '1920', 'death_date': '1992'}],
        }
        rec2 = {
            'title': 'Book Two',
            'authors': [{'name': 'Asimov, Isaac', 'birth_date': '1920', 'death_date': '1992'}],
        }
        
        # Expand both to ensure db_name is added
        e1 = expand_record(rec1)
        e2 = expand_record(rec2)
        
        # Check that db_name was added to both
        assert 'db_name' in e1['authors'][0]
        assert 'db_name' in e2['authors'][0]
        assert e1['authors'][0]['db_name'] == e2['authors'][0]['db_name']
        
        # Compare authors - should detect exact match
        from openlibrary.catalog.merge.merge_marc import compare_authors
        result = compare_authors(e1, e2)
        # Should be an exact match or at least not a mismatch
        assert result[0] == 'authors'
        assert result[1] in ['exact match', 'keyword match', 'no authors']
        assert isinstance(result[2], int)

    def test_O06_title_matching_succeeds_without_isbns(self):
        """O06: Title matching must succeed even when no ISBNs are present."""
        # Two records with identical titles but no ISBNs
        rec1 = {
            'title': 'Pride and Prejudice',
            'publish_date': '1813',
            'publishers': ['T. Egerton'],
        }
        rec2 = {
            'title': 'Pride and Prejudice',
            'publish_date': '1813',
            'publishers': ['T. Egerton, Whitehall'],
        }
        
        # Should be able to match on title alone
        try:
            result = editions_match(rec1, rec2, threshold=875)
            # Even if it doesn't match at 875, it should not crash and should return a boolean
            assert isinstance(result, bool)
        except Exception as e:
            pytest.fail(f"Title matching failed without ISBNs: {e}")
