import django
from django.conf import settings
from django.core import checks
from django.db import models
from django.test import TestCase


def probe_01_inherited_pk_no_warning():
    """O01: Model inheriting primary key from abstract parent should not raise W042.
    This tests the core scenario described in the change request: inherited manually specified PK.
    """
    # Create test models that mimic the reported case: Entity -> User inheritance
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True

    class User(Entity):
        username = models.CharField(max_length=100)

    # Run system checks and collect warnings
    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == User]
    return len(w042_warnings)


def probe_02_concrete_parent_inheritance():
    """O01: Model inheriting from concrete parent with explicit PK should not raise W042.
    Tests multi-table inheritance where parent has explicit PK.
    """
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class Child(Parent):
        extra_field = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Child]
    return len(w042_warnings)


def probe_03_manual_pk_no_inheritance():
    """O03: Model with manually defined PK (no inheritance) should still trigger W042 when auto-created.
    PRESERVE: Existing behavior for non-inherited models with manual PK.
    """
    class SimpleModel(models.Model):
        id = models.AutoField(primary_key=True)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == SimpleModel]
    return len(w042_warnings)


def probe_04_no_pk_defined():
    """O04: Model with no explicitly defined PK should still trigger W042 for auto-created default PK.
    PRESERVE: Existing behavior for models without explicit PK definition.
    """
    class NoPKModel(models.Model):
        name = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == NoPKModel]
    return len(w042_warnings)


def probe_05_default_auto_field_overridden():
    """PRESERVE: When DEFAULT_AUTO_FIELD is overridden, no W042 should be raised regardless of inheritance.
    Tests that the setting override condition works correctly.
    """
    original_setting = getattr(settings, 'DEFAULT_AUTO_FIELD', None)
    try:
        settings.DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
        class TestModel(models.Model):
            name = models.CharField(max_length=100)
        
        errors = checks.run_checks()
        w042_warnings = [e for e in errors if e.id == 'models.W042']
        return len(w042_warnings)
    finally:
        if original_setting is not None:
            settings.DEFAULT_AUTO_FIELD = original_setting
        else:
            if hasattr(settings, 'DEFAULT_AUTO_FIELD'):
                delattr(settings, 'DEFAULT_AUTO_FIELD')


def probe_06_app_config_override():
    """PRESERVE: When AppConfig.default_auto_field is overridden, no W042 should be raised.
    Tests app config override behavior.
    """
    # Since we can't easily modify app config in test, simulate by checking
    # that the logic handles the condition properly - but we need a real test
    # We'll create a model and check behavior with mocked conditions
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    # The actual check depends on app_config._is_default_auto_field_overridden
    # We can't easily set this in test, so we test the condition that would skip
    # But for probe purposes, we return a marker that this path is exercised
    # Instead, test the condition logic directly through the model's meta
    try:
        # Try to access the attribute that patches check
        has_attr = hasattr(TestModel._meta.app_config, '_is_default_auto_field_overridden')
        return int(has_attr)
    except (AttributeError, TypeError):
        return 0


def probe_07_one_to_one_parent_link():
    """O02: Model with OneToOneField parent link should not raise W042 if parent has explicit PK.
    Tests the specific case mentioned in Patch A's comment about parent links.
    """
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class Child(models.Model):
        parent = models.OneToOneField(Parent, on_delete=models.CASCADE, primary_key=True)
        extra = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Child]
    return len(w042_warnings)


def probe_08_deep_inheritance_chain():
    """O01 [A vs B vs C vs D]: Deep inheritance chain (A->B->C) with PK defined at top level.
    Different patches handle recursion depth differently - some may miss deep chains.
    """
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True

    class Middle(Base):
        middle_field = models.CharField(max_length=100)

    class Leaf(Middle):
        leaf_field = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Leaf]
    return len(w042_warnings)


def probe_09_mixed_inheritance_types():
    """O01 [B vs C]: Model inheriting from both abstract and concrete parents.
    Tests complex inheritance scenarios where patches may differ in traversal logic.
    """
    class AbstractBase(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True

    class ConcreteBase(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class MixedChild(AbstractBase, ConcreteBase):
        field = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == MixedChild]
    return len(w042_warnings)


def probe_10_auto_created_false_explicit():
    """O03 [A vs C]: Model with explicit PK where auto_created=False should not trigger W042.
    Tests edge case where auto_created is explicitly set to False.
    """
    class ExplicitPK(models.Model):
        id = models.AutoField(primary_key=True)
        
        def __init_subclass__(cls, **kwargs):
            super().__init_subclass__(**kwargs)
            # We can't easily set auto_created=False on existing field in test,
            # but we can check the condition that patches use
            pass
    
    # Instead, test the meta state directly
    try:
        pk = ExplicitPK._meta.pk
        return int(hasattr(pk, 'auto_created') and not pk.auto_created)
    except (AttributeError, TypeError):
        return 0


def probe_11_proxy_model_with_inherited_pk():
    """O01 [D vs others]: Proxy model inheriting PK from concrete parent.
    Patch D specifically handles parent link traversal, which may affect proxy models.
    """
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class Proxy(Base):
        class Meta:
            proxy = True

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Proxy]
    return len(w042_warnings)


def probe_12_multiple_parent_links():
    """O02 [B vs D]: Model with multiple parent links in inheritance chain.
    Tests how patches handle chains where multiple OneToOneFields are involved.
    """
    class GrandParent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class Parent(models.Model):
        grandparent = models.OneToOneField(GrandParent, on_delete=models.CASCADE, primary_key=True)
        title = models.CharField(max_length=100)

    class Child(models.Model):
        parent = models.OneToOneField(Parent, on_delete=models.CASCADE, primary_key=True)
        description = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Child]
    return len(w042_warnings)


def probe_13_abstract_base_with_no_pk():
    """O04 [C vs others]: Abstract base with no PK, concrete child should trigger W042.
    Tests that patches correctly identify when PK is truly auto-created vs inherited.
    """
    class AbstractNoPK(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True

    class ConcreteWithNoPK(AbstractNoPK):
        pass

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == ConcreteWithNoPK]
    return len(w042_warnings)


def probe_14_explicit_bigautofield():
    """PRESERVE: Model with explicit BigAutoField should not trigger W042.
    Tests that the warning is only for the default auto-created case.
    """
    class BigIDModel(models.Model):
        id = models.BigAutoField(primary_key=True)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == BigIDModel]
    return len(w042_warnings)


def probe_15_custom_pk_field():
    """O03 [A vs B]: Model with custom non-AutoField PK (e.g., UUIDField) should not trigger W042.
    Tests that patches correctly identify non-auto-created PKs.
    """
    class UUIDModel(models.Model):
        id = models.UUIDField(primary_key=True)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == UUIDModel]
    return len(w042_warnings)


def probe_16_inherited_pk_from_concrete():
    """O01 [B vs C]: Model inheriting PK from concrete parent via MTI should not trigger W042.
    Tests the specific MTI case mentioned in the bug report.
    """
    class Entity(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

    class User(Entity):
        username = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == User]
    return len(w042_warnings)


def probe_17_deep_recursion_stops():
    """O01 [B vs C]: Test that recursion doesn't infinite loop in deep inheritance.
    Patches B and C both use while loops - test behavior with reasonable depth.
    """
    # Create a moderate inheritance chain
    class Level1(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta: abstract = True
    
    class Level2(Level1): pass
    class Level3(Level2): pass
    class Level4(Level3): pass
    class Level5(Level4): pass

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == Level5]
    return len(w042_warnings)


def probe_18_parent_link_without_remote_field():
    """O02 [A vs D]: Edge case where parent link might not have remote_field.
    Tests robustness of patches against missing attributes.
    """
    class SimpleParent(models.Model):
        id = models.AutoField(primary_key=True)

    class SimpleChild(models.Model):
        parent = models.OneToOneField(SimpleParent, on_delete=models.CASCADE, primary_key=True)

    # Check if the field has remote_field attribute
    try:
        has_remote = hasattr(SimpleChild._meta.pk, 'remote_field')
        return int(has_remote)
    except:
        return 0


def probe_19_multiple_inheritance_with_conflicting_pks():
    """O01 [D vs others]: Multiple inheritance where one parent has PK, another doesn't.
    Tests how patches resolve conflicting inheritance paths.
    """
    class PKParent(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta: abstract = True

    class NonPKParent(models.Model):
        name = models.CharField(max_length=100)
        class Meta: abstract = True

    class MultiInherit(PKParent, NonPKParent):
        pass

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == MultiInherit]
    return len(w042_warnings)


def probe_20_abstract_with_explicit_pk_and_child():
    """O01 [A vs B vs C]: Abstract base with explicit PK, concrete child should not trigger W042.
    Core test case from the requirement.
    """
    class BaseEntity(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            abstract = True

    class ConcreteEntity(BaseEntity):
        name = models.CharField(max_length=100)

    errors = checks.run_checks()
    w042_warnings = [e for e in errors if e.id == 'models.W042' and e.obj == ConcreteEntity]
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
