def probe_01_child_model_pk_none_save_behavior():
    """O01: save in django/db/models/base.py should treat a child model instance with pk = None as a new object and perform an INSERT operation instead of UPDATE when saving"""
    from django.db import models
    from django.test import TestCase
    
    # Create minimal test models mimicking the example
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    # We cannot run actual DB operations here, but we can inspect the save logic
    # by examining how _state.adding is set and what conditions lead to INSERT vs UPDATE
    # Since we can't execute DB ops in probe, we simulate the key decision point
    # by checking the behavior of _state.adding before/after pk=None assignment
    
    # Create instance and set pk=None
    obj = Derived()
    obj.uid = None
    obj.f = True
    
    # Return the state that determines INSERT/UPDATE behavior
    return {'pk': obj.uid, '_state_adding': getattr(obj._state, 'adding', None)}


def probe_02_save_table_pk_check_scope():
    """O02: _save_table in django/db/models/base.py should check the primary key value of the current model instance (not just the parent) to determine whether to perform INSERT or UPDATE"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    # Create instance and examine which PK field is used for INSERT/UPDATE decision
    # In multi-table inheritance, the current model's PK should be checked
    obj = Derived()
    obj.uid = None
    
    # The key observation is whether the instance's own PK attribute (uid) is consulted
    # rather than some parent's PK. Since Derived inherits uid from Item, it's the same field,
    # but the logic should use the current model's perspective.
    return {
        'model_name': obj.__class__.__name__,
        'pk_field_name': obj._meta.pk.name,
        'pk_value': getattr(obj, obj._meta.pk.name, None),
        'has_own_pk': hasattr(obj.__class__, '_meta') and obj._meta.pk is not None
    }


def probe_03_state_adding_flag_on_pk_none():
    """O03: When a child model instance has its primary key set to None, the _state.adding flag should be set to True before saving to ensure INSERT behavior"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    obj = Derived()
    obj.uid = None
    
    # Check if _state.adding reflects the intended behavior for INSERT
    # The requirement is that it should be True when pk=None
    return {'pk': obj.uid, '_state_adding': getattr(obj._state, 'adding', None)}


def probe_04_non_inherited_model_pk_none_preserve():
    """PRESERVE: The existing behavior for non-inherited models must be preserved: setting pk = None on a regular model should still result in INSERT behavior"""
    from django.db import models
    
    class RegularModel(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100, default='')
        
        class Meta:
            app_label = 'test'
    
    obj = RegularModel()
    obj.id = None
    
    return {
        'model_type': 'regular',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None)
    }


def probe_05_inherited_model_pk_not_none_preserve():
    """PRESERVE: The existing behavior for inherited models with non-None primary keys must be preserved: they should continue to perform UPDATE operations"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    obj = Derived()
    obj.uid = 42  # Non-None PK
    
    return {
        'model_type': 'inherited',
        'pk': obj.uid,
        '_state_adding': getattr(obj._state, 'adding', None)
    }


def probe_06_reset_method_behavior():
    """O06: The reset method in the example should work correctly for child models, setting self.uid = None and then save() should create a new record instead of updating the existing one"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        def reset(self):
            self.uid = None
            self.f = False
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    obj = Derived()
    obj.reset()
    
    return {
        'uid_after_reset': obj.uid,
        'f_after_reset': obj.f,
        '_state_adding_after_reset': getattr(obj._state, 'adding', None)
    }


def probe_07_child_model_with_explicit_pk_assignment():
    """O01: Test child model with explicit pk=None assignment before any save"""
    from django.db import models
    
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        data = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Child(Parent):
        extra = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Child()
    obj.id = None
    obj.data = 'test'
    obj.extra = 'extra'
    
    return {
        'model': 'Child',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'data': obj.data,
        'extra': obj.extra
    }


def probe_08_abstract_base_class_inheritance():
    """O02: Verify _save_table checks current model's PK even with abstract base classes"""
    from django.db import models
    
    class AbstractBase(models.Model):
        created = models.DateTimeField(auto_now_add=True)
        
        class Meta:
            abstract = True
    
    class Concrete(AbstractBase):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Concrete()
    obj.id = None
    obj.name = 'test'
    
    return {
        'model': 'Concrete',
        'pk': obj.id,
        'pk_field': obj._meta.pk.name,
        '_state_adding': getattr(obj._state, 'adding', None)
    }


def probe_09_multiple_inheritance_levels():
    """O01: Test deep inheritance chain with pk=None at leaf level"""
    from django.db import models
    
    class Level1(models.Model):
        id = models.AutoField(primary_key=True)
        
        class Meta:
            app_label = 'test'
    
    class Level2(Level1):
        field2 = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Level3(Level2):
        field3 = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Level3()
    obj.id = None
    obj.field2 = 'two'
    obj.field3 = 'three'
    
    return {
        'model': 'Level3',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'field2': obj.field2,
        'field3': obj.field3
    }


def probe_10_proxy_model_behavior_preserve():
    """PRESERVE: Proxy models should maintain existing behavior (no change requested)"""
    from django.db import models
    
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Proxy(Base):
        class Meta:
            proxy = True
            app_label = 'test'
    
    obj = Proxy()
    obj.id = None
    obj.name = 'proxy'
    
    return {
        'model': 'Proxy',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'is_proxy': obj._meta.proxy
    }


def probe_11_auto_field_vs_uuid_field_consistency():
    """O04: Verify non-inherited models with different PK types behave consistently when pk=None"""
    from django.db import models
    
    class AutoIdModel(models.Model):
        id = models.AutoField(primary_key=True)
        val = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    # Simulate UUID model behavior without importing uuid (to avoid dependency)
    class UuidLikeModel(models.Model):
        id = models.CharField(primary_key=True, max_length=32)
        val = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    auto_obj = AutoIdModel()
    auto_obj.id = None
    auto_obj.val = 42
    
    uuid_obj = UuidLikeModel()
    uuid_obj.id = None
    uuid_obj.val = 42
    
    return {
        'auto_id_model_pk': auto_obj.id,
        'auto_id_model_adding': getattr(auto_obj._state, 'adding', None),
        'uuid_like_model_pk': uuid_obj.id,
        'uuid_like_model_adding': getattr(uuid_obj._state, 'adding', None)
    }


def probe_12_parent_link_field_handling():
    """O02: Verify PK check works correctly with parent link fields in multi-table inheritance"""
    from django.db import models
    
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Child(Parent):
        # This creates a parent link field automatically
        child_field = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Child()
    obj.id = None
    obj.name = 'parent'
    obj.child_field = 'child'
    
    return {
        'model': 'Child',
        'pk': obj.id,
        'pk_field': obj._meta.pk.name,
        'has_parent_link': any(f.one_to_one and f.parent_link for f in obj._meta.local_fields),
        '_state_adding': getattr(obj._state, 'adding', None)
    }


def probe_13_reset_method_called_twice():
    """O06: Test reset method behavior when called multiple times"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        def reset(self):
            self.uid = None
            self.f = False
        
        class Meta:
            app_label = 'test'
    
    class Derived(Item):
        class Meta:
            app_label = 'test'
    
    obj = Derived()
    obj.reset()
    obj.reset()  # Call twice
    
    return {
        'uid_after_double_reset': obj.uid,
        'f_after_double_reset': obj.f,
        '_state_adding_after_double_reset': getattr(obj._state, 'adding', None)
    }


def probe_14_child_model_with_custom_pk_field_name():
    """O01: Test child model with custom PK field name (not 'id' or 'uid')"""
    from django.db import models
    
    class Base(models.Model):
        custom_pk = models.AutoField(primary_key=True)
        data = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Derived(Base):
        extra = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Derived()
    obj.custom_pk = None
    obj.data = 'base'
    obj.extra = 'derived'
    
    return {
        'model': 'Derived',
        'pk_field_name': obj._meta.pk.name,
        'pk_value': getattr(obj, obj._meta.pk.name, None),
        '_state_adding': getattr(obj._state, 'adding', None)
    }


def probe_15_mti_inheritance_with_explicit_pk():
    """O02: Test multi-table inheritance where child defines its own PK"""
    from django.db import models
    
    class Parent(models.Model):
        parent_field = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Child(Parent):
        # Child defines its own PK, not inheriting from parent
        id = models.AutoField(primary_key=True)
        child_field = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Child()
    obj.id = None
    obj.parent_field = 'parent'
    obj.child_field = 'child'
    
    return {
        'model': 'Child',
        'pk_field': obj._meta.pk.name,
        'pk_value': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'parent_field': obj.parent_field,
        'child_field': obj.child_field
    }


def probe_16_state_adding_before_and_after_pk_assignment():
    """O03: Observe _state.adding before and after assigning pk=None"""
    from django.db import models
    
    class Model(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Model()
    before = getattr(obj._state, 'adding', None)
    obj.id = None
    after = getattr(obj._state, 'adding', None)
    
    return {
        'before_pk_none': before,
        'after_pk_none': after,
        'pk_value': obj.id
    }


def probe_17_inherited_model_with_db_constraint():
    """PRESERVE: Inherited models with database constraints should preserve UPDATE behavior when pk is not None"""
    from django.db import models
    
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Child(Base):
        # Add a field that might affect constraint handling
        status = models.CharField(max_length=10, default='active')
        
        class Meta:
            app_label = 'test'
    
    obj = Child()
    obj.id = 123
    obj.name = 'test'
    obj.status = 'active'
    
    return {
        'model': 'Child',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'status': obj.status
    }


def probe_18_child_model_with_manual_state_setting():
    """O03: Test behavior when _state.adding is manually set before pk=None assignment"""
    from django.db import models
    
    class Model(models.Model):
        id = models.AutoField(primary_key=True)
        value = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    obj = Model()
    obj._state.adding = False
    obj.id = None
    
    return {
        'initial_adding': False,
        'pk_after_assignment': obj.id,
        'adding_after_pk_none': getattr(obj._state, 'adding', None)
    }


def probe_19_proxy_model_with_pk_none():
    """PRESERVE: Proxy models should have consistent behavior with pk=None"""
    from django.db import models
    
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Proxy(Base):
        class Meta:
            proxy = True
            app_label = 'test'
    
    obj = Proxy()
    obj.id = None
    obj.name = 'proxy'
    
    return {
        'model': 'Proxy',
        'pk': obj.id,
        '_state_adding': getattr(obj._state, 'adding', None),
        'is_proxy': obj._meta.proxy
    }


def probe_20_deep_inheritance_with_abstract_base():
    """O01: Test deep inheritance with abstract base and pk=None at concrete level"""
    from django.db import models
    
    class AbstractBase(models.Model):
        timestamp = models.DateTimeField(auto_now_add=True)
        
        class Meta:
            abstract = True
    
    class Intermediate(AbstractBase):
        intermediate_field = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    class Concrete(Intermediate):
        id = models.AutoField(primary_key=True)
        concrete_field = models.CharField(max_length=10)
        
        class Meta:
            app_label = 'test'
    
    obj = Concrete()
    obj.id = None
    obj.intermediate_field = 'intermediate'
    obj.concrete_field = 'concrete'
    
    return {
        'model': 'Concrete',
        'pk': obj.id,
        'pk_field': obj._meta.pk.name,
        '_state_adding': getattr(obj._state, 'adding', None),
        'intermediate_field': obj.intermediate_field,
        'concrete_field': obj.concrete_field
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
