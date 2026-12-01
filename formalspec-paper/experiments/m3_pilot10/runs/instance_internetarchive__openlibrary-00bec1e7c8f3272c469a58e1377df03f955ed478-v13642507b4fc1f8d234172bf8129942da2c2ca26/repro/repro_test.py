import pytest

from pydantic import ValidationError

from openlibrary.plugins.importapi.import_validator import import_validator, Author


def test_validate_returns_true_if_record_meets_complete_criteria():
    """The decision to accept a record rests with `import_validator.validate(data: dict[str, Any]) -> bool`, which should return `True` if the record meets at least one of the defined criteria and should raise `pydantic.ValidationError` if it meets none."""
    validator = import_validator()
    
    # Complete record: title, authors, publish_date, publishers, source_records all present and valid
    complete_record = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "authors": [{"name": "Tom Robbins"}],
        "publishers": ["Harper Collins"],
        "publish_date": "December 2018"
    }
    
    assert validator.validate(complete_record) is True


def test_validate_returns_true_if_record_meets_differentiable_criteria():
    """A record is differentiable only if `title` is non-empty, `source_records` contains at least one non-empty element, and at least one of the strong identifiers `isbn_10`, `isbn_13`, or `lccn` is present with a non-empty list."""
    validator = import_validator()
    
    # Differentiable record: title, source_records, and at least one strong identifier
    differentiable_record = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "isbn_13": ["9780520246374"]
    }
    
    assert validator.validate(differentiable_record) is True


def test_validate_raises_validation_error_if_neither_criteria_is_met():
    """If both criteria fail, `validate` must raise the first `ValidationError` encountered; if either criterion passes, `validate` must return `True`."""
    validator = import_validator()
    
    # Record missing title and source_records - fails both criteria
    invalid_record = {
        "isbn_13": ["9780520246374"]
    }
    
    with pytest.raises(ValidationError):
        validator.validate(invalid_record)


def test_validate_accepts_record_with_title_source_records_and_isbn_10():
    """The set of recognized strong identifiers must be exactly `{isbn_10, isbn_13, lccn}`, and only these qualify for the differentiable criterion."""
    validator = import_validator()
    
    # Differentiable record with isbn_10
    record_with_isbn_10 = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "isbn_10": ["0520246374"]
    }
    
    assert validator.validate(record_with_isbn_10) is True


def test_validate_accepts_record_with_title_source_records_and_isbn_13():
    """The set of recognized strong identifiers must be exactly `{isbn_10, isbn_13, lccn}`, and only these qualify for the differentiable criterion."""
    validator = import_validator()
    
    # Differentiable record with isbn_13
    record_with_isbn_13 = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "isbn_13": ["9780520246374"]
    }
    
    assert validator.validate(record_with_isbn_13) is True


def test_validate_accepts_record_with_title_source_records_and_lccn():
    """The set of recognized strong identifiers must be exactly `{isbn_10, isbn_13, lccn}`, and only these qualify for the differentiable criterion."""
    validator = import_validator()
    
    # Differentiable record with lccn
    record_with_lccn = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "lccn": ["2005048923"]
    }
    
    assert validator.validate(record_with_lccn) is True


def test_validate_rejects_record_with_title_source_records_but_no_strong_identifier():
    """A record is differentiable only if `title` is non-empty, `source_records` contains at least one non-empty element, and at least one of the strong identifiers `isbn_10`, `isbn_13`, or `lccn` is present with a non-empty list."""
    validator = import_validator()
    
    # Record has title and source_records but no strong identifier
    incomplete_record = {
        "title": "Beowulf",
        "source_records": ["key:value"]
    }
    
    with pytest.raises(ValidationError):
        validator.validate(incomplete_record)


def test_validate_attempts_complete_criterion_first_then_differentiable():
    """The validation in `validate` must first attempt the full record criterion and, if it fails, attempt the differentiable record criterion."""
    validator = import_validator()
    
    # This record is missing publishers (so fails complete criterion) but has isbn_13 (so passes differentiable)
    # Should pass because differentiable criterion is attempted after complete fails
    partial_record = {
        "title": "Beowulf",
        "source_records": ["key:value"],
        "authors": [{"name": "Tom Robbins"}],
        "publish_date": "December 2018",
        "isbn_13": ["9780520246374"]
    }
    
    assert validator.validate(partial_record) is True
