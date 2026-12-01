import tempfile
import os
import django
from django.conf import settings
from django.db import models, connection
from django.db.models import QuerySet
from django.test import TestCase


def probe_01_multiple_inheritance_update_behavior():
    """
    O01: `update` method in `django/db/models/query.py` should update fields on the correct model table when called on a queryset of a model with multiple inheritance, using the primary key of that specific model rather than a parent model's primary key
    O07: The bug where `Child.objects.update(field_otherbase=55)` updates `OtherBase` table using `Base` primary keys instead of `Child`/`OtherBase` primary keys must be fixed
    """
    # Set up minimal Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models inline
    class Base(models.Model):
        base_id = models.AutoField(primary_key=True)
        field_base = models.IntegerField()

        class Meta:
            app_label = 'test'

    class OtherBase(models.Model):
        otherbase_id = models.AutoField(primary_key=True)
        field_otherbase = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Base, OtherBase):
        class Meta:
            app_label = 'test'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Base)
        schema_editor.create_model(OtherBase)
        schema_editor.create_model(Child)

    # Reproduce the scenario from the change request
    # In [1]: OtherBase.objects.create(field_otherbase=100)
    ob1 = OtherBase.objects.create(field_otherbase=100)
    # In [2]: OtherBase.objects.create(field_otherbase=101)
    ob2 = OtherBase.objects.create(field_otherbase=101)
    # In [3]: Child.objects.create(field_base=0, field_otherbase=0)
    c1 = Child.objects.create(field_base=0, field_otherbase=0)
    # In [4]: Child.objects.create(field_base=1, field_otherbase=1)
    c2 = Child.objects.create(field_base=1, field_otherbase=1)

    # Capture initial state
    child_values_before = list(Child.objects.values('field_otherbase'))
    otherbase_values_before = list(OtherBase.objects.filter(otherbase_id__in=[ob1.otherbase_id, ob2.otherbase_id]).values('field_otherbase'))

    # In [5]: Child.objects.update(field_otherbase=55)
    Child.objects.update(field_otherbase=55)

    # In [6]: Child.objects.values('field_otherbase')
    child_values_after = list(Child.objects.values('field_otherbase'))
    # In [7]: OtherBase.objects.filter(otherbase_id__in=[1,2]).values('field_otherbase')
    otherbase_values_after = list(OtherBase.objects.filter(otherbase_id__in=[ob1.otherbase_id, ob2.otherbase_id]).values('field_otherbase'))

    # Return the observed behavior: what Child.objects.values() returns after update
    # This shows whether the update affected Child instances (correct) or only OtherBase (buggy)
    return {
        'child_values_before': child_values_before,
        'child_values_after': child_values_after,
        'otherbase_values_before': otherbase_values_before,
        'otherbase_values_after': otherbase_values_after,
        'c1_id': c1.otherbase_id,
        'c2_id': c2.otherbase_id,
        'ob1_id': ob1.otherbase_id,
        'ob2_id': ob2.otherbase_id,
    }


def probe_02_single_inheritance_preserved():
    """
    PRESERVE: Existing single-inheritance queryset update behavior must be preserved - updates on models with single inheritance should continue to work exactly as before
    O05: Existing single-inheritance queryset update behavior must be preserved
    O06: Updates on fields that belong to the concrete model (not ancestors) should target the concrete model's table and use its primary key in the WHERE clause
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define single inheritance model
    class Parent(models.Model):
        parent_id = models.AutoField(primary_key=True)
        field_parent = models.IntegerField()

        class Meta:
            app_label = 'test'

    class ChildSingle(Parent):
        field_child = models.IntegerField()

        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Parent)
        schema_editor.create_model(ChildSingle)

    # Create instances
    c1 = ChildSingle.objects.create(field_parent=10, field_child=20)
    c2 = ChildSingle.objects.create(field_parent=11, field_child=21)

    # Record before
    before = list(ChildSingle.objects.values('field_child'))

    # Update
    ChildSingle.objects.update(field_child=99)

    # Record after
    after = list(ChildSingle.objects.values('field_child'))

    return {
        'before': before,
        'after': after,
        'c1_id': c1.pk,
        'c2_id': c2.pk,
    }


def probe_03_field_owner_identification():
    """
    O02: `add_update_values` method in `django/db/models/sql/subqueries.py` should correctly identify which model owns each field being updated and use that model's primary key for the WHERE clause when building the UPDATE query
    O03: `add_update_values` method in `django/db/models/sql/subqueries.py` should not incorrectly route updates to ancestor models when the field belongs to the concrete model being queried
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Same multiple inheritance setup
    class Base(models.Model):
        base_id = models.AutoField(primary_key=True)
        field_base = models.IntegerField()

        class Meta:
            app_label = 'test'

    class OtherBase(models.Model):
        otherbase_id = models.AutoField(primary_key=True)
        field_otherbase = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Base, OtherBase):
        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Base)
        schema_editor.create_model(OtherBase)
        schema_editor.create_model(Child)

    # Create test data
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.create(field_base=2, field_otherbase=2)

    # Update field that belongs to OtherBase (concrete model for this field)
    Child.objects.update(field_otherbase=42)

    # Check what actually got updated by querying Child directly
    child_results = list(Child.objects.values('field_otherbase', 'base_id', 'otherbase_id'))
    
    # Also check OtherBase directly to see if it was affected (which would indicate incorrect routing)
    otherbase_results = list(OtherBase.objects.values('field_otherbase', 'otherbase_id'))

    return {
        'child_results': child_results,
        'otherbase_results': otherbase_results,
    }


def probe_04_related_updates_generation():
    """
    O04: The `get_related_updates` method in `django/db/models/sql/subqueries.py` should only generate related updates for fields that actually belong to ancestor models, not for fields belonging to the concrete model
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models where one field belongs to ancestor, one to concrete model
    class Ancestor(models.Model):
        ancestor_id = models.AutoField(primary_key=True)
        field_ancestor = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Concrete(Ancestor):
        field_concrete = models.IntegerField()

        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Ancestor)
        schema_editor.create_model(Concrete)

    # Create instances
    c1 = Concrete.objects.create(field_ancestor=100, field_concrete=200)
    c2 = Concrete.objects.create(field_ancestor=101, field_concrete=201)

    # Update field that belongs to ancestor
    Concrete.objects.update(field_ancestor=999)

    # Update field that belongs to concrete model
    Concrete.objects.update(field_concrete=888)

    # Check results
    results = list(Concrete.objects.values('field_ancestor', 'field_concrete'))

    return {
        'results': results,
        'c1_id': c1.pk,
        'c2_id': c2.pk,
    }


def probe_05_concrete_model_field_update():
    """
    O06: Updates on fields that belong to the concrete model (not ancestors) should target the concrete model's table and use its primary key in the WHERE clause
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Multiple inheritance where field_otherbase belongs to OtherBase, which is a concrete parent
    class Base(models.Model):
        base_id = models.AutoField(primary_key=True)
        field_base = models.IntegerField()

        class Meta:
            app_label = 'test'

    class OtherBase(models.Model):
        otherbase_id = models.AutoField(primary_key=True)
        field_otherbase = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Base, OtherBase):
        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Base)
        schema_editor.create_model(OtherBase)
        schema_editor.create_model(Child)

    # Create data
    c1 = Child.objects.create(field_base=1, field_otherbase=10)
    c2 = Child.objects.create(field_base=2, field_otherbase=20)

    # Update field_otherbase - this field belongs to OtherBase, but the queryset is on Child
    # The update should target Child's table (or OtherBase's table) using Child's/OtherBase's PK, not Base's PK
    Child.objects.update(field_otherbase=55)

    # Get the values from Child to see if update worked
    child_values = list(Child.objects.values('field_otherbase', 'otherbase_id'))

    return {
        'child_values': child_values,
        'c1_otherbase_id': c1.otherbase_id,
        'c2_otherbase_id': c2.otherbase_id,
    }


def probe_06_primary_key_usage_verification():
    """
    O01: `update` method in `django/db/models/query.py` should update fields on the correct model table when called on a queryset of a model with multiple inheritance, using the primary key of that specific model rather than a parent model's primary key
    O07: The bug where `Child.objects.update(field_otherbase=55)` updates `OtherBase` table using `Base` primary keys instead of `Child`/`OtherBase` primary keys must be fixed
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Base(models.Model):
        base_id = models.AutoField(primary_key=True)
        field_base = models.IntegerField()

        class Meta:
            app_label = 'test'

    class OtherBase(models.Model):
        otherbase_id = models.AutoField(primary_key=True)
        field_otherbase = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Base, OtherBase):
        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Base)
        schema_editor.create_model(OtherBase)
        schema_editor.create_model(Child)

    # Create instances
    c1 = Child.objects.create(field_base=1, field_otherbase=1)
    c2 = Child.objects.create(field_base=2, field_otherbase=2)

    # Before update
    before_child = list(Child.objects.values('field_otherbase', 'base_id', 'otherbase_id'))
    before_otherbase = list(OtherBase.objects.values('field_otherbase', 'otherbase_id'))

    # Perform update
    Child.objects.update(field_otherbase=77)

    # After update
    after_child = list(Child.objects.values('field_otherbase', 'base_id', 'otherbase_id'))
    after_otherbase = list(OtherBase.objects.values('field_otherbase', 'otherbase_id'))

    return {
        'before_child': before_child,
        'after_child': after_child,
        'before_otherbase': before_otherbase,
        'after_otherbase': after_otherbase,
    }


def probe_07_ancestor_field_update():
    """
    O04: The `get_related_updates` method in `django/db/models/sql/subqueries.py` should only generate related updates for fields that actually belong to ancestor models, not for fields belonging to the concrete model
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Single inheritance: field_ancestor belongs to ancestor, field_child to concrete
    class Ancestor(models.Model):
        id = models.AutoField(primary_key=True)
        field_ancestor = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Ancestor):
        field_child = models.IntegerField()

        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Ancestor)
        schema_editor.create_model(Child)

    # Create data
    c1 = Child.objects.create(field_ancestor=10, field_child=100)
    c2 = Child.objects.create(field_ancestor=20, field_child=200)

    # Update ancestor field
    Child.objects.update(field_ancestor=999)

    # Update concrete field
    Child.objects.update(field_child=888)

    # Check both
    results = list(Child.objects.values('field_ancestor', 'field_child'))

    return {
        'results': results,
        'c1_id': c1.id,
        'c2_id': c2.id,
    }


def probe_08_multiple_inheritance_field_routing():
    """
    O02: `add_update_values` method in `django/db/models/sql/subqueries.py` should correctly identify which model owns each field being updated and use that model's primary key for the WHERE clause when building the UPDATE query
    O03: `add_update_values` method in `django/db/models/sql/subqueries.py` should not incorrectly route updates to ancestor models when the field belongs to the concrete model being queried
    """
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            USE_TZ=True,
        )
        django.setup()

    class Base(models.Model):
        base_id = models.AutoField(primary_key=True)
        field_base = models.IntegerField()

        class Meta:
            app_label = 'test'

    class OtherBase(models.Model):
        otherbase_id = models.AutoField(primary_key=True)
        field_otherbase = models.IntegerField()

        class Meta:
            app_label = 'test'

    class Child(Base, OtherBase):
        class Meta:
            app_label = 'test'

    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Base)
        schema_editor.create_model(OtherBase)
        schema_editor.create_model(Child)

    # Create instances
    Child.objects.create(field_base=1, field_otherbase=1)
    Child.objects.create(field_base=2, field_otherbase=2)

    # Update field that belongs to Base (first parent)
    Child.objects.update(field_base=33)

    # Update field that belongs to OtherBase (second parent)
    Child.objects.update(field_otherbase=44)

    # Check Child results
    child_results = list(Child.objects.values('field_base', 'field_otherbase', 'base_id', 'otherbase_id'))

    return {
        'child_results': child_results,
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
