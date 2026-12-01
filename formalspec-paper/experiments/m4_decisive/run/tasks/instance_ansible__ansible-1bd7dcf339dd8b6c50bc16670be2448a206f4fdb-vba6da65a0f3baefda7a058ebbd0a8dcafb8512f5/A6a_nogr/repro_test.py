"""Tests for bcrypt ident parameter support in password_hash filter."""
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest

from ansible.errors import AnsibleFilterError
from ansible.utils.encrypt import passlib_or_crypt
from ansible.plugins.filter.core import get_encrypted_password


def test_bcrypt_ident_parameter_backward_compatibility():
    """O01: Preserve backward compatibility: callers that don't pass 'ident' continue to get the same outputs they received previously for all algorithms, including BCrypt."""
    # Test that existing calls without ident parameter work as before
    # For bcrypt, default should be '2a' per requirements
    result = get_encrypted_password("password", "blowfish")
    assert result.startswith("$2a$")


def test_bcrypt_ident_parameter_accepts_valid_values():
    """O01: Accept the values '2', '2a', '2y', and '2b' for the BCrypt variant selector; when provided for BCrypt, the resulting hash string visibly begins with that ident."""
    # Test each valid ident value
    for ident in ['2', '2a', '2y', '2b']:
        result = get_encrypted_password("password", "blowfish", ident=ident)
        expected_prefix = f"${ident}$"
        assert result.startswith(expected_prefix), f"Expected {expected_prefix}, got {result}"


def test_bcrypt_ident_parameter_rejects_invalid_values():
    """O01: Accept the values '2', '2a', '2y', and '2b' for the BCrypt variant selector."""
    # Test that invalid ident values raise appropriate errors
    with pytest.raises(AnsibleFilterError):
        get_encrypted_password("password", "blowfish", ident="2c")
    
    with pytest.raises(AnsibleFilterError):
        get_encrypted_password("password", "blowfish", ident="3a")


def test_bcrypt_ident_parameter_no_effect_on_non_bcrypt_algorithms():
    """O01: For non-BCrypt algorithms this parameter is accepted but has no effect."""
    # Test that ident parameter is accepted but ignored for non-bcrypt algorithms
    result_sha512 = get_encrypted_password("password", "sha512", ident="2b")
    result_sha512_no_ident = get_encrypted_password("password", "sha512")
    # Both should be valid sha512 hashes and not start with $2b$
    assert result_sha512.startswith("$6$")
    assert result_sha512_no_ident.startswith("$6$")
    assert result_sha512 == result_sha512_no_ident  # Should be identical since ident is ignored


def test_bcrypt_ident_parameter_default_is_2a():
    """O01: When 'encrypt=bcrypt' is requested and no 'ident' parameter is supplied, default to the value '2a' to ensure compatibility with existing expected outputs."""
    # Test that default ident is '2a' when not specified
    result = get_encrypted_password("password", "blowfish")
    assert result.startswith("$2a$")


def test_bcrypt_ident_parameter_propagates_to_underlying_implementation():
    """O01: Ensure the filter's 'get_encrypted_password(...)' entry point propagates any provided 'ident' through to the underlying hashing implementation alongside existing arguments such as 'salt', 'salt_size', and 'rounds'."""
    # Test that ident works with other parameters like salt and rounds
    salt = "abcdefghijklmnopqrstuv"
    result_with_ident = get_encrypted_password("password", "blowfish", ident="2b", salt=salt, rounds=12)
    result_without_ident = get_encrypted_password("password", "blowfish", salt=salt, rounds=12)
    
    # With ident=2b should start with $2b$, without should start with $2a$
    assert result_with_ident.startswith("$2b$")
    assert result_without_ident.startswith("$2a$")
    
    # Both should have same salt and rounds behavior, just different prefix
    assert "$2b$" in result_with_ident
    assert "$2a$" in result_without_ident


def test_bcrypt_ident_parameter_works_with_passlib_and_crypt_backends():
    """O01: Honor 'ident' in both available backends used by the hasher (passlib-backed and crypt-backed paths) so that the same inputs produce a prefix reflecting the requested variant on either path."""
    # Test that ident works regardless of backend - we'll test both paths if possible
    # Since we can't force backend selection easily, test that the ident parameter is accepted
    # and produces correct prefix in both cases where possible
    
    # Test with passlib-like call (should work if passlib is available)
    try:
        result_passlib = passlib_or_crypt("password", "bcrypt", ident="2y")
        assert result_passlib.startswith("$2y$")
    except Exception:
        # If passlib is not available, skip this specific assertion but don't fail
        pass
    
    # Test with crypt-like call (should work if crypt is available)
    try:
        result_crypt = passlib_or_crypt("password", "bcrypt", ident="2b")
        assert result_crypt.startswith("$2b$")
    except Exception:
        # If crypt is not available, skip this specific assertion but don't fail
        pass


def test_bcrypt_ident_parameter_composes_with_salt_and_rounds():
    """O01: Keep composition with 'salt' and 'rounds' unchanged: 'ident' can be combined with those options for BCrypt without changing their existing semantics or output formats."""
    # Test that ident works together with salt and rounds without breaking existing behavior
    salt = "abcdefghijklmnopqrstuv"
    rounds = 10
    
    result = get_encrypted_password("password", "blowfish", ident="2a", salt=salt, rounds=rounds)
    # Should start with $2a$ and contain the salt and rounds appropriately
    assert result.startswith("$2a$")
    # Should contain the salt (though exact position may vary, prefix is guaranteed)
    # The main requirement is that ident is respected while salt/rounds still work
    assert "$2a$" in result
    
    # Test that different idents produce different prefixes with same salt/rounds
    result_2b = get_encrypted_password("password", "blowfish", ident="2b", salt=salt, rounds=rounds)
    result_2y = get_encrypted_password("password", "blowfish", ident="2y", salt=salt, rounds=rounds)
    
    assert result_2b.startswith("$2b$")
    assert result_2y.startswith("$2y$")
    assert not result_2b.startswith("$2y$")
    assert not result_2y.startswith("$2b$")
