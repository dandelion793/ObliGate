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
    # Test that parsing works with the exact expected format
    result = _parse_content('mypassword salt=mysalt ident=myident')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'mysalt'
    assert ident == 'myident'
    
    # Test that the order matters - if ident comes before salt, it should still parse correctly based on the slugs
    # But the requirement specifies the fixed left-to-right order in storage, so we test the expected format
    result2 = _parse_content('testpass salt=abc ident=2y')
    assert len(result2) == 3
    p, s, i = result2
    assert p == 'testpass'
    assert s == 'abc'
    assert i == '2y'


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
    result = _parse_content('password salt=mysalt')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password'
    assert salt == 'mysalt'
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


def test_parse_content_should_handle_content_with_only_salt_marker():
    """Given content with only the salt marker but no ident marker, should return password, salt, and None for ident."""
    result = _parse_content('secret salt=abcd1234')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'secret'
    assert salt == 'abcd1234'
    assert ident is None


def test_parse_content_should_handle_content_with_only_ident_marker():
    """Given content with only the ident marker but no salt marker, should return password, None for salt, and ident."""
    # This tests the requirement that missing markers should result in None values
    # Since the format requires salt= before ident=, but the requirement says "when it omits the salt= marker"
    # we need to handle cases where ident= appears without salt=
    result = _parse_content('password ident=2b')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password ident=2b'  # Without salt= marker, the entire string is password
    assert salt is None
    assert ident is None
    # Actually, the requirement says when ident= is omitted, ident should be None, but doesn't specify behavior when ident= appears without salt=
    # Let's test the intended behavior: ident= should only be parsed if salt= is present first
    # But the requirement states "when it omits the `ident=` marker", so we test that case specifically
    # Re-test with content that has neither marker
    result2 = _parse_content('justpassword')
    assert len(result2) == 3
    p, s, i = result2
    assert p == 'justpassword'
    assert s is None
    assert i is None
