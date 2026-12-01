import sys
from unittest.mock import patch, MagicMock

def probe_01_username_field_unique():
    """O01: Check that auth.E003 is skipped when USERNAME_FIELD has unique=True"""
    # Simulate a user model with unique=True on USERNAME_FIELD
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    # Mock settings and apps to avoid real Django setup
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        # Mock user model with unique=True
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = True
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_app_config = MagicMock()
        mock_app_config.get_model.return_value = mock_user_model
        mock_apps.get_model.return_value = mock_user_model
        
        # Run the check
        errors = checks.check_user_model()
        
        # Return whether auth.E003 is present
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_02_username_field_not_unique_no_constraint():
    """O02: Check that auth.E003 is raised when USERNAME_FIELD is not unique and no constraint"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_03_auth_backends_not_default():
    """O03: Check that auth.W004 is raised instead of auth.E003 when AUTHENTICATION_BACKENDS is not default"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['my.custom.Backend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        e003 = [e.id for e in errors if e.id == 'auth.E003']
        w004 = [e.id for e in errors if e.id == 'auth.W004']
        
        return {'e003': e003, 'w004': w004}

def probe_04_other_checks_preserved():
    """PRESERVE: Check that auth.E001, auth.E002, auth.C009, auth.C010 are still performed"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model.REQUIRED_FIELDS = ['username']  # triggers E002
        mock_user_model._meta.get_field.return_value.unique = True
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        
        # Mock is_anonymous as method to trigger C009
        mock_user_model.return_value.is_anonymous = lambda: None
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        ids = [e.id for e in errors]
        return {
            'e001': 'auth.E001' in ids,
            'e002': 'auth.E002' in ids,
            'c009': 'auth.C009' in ids,
            'c010': 'auth.C010' in ids
        }

def probe_05_total_unique_constraints_used():
    """O05: Check that cls._meta.total_unique_constraints is used (not just .constraints)"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        
        # Mock total_unique_constraints to contain our constraint
        mock_total_unique_constraints = MagicMock()
        mock_total_unique_constraints.__iter__.return_value = []
        mock_user_model._meta.total_unique_constraints = mock_total_unique_constraints
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        # This will fail with AttributeError if patch doesn't use total_unique_constraints
        try:
            errors = checks.check_user_model()
            return 'total_unique_constraints_accessed'
        except AttributeError as e:
            if 'total_unique_constraints' in str(e):
                return 'total_unique_constraints_not_used'
            raise

def probe_06_condition_none_check():
    """O06: Check that only constraints with condition=None are considered"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    from django.db.models import UniqueConstraint
    from django.db.models.query_utils import Q
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Create a conditional constraint (should be ignored)
        conditional_constraint = MagicMock()
        conditional_constraint.fields = ('username',)
        conditional_constraint.condition = Q(active=True)  # not None
        
        # Create an unconditional constraint (should be considered)
        unconditional_constraint = MagicMock()
        unconditional_constraint.fields = ('username',)
        unconditional_constraint.condition = None
        
        mock_user_model._meta.constraints = [conditional_constraint, unconditional_constraint]
        mock_user_model._meta.total_unique_constraints = [unconditional_constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_07_single_field_constraint():
    """O01 [A vs B vs D]: Check behavior with single-field UniqueConstraint"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    from django.db.models import UniqueConstraint
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Single-field constraint
        constraint = MagicMock()
        constraint.fields = ('username',)
        constraint.condition = None
        constraint.__class__.__name__ = 'UniqueConstraint'
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_08_multi_field_constraint():
    """O01 [A vs B vs C vs D]: Check behavior with multi-field UniqueConstraint containing USERNAME_FIELD"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Multi-field constraint that includes username
        constraint = MagicMock()
        constraint.fields = ('username', 'email')
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_09_constraint_with_condition():
    """O06 [A vs B vs D]: Check behavior with UniqueConstraint having condition=True"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Constraint with condition (should be ignored)
        constraint = MagicMock()
        constraint.fields = ('username',)
        constraint.condition = 'some_condition'  # not None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = []  # empty since condition is not None
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_10_non_uniqueconstraint():
    """O06 [C vs others]: Check behavior with non-UniqueConstraint in constraints"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Non-UniqueConstraint (e.g., CheckConstraint)
        non_unique_constraint = MagicMock()
        non_unique_constraint.fields = ('username',)  # but it's not a UniqueConstraint
        non_unique_constraint.condition = None
        non_unique_constraint.__class__.__name__ = 'CheckConstraint'
        
        mock_user_model._meta.constraints = [non_unique_constraint]
        mock_user_model._meta.total_unique_constraints = []  # should be empty
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_11_empty_constraints():
    """O01 [A vs B vs C vs D]: Check behavior with empty constraints list"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        mock_user_model._meta.constraints = []
        mock_user_model._meta.total_unique_constraints = []
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_12_field_name_mismatch():
    """O01 [C vs others]: Check behavior when USERNAME_FIELD is in constraint.fields but not exactly matching"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Constraint with different field name
        constraint = MagicMock()
        constraint.fields = ('user_name',)  # not 'username'
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_13_case_sensitive_fields():
    """O01 [A vs B vs D]: Check behavior with case-sensitive field matching"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'Username'  # capitalized
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Constraint with lowercase field
        constraint = MagicMock()
        constraint.fields = ('username',)  # lowercase
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_14_tuple_vs_list_fields():
    """O01 [A vs B vs D]: Check behavior with fields as list vs tuple"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Constraint with fields as list (not tuple)
        constraint = MagicMock()
        constraint.fields = ['username']  # list, not tuple
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_15_multiple_constraints():
    """O01 [A vs B vs D]: Check behavior with multiple constraints, some valid some not"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Valid constraint
        valid_constraint = MagicMock()
        valid_constraint.fields = ('username',)
        valid_constraint.condition = None
        
        # Invalid constraint (different field)
        invalid_constraint = MagicMock()
        invalid_constraint.fields = ('email',)
        invalid_constraint.condition = None
        
        mock_user_model._meta.constraints = [valid_constraint, invalid_constraint]
        mock_user_model._meta.total_unique_constraints = [valid_constraint, invalid_constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_16_no_constraints_attribute():
    """O05 [C vs others]: Check behavior when _meta doesn't have total_unique_constraints"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Remove total_unique_constraints attribute to test fallback
        mock_user_model._meta.total_unique_constraints = None
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        try:
            errors = checks.check_user_model()
            return 'no_error'
        except AttributeError as e:
            return f'attribute_error: {str(e)}'

def probe_17_field_not_in_constraints():
    """O02 [A vs B vs C vs D]: Check behavior when USERNAME_FIELD is not in any constraint fields"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'username'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        # Constraint with different field
        constraint = MagicMock()
        constraint.fields = ('email',)
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']

def probe_18_unicode_field_name():
    """O01 [A vs B vs D]: Check behavior with unicode USERNAME_FIELD"""
    from django.core import checks
    from django.conf import settings
    from django.apps import apps
    
    with patch('django.contrib.auth.checks.apps') as mock_apps, \
         patch('django.contrib.auth.checks.settings') as mock_settings:
        
        mock_user_model = MagicMock()
        mock_user_model.USERNAME_FIELD = 'uѕername'  # unicode 's'
        mock_user_model._meta.get_field.return_value.unique = False
        mock_user_model._meta.object_name = 'User'
        
        constraint = MagicMock()
        constraint.fields = ('uѕername',)
        constraint.condition = None
        
        mock_user_model._meta.constraints = [constraint]
        mock_user_model._meta.total_unique_constraints = [constraint]
        
        mock_settings.AUTH_USER_MODEL = 'auth.User'
        mock_settings.AUTHENTICATION_BACKENDS = ['django.contrib.auth.backends.ModelBackend']
        
        mock_apps.get_model.return_value = mock_user_model
        
        errors = checks.check_user_model()
        
        return [e.id for e in errors if e.id == 'auth.E003']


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
