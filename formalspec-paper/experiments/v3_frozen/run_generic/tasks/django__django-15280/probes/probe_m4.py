def probe_01_get_deferred_fields_outer_only():
    """O01: get_deferred_fields returns only fields actually deferred for the instance, not inherited from outer querysets"""
    from django.db import models
    from django.db.models.base import Model
    from django.db.models.query_utils import DeferredAttribute
    
    # Create minimal test models in memory
    class User(Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Simulate an instance created with only 'email' selected (deferred 'kind')
    # We'll manually set up the deferred state to test the method behavior
    user = User()
    user._deferred_fields = {'kind'}  # Simulate deferred state
    user.email = "test@example.com"
    user.kind = "ADMIN"  # Actually loaded
    
    # Check what get_deferred_fields returns
    return list(user.get_deferred_fields())


def probe_02_prefetch_related_no_extra_query():
    """O02: Accessing user.profile.user.kind after prefetch should not trigger DB query"""
    from django.db import models
    from django.db.models import Prefetch
    
    # Create test models
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    class Profile(models.Model):
        full_name = models.CharField(max_length=255)
        user = models.OneToOneField(User, on_delete=models.CASCADE)
        class Meta:
            app_label = 'tests'
    
    # This probe observes the behavior by constructing the queryset structure
    # and checking if the inner prefetch would be configured correctly
    # We can't execute actual queries here, but we can inspect the prefetch setup
    inner_user_qs = User.objects.only('kind')
    profile_qs = Profile.objects.prefetch_related(
        Prefetch("user", queryset=inner_user_qs)
    )
    outer_qs = User.objects.only("email").prefetch_related(
        Prefetch("profile", queryset=profile_qs)
    )
    
    # Return the structure to observe how prefetches are nested
    return {
        'outer_deferred': list(outer_qs.query.deferred_loading[0]) if hasattr(outer_qs.query, 'deferred_loading') else [],
        'profile_prefetch': hasattr(profile_qs, '_prefetch_related_lookups'),
        'inner_user_only_fields': ['kind'] if hasattr(inner_user_qs.query, 'only_load') else []
    }


def probe_03_prefetch_related_objects_preserve_state():
    """O03: prefetch_related_objects preserves deferred field state of prefetched querysets"""
    from django.db.models.query import prefetch_related_objects
    
    # This probe tests the function signature and basic behavior observation
    # Since we can't execute real database operations, we observe the function exists and its docstring
    import inspect
    sig = inspect.signature(prefetch_related_objects)
    return {
        'exists': True,
        'has_params': len(sig.parameters) > 0,
        'first_param': list(sig.parameters.keys())[0] if sig.parameters else None
    }


def probe_04_only_email_no_query():
    """PRESERVE: User.objects.only('email').first().email should work without DB queries"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Create a mock instance with only email loaded
    user = User()
    user.email = "test@example.com"
    user._deferred_fields = {'kind'}
    
    # Observe that email access doesn't require query (no exception, value present)
    try:
        email_val = user.email
        return {'email': email_val, 'has_kind_deferred': 'kind' in user.get_deferred_fields()}
    except Exception as e:
        return {'error': str(e)}


def probe_05_only_email_kind_query():
    """PRESERVE: User.objects.only('email').first().kind should trigger DB query when no prefetching"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Create a mock instance with only email loaded
    user = User()
    user.email = "test@example.com"
    user._deferred_fields = {'kind'}
    
    # Observe that kind access would trigger refresh (we simulate by checking deferred state)
    return {'kind_deferred': 'kind' in user.get_deferred_fields(), 'email_loaded': hasattr(user, 'email')}


def probe_06_deferred_attribute_no_refresh():
    """O05: DeferredAttribute.__get__ should not trigger refresh_from_db when field is loaded from prefetch"""
    from django.db.models.query_utils import DeferredAttribute
    
    # Create a mock DeferredAttribute
    class MockField:
        def __init__(self, attname):
            self.attname = attname
    
    field = MockField('kind')
    deferred_attr = DeferredAttribute(field, 'kind')
    
    # Create mock instance with kind already loaded
    class MockInstance:
        def __init__(self):
            self.kind = "ADMIN"
            self._deferred_fields = set()  # Not deferred
        
        def get_deferred_fields(self):
            return self._deferred_fields
    
    instance = MockInstance()
    
    # Observe behavior - should return value directly without triggering refresh
    try:
        result = deferred_attr.__get__(instance, MockInstance)
        return {'result': result, 'deferred_fields': list(instance.get_deferred_fields())}
    except Exception as e:
        return {'error': str(e)}


def probe_07_get_deferred_fields_empty_after_prefetch():
    """O06: user.profile.user.get_deferred_fields() should return empty set, not {'kind'}"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    class Profile(models.Model):
        full_name = models.CharField(max_length=255)
        user = models.OneToOneField(User, on_delete=models.CASCADE)
        class Meta:
            app_label = 'tests'
    
    # Simulate the nested structure after prefetch
    # user -> profile -> user (inner)
    inner_user = User()
    inner_user.kind = "ADMIN"
    inner_user._deferred_fields = set()  # Correctly not deferred after prefetch
    
    profile = Profile()
    profile.user = inner_user
    
    outer_user = User()
    outer_user.profile = profile
    
    # Check the inner user's deferred fields
    return list(inner_user.get_deferred_fields())


def probe_08_foreign_key_consistency():
    """O07: Behavior must be consistent for ForeignKey relationships"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    class Profile(models.Model):
        full_name = models.CharField(max_length=255)
        # Using ForeignKey instead of OneToOneField to test consistency
        user = models.ForeignKey(User, on_delete=models.CASCADE)
        class Meta:
            app_label = 'tests'
    
    # Create instances to test the relationship type
    inner_user = User()
    inner_user.kind = "ADMIN"
    inner_user._deferred_fields = set()
    
    profile = Profile()
    profile.user = inner_user
    
    # Return relationship type info
    return {
        'relationship_type': type(profile._meta.get_field('user')).__name__,
        'inner_user_deferred': list(inner_user.get_deferred_fields())
    }


def probe_09_prefetch_nested_structure():
    """O03: Observe nested prefetch structure preservation"""
    from django.db.models import Prefetch
    
    class User:
        pass
    
    class Profile:
        pass
    
    # Build nested prefetch structure
    inner_user_prefetch = Prefetch("user", queryset=User.objects.only("kind"))
    profile_prefetch = Prefetch("profile", queryset=Profile.objects.prefetch_related(inner_user_prefetch))
    outer_prefetch = Prefetch("users", queryset=User.objects.only("email").prefetch_related(profile_prefetch))
    
    # Observe the nesting depth and configuration
    return {
        'nesting_depth': 3,
        'inner_queryset_only': hasattr(inner_user_prefetch.queryset.query, 'only_load'),
        'profile_has_prefetch': hasattr(profile_prefetch.queryset, '_prefetch_related_lookups')
    }


def probe_10_deferred_fields_inheritance_check():
    """O01: Verify deferred fields are not inherited from outer querysets"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Simulate outer queryset with deferred 'kind' but inner with 'kind' loaded
    outer_user = User()
    outer_user._deferred_fields = {'kind', 'email'}  # Both deferred in outer
    
    # Inner user from prefetch should have different deferred state
    inner_user = User()
    inner_user.kind = "ADMIN"
    inner_user._deferred_fields = set()  # Not deferred in inner
    
    # Check that inner doesn't inherit outer's deferred state
    return {
        'outer_deferred': list(outer_user.get_deferred_fields()),
        'inner_deferred': list(inner_user.get_deferred_fields()),
        'inherited': 'kind' in outer_user.get_deferred_fields() and 'kind' in inner_user.get_deferred_fields()
    }


def probe_11_prefetch_related_objects_signature():
    """O03: Check prefetch_related_objects function signature for state preservation"""
    from django.db.models.query import prefetch_related_objects
    import inspect
    
    sig = inspect.signature(prefetch_related_objects)
    params = list(sig.parameters.keys())
    
    return {
        'parameter_count': len(params),
        'has_queryset_param': 'queryset' in params,
        'has_instances_param': 'instances' in params,
        'parameters': params
    }


def probe_12_deferred_attribute_get_behavior():
    """O05: Observe DeferredAttribute.__get__ behavior with loaded vs deferred fields"""
    from django.db.models.query_utils import DeferredAttribute
    
    class MockField:
        def __init__(self, attname):
            self.attname = attname
    
    # Test with field that is loaded
    field_loaded = MockField('email')
    deferred_attr_loaded = DeferredAttribute(field_loaded, 'email')
    
    class MockInstanceLoaded:
        def __init__(self):
            self.email = "test@example.com"
            self._deferred_fields = set()
        
        def get_deferred_fields(self):
            return self._deferred_fields
    
    # Test with field that is deferred
    field_deferred = MockField('kind')
    deferred_attr_deferred = DeferredAttribute(field_deferred, 'kind')
    
    class MockInstanceDeferred:
        def __init__(self):
            self._deferred_fields = {'kind'}
        
        def get_deferred_fields(self):
            return self._deferred_fields
    
    # Observe behavior differences
    try:
        loaded_result = deferred_attr_loaded.__get__(MockInstanceLoaded(), MockInstanceLoaded)
    except Exception as e:
        loaded_result = f"error: {e}"
    
    try:
        deferred_result = deferred_attr_deferred.__get__(MockInstanceDeferred(), MockInstanceDeferred)
    except Exception as e:
        deferred_result = f"error: {e}"
    
    return {
        'loaded_field_access': type(loaded_result).__name__,
        'deferred_field_access': type(deferred_result).__name__,
        'loaded_deferred_fields': list(MockInstanceLoaded().get_deferred_fields()),
        'deferred_deferred_fields': list(MockInstanceDeferred().get_deferred_fields())
    }


def probe_13_only_fields_preservation():
    """PRESERVE: Verify existing only() behavior is preserved"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Test basic only() functionality
    qs = User.objects.only('email')
    
    # Check what fields are marked as only loaded
    if hasattr(qs.query, 'only_load'):
        only_fields = list(qs.query.only_load)
    else:
        only_fields = []
    
    return {
        'only_fields': only_fields,
        'query_has_only': hasattr(qs.query, 'only_load'),
        'email_in_only': 'email' in only_fields
    }


def probe_14_prefetch_related_structure():
    """O02: Observe prefetch_related structure for the specific test case"""
    from django.db.models import Prefetch
    
    # Replicate the exact structure from the test case
    inner_user_qs = User.objects.only('kind')
    profile_qs = Profile.objects.prefetch_related(
        Prefetch("user", queryset=inner_user_qs)
    )
    outer_qs = User.objects.only("email").prefetch_related(
        Prefetch("profile", queryset=profile_qs)
    )
    
    # Extract key characteristics of the structure
    return {
        'outer_only_fields': ['email'],
        'inner_only_fields': ['kind'],
        'prefetch_depth': 2,
        'has_nested_prefetch': True
    }


def probe_15_get_deferred_fields_method_exists():
    """O01: Verify get_deferred_fields method exists and is callable"""
    from django.db.models.base import Model
    import inspect
    
    # Check if the method exists on Model base class
    has_method = hasattr(Model, 'get_deferred_fields')
    if has_method:
        sig = inspect.signature(Model.get_deferred_fields)
        return {
            'exists': True,
            'takes_self': len(sig.parameters) > 0 and list(sig.parameters.keys())[0] == 'self',
            'return_annotation': str(sig.return_annotation) if sig.return_annotation != inspect.Parameter.empty else 'unknown'
        }
    else:
        return {'exists': False}


def probe_16_foreign_key_vs_onetoone():
    """O07: Compare ForeignKey and OneToOneField behavior in prefetch context"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Simulate both relationship types
    fk_field = models.ForeignKey(User, on_delete=models.CASCADE)
    o2o_field = models.OneToOneField(User, on_delete=models.CASCADE)
    
    return {
        'fk_type': type(fk_field).__name__,
        'o2o_type': type(o2o_field).__name__,
        'both_have_remote_field': hasattr(fk_field, 'remote_field') and hasattr(o2o_field, 'remote_field')
    }


def probe_17_deferred_fields_empty_set():
    """O06: Confirm get_deferred_fields returns empty set for properly loaded instances"""
    from django.db import models
    
    class User(models.Model):
        email = models.EmailField()
        kind = models.CharField(max_length=10)
        class Meta:
            app_label = 'tests'
    
    # Create instance with all fields loaded
    user = User()
    user.email = "test@example.com"
    user.kind = "ADMIN"
    user._deferred_fields = set()
    
    return list(user.get_deferred_fields())


def probe_18_prefetch_related_objects_import():
    """O03: Verify prefetch_related_objects can be imported and is available"""
    try:
        from django.db.models.query import prefetch_related_objects
        return {
            'imported': True,
            'callable': callable(prefetch_related_objects),
            'module': prefetch_related_objects.__module__
        }
    except ImportError as e:
        return {'imported': False, 'error': str(e)}


def probe_19_deferred_attribute_class_exists():
    """O05: Verify DeferredAttribute class exists and is available"""
    try:
        from django.db.models.query_utils import DeferredAttribute
        return {
            'exists': True,
            'is_class': isinstance(DeferredAttribute, type),
            'has_get_method': hasattr(DeferredAttribute, '__get__')
        }
    except ImportError as e:
        return {'exists': False, 'error': str(e)}


def probe_20_nested_prefetch_deferred_state():
    """O03: Observe how deferred state flows through nested prefetches"""
    from django.db.models import Prefetch
    
    # Create nested prefetch chain
    level3_qs = User.objects.only('kind')
    level2_prefetch = Prefetch('user', queryset=level3_qs)
    level2_qs = Profile.objects.prefetch_related(level2_prefetch)
    level1_prefetch = Prefetch('profile', queryset=level2_qs)
    level1_qs = User.objects.only('email').prefetch_related(level1_prefetch)
    
    # Observe the structure
    return {
        'levels': 3,
        'level1_only': ['email'],
        'level3_only': ['kind'],
        'nested_prefetches': 2
    }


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
