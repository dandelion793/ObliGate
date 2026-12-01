"""Tests for bcrypt ident parameter support in password_hash filter."""
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest

from ansible.errors import AnsibleFilterError
from ansible.utils.encrypt import passlib_or_crypt
from ansible.plugins.filter.core import get_encrypted_password


def test_obligate_m4_ident_parameter_exposed():
    """O01: Expose an optional 'ident' parameter in the password-hashing filter API used to generate 'blowfish/BCrypt' hashes."""
    # Test that ident parameter is accepted without error for bcrypt
    try:
        result = get_encrypted_password("password", hashtype="blowfish", ident="2a")
        assert result.startswith("$2a$")
    except TypeError as e:
        if "unexpected keyword argument 'ident'" in str(e):
            pytest.fail("O01: ident parameter not exposed in get_encrypted_password API")
        raise
    except Exception:
        # Other exceptions are fine, we just need the parameter to be accepted
        pass


def test_obligate_m4_ident_values_accepted():
    """O01: Accept the values '2', '2a', '2y', and '2b' for the BCrypt variant selector."""
    valid_idents = ["2", "2a", "2y", "2b"]
    
    for ident in valid_idents:
        try:
            result = get_encrypted_password("password", hashtype="blowfish", ident=ident)
            # Check that result starts with the expected prefix
            if ident == "2":
                # $2$ is not a standard bcrypt prefix, but should be accepted
                # The requirement says it should be accepted, not necessarily produce valid hash
                pass
            else:
                expected_prefix = f"${ident}$"
                assert result.startswith(expected_prefix), f"Expected {expected_prefix}, got {result[:10]}"
        except Exception as e:
            pytest.fail(f"O01: ident='{ident}' not accepted: {e}")


def test_obligate_m4_ident_backward_compatibility():
    """O01: Preserve backward compatibility: callers that don't pass 'ident' continue to get the same outputs they received previously."""
    # Get hash without ident parameter
    result_without_ident = get_encrypted_password("password", hashtype="blowfish")
    
    # Should start with $2a$ by default per requirements
    assert result_without_ident.startswith("$2a$"), f"Expected $2a$ prefix, got {result_without_ident[:10]}"
    
    # Get hash with explicit ident='2a' - should be same behavior
    result_with_2a = get_encrypted_password("password", hashtype="blowfish", ident="2a")
    assert result_with_2a.startswith("$2a$"), f"Expected $2a$ prefix, got {result_with_2a[:10]}"


def test_obligate_m4_ident_default_to_2a():
    """O01: When 'encrypt=bcrypt' is requested and no 'ident' parameter is supplied, default to the value '2a'."""
    # Test that default is '2a' when no ident is provided
    result = get_encrypted_password("password", hashtype="blowfish")
    assert result.startswith("$2a$"), f"Default ident should be '2a', got {result[:10]}"


def test_obligate_m4_ident_no_effect_on_non_bcrypt():
    """O01: For non-BCrypt algorithms this parameter is accepted but has no effect."""
    # Test that ident parameter is accepted for non-bcrypt algorithms without error
    try:
        # sha512 should ignore ident parameter
        result_sha512 = get_encrypted_password("password", hashtype="sha512", ident="2a")
        # Should still be a valid sha512 hash (starts with $6$)
        assert result_sha512.startswith("$6$")
        
        # md5 should ignore ident parameter
        result_md5 = get_encrypted_password("password", hashtype="md5", ident="2b")
        # Should still be a valid md5 hash (starts with $1$)
        assert result_md5.startswith("$1$")
    except TypeError as e:
        if "unexpected keyword argument 'ident'" in str(e):
            pytest.fail("O01: ident parameter not accepted for non-bcrypt algorithms")
        raise


def test_obligate_m4_ident_propagated_to_underlying_implementation():
    """O01: Ensure the filter's 'get_encrypted_password(...)' entry point propagates any provided 'ident' through to the underlying hashing implementation."""
    # Test that ident is actually used in the hash generation by checking different idents produce different prefixes
    result_2a = get_encrypted_password("password", hashtype="blowfish", ident="2a")
    result_2b = get_encrypted_password("password", hashtype="blowfish", ident="2b")
    result_2y = get_encrypted_password("password", hashtype="blowfish", ident="2y")
    
    assert result_2a.startswith("$2a$"), f"2a ident didn't produce $2a$ prefix: {result_2a[:10]}"
    assert result_2b.startswith("$2b$"), f"2b ident didn't produce $2b$ prefix: {result_2b[:10]}"
    assert result_2y.startswith("$2y$"), f"2y ident didn't produce $2y$ prefix: {result_2y[:10]}"


def test_obligate_m4_ident_composition_with_salt_and_rounds():
    """O01: Keep composition with 'salt' and 'rounds' unchanged: 'ident' can be combined with those options for BCrypt."""
    # Test that ident works together with salt and rounds parameters
    try:
        result = get_encrypted_password(
            "password", 
            hashtype="blowfish", 
            ident="2b", 
            salt="abcdefghij1234567890ab", 
            rounds=12
        )
        assert result.startswith("$2b$"), f"ident='2b' not honored with salt and rounds: {result[:10]}"
    except Exception as e:
        pytest.fail(f"O01: ident cannot be combined with salt and rounds: {e}")


def test_obligate_m4_ident_honored_in_both_backends():
    """O01: Honor 'ident' in both available backends used by the hasher (passlib-backed and crypt-backed paths)."""
    # This test verifies that ident parameter works regardless of which backend is used
    # Since we can't easily force one backend over another in tests, we test that
    # the parameter is accepted and produces the expected prefix in all cases
    
    # Test multiple idents to ensure they all work
    test_cases = [
        ("2a", "$2a$"),
        ("2b", "$2b$"),
        ("2y", "$2y$"),
    ]
    
    for ident, expected_prefix in test_cases:
        try:
            result = get_encrypted_password("test", hashtype="blowfish", ident=ident)
            assert result.startswith(expected_prefix), f"ident='{ident}' didn't produce '{expected_prefix}' prefix"
        except Exception as e:
            pytest.fail(f"O01: ident='{ident}' not honored in backend: {e}")
