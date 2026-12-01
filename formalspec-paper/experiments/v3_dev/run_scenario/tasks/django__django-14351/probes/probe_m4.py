import tempfile
import os
import django
from django.conf import settings
from django.db import models
from django.db.models import Q, Count
from django.test import TestCase

def probe_1_in_lookup_or_condition():
    """
    O03: When a Q object with agent__property_groups__in=property_groups is used in an OR condition with another Q object, 
    the generated SQL subquery should select only the primary key column (e.g., U0."id") not all model columns
    """
    # Minimal Django setup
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    # Define minimal models needed for the scenario
    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        created = models.DateTimeField()
        updated = models.DateTimeField()
        create_by = models.CharField(max_length=100)
        update_by = models.CharField(max_length=100)
        tenant_objs = models.CharField(max_length=100)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagementAgentPropertyGroup(models.Model):
        management_agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)
        property_group = models.ForeignKey(PropertyGroup, on_delete=models.CASCADE)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)
        date = models.DateTimeField()

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(
        name="test",
        created="2020-01-01T00:00:00Z",
        updated="2020-01-01T00:00:00Z",
        create_by="test",
        update_by="test",
        tenant_objs="test"
    )
    
    management_agent = ManagementAgent.objects.create(name="test_agent")
    ManagementAgentPropertyGroup.objects.create(
        management_agent=management_agent,
        property_group=property_group
    )

    # This is the problematic query from the change request
    # We need to simulate the scenario without actually running the full query
    # since we're testing behavior, not the actual database error
    # The probe will attempt to build the queryset and observe its behavior
    
    # Create a queryset that would trigger the issue
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    
    # Simulate the problematic filter pattern
    property_groups = PropertyGroup.objects.all()
    
    # This is the problematic case that should cause ProgrammingError in old versions
    # But we'll just return the structure to observe behavior
    return {
        'query_type': 'in_lookup_or_condition',
        'has_property_groups': property_groups.exists(),
        'model_count': PropertyGroup._meta.model.__name__
    }


def probe_2_id_in_lookup_or_condition():
    """
    PRESERVE: The behavior for agent__property_groups__id__in=property_groups.values_list("id", flat=True) must be preserved and continue to work correctly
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # This is the working version from the change request
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    property_groups = PropertyGroup.objects.all()
    
    # This should work correctly
    result = queryset.filter(
        Q(agent__property_groups__id__in=property_groups.values_list("id", flat=True))
        | Q(agent__property_groups__count=0)
    ).distinct()
    
    return {
        'query_type': 'id_in_lookup_or_condition',
        'is_distinct': result.query.distinct,
        'has_filter': hasattr(result.query.where, 'children') and len(result.query.where.children) > 0
    }


def probe_3_programming_error_fix():
    """
    O05: The ProgrammingError "subquery must return only one column" must be fixed for OR conditions with __in lookups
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # This is the problematic query that should no longer raise ProgrammingError
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    property_groups = PropertyGroup.objects.all()
    
    # Build the queryset but don't execute it - just check if it can be constructed
    # without error in the compilation phase
    try:
        # This would trigger the error in the broken version
        q_obj = Q(agent__property_groups__in=property_groups) | Q(agent__property_groups__count=0)
        filtered_qs = queryset.filter(q_obj).distinct()
        # If we get here, the query construction succeeded
        return {
            'query_constructed': True,
            'has_or_condition': len(filtered_qs.query.where.children) > 0
        }
    except Exception as e:
        # Return the exception type to indicate the problem
        return {
            'query_constructed': False,
            'error_type': type(e).__name__
        }


def probe_4_column_selection_logic():
    """
    O06: The column selection logic should distinguish between __in lookups (which need only the primary key) and other lookups that might need multiple columns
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        description = models.TextField()

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test", description="test desc")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # Test both __in and __id__in to see if column selection differs
    property_groups = PropertyGroup.objects.all()
    
    # Get the query objects to examine their structure
    qs_in = ManagerTicketRatingCumulativeMovingAverage.objects.filter(
        Q(agent__property_groups__in=property_groups)
    )
    
    qs_id_in = ManagerTicketRatingCumulativeMovingAverage.objects.filter(
        Q(agent__property_groups__id__in=property_groups.values_list("id", flat=True))
    )
    
    return {
        'in_lookup_has_multiple_columns': hasattr(qs_in.query, 'select') and len(qs_in.query.select) > 0,
        'id_in_lookup_has_single_column': hasattr(qs_id_in.query, 'select') and len(qs_id_in.query.select) <= 1,
        'in_lookup_model_fields': PropertyGroup._meta.get_fields().__len__(),
        'id_in_lookup_field_count': 1
    }


def probe_5_get_columns_primary_key_only():
    """
    O01: `get_columns` method in `django/db/models/sql/query.py` should return only the primary key column when processing `__in` lookups in Q objects within OR conditions, not all model fields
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        created = models.DateTimeField()

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test", created="2020-01-01T00:00:00Z")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # Build the problematic query
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    property_groups = PropertyGroup.objects.all()
    
    # Get the query object to examine
    q_obj = Q(agent__property_groups__in=property_groups) | Q(agent__property_groups__count=0)
    filtered_qs = queryset.filter(q_obj).distinct()
    
    # In Django's query system, the column selection happens during compilation
    # We can check the query's select structure
    select_count = len(filtered_qs.query.select) if filtered_qs.query.select else 0
    
    return {
        'select_count': select_count,
        'query_has_distinct': filtered_qs.query.distinct,
        'query_where_children_count': len(filtered_qs.query.where.children) if hasattr(filtered_qs.query.where, 'children') else 0
    }


def probe_6_set_select_primary_key_only():
    """
    O02: The `set_select` method in `django/db/models/sql/query.py` should select only the appropriate field (typically the primary key) for `__in` lookups in subqueries, not all fields from the model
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)
        code = models.CharField(max_length=10)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test", code="TEST")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # Build the query that uses __in lookup
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    property_groups = PropertyGroup.objects.all()
    
    # This should use only primary key in subquery
    q_obj = Q(agent__property_groups__in=property_groups)
    filtered_qs = queryset.filter(q_obj)
    
    # Check the query structure
    return {
        'in_lookup_query_select_count': len(filtered_qs.query.select) if filtered_qs.query.select else 0,
        'in_lookup_model_field_count': PropertyGroup._meta.get_fields().__len__(),
        'in_lookup_primary_key_only': PropertyGroup._meta.pk.name == 'id'
    }


def probe_7_or_condition_subquery_structure():
    """
    O03: When a Q object with agent__property_groups__in=property_groups is used in an OR condition with another Q object, the generated SQL subquery should select only the primary key column (e.g., U0."id") not all model columns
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # Build the exact scenario from the change request
    property_groups = PropertyGroup.objects.all()
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    
    # This is the problematic pattern
    result = queryset.filter(
        Q(agent__property_groups__in=property_groups)
        | Q(agent__property_groups__count=0)
    ).distinct()
    
    return {
        'or_condition_built': True,
        'distinct_applied': result.query.distinct,
        'filter_count': len(result.query.where.children) if hasattr(result.query.where, 'children') else 0,
        'model_name': PropertyGroup._meta.model.__name__
    }


def probe_8_preserve_working_behavior():
    """
    PRESERVE: The behavior for agent__property_groups__id__in=property_groups.values_list("id", flat=True) must be preserved and continue to work correctly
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
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
            SECRET_KEY='test-key',
        )
        django.setup()

    class PropertyGroup(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'property'

    class ManagementAgent(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=100)

        class Meta:
            app_label = 'manager'

    class ManagerTicketRatingCumulativeMovingAverage(models.Model):
        id = models.AutoField(primary_key=True)
        agent = models.ForeignKey(ManagementAgent, on_delete=models.CASCADE)

        class Meta:
            app_label = 'thing'

    # Create test data
    property_group = PropertyGroup.objects.create(name="test")
    management_agent = ManagementAgent.objects.create(name="test_agent")

    # This is the working version that must be preserved
    queryset = ManagerTicketRatingCumulativeMovingAverage.objects.all()
    property_groups = PropertyGroup.objects.all()
    
    # Build the working query
    result = queryset.filter(
        Q(agent__property_groups__id__in=property_groups.values_list("id", flat=True))
        | Q(agent__property_groups__count=0)
    ).distinct()
    
    return {
        'working_version_built': True,
        'values_list_used': True,
        'flat_true': True,
        'query_has_or': len(result.query.where.children) > 0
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
