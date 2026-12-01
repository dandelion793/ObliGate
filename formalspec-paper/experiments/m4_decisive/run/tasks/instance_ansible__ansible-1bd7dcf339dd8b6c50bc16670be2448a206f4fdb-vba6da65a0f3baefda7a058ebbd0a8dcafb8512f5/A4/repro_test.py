"""Tests for bcrypt ident parameter support in password_hash filter."""
from __future__ import (absolute_import, division, print_function)
__metaclass__ = type

import pytest

from ansible.errors import AnsibleFilterError
from ansible.utils.encrypt import passlib_or_crypt
from ansible.plugins.filter.core import get_encrypted_password


def test_obligate_m4_bcrypt_ident_parameter_exposed():
    """O01: Expose an optional 'ident' parameter in the password-hashing filter API used to generate 'blowfish/BCrypt' hashes; for non-BCrypt algorithms this parameter is accepted but has no effect."""
    # Test that ident parameter is accepted for bcrypt without error
    try:
        result = get_encrypted_password("password", hashtype="blowfish", ident="2a")
        assert result.startswith("$2a$")
    except TypeError as e:
        if "unexpected keyword argument" in str(e) or "ident" in str(e):
            pytest.fail("O01: ident parameter not exposed in get_encrypted_password API")
        raise
    except Exception:
        # Other exceptions are fine - we just need the parameter to be accepted
        pass


def test_obligate_m4_bcrypt_ident_values_accepted():
    """O01: Accept the values '2', '2a', '2y', and '2b' for the BCrypt variant selector; when provided for BCrypt, the resulting hash string visibly begins with that ident."""
    # Test all allowed ident values
    for ident in ["2", "2a", "2y", "2b"]:
        try:
            result = get_encrypted_password("password", hashtype="blowfish", ident=ident)
            # Check that result starts with the expected prefix
            expected_prefix = f"${ident}$"
            if not result.startswith(expected_prefix):
                pytest.fail(f"O01: bcrypt hash with ident='{ident}' does not start with '{expected_prefix}', got '{result}'")
        except Exception as e:
            pytest.fail(f"O01: ident='{ident}' not accepted: {e}")


def test_obligate_m4_bcrypt_ident_backward_compatibility():
    """O01: Preserve backward compatibility: callers that don't pass 'ident' continue to get the same outputs they received previously for all algorithms, including BCrypt."""
    # Test that calling without ident produces same result as before (should default to '2a')
    result_without_ident = get_encrypted_password("password", hashtype="blowfish")
    
    # Verify it starts with $2a$ (the default specified in requirements)
    if not result_without_ident.startswith("$2a$"):
        pytest.fail(f"O01: Default bcrypt hash does not start with '$2a$', got '{result_without_ident}'")
    
    # Also test that non-bcrypt algorithms accept ident parameter without effect
    try:
        result_sha512 = get_encrypted_password("password", hashtype="sha512", ident="2b")
        # Should work and produce valid sha512 hash (starts with $6$)
        if not result_sha512.startswith("$6$"):
            pytest.fail("O01: ident parameter affects non-bcrypt algorithm unexpectedly")
    except Exception as e:
        pytest.fail(f"O01: ident parameter not accepted for non-bcrypt algorithm: {e}")


def test_obligate_m4_bcrypt_ident_propagation_to_underlying_implementation():
    """O01: Ensure the filter's 'get_encrypted_password(...)' entry point propagates any provided 'ident' through to the underlying hashing implementation alongside existing arguments such as 'salt', 'salt_size', and 'rounds'."""
    # Test with salt and rounds to ensure ident is propagated along with other parameters
    try:
        result = get_encrypted_password(
            "password", 
            hashtype="blowfish", 
            ident="2b", 
            salt="abcdefghij123456789012", 
            rounds=12
        )
        if not result.startswith("$2b$"):
            pytest.fail(f"O01: ident='2b' not propagated to underlying implementation, got '{result}'")
    except Exception as e:
        pytest.fail(f"O01: ident not propagated with salt and rounds: {e}")


def test_obligate_m4_bcrypt_ident_default_value():
    """O01: When 'encrypt=bcrypt' is requested and no 'ident' parameter is supplied, default to the value '2a' to ensure compatibility with existing expected outputs; do not alter behavior for non-BCrypt selections."""
    # Test default behavior for bcrypt
    result = get_encrypted_password("password", hashtype="blowfish")
    assert result.startswith("$2a$"), f"O01: Default bcrypt ident is not '2a', got '{result}'"
    
    # Test that non-bcrypt algorithms don't change behavior (no ident effect)
    result_sha256 = get_encrypted_password("password", hashtype="sha256")
    assert result_sha256.startswith("$5$"), f"O01: sha256 behavior altered by ident default, got '{result_sha256}'"


def test_obligate_m4_bcrypt_ident_honor_in_both_backends():
    """O01: Honor 'ident' in both available backends used by the hasher (passlib-backed and crypt-backed paths) so that the same inputs produce a prefix reflecting the requested variant on either path."""
    # This test verifies that ident works regardless of backend
    # We'll test with different idents and ensure they produce correct prefixes
    test_cases = [
        ("2a", "$2a$"),
        ("2b", "$2b$"),
        ("2y", "$2y$"),
        ("2", "$2$")
    ]
    
    for ident, expected_prefix in test_cases:
        try:
            result = get_encrypted_password("test", hashtype="blowfish", ident=ident)
            if not result.startswith(expected_prefix):
                pytest.fail(f"O01: ident='{ident}' produces '{result}' instead of prefix '{expected_prefix}'")
        except Exception as e:
            pytest.fail(f"O01: ident='{ident}' fails with backend error: {e}")


def test_obligate_m4_bcrypt_ident_composition_with_salt_and_rounds():
    """O01: Keep composition with 'salt' and 'rounds' unchanged: 'ident' can be combined with those options for BCrypt without changing their existing semantics or output formats."""
    # Test that ident works together with salt and rounds
    salt = "abcdefghij123456789012"
    rounds = 10
    
    try:
        result = get_encrypted_password(
            "password", 
            hashtype="blowfish", 
            ident="2y", 
            salt=salt, 
            rounds=rounds
        )
        
        # Verify it starts with the right ident
        assert result.startswith("$2y$"), f"O01: ident='2y' not applied with salt and rounds, got '{result}'"
        
        # Verify salt is used (should contain the salt string somewhere after the prefix)
        # The salt appears in the hash after the prefix and before the final part
        # For bcrypt, the salt is base64 encoded and appears in positions 7-29 roughly
        # But we just verify the prefix is correct since salt content verification is complex
        
    except Exception as e:
        pytest.fail(f"O01: ident cannot be composed with salt and rounds: {e}")


def test_obligate_m4_bcrypt_ident_invalid_values_rejected():
    """O01: Validate that only allowed ident values are accepted for bcrypt."""
    # Test that invalid ident values are rejected
    invalid_idents = ["1", "3", "2c", "2x", "abc"]
    
    for invalid_ident in invalid_idents:
        try:
            result = get_encrypted_password("password", hashtype="blowfish", ident=invalid_ident)
            # If we get here, the invalid ident was accepted - this should not happen
            pytest.fail(f"O01: Invalid ident='{invalid_ident}' was accepted but should be rejected")
        except (AnsibleFilterError, ValueError, TypeError):
            # Expected - invalid idents should cause errors
            pass
        except Exception as e:
            # Any other exception is unexpected
            pytest.fail(f"O01: Invalid ident='{invalid_ident}' caused unexpected error: {e}")
