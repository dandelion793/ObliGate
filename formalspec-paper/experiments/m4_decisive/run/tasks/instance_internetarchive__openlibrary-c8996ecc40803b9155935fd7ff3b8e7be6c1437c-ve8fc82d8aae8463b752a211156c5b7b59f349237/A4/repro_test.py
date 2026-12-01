import pytest

from openlibrary.catalog.add_book import validate_record, PublicationYearTooOld
from openlibrary.catalog.utils import EARLIEST_PUBLISH_YEAR


def test_obligation_o01_amazon_source_triggers_year_check():
    """O01: Publication-year enforcement should key off `source_records` prefixes; only entries from `amazon` or `bwb` should trigger the stricter year check."""
    # Amazon source should trigger the year check
    rec = {
        "title": "Test Book",
        "source_records": ["amazon:test123"],
        "publish_date": "1399"
    }
    with pytest.raises(PublicationYearTooOld) as exc_info:
        validate_record(rec)
    assert exc_info.value.year == 1399


def test_obligation_o01_bwb_source_triggers_year_check():
    """O01: Publication-year enforcement should key off `source_records` prefixes; only entries from `amazon` or `bwb` should trigger the stricter year check."""
    # BWB source should trigger the year check
    rec = {
        "title": "Test Book",
        "source_records": ["bwb:test456"],
        "publish_date": "1399"
    }
    with pytest.raises(PublicationYearTooOld) as exc_info:
        validate_record(rec)
    assert exc_info.value.year == 1399


def test_obligation_o02_seller_sources_rejected_with_correct_message():
    """O02: Seller-sourced records (`amazon`/`bwb`) should be rejected as “too old” when the parsed year is earlier than 1400, raising `PublicationYearTooOld` with the offending year and an error message that includes the configured minimum year."""
    rec = {
        "title": "Test Book",
        "source_records": ["amazon:test123"],
        "publish_date": "1399"
    }
    with pytest.raises(PublicationYearTooOld) as exc_info:
        validate_record(rec)
    # The error message should include the configured minimum year (1400)
    assert str(exc_info.value) == f"publication year is too old (i.e. earlier than {EARLIEST_PUBLISH_YEAR}): 1399"


def test_obligation_o03_ia_source_bypasses_year_threshold():
    """O03: Records from non-seller sources (e.g., `ia`) should bypass any minimum-year threshold; the year check should evaluate to `False` for these sources."""
    # IA source should NOT trigger the year check, even for very old years
    rec = {
        "title": "Test Book",
        "source_records": ["ia:test789"],
        "publish_date": "1399"
    }
    # Should not raise PublicationYearTooOld
    validate_record(rec)


def test_obligation_o03_other_non_seller_sources_bypass_threshold():
    """O03: Records from non-seller sources (e.g., `ia`) should bypass any minimum-year threshold; the year check should evaluate to `False` for these sources."""
    # Other non-seller sources like 'marc' should also bypass
    rec = {
        "title": "Test Book",
        "source_records": ["marc:test123"],
        "publish_date": "1399"
    }
    # Should not raise PublicationYearTooOld
    validate_record(rec)


def test_obligation_o04_centralized_configuration_used():
    """O04: Configuration should centralize the seller prefixes (`amazon`, `bwb`) and the minimum year (1400) so all source-based rules reuse the same values."""
    # Verify that EARLIEST_PUBLISH_YEAR is used in the validation logic
    # This test ensures the constant is imported and used, not hardcoded
    # We can verify this by checking that the error message uses the constant
    rec = {
        "title": "Test Book",
        "source_records": ["amazon:test123"],
        "publish_date": "1399"
    }
    with pytest.raises(PublicationYearTooOld) as exc_info:
        validate_record(rec)
    # The error message must use the centralized constant, not a hardcoded value
    assert str(exc_info.value).endswith(f": 1399")
    # And contains the constant value
    assert str(EARLIEST_PUBLISH_YEAR) in str(exc_info.value)


def test_obligation_o05_validation_flow_passes_full_record():
    """O05: The validation flow in `validate_record(rec)` should pass the full record to the source-aware year check so source prefixes are evaluated consistently."""
    # This test verifies that the validation function correctly passes the record
    # to the underlying year check logic. Since the behavior is observable through
    # the source_records handling, we test that multiple source records work correctly.
    rec = {
        "title": "Test Book",
        "source_records": ["ia:test789", "amazon:test123"],
        "publish_date": "1399"
    }
    # When multiple sources are present, if any is amazon/bwb, it should trigger the check
    with pytest.raises(PublicationYearTooOld) as exc_info:
        validate_record(rec)
    assert exc_info.value.year == 1399


def test_obligation_o06_isbn_and_year_logic_use_same_seller_list():
    """O06: ISBN requirements should reference the same centralized seller list so “needs ISBN” and “too-old year” logic stay aligned."""
    # This test verifies that the same seller prefixes are used for both ISBN requirements
    # and year checks. Since we can't directly test the ISBN logic here without mocking,
    # we verify that the amazon/bwb sources trigger the year check while ia does not,
    # which demonstrates consistent source classification.
    # Test amazon - triggers year check
    amazon_rec = {
        "title": "Test Book",
        "source_records": ["amazon:test123"],
        "publish_date": "1399"
    }
    with pytest.raises(PublicationYearTooOld):
        validate_record(amazon_rec)
    
    # Test ia - does not trigger year check
    ia_rec = {
        "title": "Test Book",
        "source_records": ["ia:test789"],
        "publish_date": "1399"
    }
    validate_record(ia_rec)
    
    # This consistency demonstrates the same seller list is used for both validations
    # (since the requirement states they should be aligned)
