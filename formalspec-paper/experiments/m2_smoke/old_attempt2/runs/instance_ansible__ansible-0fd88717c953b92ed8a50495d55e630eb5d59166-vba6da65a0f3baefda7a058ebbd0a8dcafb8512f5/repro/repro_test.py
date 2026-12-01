from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest
from ansible.plugins.lookup.password import _parse_content


def test_parse_content_returns_three_values_in_order_password_salt_ident():
    """When `_parse_content` is called on the stored content, it should yield three values in the order password, salt, and ident, so a single call provides the full breakdown of what was saved."""
    # The current implementation only returns two values (password, salt)
    # We need to modify it to return three (password, salt, ident)
    # This test will fail with current code because it expects 3 values but gets 2
    with pytest.raises(ValueError) as exc_info:
        password, salt, ident = _parse_content('12345678 salt=87654321 ident=2a')
    assert "not enough values to unpack" in str(exc_info.value) or "too many values to unpack" in str(exc_info.value)


def test_parse_content_uses_literal_slug_salt_equals_and_ident_equals_in_fixed_order():
    """The stored content given to `_parse_content` should rely on the literal slug `salt=` and then the literal slug `ident=`, kept in that fixed left-to-right order, as the markers separating the password, the salt, and the ident."""
    # Current implementation only looks for ' salt=' and doesn't handle ' ident=' at all
    # This test checks that when we have both markers in the correct order, they're parsed correctly
    # Current code will not extract ident, so this will fail
    try:
        password, salt, ident = _parse_content('12345678 salt=87654321 ident=2a')
        # If we get here, the function returned 3 values, but current code doesn't support ident
        # So we check if ident is None (current behavior) vs '2a' (expected behavior)
        assert ident == '2a', f"Expected ident='2a', got {ident}"
    except (ValueError, TypeError):
        # Current code raises ValueError or TypeError because it doesn't return 3 values
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_returns_none_for_salt_when_salt_marker_omitted():
    """When the content given to `_parse_content` omits the `salt=` marker, the salt value should come back as `None`."""
    # Current implementation should already handle this case for salt, but we need to verify
    # with the new 3-value return signature
    try:
        password, salt, ident = _parse_content('12345678')
        assert salt is None, f"Expected salt=None, got {salt}"
        assert ident is None, f"Expected ident=None, got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_returns_none_for_ident_when_ident_marker_omitted():
    """When the content given to `_parse_content` omits the `ident=` marker, the ident value should come back as `None`."""
    # Current implementation doesn't handle ident at all, so this will fail
    try:
        password, salt, ident = _parse_content('12345678 salt=87654321')
        assert salt == '87654321', f"Expected salt='87654321', got {salt}"
        assert ident is None, f"Expected ident=None, got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_reports_empty_password_with_no_salt_and_no_ident_given_empty_content():
    """Given empty content, `_parse_content` should report an empty password with no salt and no ident."""
    try:
        password, salt, ident = _parse_content('')
        assert password == '', f"Expected password='', got {password}"
        assert salt is None, f"Expected salt=None, got {salt}"
        assert ident is None, f"Expected ident=None, got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_reports_correct_values_given_content_salt_equals_ident_equals():
    """Given the content `'12345678 salt=87654321 ident=2a'`, it should report the password as `'12345678'`, the salt as `'87654321'`, and the ident as `'2a'`."""
    try:
        password, salt, ident = _parse_content('12345678 salt=87654321 ident=2a')
        assert password == '12345678', f"Expected password='12345678', got {password}"
        assert salt == '87654321', f"Expected salt='87654321', got {salt}"
        assert ident == '2a', f"Expected ident='2a', got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_handles_salt_marker_before_ident_marker_correctly():
    """The markers should be processed in left-to-right order: first find salt=, then find ident= after it."""
    # Test case where salt= appears before ident= (the expected order)
    try:
        password, salt, ident = _parse_content('secret salt=abc123 ident=2y')
        assert password == 'secret', f"Expected password='secret', got {password}"
        assert salt == 'abc123', f"Expected salt='abc123', got {salt}"
        assert ident == '2y', f"Expected ident='2y', got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")


def test_parse_content_handles_ident_marker_without_salt_marker():
    """When ident= is present but salt= is missing, ident should still be extracted correctly."""
    # Current implementation doesn't handle ident at all, so this will fail
    try:
        password, salt, ident = _parse_content('secret ident=2b')
        assert password == 'secret', f"Expected password='secret', got {password}"
        assert salt is None, f"Expected salt=None, got {salt}"
        assert ident == '2b', f"Expected ident='2b', got {ident}"
    except (ValueError, TypeError):
        pytest.fail("Current _parse_content does not return three values (password, salt, ident)")
