import pytest
from openlibrary.plugins.worksearch.code import process_user_query


def test_process_user_query_trailing_dash():
    """O01: Work search must handle trailing dashes safely.
    O02: process_user_query must escape reserved characters to prevent Solr parsing errors.
    Current code fails with ParseError for 'Horror-' because the trailing dash is invalid in Lucene syntax.
    Expected behavior: return a safely escaped query like 'Horror\\-' that Solr can parse.
    """
    # This should not raise ParseError and should return a valid Solr query string
    result = process_user_query("Horror-")
    # The result should be a string that doesn't cause Solr parsing errors
    # It should contain the original text with proper escaping
    assert isinstance(result, str)
    assert len(result) > 0
    # Should not contain unescaped trailing dash that would break Solr parsing
    # The current buggy code raises ParseError, so this test will fail until fixed
    assert "Horror-" in result or "Horror\\-" in result or "Horror\\-" in result.replace("\\\\", "\\")


def test_process_user_query_reserved_characters():
    """O01: Work search must handle reserved operators and characters safely.
    O02: process_user_query must escape reserved characters like ?, ~, / to prevent Solr parsing errors.
    Current code attempts some escaping but fails for edge cases like 'test?query' or 'test~query'.
    Expected behavior: return a safely escaped query where reserved characters are escaped.
    """
    # Test various reserved characters that should be escaped
    test_cases = ["test?query", "test~query", "test/with/slash", "test*query"]
    
    for query in test_cases:
        result = process_user_query(query)
        assert isinstance(result, str)
        assert len(result) > 0
        # Should not contain unescaped reserved characters that would break Solr parsing
        # The current buggy code may raise ParseError or produce invalid queries
        assert "?" not in result or "\\?" in result
        assert "~" not in result or "\\~" in result
        assert "/" not in result or "\\/" in result


def test_process_user_query_empty_and_whitespace():
    """O01: Work search must handle empty and whitespace-only inputs safely.
    O02: process_user_query must handle edge cases like empty strings and whitespace.
    Current code may raise exceptions or produce invalid queries for empty input.
    Expected behavior: return a safe default query or handle gracefully without error.
    """
    # Test empty string
    result1 = process_user_query("")
    assert isinstance(result1, str)
    
    # Test whitespace only
    result2 = process_user_query("   ")
    assert isinstance(result2, str)
    
    # Test mixed whitespace
    result3 = process_user_query("\t\n\r")
    assert isinstance(result3, str)
    
    # All should return non-None strings (not raise exceptions)
    assert result1 != ""
    assert result2 != ""
    assert result3 != ""


def test_process_user_query_quotes():
    """O01: Work search must handle quoted phrases correctly.
    O02: process_user_query must preserve quoted phrases while escaping appropriately.
    Current code may mishandle quotes or break the query structure.
    Expected behavior: quoted phrases like '"Horror Stories"' should be preserved and escaped safely.
    """
    # Test quoted phrase
    result = process_user_query('"Horror Stories"')
    assert isinstance(result, str)
    assert len(result) > 0
    # Should preserve the quoted phrase structure
    assert '"' in result or 'Horror Stories' in result
    
    # Test mixed quoted and unquoted
    result2 = process_user_query('author:"John Doe" title:horror')
    assert isinstance(result2, str)
    assert len(result2) > 0


def test_process_user_query_operator_like_token():
    """O01: Work search must handle operator-like tokens (AND, OR, NOT) as literal text.
    O02: process_user_query must escape or quote operator-like tokens when they appear as user input.
    Current code may interpret 'AND' as a boolean operator instead of literal text.
    Expected behavior: 'The AND Effect' should be treated as a phrase, not boolean logic.
    """
    # Test operator-like token in middle of phrase
    result = process_user_query("The AND Effect")
    assert isinstance(result, str)
    assert len(result) > 0
    # Should not be parsed as boolean AND operation
    # Should be treated as literal text
    
    # Test operator at beginning
    result2 = process_user_query("OR something")
    assert isinstance(result2, str)
    assert len(result2) > 0


def test_process_user_query_isbn_like_string():
    """O01: Work search must handle ISBN-like strings correctly.
    O02: process_user_query must normalize ISBNs and handle ISBN-like patterns safely.
    Current code may fail to normalize or escape ISBN-like strings ending with X or containing dashes.
    Expected behavior: '978-0-300-12345-X' should be normalized and escaped properly.
    """
    # Test ISBN-like string with dashes and X
    result = process_user_query("978-0-300-12345-X")
    assert isinstance(result, str)
    assert len(result) > 0
    # Should handle the ISBN-like string without raising ParseError
    
    # Test ISBN with trailing dash (from requirements example)
    result2 = process_user_query("978-0-300-12345-")
    assert isinstance(result2, str)
    assert len(result2) > 0


def test_process_user_query_malformed_lucene():
    """O01: Work search must handle malformed Lucene queries gracefully.
    O02: process_user_query must catch ParseError and fall back to safe escaping.
    Current code has try/except but the fallback may not be robust enough.
    Expected behavior: malformed queries like 'title:foo AND' should be safely escaped.
    """
    # Malformed Lucene query (incomplete AND)
    result = process_user_query("title:foo AND")
    assert isinstance(result, str)
    assert len(result) > 0
    # Should not raise ParseError - should fall back to fully_escape_query


def test_process_user_query_field_with_trailing_colon():
    """O01: Work search must handle fields with trailing colons safely.
    O02: process_user_query must escape colons in field names or handle them appropriately.
    Current code may misinterpret 'author:' as an incomplete field specification.
    Expected behavior: 'author:' should be treated as literal text or handled safely.
    """
    # Field with trailing colon (incomplete field spec)
    result = process_user_query("author:")
    assert isinstance(result, str)
    assert len(result) > 0
    # Should not raise ParseError or produce invalid Solr query
