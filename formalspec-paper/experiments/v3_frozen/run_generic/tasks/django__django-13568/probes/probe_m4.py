def probe_01_username_field_unique():
    """O01: Skip auth.E003 when USERNAME_FIELD is covered by total UniqueConstraint"""
    from django.core import checks
    from django.test import TestCase
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["username"], name="user_username_unq")]
    
    # Simulate check execution
    errors = []
    # Mock the check logic for this specific case
    field = TestUser._meta.get_field("username")
    is_unique = field.unique
    total_unique_constraints = TestUser._meta.total_unique_constraints
    username_field_in_constraints = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                username_field_in_constraints = True
                break
    
    # This would be the condition in check_user_model after the change
    should_skip_e003 = is_unique or username_field_in_constraints
    return should_skip_e003


def probe_02_username_field_not_unique_no_constraint():
    """O02: Raise auth.E003 when USERNAME_FIELD is not unique and not covered by any total UniqueConstraint"""
    from django.core import checks
    from django.test import TestCase
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            pass  # No constraints
    
    # Simulate check execution
    field = TestUser._meta.get_field("username")
    is_unique = field.unique
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    username_field_in_constraints = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                username_field_in_constraints = True
                break
    
    # This would be the condition in check_user_model after the change
    should_raise_e003 = not (is_unique or username_field_in_constraints)
    return should_raise_e003


def probe_03_non_default_auth_backend():
    """O03: Preserve auth.W004 warning instead of auth.E003 error when AUTHENTICATION_BACKENDS is not default"""
    from django.conf import settings
    from django.test import TestCase, override_settings
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            pass
    
    # Simulate the check logic with non-default backend
    original_backends = settings.AUTHENTICATION_BACKENDS
    try:
        # Override to non-default backend
        with override_settings(AUTHENTICATION_BACKENDS=['django.contrib.auth.backends.AllowAllUsersModelBackend']):
            # This would trigger the W004 path in check_user_model
            field = TestUser._meta.get_field("username")
            is_unique = field.unique
            # The logic would check AUTHENTICATION_BACKENDS != ['django.contrib.auth.backends.ModelBackend']
            is_default_backend = settings.AUTHENTICATION_BACKENDS == ['django.contrib.auth.backends.ModelBackend']
            should_warn_w004 = not is_unique and not is_default_backend
            return should_warn_w004
    finally:
        pass


def probe_04_required_fields_list_check():
    """PRESERVE: Existing behavior for REQUIRED_FIELDS must be a list or tuple (auth.E001)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        REQUIRED_FIELDS = "not a list"  # Invalid type
        
        class Meta:
            pass
    
    # Check that the validation still happens
    is_required_fields_list_or_tuple = isinstance(TestUser.REQUIRED_FIELDS, (list, tuple))
    return is_required_fields_list_or_tuple


def probe_05_username_field_not_in_required_fields():
    """PRESERVE: Existing behavior for USERNAME_FIELD not included in REQUIRED_FIELDS (auth.E002)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        REQUIRED_FIELDS = ["email"]
        
        class Meta:
            pass
    
    # Check that USERNAME_FIELD is not in REQUIRED_FIELDS
    username_in_required = TestUser.USERNAME_FIELD in TestUser.REQUIRED_FIELDS
    return not username_in_required


def probe_06_is_anonymous_method_check():
    """PRESERVE: Existing behavior for is_anonymous must not be a method (auth.C009)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        def is_anonymous(self):
            return False
            
        class Meta:
            pass
    
    # Check that is_anonymous is a method
    from types import MethodType
    is_method = isinstance(TestUser().is_anonymous, MethodType)
    return is_method


def probe_07_is_authenticated_method_check():
    """PRESERVE: Existing behavior for is_authenticated must not be a method (auth.C010)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        def is_authenticated(self):
            return True
            
        class Meta:
            pass
    
    # Check that is_authenticated is a method
    from types import MethodType
    is_method = isinstance(TestUser().is_authenticated, MethodType)
    return is_method


def probe_08_partial_unique_constraint():
    """O05: Check that only total UniqueConstraints (without condition) are considered"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    from django.db.models import Q
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        email = models.EmailField()
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [
                models.UniqueConstraint(fields=["username"], name="user_username_unq"),
                models.UniqueConstraint(fields=["email"], condition=Q(is_active=True), name="user_email_active_unq")
            ]
    
    # Get total unique constraints (should exclude the conditional one)
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    # Count how many total unique constraints exist (should be 1 for username)
    count_total = 0
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                count_total += 1
    
    return count_total


def probe_09_multiple_fields_unique_constraint():
    """O05: Check USERNAME_FIELD in multi-field UniqueConstraint"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        first_name = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["username", "first_name"], name="user_username_fn_unq")]
    
    # Check if username is covered by multi-field constraint
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    username_covered = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                username_covered = True
                break
    
    return username_covered


def probe_10_empty_constraints_list():
    """O05: Handle case where there are no constraints defined"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            pass  # No constraints
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    return len(total_unique_constraints)


def probe_11_non_unique_constraint():
    """O06: Verify only UniqueConstraint instances are considered (not CheckConstraint)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    from django.db.models import Q
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [
                models.CheckConstraint(check=Q(username__isnull=False), name="user_username_not_null")
            ]
    
    # Check that CheckConstraint is not considered for E003 bypass
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    unique_constraint_count = 0
    for constraint in total_unique_constraints:
        if isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            unique_constraint_count += 1
    
    return unique_constraint_count


def probe_12_case_sensitive_field_name():
    """O05: Verify field name matching is exact (case-sensitive)"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["USERNAME"], name="user_USERNAME_unq")]
    
    # Check if constraint with uppercase field name matches
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    username_match = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields and "USERNAME" not in constraint.fields:
                username_match = True
                break
    
    return username_match


def probe_13_duplicate_username_in_constraints():
    """O05: Verify multiple constraints covering USERNAME_FIELD still works"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [
                models.UniqueConstraint(fields=["username"], name="user_username_unq1"),
                models.UniqueConstraint(fields=["username"], name="user_username_unq2")
            ]
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    username_constraints_count = 0
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                username_constraints_count += 1
    
    return username_constraints_count


def probe_14_abstract_user_model():
    """O05: Verify behavior with abstract user model"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class AbstractTestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            abstract = True
            constraints = [models.UniqueConstraint(fields=["username"], name="user_username_unq")]
    
    # Abstract models may not have total_unique_constraints populated the same way
    total_unique_constraints = getattr(AbstractTestUser._meta, 'total_unique_constraints', [])
    return len(total_unique_constraints)


def probe_15_inherited_constraints():
    """O05: Verify constraints from parent classes are considered"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class BaseUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["username"], name="base_user_username_unq")]
    
    class ConcreteUser(BaseUser):
        class Meta:
            pass
    
    # Check if concrete user inherits the constraint
    total_unique_constraints = getattr(ConcreteUser._meta, 'total_unique_constraints', [])
    username_in_inherited = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username" in constraint.fields:
                username_in_inherited = True
                break
    
    return username_in_inherited


def probe_16_empty_fields_constraint():
    """O05: Verify constraint with empty fields list doesn't cause issues"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            # This would normally raise a ValueError, but we want to test robustness
            pass
    
    # Check basic attributes exist
    has_username_field = hasattr(TestUser, 'USERNAME_FIELD')
    return has_username_field


def probe_17_custom_constraint_class():
    """O06: Verify only django.db.models.UniqueConstraint is considered, not custom subclasses"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    # Define a custom constraint class that's not UniqueConstraint
    class CustomConstraint:
        def __init__(self, fields, name):
            self.fields = fields
            self.name = name
            self.condition = None
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            # This won't be in total_unique_constraints since it's not a real constraint
            pass
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    custom_constraint_count = 0
    for constraint in total_unique_constraints:
        if not isinstance(constraint, models.UniqueConstraint):
            custom_constraint_count += 1
    
    return custom_constraint_count


def probe_18_unicode_username_field():
    """O05: Verify Unicode field names work correctly"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username_ñ = models.CharField(max_length=30, db_column='username')
        USERNAME_FIELD = "username_ñ"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["username_ñ"], name="user_username_n_unq")]
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    unicode_field_covered = False
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint) and constraint.condition is None:
            if "username_ñ" in constraint.fields:
                unicode_field_covered = True
                break
    
    return unicode_field_covered


def probe_19_none_condition_constraint():
    """O06: Verify constraint with condition=None is treated as total"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [models.UniqueConstraint(fields=["username"], condition=None, name="user_username_unq")]
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    none_condition_count = 0
    for constraint in total_unique_constraints:
        if hasattr(constraint, 'fields') and isinstance(constraint, models.UniqueConstraint):
            if constraint.condition is None:
                none_condition_count += 1
    
    return none_condition_count


def probe_20_mixed_constraint_types():
    """O05: Verify mixed constraint types in Meta.constraints"""
    from django.db import models
    from django.contrib.auth.base_user import AbstractBaseUser
    
    class TestUser(AbstractBaseUser):
        username = models.CharField(max_length=30)
        email = models.EmailField()
        USERNAME_FIELD = "username"
        
        class Meta:
            constraints = [
                models.UniqueConstraint(fields=["username"], name="user_username_unq"),
                models.CheckConstraint(check=models.Q(email__isnull=False), name="user_email_not_null"),
                models.UniqueConstraint(fields=["email"], name="user_email_unq"),
            ]
    
    total_unique_constraints = getattr(TestUser._meta, 'total_unique_constraints', [])
    unique_constraints_only = sum(
        1 for c in total_unique_constraints 
        if isinstance(c, models.UniqueConstraint) and c.condition is None
    )
    
    return unique_constraints_only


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
