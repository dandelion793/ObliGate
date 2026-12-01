import io
import sys
from unittest.mock import patch

def probe_01_inherited_pk_no_w042():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Creates a parent model with explicit PK and child inheriting it, then runs system checks.
    """
    # Import inside function to avoid dependency issues
    from django.db import models
    from django.core import checks
    
    # Define models inline
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class Child(Parent):
        name = models.CharField(max_length=100)
    
    # Capture check output
    with io.StringIO() as captured_output:
        with patch('sys.stdout', captured_output):
            # Run checks - we need to trigger the model checks that include _check_default_pk
            # Since we can't easily call _check_default_pk directly without Django app setup,
            # we simulate by checking if W042 appears in the warnings for Child
            errors = Child.check()
            # Look for W042 in any error messages
            w042_found = any('W042' in str(e) for e in errors)
            return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_02_auto_created_pk_triggers_w042():
    """
    O02: _check_default_pk should only raise models.W042 when the primary key is auto-created and not inherited from a parent class.
    Tests a model with no explicit PK (should get auto-created) and verify W042 is raised.
    """
    from django.db import models
    from django.core import checks
    
    class AutoCreatedPKModel(models.Model):
        name = models.CharField(max_length=100)
        # No explicit PK - should get auto-created id field
    
    errors = AutoCreatedPKModel.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_03_manual_pk_no_inheritance_triggers_w042():
    """
    O03: _check_default_pk should preserve existing behavior for models that do not inherit from other models (i.e., models with manually defined primary keys should still trigger W042 if they are auto-created).
    Tests a model with manually defined PK that is auto-created (like AutoField) - should trigger W042.
    """
    from django.db import models
    
    class ManualAutoPKModel(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = ManualAutoPKModel.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_04_no_pk_defines_triggers_w042():
    """
    O04: _check_default_pk should preserve existing behavior for models that have no explicitly defined primary key (i.e., should still trigger W042 for auto-created default primary keys).
    Tests model with no PK definition at all - should trigger W042.
    """
    from django.db import models
    
    class NoPKModel(models.Model):
        name = models.CharField(max_length=100)
        # No primary key defined
    
    errors = NoPKModel.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_05_abstract_parent_with_pk():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests abstract parent with explicit PK and concrete child.
    """
    from django.db import models
    
    class AbstractParent(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class ConcreteChild(AbstractParent):
        name = models.CharField(max_length=100)
    
    errors = ConcreteChild.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_06_multiple_inheritance_pk():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests multiple inheritance where one parent provides PK.
    """
    from django.db import models
    
    class BasePK(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True
    
    class Mixin:
        extra_field = "mixin"
    
    class MultiInherit(BasePK, Mixin, models.Model):
        name = models.CharField(max_length=100)
    
    errors = MultiInherit.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_07_proxy_model_inherits_pk():
    """
    PRESERVE: Proxy models should preserve existing behavior - they inherit PK from base and should not trigger W042.
    """
    from django.db import models
    
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    class Proxy(Base):
        class Meta:
            proxy = True
    
    errors = Proxy.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_08_concrete_parent_inheritance():
    """
    PRESERVE: Concrete parent inheritance should preserve existing behavior - child gets parent_link field but should not trigger W042 for inherited PK.
    """
    from django.db import models
    
    class ConcreteParent(models.Model):
        name = models.CharField(max_length=100)
    
    class ChildWithParentLink(ConcreteParent):
        # This will get a parent_link field, but PK comes from parent
        child_field = models.CharField(max_length=100)
    
    errors = ChildWithParentLink.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_09_explicit_pk_non_autofield():
    """
    PRESERVE: Models with explicit non-AutoField PK (e.g., CharField with primary_key=True) should not trigger W042.
    """
    from django.db import models
    
    class ExplicitCharPK(models.Model):
        code = models.CharField(max_length=10, primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = ExplicitCharPK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_10_inherited_pk_from_concrete():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests inheritance from concrete (non-abstract) parent with explicit PK.
    """
    from django.db import models
    
    class ConcreteParent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    class ChildFromConcrete(ConcreteParent):
        child_name = models.CharField(max_length=100)
    
    errors = ChildFromConcrete.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_11_mti_inheritance_no_w042():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests multi-table inheritance where child inherits PK from concrete parent.
    """
    from django.db import models
    
    class MTIParent(models.Model):
        name = models.CharField(max_length=100)
    
    class MTIChild(MTIParent):
        child_field = models.CharField(max_length=100)
        # Should inherit PK from parent via parent_link
    
    errors = MTIChild.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_12_explicit_pk_override():
    """
    O03: _check_default_pk should preserve existing behavior for models that do not inherit from other models.
    Tests model with explicit PK override (different field) - should still trigger W042 if it's auto-created.
    """
    from django.db import models
    
    class OverridePK(models.Model):
        custom_id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = OverridePK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_13_no_fields_model():
    """
    O04: _check_default_pk should preserve existing behavior for models that have no explicitly defined primary key.
    Tests empty model with no fields - should get auto-created PK and trigger W042.
    """
    from django.db import models
    
    class EmptyModel(models.Model):
        pass
    
    errors = EmptyModel.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_14_inherited_pk_from_mixin():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests mixin pattern with PK definition.
    """
    from django.db import models
    
    class PKMixin:
        id = models.AutoField(primary_key=True)
    
    class ModelWithPKMixin(PKMixin, models.Model):
        name = models.CharField(max_length=100)
    
    errors = ModelWithPKMixin.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_15_abstract_with_no_pk():
    """
    PRESERVE: Abstract models with no PK should not trigger W042 (since they don't get auto-created PK).
    """
    from django.db import models
    
    class AbstractNoPK(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    # Abstract models don't get checked for W042 since they don't have auto-created PKs
    errors = AbstractNoPK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_16_explicit_bigautofield():
    """
    PRESERVE: Models with explicit BigAutoField should not trigger W042 (they're not the default auto-created field).
    """
    from django.db import models
    
    class ExplicitBigPK(models.Model):
        id = models.BigAutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    errors = ExplicitBigPK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_17_inherited_pk_with_custom_name():
    """
    O01: _check_default_pk should not raise models.W042 when the model inherits a primary key from a parent class that has primary_key=True explicitly set.
    Tests inheritance where PK field has custom name (not 'id').
    """
    from django.db import models
    
    class CustomPKParent(models.Model):
        custom_id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class ChildWithCustomPK(CustomPKParent):
        child_field = models.CharField(max_length=100)
    
    errors = ChildWithCustomPK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}

def probe_18_proxy_with_no_pk_defined():
    """
    PRESERVE: Proxy models with no PK defined should inherit from base and not trigger W042.
    """
    from django.db import models
    
    class BaseWithPK(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    class ProxyNoPK(BaseWithPK):
        class Meta:
            proxy = True
    
    errors = ProxyNoPK.check()
    w042_found = any('W042' in str(e) for e in errors)
    return {'w042_found': w042_found, 'error_count': len(errors)}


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
