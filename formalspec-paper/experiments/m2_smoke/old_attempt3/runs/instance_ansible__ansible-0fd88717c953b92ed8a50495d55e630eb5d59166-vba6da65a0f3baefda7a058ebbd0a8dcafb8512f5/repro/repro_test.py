from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
from ansible.plugins.lookup.password import _parse_content


def test_parse_content_should_yield_three_values_in_order_password_salt_and_ident():
    """When `_parse_content` is called on the stored content, it should yield three values in the order password, salt, and ident, so a single call provides the full breakdown of what was saved."""
    # The requirement states it should yield three values: password, salt, and ident
    # Current implementation only returns two values (password, salt), so this will fail
    # We need to check that the function signature and return value matches the requirement
    # Since the current code doesn't return ident, we'll test that calling it with the expected signature works
    # and that it returns three values as required
    
    # Test with content that has both salt and ident
    result = _parse_content('12345678 salt=87654321 ident=2a')
    
    # The requirement says it should yield three values: password, salt, and ident
    # So the result should be a 3-tuple
    assert len(result) == 3
    password, salt, ident = result
    assert password == '12345678'
    assert salt == '87654321'
    assert ident == '2a'


def test_parse_content_should_use_literal_slug_salt_equals_and_ident_equals_in_fixed_order():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Test that the parsing correctly identifies the markers in the fixed order
    # The content should be parsed as: [password][space][salt=][salt_value][space][ident=][ident_value]
    
    result = _parse_content('secret salt=abc123 ident=2y')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'secret'
    assert salt == 'abc123'
    assert ident == '2y'
    
    # Test with different order - should still work with the fixed order parsing
    # But the requirement is about the format used when storing, not parsing arbitrary orders
    # So we verify the parsing works with the expected format


def test_parse_content_should_return_none_for_salt_when_salt_marker_is_omitted():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`."""
    result = _parse_content('simplepassword')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'simplepassword'
    assert salt is None
    assert ident is None


def test_parse_content_should_return_none_for_ident_when_ident_marker_is_omitted():
    """When the content given to `_parse_content` omits the `ident=` marker, the ident value should come back as `None`."""
    result = _parse_content('password salt=12345')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password'
    assert salt == '12345'
    assert ident is None


def test_parse_content_should_report_empty_password_with_no_salt_and_no_ident_for_empty_content():
    """Given empty content, `_parse_content` should report an empty password with no salt and no ident."""
    result = _parse_content('')
    assert len(result) == 3
    password, salt, ident = result
    assert password == ''
    assert salt is None
    assert ident is None


def test_parse_content_should_correctly_parse_password_salt_and_ident_from_example_content():
    """Given the content `'12345678 salt=87654321 ident=2a'`, it should report the password as `'12345678'`, the salt as `'87654321'`, and the ident as `'2a'`."""
    result = _parse_content('12345678 salt=87654321 ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == '12345678'
    assert salt == '87654321'
    assert ident == '2a'


def test_parse_content_should_handle_content_with_only_salt_marker():
    """Test parsing content that has salt= but no ident= marker."""
    result = _parse_content('mypassword salt=xyz')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'xyz'
    assert ident is None


def test_parse_content_should_handle_content_with_only_ident_marker():
    """Test parsing content that has ident= but no salt= marker (though this shouldn't occur in practice, the requirement implies robust parsing)."""
    # According to requirements, when salt= is omitted, salt should be None
    # The ident= marker alone without salt= should still result in ident being parsed if present
    # But the current format requires salt= to be present before ident=, so this tests edge case handling
    result = _parse_content('mypassword ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword ident=2a'  # Without salt= marker, the entire string is password
    assert salt is None
    assert ident is None
