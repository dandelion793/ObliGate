import pytest

from openlibrary.catalog.add_book import process_user_query


def test_process_user_query_obligations():
    """
    Test suite for process_user_query function covering all obligations.
    These tests are designed to fail on current buggy implementation and pass after fixes.
    """
    pass


def test_process_user_query_O01_O02():
    """O01: The process_user_query function should parse user queries and return normalized query strings with proper field mappings.
    O02: Field aliases should be mapped case-insensitively: "title" to "alternative_title" and "author"/"authors"/"by" to "author_name"."""
    # Test case-insensitive field alias mapping
    assert process_user_query("title:foo") == "alternative_title:foo"
    assert process_user_query("TITLE:foo") == "alternative_title:foo"
    assert process_user_query("Title:foo") == "alternative_title:foo"
    
    assert process_user_query("author:bar") == "author_name:bar"
    assert process_user_query("AUTHOR:bar") == "author_name:bar"
    assert process_user_query("Author:bar") == "author_name:bar"
    
    assert process_user_query("authors:bar") == "author_name:bar"
    assert process_user_query("by:bar") == "author_name:bar"


def test_process_user_query_O03():
    """O03: Field binding should be greedy, where a field applies to all subsequent terms until another field is encountered."""
    # "title:foo bar" should apply title field to both "foo" and "bar"
    assert process_user_query("title:foo bar") == "alternative_title:foo alternative_title:bar"
    
    # "title:foo bar by:author" should apply title to "foo" and "bar", then author to "author"
    assert process_user_query("title:foo bar by:author") == "alternative_title:foo alternative_title:bar author_name:author"
    
    # Multiple fields in sequence
    assert process_user_query("title:foo by:bar title:baz") == "alternative_title:foo author_name:bar alternative_title:baz"


def test_process_user_query_O04():
    """O04: LCC classification codes should be normalized to zero-padded sortable format when possible."""
    # LCC codes like "QA76.73" should be normalized
    assert process_user_query("lcc:QA76.73") == "lcc:QA0000076.73"
    
    # More complex LCC examples
    assert process_user_query("lcc:TK5102.5") == "lcc:TK0005102.5"
    assert process_user_query("lcc:PS3563.A89") == "lcc:PS0003563.A89"


def test_process_user_query_O05():
    """O05: Boolean operators like "OR" should be preserved between fielded clauses."""
    # Boolean operators should be preserved in output
    assert process_user_query("title:foo OR title:bar") == "alternative_title:foo OR alternative_title:bar"
    
    # Mixed field types with boolean operators
    assert process_user_query("title:foo OR by:author") == "alternative_title:foo OR author_name:author"
    
    # Multiple boolean operators
    assert process_user_query("title:foo AND by:author OR title:bar") == "alternative_title:foo AND author_name:author OR alternative_title:bar"


def test_process_user_query_O06():
    """O06: Multi-word field values should be properly grouped to maintain search intent."""
    # Multi-word phrases should be quoted or otherwise grouped
    assert process_user_query('title:"foo bar"') == 'alternative_title:"foo bar"'
    
    # Multi-word without quotes should still be handled correctly (greedy binding)
    assert process_user_query("title:foo bar baz") == "alternative_title:foo alternative_title:bar alternative_title:baz"
    
    # Mixed single and multi-word
    assert process_user_query('title:foo "bar baz" by:author') == 'alternative_title:foo alternative_title:"bar baz" author_name:author'


def test_process_user_query_comprehensive():
    """Comprehensive test covering multiple obligations together."""
    # This combines field aliases, greedy binding, boolean operators, and multi-word handling
    result = process_user_query('title:hello world by:"John Doe" OR title:goodbye')
    expected = 'alternative_title:hello alternative_title:world author_name:"John Doe" OR alternative_title:goodbye'
    assert result == expected
