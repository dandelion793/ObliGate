def probe_01_child_model_pk_none_save_behavior():
    """O01 [A vs B vs C vs D]: Child model with pk=None should perform INSERT not UPDATE on save()"""
    from django.db import models
    from django.test import TestCase
    
    # Create minimal inheritance setup like the bug report
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    # Simulate the test case logic without actual DB interaction
    # We'll observe the behavior by checking what _state.adding would be set to
    # before save() is called, and what save() would do based on current logic
    obj = Derived(f=True)
    obj.uid = None
    # In unchanged code, _state.adding remains False for inherited models with pk=None
    # In fixed code, it should be True before save()
    return {'pk': obj.pk, 'adding': obj._state.adding, 'uid': obj.uid}

def probe_02_save_table_pk_check_scope():
    """O02 [A vs B vs C vs D]: _save_table should check current model's PK, not just parent's"""
    from django.db import models
    from django.test import TestCase
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    # The key observation is whether _save_table would use obj.uid or parent's pk value
    # We can't call _save_table directly (private), but we can observe state before save()
    # that determines the INSERT/UPDATE path
    return {'current_model_pk': obj.pk, 'parent_pk': getattr(obj, 'item_ptr_id', None)}

def probe_03_state_adding_set_on_pk_none():
    """O03 [A vs B vs C vs D]: When child model has pk=None, _state.adding should be True before saving"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    # This is the critical state that determines INSERT vs UPDATE behavior
    return obj._state.adding

def probe_04_non_inherited_pk_none_preserve():
    """PRESERVE [A vs B vs C vs D]: Non-inherited model with pk=None should still do INSERT"""
    from django.db import models
    
    class SimpleModel(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
    
    obj = SimpleModel(name="test")
    obj.id = None
    return {'pk': obj.pk, 'adding': obj._state.adding}

def probe_05_inherited_non_none_pk_preserve():
    """PRESERVE [A vs B vs C vs D]: Inherited model with non-None pk should continue UPDATE"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    # Don't set pk to None - keep it as auto-generated
    # Should remain adding=False
    return {'pk': obj.pk, 'adding': obj._state.adding}

def probe_06_reset_method_behavior():
    """O06 [A vs B vs C vs D]: reset() method should work correctly for child models"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        def reset(self):
            self.uid = None
            self.f = False
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.reset()
    return {'uid': obj.uid, 'f': obj.f, 'adding': obj._state.adding}

def probe_07_parent_link_field_sync():
    """O01 [A vs B vs C vs D]: Behavior when parent link field and parent pk get out of sync"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    # Set parent link field to something, then set pk to None
    # In different patches, this will affect synchronization behavior
    obj.uid = None
    return {
        'uid': obj.uid,
        'item_ptr_id': getattr(obj, 'item_ptr_id', None),
        'adding': obj._state.adding
    }

def probe_08_multiple_inheritance_levels():
    """O01 [A vs B vs C vs D]: Multi-level inheritance with pk=None at deepest level"""
    from django.db import models
    
    class Base(models.Model):
        id = models.AutoField(primary_key=True)
    
    class Middle(Base):
        pass
    
    class Leaf(Middle):
        pass
    
    obj = Leaf()
    obj.id = None
    return {'pk': obj.pk, 'adding': obj._state.adding, 'model': obj.__class__.__name__}

def probe_09_pk_assignment_propagation():
    """O01 [A vs B vs C vs D]: Setting pk=None on child should propagate to parent PKs"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    # Check if parent PK attributes are also set to None
    return {
        'child_uid': obj.uid,
        'parent_uid': getattr(obj, 'item_ptr_id', None),
        'adding': obj._state.adding
    }

def probe_10_save_with_update_fields():
    """O01 [A vs B vs C vs D]: save(update_fields=...) behavior with pk=None"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    # We can't actually call save(), but we can observe state that determines behavior
    return {'pk': obj.pk, 'update_fields': None, 'adding': obj._state.adding}

def probe_11_proxy_model_behavior():
    """PRESERVE [A vs B vs C vs D]: Proxy models should not be affected by pk=None changes"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class ItemProxy(Item):
        class Meta:
            proxy = True
    
    obj = ItemProxy(f=True)
    obj.uid = None
    return {'pk': obj.pk, 'adding': obj._state.adding, 'proxy': obj._meta.proxy}

def probe_12_abstract_base_class():
    """PRESERVE [A vs B vs C vs D]: Abstract base classes should not be affected"""
    from django.db import models
    
    class AbstractBase(models.Model):
        common_field = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class Concrete(AbstractBase):
        specific_field = models.CharField(max_length=100)
    
    obj = Concrete(common_field="test", specific_field="test")
    obj.pk = None
    return {'pk': obj.pk, 'adding': obj._state.adding, 'abstract': obj._meta.abstract}

def probe_13_one_to_one_primary_key():
    """O01 [A vs B vs C vs D]: OneToOneField as primary key inheritance"""
    from django.db import models
    
    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
    
    class Child(models.Model):
        parent = models.OneToOneField(Parent, primary_key=True, on_delete=models.CASCADE)
        name = models.CharField(max_length=100)
    
    obj = Child(name="test")
    obj.parent_id = None
    return {'pk': obj.pk, 'parent_id': obj.parent_id, 'adding': obj._state.adding}

def probe_14_custom_pk_field_name():
    """O01 [A vs B vs C vs D]: Custom primary key field name (not 'id' or 'uid')"""
    from django.db import models
    
    class Item(models.Model):
        custom_pk = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.custom_pk = None
    return {'pk': obj.pk, 'custom_pk': obj.custom_pk, 'adding': obj._state.adding}

def probe_15_bulk_create_interaction():
    """O01 [A vs B vs C vs D]: Interaction between bulk_create and individual pk=None"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    # Create an object with pk=None and see if bulk operations would be affected
    obj = Derived(f=True)
    obj.uid = None
    return {'pk': obj.pk, 'f': obj.f, 'adding': obj._state.adding}

def probe_16_foreign_key_relationship():
    """O01 [A vs B vs C vs D]: Foreign key relationships when child pk is None"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Related(models.Model):
        item = models.ForeignKey(Item, on_delete=models.CASCADE)
        name = models.CharField(max_length=100)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    # Check relationship state
    return {'pk': obj.pk, 'adding': obj._state.adding, 'related_count': 0}

def probe_17_uuid_primary_key():
    """O01 [A vs B vs C vs D]: UUID primary key instead of AutoField"""
    from django.db import models
    import uuid
    
    class Item(models.Model):
        uid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    obj = Derived(f=True)
    obj.uid = None
    return {'pk': obj.pk, 'uid_type': type(obj.uid).__name__, 'adding': obj._state.adding}

def probe_18_manager_creation():
    """PRESERVE [A vs B vs C vs D]: Manager creation should not be affected"""
    from django.db import models
    
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class Derived(Item):
        pass
    
    # Check that managers are available and work normally
    return {
        'has_objects': hasattr(Derived, 'objects'),
        'manager_type': type(Derived.objects).__name__ if hasattr(Derived, 'objects') else None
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
