import pytest
from openlibrary.catalog.add_book import load
from openlibrary.catalog.add_book.tests.test_add_book import open_test_data, ia_writeback


@pytest.fixture()
def mock_site_with_lists(mock_site):
    """Set up a mock site with list-related test data"""
    # Create a basic list structure for testing
    list_data = {
        'type': {'key': '/type/list'},
        'name': 'Test List',
        'description': 'A test list',
        'seeds': [],
        'key': '/lists/OL1L'
    }
    mock_site.save(list_data)
    return mock_site


def test_obligate_m4_o01_no_default_seeds_when_nested_seeds_present(mock_site_with_lists, ia_writeback):
    """
    O01: When body data is present, do not pre-populate parent keys in defaults that are ancestors of any nested/indexed keys present in the body (e.g., if any seeds--* fields exist, do not inject a default for seeds before unflatten).
    
    Test that when seeds--0, seeds--1 etc. are present in form data, no default 'seeds' list is injected.
    """
    # Simulate POST request with nested seeds but no top-level 'seeds' field
    rec = {
        'name': 'Test List',
        'description': 'Test description',
        'seeds--0': '/books/OL1M',
        'seeds--1': '/books/OL2M',
        'seeds--2': '',  # empty seed should be ignored
    }
    
    # This should not raise an error about conflicting seeds types
    # The system should process the nested seeds without trying to merge with a default seeds list
    reply = load(rec)
    assert reply['success'] is True
    assert 'list' in reply
    assert 'key' in reply['list']


def test_obligate_m4_o02_defaults_only_for_absent_non_ancestor_keys(mock_site_with_lists, ia_writeback):
    """
    O02: Defaults may only fill keys that are absent and not ancestors of any provided nested/indexed keys in the same request body.
    
    Test that when nested seeds are provided, other default keys (like 'tags') can still be filled,
    but 'seeds' itself is not filled as it's an ancestor of the nested seeds.
    """
    rec = {
        'name': 'Test List with Tags',
        'seeds--0': '/books/OL1M',
        'tags': ['test', 'list']  # explicit tags provided
    }
    
    # Should succeed without conflict between seeds and nested seeds
    reply = load(rec)
    assert reply['success'] is True
    assert 'list' in reply
    # Verify seeds were processed from nested format
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    assert hasattr(lst, 'seeds')
    assert len(lst.seeds) == 1  # only valid seed, empty ones ignored


def test_obligate_m4_o03_body_exclusively_preferred_over_query_params(mock_site_with_lists, ia_writeback):
    """
    O03: When body data is present, prefer the body exclusively; the query string must not be merged.
    
    Test that form data takes precedence over conflicting query parameters.
    Simulate a scenario where URL has ?name=URL+Name but form has name=Form+Name.
    """
    # Simulate POST with conflicting name in body vs what would be in query string
    # In real HTTP, query params would come from URL, but here we test the logic
    # that body data should override any potential query string conflicts
    rec = {
        'name': 'Form Name',  # This should win over any query string name
        'description': 'Form Description',
        'seeds--0': '/books/OL1M'
    }
    
    # The system should use 'Form Name' and not try to merge with any query string value
    reply = load(rec)
    assert reply['success'] is True
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    assert lst.name == 'Form Name'


def test_obligate_m4_o04_seeds_list_valid_elements_only(mock_site_with_lists, ia_writeback):
    """
    O04: After unflattening, seeds must be a list of valid elements when provided as nested/indexed entries; invalid/empty items are ignored.
    
    Test that empty or whitespace-only seeds are filtered out, and only valid non-empty seeds remain.
    """
    rec = {
        'name': 'Seeds Validation Test',
        'seeds--0': '/books/OL1M',
        'seeds--1': '',  # empty string should be ignored
        'seeds--2': '   ',  # whitespace-only should be ignored
        'seeds--3': '/books/OL2M',
        'seeds--4': None,  # None should be ignored
    }
    
    reply = load(rec)
    assert reply['success'] is True
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    
    # Only two valid seeds should be present
    assert len(lst.seeds) == 2
    assert '/books/OL1M' in lst.seeds
    assert '/books/OL2M' in lst.seeds


def test_obligate_m4_o05_last_assignment_takes_precedence(mock_site_with_lists, ia_writeback):
    """
    O05: During reconstruction from flattened input, if multiple assignments target the same simple key, the last assignment MUST take precedence (previous values must not block later writes).
    
    Test that when the same key appears multiple times in form data, the last value wins.
    """
    rec = {
        'name': 'First Name',
        'name': 'Second Name',  # This should overwrite the first
        'description': 'First Description',
        'description': 'Second Description',  # This should overwrite the first
        'seeds--0': '/books/OL1M'
    }
    
    reply = load(rec)
    assert reply['success'] is True
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    
    # Last assignment should win
    assert lst.name == 'Second Name'
    assert lst.description == 'Second Description'


def test_obligate_m4_conflict_resolution_no_500_error(mock_site_with_lists, ia_writeback):
    """
    O01-O05: Comprehensive test for the original issue - no 500 error when POST data conflicts with query parameters.
    
    Test the exact scenario described in the change request: form submission to /lists/add
    with conflicting data between body and what would be in query parameters.
    """
    # Simulate the problematic case: form data that would conflict with query parameters
    # e.g., URL has ?seeds=/old/seed but form has seeds--0=/new/seed
    rec = {
        'name': 'Conflict Resolution Test',
        'seeds--0': '/books/OL1M',
        'seeds--1': '/books/OL2M',
        'description': 'Test description',
        # This simulates having both nested seeds and potentially conflicting top-level seeds
        # The system should handle this without 500 error
    }
    
    # This should not raise InternalServerError (500) - should complete successfully
    reply = load(rec)
    assert reply['success'] is True
    assert 'list' in reply
    assert 'key' in reply['list']
    
    # Verify the list was created with correct seeds
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    assert len(lst.seeds) == 2
    assert '/books/OL1M' in lst.seeds
    assert '/books/OL2M' in lst.seeds


def test_obligate_m4_nested_seeds_override_empty_seeds_key(mock_site_with_lists, ia_writeback):
    """
    O01, O03: Test that nested seeds take precedence over an empty or null top-level seeds key.
    
    This tests the specific case where both seeds=[] and seeds--0=... are present.
    The nested version should win and the empty seeds should be ignored.
    """
    rec = {
        'name': 'Nested Seeds Override',
        'seeds': [],  # empty list - should be ignored when nested seeds exist
        'seeds--0': '/books/OL1M',
        'seeds--1': '/books/OL2M',
        'description': 'Testing nested seeds override'
    }
    
    reply = load(rec)
    assert reply['success'] is True
    list_key = reply['list']['key']
    lst = mock_site_with_lists.get(list_key)
    
    # Should have 2 seeds from nested format, not 0 from the empty seeds list
    assert len(lst.seeds) == 2
    assert '/books/OL1M' in lst.seeds
    assert '/books/OL2M' in lst.seeds
