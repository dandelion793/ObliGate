import tempfile
import os
import django
from django.conf import settings
from django.db import models
from django.db.models import Q, F, Case, When, Value
from django.db.models.query_utils import FilteredRelation
from django.test import TestCase


def probe_01_multiple_filtered_relations_same_relation():
    """
    O01: add_filtered_relation should store multiple FilteredRelation objects with the same relation_name but different aliases
    O02: add_filtered_relation should not overwrite existing FilteredRelation objects when called with different alias arguments
    """
    # Configure Django settings for testing
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models to reproduce the scenario
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Create a QuerySet and apply the scenario from the change request
    # We'll use the QuerySet API to trigger the behavior without needing actual database tables
    # Since we only need to inspect the query structure, we'll build a minimal query
    from django.db.models.sql.query import Query
    
    # Create a dummy query (we don't need real model data for this probe)
    # The key is to test that _filtered_relations stores multiple entries
    query = Query(TestModel)
    
    # Add two FilteredRelation with same relation_name but different aliases
    fr_zone = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr_all = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    # Call add_filtered_relation twice with different aliases
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Check that both are stored in _filtered_relations
    # Return the keys to verify they're both present
    return sorted(list(query._filtered_relations.keys()))


def probe_02_sql_join_generation():
    """
    O03: Multiple FilteredRelation objects with the same relation_name but different aliases should each generate separate SQL JOIN clauses
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Create a QuerySet and apply the scenario
    # We'll use the actual QuerySet API to get the SQL representation
    from django.db.models import QuerySet
    
    # Create a base queryset (we don't need real data, just the query structure)
    # Use a mock model that has the required relations
    qs = QuerySet(model=TestModel)
    
    # Apply the alias() call as in the change request
    # We need to simulate the scenario without actual database access
    # Since we can't execute real queries without migrations, we'll check the query structure
    
    # Instead, we'll create a query and inspect its _filtered_relations
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    fr_zone = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr_all = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Count how many filtered relations are stored
    return len(query._filtered_relations)


def probe_03_unique_aliases_preserved():
    """
    PRESERVE: O04: Existing behavior of FilteredRelation with unique aliases must be preserved
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Test that unique aliases work as before
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    fr1 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    
    # Should have exactly 2 entries
    return len(query._filtered_relations) == 2


def probe_04_same_alias_overwrite():
    """
    PRESERVE: O05: Existing behavior of FilteredRelation with the same alias should be preserved (overwriting)
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Test that same alias overwrites previous entry
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    fr1 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_zone", fr2)  # Overwrite
    
    # Should have exactly 1 entry after overwrite
    return len(query._filtered_relations) == 1


def probe_05_filtered_relation_interface():
    """
    PRESERVE: O06: FilteredRelation class should maintain current interface and behavior for single instances
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Test basic FilteredRelation instantiation and attributes
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    
    # Check that basic attributes exist and work as expected
    return {
        'relation_name': fr.relation_name,
        'condition': hasattr(fr, 'condition'),
        'alias': hasattr(fr, 'alias'),
    }


def probe_06_scenario_execution():
    """
    O03: Multiple FilteredRelation objects should each generate separate SQL JOIN clauses in final query
    This probe attempts to execute the exact scenario from the change request
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models to match the scenario
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Create a QuerySet and apply the exact scenario from the change request
    from django.db.models import QuerySet
    
    # We'll create a query and check if it contains both relation_zone and relation_all
    # Since we can't run real queries without migrations, we'll check the query structure
    
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    # Add the two FilteredRelations as in the scenario
    fr_zone = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    fr_all = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Check that both aliases are present in the filtered relations
    aliases = list(query._filtered_relations.keys())
    return sorted(aliases)


def probe_07_add_filtered_relation_return_value():
    """
    O01: add_filtered_relation should store multiple FilteredRelation objects with same relation_name but different aliases
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Test the add_filtered_relation method behavior
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    fr_zone = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr_all = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    # Store both
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Return the values to verify they're stored correctly
    return {
        'relation_zone': query._filtered_relations.get('relation_zone') is not None,
        'relation_all': query._filtered_relations.get('relation_all') is not None,
    }


def probe_08_filtered_relation_condition_check():
    """
    O02: add_filtered_relation should not overwrite existing FilteredRelation objects when called with different alias arguments
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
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

    # Define minimal models
    class MyRelationNested(models.Model):
        is_all = models.BooleanField(default=False)
        zone = models.CharField(max_length=100, blank=True)
        price = models.DecimalField(max_digits=10, decimal_places=2)

    class MyRelation(models.Model):
        nested = models.ForeignKey(MyRelationNested, on_delete=models.CASCADE)

    class TestModel(models.Model):
        myrelation = models.ForeignKey(MyRelation, on_delete=models.CASCADE)
        zone = models.CharField(max_length=100, blank=True)

    # Test that different aliases don't overwrite each other
    from django.db.models.sql.query import Query
    query = Query(TestModel)
    
    fr_zone = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr_all = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Get both filtered relations and check they're different objects
    zone_fr = query._filtered_relations.get('relation_zone')
    all_fr = query._filtered_relations.get('relation_all')
    
    return {
        'both_exist': zone_fr is not None and all_fr is not None,
        'different_objects': zone_fr is not all_fr,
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
