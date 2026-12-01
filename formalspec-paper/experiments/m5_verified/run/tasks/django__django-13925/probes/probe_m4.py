def probe_01_inherited_pk_no_auto_field():
    """PRESERVE: When a model inherits from an abstract base with explicit PK, no W042 should be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    # Define abstract base with explicit PK
    class Entity(models.Model):
        id = models.UUIDField(primary_key=True)
        
        class Meta:
            abstract = True
    
    # Concrete model inheriting PK
    class User(Entity):
        name = models.CharField(max_length=100)
    
    # Run checks and collect warnings
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_02_concrete_parent_pk_inheritance():
    """PRESERVE: When a model inherits from concrete parent with explicit PK, no W042 should be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    # Concrete parent with explicit PK
    class Entity(models.Model):
        id = models.IntegerField(primary_key=True)
    
    # Child model (MTI)
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_03_proxy_model_with_inherited_pk():
    """PRESERVE: Proxy models should not trigger W042 when inheriting PK from concrete parent."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    class UserProxy(User):
        class Meta:
            proxy = True
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_04_no_pk_defined_in_concrete_model():
    """O03: When concrete model has no PK defined and no inherited PK, W042 must be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class User(models.Model):
        name = models.CharField(max_length=100)
        # No primary key defined
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_05_abstract_base_no_pk_concrete_child():
    """O03: When abstract base has no PK and concrete child has no PK, W042 must be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class BaseEntity(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class User(BaseEntity):
        pass  # No PK defined
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_06_explicit_auto_field_in_concrete_model():
    """PRESERVE: Explicitly defined AutoField in concrete model should not trigger W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class User(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_07_explicit_bigauto_field_in_concrete_model():
    """PRESERVE: Explicitly defined BigAutoField in concrete model should not trigger W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class User(models.Model):
        id = models.BigAutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_08_inherited_pk_from_abstract_with_auto_field():
    """O03: When abstract base defines AutoField PK and concrete inherits, W042 should NOT be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_09_inherited_pk_from_abstract_with_bigauto_field():
    """O03: When abstract base defines BigAutoField PK and concrete inherits, W042 should NOT be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.BigAutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_10_multiple_inheritance_with_pk():
    """O03: When model inherits from multiple bases, only one with PK should matter; no spurious W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Base1(models.Model):
        id = models.UUIDField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class Base2(models.Model):
        extra = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class User(Base1, Base2):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_11_concrete_parent_with_auto_field_pk():
    """O03: When concrete parent has AutoField PK and child inherits via MTI, no W042 should be raised."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_12_no_pk_but_explicit_default_auto_field_setting():
    """PRESERVE: When DEFAULT_AUTO_FIELD is set, models without PK should use it and not trigger W042."""
    import django
    from django.conf import settings
    from django.db import models
    from django.core.checks import run_checks
    
    # Temporarily override setting
    original_setting = getattr(settings, 'DEFAULT_AUTO_FIELD', None)
    try:
        settings.DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
        
        class User(models.Model):
            name = models.CharField(max_length=100)
            # No PK defined
        
        errors = run_checks()
        w042_warnings = [e for e in errors if e.id == 'models.W042']
        return len(w042_warnings)
    finally:
        if original_setting is None:
            delattr(settings, 'DEFAULT_AUTO_FIELD')
        else:
            setattr(settings, 'DEFAULT_AUTO_FIELD', original_setting)


def probe_13_abstract_base_with_manual_pk_and_concrete_child_with_manual_pk():
    """O03: When both abstract base and concrete child define PK, child's should be used, no W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.UUIDField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class User(Entity):
        id = models.IntegerField(primary_key=True)  # Overrides inherited
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_14_proxy_model_with_no_pk_defined():
    """O03: Proxy model with no PK defined should inherit PK from concrete parent, no W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    class UserProxy(User):
        class Meta:
            proxy = True
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_15_inherited_pk_from_concrete_parent_with_custom_auto_field():
    """O03: When concrete parent uses custom AutoField subclass, child should inherit without W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class CustomAutoField(models.AutoField):
        pass
    
    class Entity(models.Model):
        id = CustomAutoField(primary_key=True)
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_16_explicit_pk_in_child_of_abstract_with_no_pk():
    """PRESERVE: When abstract base has no PK but child explicitly defines one, no W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class BaseEntity(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class User(BaseEntity):
        id = models.AutoField(primary_key=True)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_17_multiple_concrete_parents_with_pk():
    """O03: Multiple concrete parents with PK should cause error, but W042 should not be the issue."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    # This should raise FieldError during model creation, not W042 warning
    # But we test that W042 is not raised inappropriately
    try:
        class Parent1(models.Model):
            id = models.AutoField(primary_key=True)
        
        class Parent2(models.Model):
            id = models.AutoField(primary_key=True)
        
        # This will fail during metaclass creation, but we want to observe W042 count
        # We'll catch the exception and check if W042 appears in errors
        class User(Parent1, Parent2):
            name = models.CharField(max_length=100)
        
        errors = run_checks()
        w042_warnings = [e for e in errors if e.id == 'models.W042']
        return len(w042_warnings)
    except Exception:
        # If model creation fails, we can't run checks, so return 0 as baseline
        return 0


def probe_18_inherited_pk_from_abstract_with_auto_created_false():
    """O03: When abstract base defines PK with auto_created=False, concrete child should inherit without W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True, auto_created=False)
        
        class Meta:
            abstract = True
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_19_concrete_parent_with_non_auto_pk_and_child():
    """O03: When concrete parent has non-AutoField PK (e.g., CharField), child should inherit without W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        code = models.CharField(primary_key=True, max_length=10)
    
    class User(Entity):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


def probe_20_abstract_base_with_pk_and_mixin_without_pk():
    """O03: When model inherits from abstract base with PK and mixin without PK, no W042."""
    import django
    from django.db import models
    from django.core.checks import run_checks
    
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class Mixin:
        extra_attr = "test"
    
    class User(Entity, Mixin):
        name = models.CharField(max_length=100)
    
    errors = run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042']
    return len(w042_warnings)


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
