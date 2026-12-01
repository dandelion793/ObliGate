import tempfile
import os
import django
from django.conf import settings
from django.db import models, connection
from django.test import TestCase


def probe_01_composed_values_list_name_order():
    """
    O05: When qs1.union(qs1).values_list('name', 'order').get() is called, it should return ('a', 2)
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario
    qs1 = ReservedName.objects.all()
    result = qs1.union(qs1).values_list('name', 'order').get()
    
    return result


def probe_02_composed_values_list_order_only():
    """
    O06: When qs1.union(qs1).values_list('order').get() is called, it should return (2,) not ('a', 2)
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario
    qs1 = ReservedName.objects.all()
    result = qs1.union(qs1).values_list('order').get()
    
    return result


def probe_03_composed_values_list_flat():
    """
    O03: Composed queries should allow different values_list() calls with different column lists to produce different SQL SELECT clauses
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=1)
    
    # Run the scenario - check that different values_list calls produce different results
    qs1 = ReservedName.objects.all()
    result_name_order = list(qs1.union(qs1).values_list('name', 'order'))
    result_order = list(qs1.union(qs1).values_list('order'))
    
    # Return structure that shows they are different
    return {
        'name_order_count': len(result_name_order),
        'order_count': len(result_order),
        'name_order_first': result_name_order[0] if result_name_order else None,
        'order_first': result_order[0] if result_order else None,
    }


def probe_04_single_query_values_list_name_order():
    """
    PRESERVE: The behavior of single queries (non-composed) using values_list() must be preserved
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - single query (not composed)
    qs1 = ReservedName.objects.all()
    result = qs1.values_list('name', 'order').get()
    
    return result


def probe_05_single_query_values_list_order_only():
    """
    PRESERVE: The behavior of single queries (non-composed) using values_list() must be preserved
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - single query (not composed)
    qs1 = ReservedName.objects.all()
    result = qs1.values_list('order').get()
    
    return result


def probe_06_composed_intersection_values_list():
    """
    O03: Composed queries (union, intersection, difference) should allow different values_list() calls
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=1)
    
    # Run the scenario - intersection (another composed query type)
    qs1 = ReservedName.objects.filter(order=2)
    qs2 = ReservedName.objects.filter(name='a')
    result = qs1.intersection(qs2).values_list('name', 'order').get()
    
    return result


def probe_07_composed_difference_values_list():
    """
    O03: Composed queries (union, intersection, difference) should allow different values_list() calls
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    ReservedName.objects.create(name='b', order=1)
    
    # Run the scenario - difference (another composed query type)
    qs1 = ReservedName.objects.filter(order=2)
    qs2 = ReservedName.objects.filter(name='b')
    result = qs1.difference(qs2).values_list('name', 'order').get()
    
    return result


def probe_08_composed_union_values_list_flat_true():
    """
    O04: The behavior of single queries (non-composed) using values_list() must be preserved - flat=True case
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - flat=True on composed query
    qs1 = ReservedName.objects.all()
    result = list(qs1.union(qs1).values_list('order', flat=True))
    
    return result


def probe_09_composed_union_values_list_named():
    """
    O04: The behavior of single queries (non-composed) using values_list() must be preserved - named=True case
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - named=True on composed query
    qs1 = ReservedName.objects.all()
    result = list(qs1.union(qs1).values_list('name', 'order', named=True))
    
    # Return first element's type and fields to verify it's a namedtuple
    if result:
        return {
            'type': type(result[0]).__name__,
            'fields': result[0]._fields,
            'values': tuple(result[0])
        }
    return None


def probe_10_composed_union_values():
    """
    O03: Composed queries should allow different values() calls with different column lists
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - values() instead of values_list() on composed query
    qs1 = ReservedName.objects.all()
    result = qs1.union(qs1).values('name', 'order').get()
    
    return result


def probe_11_composed_union_values_order_only():
    """
    O03: Composed queries should allow different values() calls with different column lists
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - values() with single field on composed query
    qs1 = ReservedName.objects.all()
    result = qs1.union(qs1).values('order').get()
    
    return result


def probe_12_composed_union_multiple_values_list_calls():
    """
    O01: set_values should update values_select and select fields when called multiple times on the same query object
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - multiple values_list calls on same composed query
    qs1 = ReservedName.objects.all()
    composed = qs1.union(qs1)
    
    # First call
    result1 = list(composed.values_list('name', 'order'))
    # Second call with different fields
    result2 = list(composed.values_list('order'))
    
    return {
        'first_result_count': len(result1),
        'second_result_count': len(result2),
        'first_result_sample': result1[0] if result1 else None,
        'second_result_sample': result2[0] if result2 else None,
    }


def probe_13_composed_union_empty_result():
    """
    O07: The fix should not break existing functionality for non-composed queries or other composed query operations
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - empty union result handling
    qs1 = ReservedName.objects.filter(name='nonexistent')
    qs2 = ReservedName.objects.filter(name='also_nonexistent')
    composed = qs1.union(qs2)
    
    # This should not raise an exception, just return empty list
    result = list(composed.values_list('name', 'order'))
    
    return result


def probe_14_composed_union_with_annotations():
    """
    O07: The fix should not break existing functionality for non-composed queries or other composed query operations
    """
    # Setup Django settings if not already configured
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                '__main__',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define model inline
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()

        class Meta:
            app_label = 'main'

    # Create tables
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(ReservedName)

    # Create test data
    ReservedName.objects.create(name='a', order=2)
    
    # Run the scenario - composed query with annotations
    qs1 = ReservedName.objects.annotate(count=models.Count('id'))
    composed = qs1.union(qs1)
    
    # This should work without error
    result = list(composed.values_list('name', 'order', 'count'))
    
    return result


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
