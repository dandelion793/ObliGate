import os
import sys
import tempfile
import django
from django.conf import settings
from django.db import models
from django.test import TestCase
import uuid


def probe_1_child_model_reset_pk():
    """
    O06: The `reset` method in the example should work correctly for child models, 
    setting `self.uid = None` and then `save()` should create a new record instead of updating the existing one.
    """
    # Configure Django settings minimally
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models inline
    class Item(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        def reset(self):
            self.uid = None
            self.f = False

    class Derived(Item):
        pass

    # Create test data
    derived = Derived.objects.create(f=True)
    item = Item.objects.get(pk=derived.pk)
    obj1 = item.derived
    obj1.reset()
    obj1.save()  # This should create a new record, not update
    
    # Return the count of items with f=True to observe behavior
    # If reset worked correctly, there should be 2 records: original and new
    # But since we're only observing (not asserting), return the state
    return {
        'original_pk': derived.pk,
        'new_record_count': Item.objects.filter(f=True).count(),
        'all_records_count': Item.objects.count(),
    }


def probe_2_non_inherited_model_pk_none():
    """
    O04: The existing behavior for non-inherited models must be preserved: 
    setting `pk = None` on a regular model should still result in INSERT behavior.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class RegularModel(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100, default='test')

    # Create initial instance
    obj = RegularModel.objects.create(name='first')
    
    # Reset pk to None and save
    obj.id = None
    obj.name = 'second'
    obj.save()
    
    # Return count to observe INSERT behavior
    return {
        'total_count': RegularModel.objects.count(),
        'names': list(RegularModel.objects.values_list('name', flat=True)),
    }


def probe_3_inherited_model_non_none_pk():
    """
    O05: The existing behavior for inherited models with non-None primary keys 
    must be preserved: they should continue to perform UPDATE operations.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Parent(models.Model):
        id = models.AutoField(primary_key=True)
        value = models.IntegerField(default=0)

    class Child(Parent):
        extra = models.CharField(max_length=100, default='child')

    # Create initial instance
    child = Child.objects.create(value=1, extra='initial')
    
    # Modify and save without changing pk
    child.value = 42
    child.extra = 'modified'
    child.save()
    
    # Return the updated values to observe UPDATE behavior
    updated_child = Child.objects.get(pk=child.pk)
    return {
        'pk': updated_child.pk,
        'value': updated_child.value,
        'extra': updated_child.extra,
        'total_count': Child.objects.count(),
    }


def probe_4_save_method_treats_none_as_new():
    """
    O01: `save` in `django/db/models/base.py` should treat a child model instance 
    with `pk = None` as a new object and perform an INSERT operation instead of UPDATE when saving.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Base(models.Model):
        id = models.AutoField(primary_key=True)
        flag = models.BooleanField(default=False)

    class Inherited(Base):
        description = models.CharField(max_length=100, default='inherited')

    # Create first instance
    first = Inherited.objects.create(flag=True, description='first')
    
    # Create second instance by resetting pk of first
    second = Inherited.objects.get(pk=first.pk)
    second.id = None
    second.flag = False
    second.description = 'second'
    second.save()
    
    # Return counts and pks to observe INSERT behavior
    return {
        'first_pk': first.pk,
        'second_pk': second.pk,
        'total_count': Inherited.objects.count(),
        'flag_counts': {
            'true': Inherited.objects.filter(flag=True).count(),
            'false': Inherited.objects.filter(flag=False).count(),
        }
    }


def probe_5_state_adding_flag_set():
    """
    O03: When a child model instance has its primary key set to `None`, 
    the `_state.adding` flag should be set to `True` before saving to ensure INSERT behavior.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class TestModel(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=50, default='test')

    class ChildModel(TestModel):
        extra_field = models.CharField(max_length=50, default='extra')

    # Create instance and check _state.adding before and after setting pk=None
    obj = ChildModel.objects.create(name='initial')
    
    # Before resetting pk
    before_adding = obj._state.adding
    
    # After resetting pk
    obj.id = None
    after_adding = obj._state.adding
    
    # Save and check again
    obj.name = 'after_reset'
    obj.save()
    after_save_adding = obj._state.adding
    
    return {
        'before_reset_adding': before_adding,
        'after_reset_adding': after_adding,
        'after_save_adding': after_save_adding,
        'final_pk': obj.pk,
        'total_count': ChildModel.objects.count(),
    }


def probe_6_autofield_primary_key_behavior():
    """
    O02: `_save_table` in `django/db/models/base.py` should check the primary key value 
    of the current model instance (not just the parent) to determine whether to perform INSERT or UPDATE.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class ParentWithAuto(models.Model):
        id = models.AutoField(primary_key=True)
        data = models.CharField(max_length=100, default='parent')

    class ChildWithAuto(ParentWithAuto):
        child_data = models.CharField(max_length=100, default='child')

    # Create parent instance
    parent = ParentWithAuto.objects.create(data='parent1')
    
    # Create child instance with same pk as parent (should be possible in inheritance)
    child = ChildWithAuto.objects.create(id=parent.pk, data='child1', child_data='child1')
    
    # Reset child's pk to None and save
    child.id = None
    child.data = 'child2'
    child.child_data = 'child2_modified'
    child.save()
    
    return {
        'parent_pk': parent.pk,
        'child_initial_pk': child.pk,
        'child_after_reset_pk': child.pk,
        'total_parent_count': ParentWithAuto.objects.count(),
        'total_child_count': ChildWithAuto.objects.count(),
    }


def probe_7_uuidfield_comparison():
    """
    PRESERVE: The example mentions a commented-out UUIDField version that should work similarly.
    This tests that UUIDField behavior is preserved when pk=None is set.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class UUIDItem(models.Model):
        uid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
        f = models.BooleanField(default=False)

    class UUIDDerived(UUIDItem):
        pass

    # Create initial instance
    derived = UUIDDerived.objects.create(f=True)
    
    # Reset pk and save
    obj = UUIDDerived.objects.get(pk=derived.pk)
    obj.uid = None
    obj.f = False
    obj.save()
    
    return {
        'original_uid': str(derived.uid),
        'new_record_count': UUIDItem.objects.count(),
        'f_false_count': UUIDItem.objects.filter(f=False).count(),
    }


def probe_8_multiple_inheritance_levels():
    """
    O06: Testing the reset behavior through multiple inheritance levels.
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Level1(models.Model):
        id = models.AutoField(primary_key=True)
        level1_field = models.CharField(max_length=50, default='l1')

    class Level2(Level1):
        level2_field = models.CharField(max_length=50, default='l2')

    class Level3(Level2):
        level3_field = models.CharField(max_length=50, default='l3')

    # Create instance at deepest level
    obj = Level3.objects.create(level1_field='a', level2_field='b', level3_field='c')
    
    # Reset pk and save
    obj.id = None
    obj.level1_field = 'a2'
    obj.level2_field = 'b2'
    obj.level3_field = 'c2'
    obj.save()
    
    return {
        'original_pk': obj.pk,
        'level3_count': Level3.objects.count(),
        'level2_count': Level2.objects.count(),
        'level1_count': Level1.objects.count(),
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
