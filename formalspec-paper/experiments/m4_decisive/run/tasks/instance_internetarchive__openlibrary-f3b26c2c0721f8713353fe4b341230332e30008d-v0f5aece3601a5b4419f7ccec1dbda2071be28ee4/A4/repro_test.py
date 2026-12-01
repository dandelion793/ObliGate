import pytest
from pydantic import ValidationError

# Import the new classes and functions that will be introduced
# These imports will be attempted inside test functions to avoid collection failures
# if the modules don't exist yet in the current codebase


def test_complete_book_class_exists():
    """O01: A new class `CompleteBook` must be implemented to represent a fully importable book record."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        assert CompleteBook is not None
    except ImportError:
        pytest.fail("CompleteBook class not found - O01 not implemented")


def test_strong_identifier_book_class_exists():
    """O02: A new class `StrongIdentifierBook` must be implemented to represent a book with a title, a strong identifier, and `source_records`."""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        assert StrongIdentifierBook is not None
    except ImportError:
        pytest.fail("StrongIdentifierBook class not found - O02 not implemented")


def test_complete_book_requires_minimal_fields():
    """O05: A minimal complete record must include `title`, `authors`, `publishers`, `publish_date`, and `source_records` with valid non-empty values."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        from openlibrary.plugins.importapi.import_validator import Author
        
        # Valid minimal complete record
        valid_data = {
            "title": "Test Book",
            "authors": [{"name": "Author Name"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        # This should pass validation
        CompleteBook.model_validate(valid_data)
        
        # Test missing required fields
        for field in ["title", "authors", "publishers", "publish_date", "source_records"]:
            invalid_data = valid_data.copy()
            del invalid_data[field]
            with pytest.raises(ValidationError):
                CompleteBook.model_validate(invalid_data)
                
    except ImportError:
        pytest.fail("CompleteBook class not found - O05 not implemented")
    except Exception as e:
        # If the class exists but validation fails differently, let it propagate
        raise e


def test_strong_identifier_book_requires_strong_identifier():
    """O06: A minimal differentiable strong record must include `title`, `source_records`, and at least one strong identifier among `isbn_10`, `isbn_13`, or `lccn`."""
    try:
        from openlibrary.plugins.importapi.import_validator import StrongIdentifierBook
        
        # Valid minimal strong identifier record
        valid_data = {
            "title": "Test Book",
            "source_records": ["source:123"],
            "isbn_13": ["9780123456789"]
        }
        
        # This should pass validation
        StrongIdentifierBook.model_validate(valid_data)
        
        # Test without any strong identifier
        invalid_data = {
            "title": "Test Book",
            "source_records": ["source:123"]
        }
        with pytest.raises(ValidationError) as exc_info:
            StrongIdentifierBook.model_validate(invalid_data)
        
        # Check error message mentions at least one of the required identifiers
        error_msg = str(exc_info.value)
        assert "isbn_10" in error_msg or "isbn_13" in error_msg or "lccn" in error_msg
        
    except ImportError:
        pytest.fail("StrongIdentifierBook class not found - O06 not implemented")
    except Exception as e:
        raise e


def test_remove_invalid_dates_pre_validation():
    """O07: Records with `publish_date` values in `["1900", "January 1, 1900", "1900-01-01", "01-01-1900", "????"]` must have the `publish_date` removed prior to validation."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        from openlibrary.plugins.importapi.import_validator import remove_invalid_dates
        
        # Test that invalid dates are removed before validation
        # First test that the function works directly
        invalid_dates = ["1900", "January 1, 1900", "1900-01-01", "01-01-1900", "????"]
        
        for invalid_date in invalid_dates:
            values = {"publish_date": invalid_date}
            cleaned = remove_invalid_dates(values)
            assert "publish_date" not in cleaned or cleaned["publish_date"] is None
            
        # Test that CompleteBook validation fails when publish_date is invalid
        # but passes when it's removed (so the field becomes optional)
        valid_base = {
            "title": "Test Book",
            "authors": [{"name": "Author Name"}],
            "publishers": ["Publisher"],
            "source_records": ["source:123"]
        }
        
        # With invalid date, it should still validate because date gets removed
        for invalid_date in invalid_dates:
            data_with_invalid_date = valid_base.copy()
            data_with_invalid_date["publish_date"] = invalid_date
            # Should pass because publish_date is removed pre-validation
            CompleteBook.model_validate(data_with_invalid_date)
            
    except ImportError:
        pytest.fail("CompleteBook or remove_invalid_dates not found - O07 not implemented")
    except Exception as e:
        raise e


def test_remove_invalid_authors_pre_validation():
    """O08: Records with author names in `["unknown", "n/a"]` (case insensitive) must have those authors removed prior to validation."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        from openlibrary.plugins.importapi.import_validator import remove_invalid_authors
        from openlibrary.plugins.importapi.import_validator import Author
        
        # Test that invalid authors are removed before validation
        invalid_names = ["unknown", "Unknown", "UNKNOWN", "n/a", "N/A", "n/a"]
        
        for invalid_name in invalid_names:
            values = {"authors": [{"name": invalid_name}]}
            cleaned = remove_invalid_authors(values)
            # After cleaning, authors list should be empty
            assert len(cleaned["authors"]) == 0
            
        # Test that CompleteBook validation works with mixed valid/invalid authors
        valid_base = {
            "title": "Test Book",
            "authors": [{"name": "Valid Author"}, {"name": "unknown"}, {"name": "N/A"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        # Should pass because invalid authors are removed, leaving at least one valid author
        CompleteBook.model_validate(valid_base)
        
        # Test case with only invalid authors - should fail because authors list becomes empty
        only_invalid_authors = {
            "title": "Test Book",
            "authors": [{"name": "unknown"}, {"name": "N/A"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(only_invalid_authors)
            
    except ImportError:
        pytest.fail("CompleteBook or remove_invalid_authors not found - O08 not implemented")
    except Exception as e:
        raise e


def test_author_structure_validation():
    """O04: Author entries must be dictionaries with a `"name"` key whose value is a string; any author not conforming to this structure should be treated as invalid and removed prior to validation."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        
        # Valid author structure
        valid_data = {
            "title": "Test Book",
            "authors": [{"name": "Author Name"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        CompleteBook.model_validate(valid_data)
        
        # Invalid author structures should be removed or cause validation failure
        # Author without name key
        invalid_author_no_name = {
            "title": "Test Book",
            "authors": [{"not_name": "Author Name"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        # This should fail validation because after removing invalid authors, no valid authors remain
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(invalid_author_no_name)
            
        # Author with name as non-string
        invalid_author_non_string = {
            "title": "Test Book",
            "authors": [{"name": 123}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(invalid_author_non_string)
            
    except ImportError:
        pytest.fail("CompleteBook not found - O04 not implemented")
    except Exception as e:
        raise e


def test_list_validation_rules():
    """O03: Lists such as `authors` and `source_records` must not be empty, and each element in the list must be a non-empty string; if a list is empty or contains an empty string, the record should fail validation."""
    try:
        from openlibrary.plugins.importapi.import_validator import CompleteBook
        
        valid_base = {
            "title": "Test Book",
            "authors": [{"name": "Author Name"}],
            "publishers": ["Publisher"],
            "publish_date": "2020",
            "source_records": ["source:123"]
        }
        
        # Test empty authors list
        empty_authors = valid_base.copy()
        empty_authors["authors"] = []
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(empty_authors)
            
        # Test empty source_records list
        empty_source = valid_base.copy()
        empty_source["source_records"] = []
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(empty_source)
            
        # Test authors with empty name
        authors_with_empty_name = valid_base.copy()
        authors_with_empty_name["authors"] = [{"name": ""}]
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(authors_with_empty_name)
            
        # Test source_records with empty string
        source_with_empty = valid_base.copy()
        source_with_empty["source_records"] = [""]
        with pytest.raises(ValidationError):
            CompleteBook.model_validate(source_with_empty)
            
    except ImportError:
        pytest.fail("CompleteBook not found - O03 not implemented")
    except Exception as e:
        raise e
