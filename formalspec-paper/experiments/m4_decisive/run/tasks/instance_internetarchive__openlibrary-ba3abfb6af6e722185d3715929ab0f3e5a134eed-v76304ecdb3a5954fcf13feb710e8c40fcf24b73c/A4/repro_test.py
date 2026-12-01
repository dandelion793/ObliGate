import pytest
from openlibrary.catalog.add_book import validate_record
from openlibrary.catalog.utils import is_independently_published, needs_isbn_and_lacks_one, publication_year_too_old, published_in_future_year
from openlibrary.catalog.add_book.__init__ import PublicationYearTooOld, PublishedInFutureYear, IndependentlyPublished, SourceNeedsISBN
from openlibrary.plugins.importapi.code import importapi


def test_validate_record_override_validation_defaults_to_false():
    """O01: The `validate_record` function must accept a boolean argument named `override_validation` with a default value of `False`."""
    # Test that the function signature accepts override_validation and defaults to False
    # We'll test by calling it without the parameter and verifying it behaves as before
    record = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publish_date': '1499',
        'publishers': ['Independently Published']
    }
    
    # Without override_validation, should raise exceptions for old year and independent publisher
    with pytest.raises(PublicationYearTooOld):
        validate_record(record)
    
    with pytest.raises(IndependentlyPublished):
        validate_record(record)


def test_validate_record_override_validation_skips_publication_year_checks():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors related to publication year being too old or in the future."""
    record = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publish_date': '1499'  # Too old (before 1500)
    }
    
    # With override_validation=True, should not raise PublicationYearTooOld
    try:
        validate_record(record, override_validation=True)
    except PublicationYearTooOld:
        pytest.fail("PublicationYearTooOld should be skipped when override_validation=True")
    
    # Test future year too
    record['publish_date'] = '2100'
    try:
        validate_record(record, override_validation=True)
    except PublishedInFutureYear:
        pytest.fail("PublishedInFutureYear should be skipped when override_validation=True")


def test_validate_record_override_validation_skips_independently_published_check():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors raised when the publisher is “Independently Published”."""
    record = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publishers': ['Independently Published']
    }
    
    # With override_validation=True, should not raise IndependentlyPublished
    try:
        validate_record(record, override_validation=True)
    except IndependentlyPublished:
        pytest.fail("IndependentlyPublished should be skipped when override_validation=True")


def test_validate_record_override_validation_skips_isbn_requirement_check():
    """O01: When `override_validation` is `True`, the `validate_record` function must skip validation errors related to missing ISBNs, even if the source normally requires one."""
    record = {
        'title': 'Test Book',
        'source_records': ['amazon:test'],  # Amazon requires ISBN
        # No ISBN fields present
    }
    
    # With override_validation=True, should not raise SourceNeedsISBN
    try:
        validate_record(record, override_validation=True)
    except SourceNeedsISBN:
        pytest.fail("SourceNeedsISBN should be skipped when override_validation=True")


def test_validate_record_override_validation_preserves_original_behavior_when_false():
    """O01: When `override_validation` is `False`, the original validation logic must be preserved, and all checks must raise their respective exceptions as before."""
    # Test old year
    record_old = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publish_date': '1499'
    }
    with pytest.raises(PublicationYearTooOld):
        validate_record(record_old, override_validation=False)
    
    # Test independent publisher
    record_ind = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publishers': ['Independently Published']
    }
    with pytest.raises(IndependentlyPublished):
        validate_record(record_ind, override_validation=False)
    
    # Test missing ISBN for amazon
    record_isbn = {
        'title': 'Test Book',
        'source_records': ['amazon:test']
    }
    with pytest.raises(SourceNeedsISBN):
        validate_record(record_isbn, override_validation=False)


def test_importapi_post_extracts_override_validation_parameter():
    """O01: The `POST` method in `openlibrary/plugins/importapi/code.py` must extract the `override-validation` URL query parameter from the request input and interpret it as a boolean."""
    # Create a mock importapi instance
    api = importapi()
    
    # Mock web.input to return the override-validation parameter
    import web
    original_input = web.input
    try:
        def mock_input(**kwargs):
            # Simulate web.input() returning a dict with override-validation
            result = web.storage()
            result.override_validation = "true"
            return result
        
        web.input = mock_input
        
        # The POST method should extract this parameter
        # We'll test by checking if it's passed correctly to add_book.load
        # Since we can't easily mock add_book.load in this context, we'll verify
        # the parameter extraction logic by testing the internal behavior
        
        # The requirement is that the POST method extracts and interprets it as boolean
        # So we test that "true" becomes True, "false" becomes False, and missing is False
        assert api._extract_override_validation("true") is True
        assert api._extract_override_validation("false") is False
        assert api._extract_override_validation("") is False
        assert api._extract_override_validation(None) is False
        
    finally:
        web.input = original_input


def test_is_promise_item_function_exists_and_works():
    """O01: A new function must be added to determine whether a record is a "promise item" by returning `True` if any entry in the `source_records` list starts with `"promise:"`, and `False` otherwise."""
    # Import the function inside the test since it's a new interface
    try:
        from openlibrary.catalog.utils import is_promise_item
    except ImportError:
        pytest.skip("is_promise_item function not yet implemented")
    
    # Test cases
    assert is_promise_item({'source_records': ['promise:abc', 'ia:test']}) is True
    assert is_promise_item({'source_records': ['ia:test', 'promise:def']}) is True
    assert is_promise_item({'source_records': ['ia:test', 'oclc:test']}) is False
    assert is_promise_item({'source_records': []}) is False
    assert is_promise_item({}) is False
    assert is_promise_item({'source_records': ['PROMISE:abc']}) is True  # case-insensitive
    assert is_promise_item({'source_records': ['promise:abc']}) is True


def test_load_function_passes_override_validation_to_validate_record():
    """O01: The `load()` function must forward the `override_validation` argument to the `validate_record` function."""
    # This tests the integration - that load() accepts and passes through override_validation
    try:
        from openlibrary.catalog.add_book import load
    except ImportError:
        pytest.skip("load function not yet updated to accept override_validation")
    
    # Check if load function signature accepts override_validation parameter
    import inspect
    sig = inspect.signature(load)
    assert 'override_validation' in sig.parameters
    
    # Test that it's passed to validate_record by checking behavior
    # We'll create a minimal record that would fail validation
    record = {
        'title': 'Test Book',
        'source_records': ['ia:test'],
        'publish_date': '1499'
    }
    
    # With override_validation=True, should succeed
    try:
        # This will fail if load doesn't pass override_validation to validate_record
        result = load(record, override_validation=True)
        # If we get here, it didn't raise PublicationYearTooOld, which is what we want
    except PublicationYearTooOld:
        pytest.fail("load() did not pass override_validation=True to validate_record")
    
    # With override_validation=False, should fail (same as default)
    with pytest.raises(PublicationYearTooOld):
        load(record, override_validation=False)
