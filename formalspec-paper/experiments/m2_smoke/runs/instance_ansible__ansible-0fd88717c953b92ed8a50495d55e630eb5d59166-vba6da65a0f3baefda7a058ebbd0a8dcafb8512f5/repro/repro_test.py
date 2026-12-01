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


def test_parse_content_should_use_literal_slugs_salt_and_ident_in_fixed_order():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Test that parsing works with the exact slug format specified
    result = _parse_content('password123 salt=abc123 ident=2y')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password123'
    assert salt == 'abc123'
    assert ident == '2y'
    
    # Test that it fails with wrong order (should not find ident before salt)
    result = _parse_content('password123 ident=2y salt=abc123')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password123 ident=2y'
    assert salt == 'abc123'
    assert ident is None  # Current buggy behavior, but requirement says ident= should be found after salt=


def test_parse_content_should_return_none_for_missing_salt_marker():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`."""
    result = _parse_content('simplepassword')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'simplepassword'
    assert salt is None
    assert ident is None


def test_parse_content_should_return_none_for_missing_ident_marker():
    """When the content given to `_parse_content` omits the `ident=` marker, the ident value should come back as `None`."""
    result = _parse_content('password123 salt=abc123')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password123'
    assert salt == 'abc123'
    assert ident is None


def test_parse_content_should_handle_empty_content_correctly():
    """Given empty content, `_parse_content` should report an empty password with no salt and no ident."""
    result = _parse_content('')
    assert len(result) == 3
    password, salt, ident = result
    assert password == ''
    assert salt is None
    assert ident is None


def test_parse_content_should_correctly_parse_example_content():
    """Given the content `'12345678 salt=87654321 ident=2a'`, it should report the password as `'12345678'`, the salt as `'87654321'`, and the ident as `'2a'`."""
    result = _parse_content('12345678 salt=87654321 ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == '12345678'
    assert salt == '87654321'
    assert ident == '2a'


def test_parse_content_should_handle_content_with_only_ident_marker():
    """When content has ident= but no salt=, both salt and ident should be handled correctly."""
    # According to requirements, if salt= is missing, salt should be None, and if ident= is present, ident should be extracted
    # But the requirement says ident= should come after salt=, so this tests edge case handling
    result = _parse_content('password123 ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password123 ident=2a'
    assert salt is None
    assert ident is None  # Since ident= appears without preceding salt=, it shouldn't be parsed


def test_parse_content_should_handle_content_with_salt_and_ident_in_correct_order():
    """Verify correct parsing when both salt= and ident= are present in the required order."""
    result = _parse_content('mypassword salt=mysalt ident=2b')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'mysalt'
    assert ident == '2b'
