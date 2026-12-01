def probe_01_email_in_hash_value():
    """O01: _make_hash_value should include the user's email address in the hash value when generating password reset tokens.
    Uses a mock user with email to observe the hash value composition.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    # Create a simple mock user that has email attribute
    class MockUser:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    # Get the hash value for a timestamp
    timestamp = 1234567890
    hash_value = generator._make_hash_value(user, timestamp)
    
    # Return the hash value string to observe if email is included
    return hash_value


def probe_02_backward_compatibility_fields():
    """O02: _make_hash_value should continue to include pk, password, last_login, and timestamp.
    Observes whether all required fields are present in the hash value.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    timestamp = 1234567890
    hash_value = generator._make_hash_value(user, timestamp)
    
    # Return components to check presence of required fields
    return {
        'pk_in_hash': str(user.pk) in hash_value,
        'password_in_hash': user.password in hash_value,
        'last_login_in_hash': str(user.last_login).replace(' ', '').replace('-', '').replace(':', '') in hash_value.replace(' ', '').replace('-', '').replace(':', ''),
        'timestamp_in_hash': str(timestamp) in hash_value,
        'hash_length': len(hash_value)
    }


def probe_03_no_email_field_handling():
    """O03: _make_hash_value should handle users without email field using empty string fallback.
    O03 [A vs C vs D]: Patch A uses get_email_field_name(), Patch C uses direct 'email' access, Patch D has try/except.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    # Mock user without email attribute
    class MockUserNoEmail:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
    
    user = MockUserNoEmail(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    timestamp = 1234567890
    try:
        hash_value = generator._make_hash_value(user, timestamp)
        return {'hash_value': hash_value, 'error': None}
    except Exception as e:
        return {'hash_value': None, 'error': type(e).__name__}


def probe_04_check_token_backward_compatibility():
    """O04: check_token should work with both old and new tokens.
    PRESERVE: This tests the basic functionality that should remain unchanged.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.contrib.auth.models import User
    from django.test import TestCase
    from unittest.mock import patch, MagicMock
    from datetime import datetime
    
    # Since we can't create real Django models without settings, use minimal mock
    class MockUser:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
    
    # Mock the _make_token_with_timestamp to return predictable tokens
    generator = PasswordResetTokenGenerator()
    
    # Create a token manually (simplified version)
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    
    # We'll test with a simple token structure that matches the pattern
    # ts_b36-hash_string format
    try:
        # Try to generate a token - this will fail if _make_token_with_timestamp fails
        with patch.object(generator, '_make_token_with_timestamp') as mock_make:
            mock_make.return_value = "123456-abcdef"
            token = generator.make_token(user)
            return {'token_generated': True, 'token': token}
    except Exception as e:
        return {'token_generated': False, 'error': type(e).__name__}


def probe_05_make_token_includes_email():
    """O05: make_token should generate tokens that incorporate the user's email address.
    O05 [A vs C vs D]: Different patches handle email differently - observe token generation.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    try:
        token = generator.make_token(user)
        return {'token': token, 'token_type': type(token).__name__}
    except Exception as e:
        return {'token': None, 'error': type(e).__name__}


def probe_06_email_field_name_method():
    """O03 [A vs B vs D]: Patches A, B, D use get_email_field_name(), Patch C uses direct 'email'.
    Observes behavior when user has custom email field name.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    # Mock user with custom email field name
    class MockUserCustomEmail:
        def __init__(self, pk, password, last_login, contact_email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.contact_email = contact_email
        
        def get_email_field_name(self):
            return 'contact_email'
    
    user = MockUserCustomEmail(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), contact_email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'has_contact_email': 'test@example.com' in hash_value}
    except Exception as e:
        return {'hash_value': None, 'error': type(e).__name__}


def probe_07_empty_email_handling():
    """O03 [C vs others]: Patch C uses getattr(user, 'email', '') directly, others use get_email_field_name().
    Tests behavior with empty email string.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUserEmptyEmail:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUserEmptyEmail(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='')
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'empty_email_in_hash': '' in hash_value or 'None' in hash_value or 'null' in hash_value.lower()}
    except Exception as e:
        return {'hash_value': None, 'error': type(e).__name__}


def probe_08_none_email_handling():
    """O03 [A vs B vs D]: How patches handle None email values.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUserNoneEmail:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUserNoneEmail(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email=None)
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'none_handled': 'None' not in hash_value or 'null' not in hash_value.lower()}
    except Exception as e:
        return {'hash_value': None, 'error': type(e).__name__}


def probe_09_timestamp_position():
    """O02 [all]: Verify timestamp is still included and in expected position relative to other fields.
    PRESERVE: This tests backward compatibility of field ordering.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    timestamp = 1234567890
    hash_value = generator._make_hash_value(user, timestamp)
    
    # Check if timestamp appears after the core fields (pk, password, last_login) and before email
    pk_pos = hash_value.find(str(user.pk))
    pwd_pos = hash_value.find(user.password)
    login_pos = hash_value.find(str(user.last_login).replace(' ', '').replace('-', '').replace(':', ''))
    ts_pos = hash_value.find(str(timestamp))
    email_pos = hash_value.find('test@example.com')
    
    return {
        'pk_before_ts': pk_pos < ts_pos if pk_pos != -1 and ts_pos != -1 else False,
        'pwd_before_ts': pwd_pos < ts_pos if pwd_pos != -1 and ts_pos != -1 else False,
        'login_before_ts': login_pos < ts_pos if login_pos != -1 and ts_pos != -1 else False,
        'email_after_ts': email_pos > ts_pos if email_pos != -1 and ts_pos != -1 else False,
        'hash_value_len': len(hash_value)
    }


def probe_10_legacy_token_compatibility():
    """O04 [all]: check_token should handle legacy tokens (pre-email inclusion).
    PRESERVE: Tests that legacy token validation path still works.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from django.test import TestCase
    from unittest.mock import patch, MagicMock
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    # Mock the legacy token generation
    try:
        with patch.object(generator, '_make_token_with_timestamp') as mock_make:
            mock_make.return_value = "123456-abcdef"
            token = generator.make_token(user)
            
        # Test check_token with a valid token structure
        with patch.object(generator, '_make_token_with_timestamp') as mock_make_check:
            mock_make_check.return_value = "123456-abcdef"
            result = generator.check_token(user, "123456-abcdef")
            
        return {'check_token_result': result, 'token': token}
    except Exception as e:
        return {'check_token_result': None, 'error': type(e).__name__}


def probe_11_email_in_different_positions():
    """O01 [A vs C vs D]: Different patches add email at different positions in the hash string.
    Patch A: ... + str(timestamp) + str(email)
    Patch C: ... + str(email) + str(timestamp)
    Patch D: ... + user_email + str(timestamp)
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    timestamp = 1234567890
    hash_value = generator._make_hash_value(user, timestamp)
    
    # Find positions of key components
    ts_str = str(timestamp)
    email_str = 'test@example.com'
    
    ts_pos = hash_value.find(ts_str)
    email_pos = hash_value.find(email_str)
    
    return {
        'timestamp_position': ts_pos,
        'email_position': email_pos,
        'email_before_timestamp': email_pos < ts_pos if email_pos != -1 and ts_pos != -1 else None,
        'email_after_timestamp': email_pos > ts_pos if email_pos != -1 and ts_pos != -1 else None,
        'hash_contains_email': email_str in hash_value,
        'hash_contains_timestamp': ts_str in hash_value
    }


def probe_12_get_email_field_name_exception():
    """O03 [D]: Patch D has try/except around get_email_field_name(), others don't.
    Tests behavior when get_email_field_name() raises an exception.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUserExceptionEmail:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
        
        def get_email_field_name(self):
            raise AttributeError("No email field")
    
    user = MockUserExceptionEmail(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'exception_handled': True}
    except AttributeError:
        return {'hash_value': None, 'exception_handled': False, 'error': 'AttributeError'}
    except Exception as e:
        return {'hash_value': None, 'exception_handled': False, 'error': type(e).__name__}


def probe_13_abstract_base_user_compatibility():
    """O03 [all]: Test with AbstractBaseUser-like user that may not have email.
    PRESERVE: Tests basic compatibility with Django's AbstractBaseUser contract.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    # Mock minimal AbstractBaseUser behavior
    class MockAbstractBaseUser:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
    
    user = MockAbstractBaseUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'success': True}
    except Exception as e:
        return {'hash_value': None, 'success': False, 'error': type(e).__name__}


def probe_14_email_field_name_fallback():
    """O03 [A vs B vs D]: All patches A, B, D use get_email_field_name() but with different fallbacks.
    Tests what happens when get_email_field_name() returns non-existent field.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUserBadField:
        def __init__(self, pk, password, last_login):
            self.pk = pk
            self.password = password
            self.last_login = last_login
        
        def get_email_field_name(self):
            return 'nonexistent_email_field'
    
    user = MockUserBadField(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1))
    generator = PasswordResetTokenGenerator()
    
    try:
        hash_value = generator._make_hash_value(user, 1234567890)
        return {'hash_value': hash_value, 'contains_empty': '' in hash_value or 'None' in hash_value}
    except Exception as e:
        return {'hash_value': None, 'error': type(e).__name__}


def probe_15_token_generation_consistency():
    """PRESERVE: make_token should generate consistent tokens for same user/timestamp.
    Tests that token generation is deterministic.
    """
    from django.contrib.auth.tokens import PasswordResetTokenGenerator
    from datetime import datetime
    
    class MockUser:
        def __init__(self, pk, password, last_login, email):
            self.pk = pk
            self.password = password
            self.last_login = last_login
            self.email = email
    
    user = MockUser(pk=1, password='pbkdf2_sha256$260000$abc$def', last_login=datetime(2020, 1, 1), email='test@example.com')
    generator = PasswordResetTokenGenerator()
    
    try:
        token1 = generator.make_token(user)
        token2 = generator.make_token(user)
        return {'tokens_equal': token1 == token2, 'token1': token1, 'token2': token2}
    except Exception as e:
        return {'tokens_equal': False, 'error': type(e).__name__}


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
