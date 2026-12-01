import pytest
from collections.abc import Callable

import luqum.tree
from luqum.exceptions import ParseError

from openlibrary.plugins.worksearch.schemes import SearchScheme
from openlibrary.plugins.worksearch.schemes.works import WorkSearchScheme
from openlibrary.plugins.worksearch.schemes.__init__ import SearchScheme as BaseSearchScheme
from openlibrary.plugins.worksearch.schemes.works import convert_work_query_to_edition_query
from openlibrary.plugins.worksearch.schemes.__init__ import SearchScheme as SearchSchemeBase
from openlibrary.solr.query_utils import luqum_parser


def test_obligation_o01_user_work_query_parameter():
    """
    O01: q_to_solr_params should include a parameter named 'userWorkQuery' (replacing 'workQuery') whose value is exactly the user's original query string.
    """
    # Create a WorkSearchScheme instance
    scheme = WorkSearchScheme()
    
    # Test with a simple query
    q = "title:Harry Potter"
    solr_fields = {"key", "title", "edition_count"}
    cur_solr_params = []
    
    # Call q_to_solr_params
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    
    # Convert to dict for easier lookup
    params_dict = dict(params)
    
    # Check that 'userWorkQuery' exists and has the exact original query
    assert 'userWorkQuery' in params_dict
    assert params_dict['userWorkQuery'] == q
    
    # Check that 'workQuery' is NOT present (replaced)
    assert 'workQuery' not in params_dict


def test_obligation_o02_user_ed_query_parameter():
    """
    O02: convert_work_query_to_edition_query (and its plumbing into q_to_solr_params) should include a parameter named 'userEdQuery' whose value is exactly the computed edition-level query.
    """
    # Create a WorkSearchScheme instance
    scheme = WorkSearchScheme()
    
    # Test with a query that includes edition_key field
    q = "edition_key:OL123M"
    solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
    cur_solr_params = []
    
    # Call q_to_solr_params
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    
    # Convert to dict for easier lookup
    params_dict = dict(params)
    
    # Check that 'userEdQuery' exists
    assert 'userEdQuery' in params_dict
    
    # The userEdQuery should be the edition-level version of the query
    # For edition_key:OL123M, it should become key:"/books/OL123M" 
    # (or similar canonical form - we'll check it's not empty and contains the ID)
    ed_query = params_dict['userEdQuery']
    assert isinstance(ed_query, str)
    assert len(ed_query) > 0
    assert "OL123M" in ed_query or "/books/OL123M" in ed_query


def test_obligation_o03_edition_key_parsing_canonical_form():
    """
    O03: Parsing of edition_key should accept bare IDs, quoted IDs, full paths, a single parenthesized ID, or a parenthesized OR list, and normalize them to a canonical filter that targets the key field using the book-path form, uses standard double quotes with no backslash-escaped quotes, and preserves grouping/OR semantics.
    """
    # Test various edition_key input forms
    test_cases = [
        # (input_query, expected_contains_in_ed_query, should_not_contain_backslash_escaped_quotes)
        ("edition_key:OL123M", "key:\"/books/OL123M\"", True),
        ("edition_key:\"OL123M\"", "key:\"/books/OL123M\"", True),
        ("edition_key:/books/OL123M", "key:\"/books/OL123M\"", True),
        ("edition_key:\"/books/OL123M\"", "key:\"/books/OL123M\"", True),
        ("edition_key:(OL123M)", "key:\"/books/OL123M\"", True),
        ("edition_key:(OL123M OR OL456M)", "key:\"/books/OL123M\" OR key:\"/books/OL456M\"", True),
        ("edition_key:(\"OL123M\" OR \"OL456M\")", "key:\"/books/OL123M\" OR key:\"/books/OL456M\"", True),
    ]
    
    scheme = WorkSearchScheme()
    
    for input_query, expected_contains, should_not_have_backslash in test_cases:
        solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
        cur_solr_params = []
        
        params = scheme.q_to_solr_params(input_query, solr_fields, cur_solr_params)
        params_dict = dict(params)
        
        # Check userEdQuery exists
        assert 'userEdQuery' in params_dict
        ed_query = params_dict['userEdQuery']
        
        # Check expected content is present
        assert expected_contains in ed_query
        
        # Check no backslash-escaped quotes (e.g., no \"...\" but just "...")
        if should_not_have_backslash:
            assert '\\"' not in ed_query
            # Should have standard double quotes
            assert '"' in ed_query
            # Should not have escaped quotes
            assert not ed_query.startswith('"\\"') and not ' \\"' in ed_query


def test_obligation_o03_edition_key_parsing_no_over_escaping():
    """
    O03: Verify edition_key parsing produces clean, canonical form without over-escaping quotes.
    """
    scheme = WorkSearchScheme()
    
    # Test case that would produce over-escaped quotes in current buggy code
    q = 'edition_key:"OL123M"'
    solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
    cur_solr_params = []
    
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    params_dict = dict(params)
    
    assert 'userEdQuery' in params_dict
    ed_query = params_dict['userEdQuery']
    
    # Should contain clean double quotes, not backslash-escaped ones
    assert 'key:"/books/OL123M"' in ed_query
    assert '\\"OL123M\\"' not in ed_query
    assert '"OL123M"' not in ed_query  # Should be converted to book-path form
    assert '/books/OL123M' in ed_query


def test_obligation_o01_and_o02_both_parameters_present():
    """
    O01 & O02: Verify both userWorkQuery and userEdQuery parameters are present and correct.
    """
    scheme = WorkSearchScheme()
    
    q = "title:Harry Potter edition_key:OL123M"
    solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
    cur_solr_params = []
    
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    params_dict = dict(params)
    
    # Check O01
    assert 'userWorkQuery' in params_dict
    assert params_dict['userWorkQuery'] == q
    
    # Check O02
    assert 'userEdQuery' in params_dict
    ed_query = params_dict['userEdQuery']
    assert isinstance(ed_query, str)
    assert len(ed_query) > 0
    assert 'key:"/books/OL123M"' in ed_query or '/books/OL123M' in ed_query


def test_obligation_o03_multiple_edition_keys_or_list():
    """
    O03: Test edition_key parsing with OR lists preserves semantics in canonical form.
    """
    scheme = WorkSearchScheme()
    
    # Test OR list
    q = 'edition_key:(OL123M OR OL456M OR OL789M)'
    solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
    cur_solr_params = []
    
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    params_dict = dict(params)
    
    assert 'userEdQuery' in params_dict
    ed_query = params_dict['userEdQuery']
    
    # Should contain all three keys in canonical form with OR
    assert 'key:"/books/OL123M"' in ed_query
    assert 'key:"/books/OL456M"' in ed_query
    assert 'key:"/books/OL789M"' in ed_query
    assert ' OR ' in ed_query
    assert '\\"' not in ed_query  # No backslash escaping


def test_obligation_o03_edition_key_with_special_chars():
    """
    O03: Test edition_key parsing handles special characters correctly in canonical form.
    """
    scheme = WorkSearchScheme()
    
    # Test with edition key containing special chars (should be handled by quoting)
    q = 'edition_key:OL123-M'
    solr_fields = {"key", "title", "edition_count", "editions:[subquery]"}
    cur_solr_params = []
    
    params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
    params_dict = dict(params)
    
    assert 'userEdQuery' in params_dict
    ed_query = params_dict['userEdQuery']
    
    # Should be properly quoted in canonical form
    assert 'key:"/books/OL123-M"' in ed_query
    assert '\\"' not in ed_query


def test_obligation_o01_original_query_preserved_exactly():
    """
    O01: Verify userWorkQuery contains the exact original query string, including whitespace and special characters.
    """
    scheme = WorkSearchScheme()
    
    # Test with various query formats
    test_queries = [
        "title:Harry Potter",
        "  title:Harry Potter  ",
        "title:\"Harry Potter\"",
        "author:Rowling AND title:Harry",
        "*:*",
        "",
        "   ",
    ]
    
    for q in test_queries:
        solr_fields = {"key", "title", "edition_count"}
        cur_solr_params = []
        
        params = scheme.q_to_solr_params(q, solr_fields, cur_solr_params)
        params_dict = dict(params)
        
        assert 'userWorkQuery' in params_dict
        assert params_dict['userWorkQuery'] == q
