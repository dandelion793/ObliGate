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


def test_parse_content_should_use_literal_slug_salt_equals_as_marker():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Test that it correctly parses with the exact 'salt=' marker
    result = _parse_content('mypassword salt=mysalt ident=myident')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'mypassword'
    assert salt == 'mysalt'
    assert ident == 'myident'


def test_parse_content_should_use_literal_slug_ident_equals_as_marker():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Test that it correctly parses with the exact 'ident=' marker after 'salt='
    result = _parse_content('pass salt=saltval ident=identval')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'pass'
    assert salt == 'saltval'
    assert ident == 'identval'


def test_parse_content_should_return_none_for_salt_when_salt_marker_omitted():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`, and likewise when it omits the `ident=` marker, the ident value should come back as `None`."""
    result = _parse_content('justapassword')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'justapassword'
    assert salt is None
    assert ident is None


def test_parse_content_should_return_none_for_ident_when_ident_marker_omitted():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`, and likewise when it omits the `ident=` marker, the ident value should come back as `None`."""
    result = _parse_content('password salt=mysalt')
    assert len(result) == 3
    password, salt, ident = result
    assert password == 'password'
    assert salt == 'mysalt'
    assert ident is None


def test_parse_content_should_report_empty_password_with_no_salt_and_no_ident_given_empty_content():
    """Given empty content, `_parse_content` should report an empty password with no salt and no ident; and given the content `'12345678 salt=87654321 ident=2a'`, it should report the password as `'12345678'`, the salt as `'87654321'`, and the ident as `'2a'`."""
    result = _parse_content('')
    assert len(result) == 3
    password, salt, ident = result
    assert password == ''
    assert salt is None
    assert ident is None


def test_parse_content_should_report_correct_values_given_content_with_salt_and_ident():
    """Given empty content, `_parse_content` should report an empty password with no salt and no ident; and given the content `'12345678 salt=87654321 ident=2a'`, it should report the password as `'12345678'`, the salt as `'87654321'`, and the ident as `'2a'`."""
    result = _parse_content('12345678 salt=87654321 ident=2a')
    assert len(result) == 3
    password, salt, ident = result
    assert password == '12345678'
    assert salt == '87654321'
    assert ident == '2a'
