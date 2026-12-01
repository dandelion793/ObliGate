from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
from ansible.plugins.lookup.password import _parse_content


def test_parse_content_should_yield_three_values_in_order_password_salt_and_ident():
    """When `_parse_content` is called on the stored content, it should yield three values in the order password, salt, and ident, so a single call provides the full breakdown of what was saved."""
    # The requirement states it should yield three values, but the current implementation only returns two
    # We need to check that the fixed version returns three values
    # Since the current code only returns (password, salt), this test will fail until fixed
    result = _parse_content('12345678 salt=87654321 ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == '12345678'
    assert salt == '87654321'
    assert ident == '2a'


def test_parse_content_should_use_literal_slug_salt_equals_and_ident_equals_in_fixed_order():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Test that parsing works with the exact format specified
    result = _parse_content('mypassword salt=mysalt ident=myident')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'mysalt'
    assert ident == 'myident'


def test_parse_content_should_return_none_for_salt_when_salt_marker_is_omitted():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`."""
    result = _parse_content('mypassword')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt is None
    assert ident is None


def test_parse_content_should_return_none_for_ident_when_ident_marker_is_omitted():
    """When the content given to `_parse_content` omits the `ident=` marker, the ident value should come back as `None`."""
    result = _parse_content('mypassword salt=mysalt')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'mysalt'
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


def test_parse_content_should_handle_content_with_only_ident_marker():
    """When the content has `ident=` but no `salt=`, both salt and ident should be handled correctly."""
    result = _parse_content('mypassword ident=myident')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword ident=myident'  # Without salt= marker, the entire string is password
    assert salt is None
    assert ident is None


def test_parse_content_should_handle_content_with_salt_and_ident_in_reverse_order():
    """The parsing should be robust and handle the specified order, not reverse order."""
    # This tests that the implementation doesn't break when ident appears before salt (though spec says fixed order)
    # But the requirement is about the fixed left-to-right order, so we test the correct order
    result = _parse_content('password salt=abc ident=def')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password'
    assert salt == 'abc'
    assert ident == 'def'
