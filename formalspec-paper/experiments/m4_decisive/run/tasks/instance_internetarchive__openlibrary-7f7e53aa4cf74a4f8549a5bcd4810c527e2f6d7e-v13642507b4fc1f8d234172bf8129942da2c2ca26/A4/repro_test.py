import pytest

from openlibrary.catalog.utils import InvalidLanguage, format_languages


def test_obligation_o01_iso639_1_to_marc():
    """O01: format_languages should accept ISO-639-1 2-letter codes and map them to the corresponding MARC 3-letter codes before returning the key."""
    # This should work after the fix - currently raises InvalidLanguage
    result = format_languages(["es"])
    assert len(result) == 1
    assert result[0]["key"] == "/languages/spa"


def test_obligation_o02_full_language_names():
    """O02: format_languages should accept full language names (English and native) and resolve them to the correct MARC 3-letter code."""
    # These should work after the fix - currently raise InvalidLanguage
    result_german = format_languages(["German"])
    assert len(result_german) == 1
    assert result_german[0]["key"] == "/languages/ger"
    
    result_deutsch = format_languages(["Deutsch"])
    assert len(result_deutsch) == 1
    assert result_deutsch[0]["key"] == "/languages/ger"


def test_obligation_o03_deduplication_preserves_order():
    """O03: format_languages should de-duplicate results when multiple inputs map to the same language, preserving the order of first occurrence."""
    # This should return only one entry after the fix, not two
    result = format_languages(["eng", "eng"])
    assert len(result) == 1
    assert result[0]["key"] == "/languages/eng"


def test_obligation_o01_o02_o03_combined():
    """O01, O02, O03: Combined test with ISO-639-1, English name, native name, and duplicates."""
    # All these refer to German language: "German" (English), "Deutsch" (native), "de" (ISO-639-1)
    # Should normalize all to "/languages/ger" and deduplicate to single entry
    result = format_languages(["German", "Deutsch", "de"])
    assert len(result) == 1
    assert result[0]["key"] == "/languages/ger"


def test_obligation_o01_case_insensitive_iso639_1():
    """O01: format_languages should handle ISO-639-1 codes case-insensitively."""
    # Should work for uppercase, lowercase, mixed case
    result_upper = format_languages(["ES"])
    assert len(result_upper) == 1
    assert result_upper[0]["key"] == "/languages/spa"
    
    result_mixed = format_languages(["Es"])
    assert len(result_mixed) == 1
    assert result_mixed[0]["key"] == "/languages/spa"


def test_obligation_o02_mixed_case_language_names():
    """O02: format_languages should handle full language names case-insensitively."""
    # Should work for various cases of "German" and "Spanish"
    result_german = format_languages(["GERMAN", "german", "German"])
    assert len(result_german) == 1
    assert result_german[0]["key"] == "/languages/ger"
    
    result_spanish = format_languages(["SPANISH", "spanish", "Spanish"])
    assert len(result_spanish) == 1
    assert result_spanish[0]["key"] == "/languages/spa"


def test_obligation_o01_o02_unknown_language():
    """O01, O02: format_languages should still raise InvalidLanguage for unknown languages."""
    # This should still raise InvalidLanguage both before and after the fix
    with pytest.raises(InvalidLanguage):
        format_languages(["xyz"])
    
    with pytest.raises(InvalidLanguage):
        format_languages(["UnknownLanguage"])
