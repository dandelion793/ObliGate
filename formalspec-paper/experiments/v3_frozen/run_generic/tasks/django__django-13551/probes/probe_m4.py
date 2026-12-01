def probe_01_email_in_hash_value():
    """O01: _make_hash_value includes user's email address in the hash value when generating password reset tokens"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user with email
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    # Call _make_hash_value directly to observe its output
    result = generator._make_hash_value(user, 1234567890)
    return result


def probe_02_backward_compatibility_fields():
    """O02: _make_hash_value continues to include pk, password, last_login, and timestamp"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    from datetime import datetime
    
    # Create a mock user with all required fields
    user = Mock()
    user.pk = 42
    user.password = "hashed_password"
    user.last_login = datetime(2023, 1, 1, 12, 0, 0)
    user.email = "user@example.com"
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    # Check that all expected components are present in the string
    components = [str(user.pk), user.password, str(user.last_login.replace(microsecond=0, tzinfo=None)), "1234567890"]
    return {
        'contains_pk': str(user.pk) in result,
        'contains_password': user.password in result,
        'contains_last_login': str(user.last_login.replace(microsecond=0, tzinfo=None)) in result,
        'contains_timestamp': "1234567890" in result,
        'full_result_length': len(result)
    }


def probe_03_no_email_field_handling():
    """O03: _make_hash_value handles users without email field using empty string fallback"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user without email attribute
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    # Don't set email attribute to simulate AbstractBaseUser without email
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    # Check if email part is handled (should be empty string or similar)
    # We'll look for the pattern where email would be inserted
    return result


def probe_04_check_token_backward_compatibility():
    """O04: check_token works correctly with both old and new tokens"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Generate a token (this will use _make_token_with_timestamp which uses _make_hash_value)
    # We need to capture the token generation process
    try:
        # Try to generate a token - this will exercise the full flow
        token = generator.make_token(user)
        # Check if token is generated successfully
        return {'token_generated': bool(token), 'token_length': len(token) if token else 0}
    except Exception as e:
        return {'error': str(e), 'token_generated': False}


def probe_05_make_token_includes_email():
    """O05: make_token generates tokens that incorporate user's email address in hash calculation"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create two users with same pk, password, last_login but different emails
    user1 = Mock()
    user1.pk = 1
    user1.password = "pbkdf2_sha256$30000$abc123$def456"
    user1.last_login = None
    user1.email = "user1@example.com"
    
    user2 = Mock()
    user2.pk = 1
    user2.password = "pbkdf2_sha256$30000$abc123$def456"
    user2.last_login = None
    user2.email = "user2@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Generate tokens for both users at same timestamp
    # We'll use a fixed timestamp to ensure consistency
    timestamp = 1234567890
    
    try:
        # Use internal method to generate tokens with same timestamp
        token1 = generator._make_token_with_timestamp(user1, timestamp)
        token2 = generator._make_token_with_timestamp(user2, timestamp)
        
        # Tokens should be different if email is included in hash
        return {
            'token1': token1,
            'token2': token2,
            'tokens_different': token1 != token2,
            'token1_prefix': token1.split('-')[0] if '-' in token1 else token1,
            'token2_prefix': token2.split('-')[0] if '-' in token2 else token2
        }
    except Exception as e:
        return {'error': str(e)}


def probe_06_email_none_handling():
    """PRESERVE: _make_hash_value handles None email gracefully"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user with None email
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = None
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    return result


def probe_07_email_empty_string_handling():
    """PRESERVE: _make_hash_value handles empty string email"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user with empty email
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = ""
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    return result


def probe_08_last_login_none_handling():
    """PRESERVE: _make_hash_value handles None last_login correctly"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user with None last_login (as in original code)
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    return result


def probe_09_timestamp_truncation():
    """PRESERVE: _make_hash_value uses timestamp parameter as-is"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Test with different timestamps
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    result1 = generator._make_hash_value(user, 1000)
    result2 = generator._make_hash_value(user, 2000)
    
    return {
        'result1_contains_1000': '1000' in result1,
        'result2_contains_2000': '2000' in result2,
        'results_different': result1 != result2
    }


def probe_10_make_token_basic_functionality():
    """PRESERVE: make_token generates valid tokens"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a basic mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    try:
        token = generator.make_token(user)
        return {
            'token': token,
            'has_hyphen': '-' in token if token else False,
            'token_parts': token.split('-') if token else []
        }
    except Exception as e:
        return {'error': str(e)}


def probe_11_check_token_basic_functionality():
    """PRESERVE: check_token returns False for invalid tokens"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    try:
        # Test with obviously invalid token
        result = generator.check_token(user, "invalid-token")
        return {'check_result': result}
    except Exception as e:
        return {'error': str(e)}


def probe_12_legacy_token_support():
    """O04: check_token supports legacy tokens (sha1 algorithm)"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create a mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Try to generate a legacy token (if possible) or test the legacy path
    try:
        # The check_token method has legacy support logic
        # We'll test by calling check_token with various inputs
        result = generator.check_token(user, "")
        return {'check_empty_token': result}
    except Exception as e:
        return {'error': str(e)}


def probe_13_email_attribute_absence():
    """O03: _make_hash_value handles absence of email attribute"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock, patch
    
    # Create a mock user without email attribute at all
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    
    # Remove email attribute entirely
    if hasattr(user, 'email'):
        delattr(user, 'email')
    
    generator = PasswordResetTokenGenerator()
    
    try:
        result = generator._make_hash_value(user, 1234567890)
        return {'result': result, 'has_email_attr': hasattr(user, 'email')}
    except AttributeError as e:
        return {'error': str(e), 'has_email_attr': hasattr(user, 'email')}
    except Exception as e:
        return {'error': str(e)}


def probe_14_password_reset_flow_simulation():
    """O05: Email change invalidates tokens - simulation of the full flow"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Simulate the scenario: user changes email after token generation
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "original@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Generate token with original email
    try:
        token = generator.make_token(user)
        
        # Simulate email change
        user.email = "changed@example.com"
        
        # Check if token is still valid (it should be invalid if email is in hash)
        is_valid = generator.check_token(user, token)
        
        return {
            'token_generated': bool(token),
            'token_valid_after_email_change': is_valid,
            'token': token[:20] + "..." if token and len(token) > 20 else token
        }
    except Exception as e:
        return {'error': str(e)}


def probe_15_hash_value_consistency():
    """O01: Same user and timestamp always produces same hash value"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create consistent mock user
    user = Mock()
    user.pk = 42
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    timestamp = 1234567890
    
    # Generate hash value multiple times
    result1 = generator._make_hash_value(user, timestamp)
    result2 = generator._make_hash_value(user, timestamp)
    
    return {
        'results_equal': result1 == result2,
        'result1_length': len(result1),
        'result2_length': len(result2),
        'result1': result1[:50] + "..." if len(result1) > 50 else result1
    }


def probe_16_email_case_sensitivity():
    """O01: Email case sensitivity in hash value"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create users with same email but different cases
    user_lower = Mock()
    user_lower.pk = 1
    user_lower.password = "pbkdf2_sha256$30000$abc123$def456"
    user_lower.last_login = None
    user_lower.email = "test@example.com"
    
    user_upper = Mock()
    user_upper.pk = 1
    user_upper.password = "pbkdf2_sha256$30000$abc123$def456"
    user_upper.last_login = None
    user_upper.email = "TEST@EXAMPLE.COM"
    
    generator = PasswordResetTokenGenerator()
    timestamp = 1234567890
    
    try:
        hash_lower = generator._make_hash_value(user_lower, timestamp)
        hash_upper = generator._make_hash_value(user_upper, timestamp)
        
        return {
            'hashes_different': hash_lower != hash_upper,
            'hash_lower': hash_lower[:30],
            'hash_upper': hash_upper[:30]
        }
    except Exception as e:
        return {'error': str(e)}


def probe_17_unicode_email_handling():
    """O03: _make_hash_value handles unicode email addresses"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create user with unicode email
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "user@exämple.com"
    
    generator = PasswordResetTokenGenerator()
    result = generator._make_hash_value(user, 1234567890)
    
    return result


def probe_18_token_validation_edge_case():
    """O04: check_token handles edge cases like malformed tokens"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Test various malformed tokens
    test_tokens = [
        "invalid",
        "123-",
        "-abc",
        "123-abc-def",
        ""
    ]
    
    results = {}
    for token in test_tokens:
        try:
            results[token] = generator.check_token(user, token)
        except Exception as e:
            results[token] = f"exception: {str(e)}"
    
    return results


def probe_19_password_change_impact():
    """PRESERVE: Password change invalidates tokens (existing behavior)"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    
    # Create mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    try:
        # Generate token
        token = generator.make_token(user)
        
        # Simulate password change
        user.password = "pbkdf2_sha256$30000$newhash$newvalue"
        
        # Check if token is invalid (should be due to password change)
        is_valid = generator.check_token(user, token)
        
        return {
            'token_valid_after_password_change': is_valid,
            'token_generated': bool(token)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_20_timestamp_based_expiration():
    """PRESERVE: Token expiration based on timestamp (existing behavior)"""
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from unittest.mock import Mock
    from datetime import datetime
    
    # Create mock user
    user = Mock()
    user.pk = 1
    user.password = "pbkdf2_sha256$30000$abc123$def456"
    user.last_login = None
    user.email = "test@example.com"
    
    generator = PasswordResetTokenGenerator()
    
    # Generate token with old timestamp
    old_timestamp = 1  # Very old timestamp
    try:
        # Use internal method to create token with old timestamp
        token = generator._make_token_with_timestamp(user, old_timestamp)
        
        # Check if it's considered expired
        # We'll simulate the check by looking at the timestamp part
        if '-' in token:
            ts_part = token.split('-')[0]
            # This is base36, but we can just check if it's very small
            return {'token_timestamp_part': ts_part, 'token_length': len(token)}
        else:
            return {'token': token}
    except Exception as e:
        return {'error': str(e)}


# ---- harness (appended by m4/probes.py) ----
if __name__ == "__main__":
    import json as _json, re as _re, signal as _signal, sys as _sys

    def _canon(x, depth=0):
        if depth > 6:
            return "<deep>"
        if isinstance(x, dict):
            return {str(k): _canon(v, depth + 1) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (set, frozenset)):
            return sorted((_canon(v, depth + 1) for v in x), key=repr)
        if isinstance(x, (list, tuple)):
            return [_canon(v, depth + 1) for v in x]
        if isinstance(x, (str, int, float, bool)) or x is None:
            return x
        return type(x).__name__ + ":" + repr(x)

    def _norm(s):
        s = _re.sub(r"0x[0-9a-fA-F]+", "0x?", s)
        return _re.sub(r"/tmp/[^\s'\"]+", "/tmp/?", s)[:2000]

    def _alarm(*_):
        raise TimeoutError("probe timeout")
    _signal.signal(_signal.SIGALRM, _alarm)
    _names = sorted(n for n, f in list(globals().items()) if n.startswith("probe_") and callable(f))
    for _n in _names:
        _f = globals()[_n]
        _tag = ((_f.__doc__ or "").strip().split(":", 1)[0] or "?")[:12]
        _signal.alarm(20)
        try:
            _out = "RET " + _norm(_json.dumps(_canon(_f()), sort_keys=True, default=repr))
        except BaseException as _e:
            _out = "EXC " + type(_e).__name__ + ": " + _norm(str(_e))[:300]
        finally:
            _signal.alarm(0)
        _sys.__stdout__.write("@@PROBE " + _json.dumps({"id": _n, "tag": _tag, "out": _out}) + "\n")
        _sys.__stdout__.flush()
