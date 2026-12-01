def probe_01_composed_values_list_two_columns():
    """O05: When qs1.union(qs1).values_list('name', 'order').get() is called, it should return ('a', 2)"""
    from django.db import models
    from django.db.models import QuerySet
    from django.db.models.sql.query import Query
    
    # Create a minimal ReservedName model equivalent for testing
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    # Mock the query setup without actual DB connection
    # We'll observe the behavior through the query object state and compiler interaction
    qs1 = QuerySet(model=ReservedName)
    # Simulate the union composition
    combined_qs = qs1.union(qs1)
    # Apply values_list with two columns
    result_qs = combined_qs.values_list('name', 'order')
    
    # Return observable state: the values_select attribute of the query
    return getattr(result_qs.query, 'values_select', ())


def probe_02_composed_values_list_one_column():
    """O06: When qs1.union(qs1).values_list('order').get() is called, it should return (2,) not ('a', 2)"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    combined_qs = qs1.union(qs1)
    # Apply values_list with one column
    result_qs = combined_qs.values_list('order')
    
    # Return the values_select to observe if it's updated correctly
    return getattr(result_qs.query, 'values_select', ())


def probe_03_multiple_values_list_calls():
    """O01: set_values should update values_select and select fields when called multiple times on same query object"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    # Create query object
    query = Query(model=ReservedName)
    
    # First call to set_values
    query.set_values(['name'])
    first_values = getattr(query, 'values_select', ())
    
    # Second call to set_values with different columns
    query.set_values(['order'])
    second_values = getattr(query, 'values_select', ())
    
    return (first_values, second_values)


def probe_04_composed_query_compiler_values_select():
    """O02: as_sql should use current values_select from each compiler's query, not retain first values_select"""
    from django.db.models.sql.compiler import SQLCompiler
    from django.db.models.sql.query import Query
    from django.db import models
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    # Create base query
    query = Query(model=ReservedName)
    # Simulate composed query by setting combinator
    query.combinator = 'UNION'
    query.combined_queries = (Query(model=ReservedName),)
    
    # Create compiler
    compiler = SQLCompiler(query=query, connection=None, using='default')
    
    # Get values_select before and after setting values
    initial_values = getattr(query, 'values_select', ())
    
    # Set values on the query
    query.set_values(['order'])
    updated_values = getattr(query, 'values_select', ())
    
    # Return both to observe if compiler uses updated values
    return (initial_values, updated_values)


def probe_05_union_different_values_lists():
    """O03: Composed queries should allow different values_list() calls with different column lists to produce different SQL SELECT clauses"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Get values_select for two different values_list calls
    qs_two_cols = union_qs.values_list('name', 'order')
    qs_one_col = union_qs.values_list('order')
    
    return (
        getattr(qs_two_cols.query, 'values_select', ()),
        getattr(qs_one_col.query, 'values_select', ())
    )


def probe_06_single_query_values_list_preserve():
    """PRESERVE: The behavior of single queries (non-composed) using values_list() must be preserved"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs = QuerySet(model=ReservedName)
    result_qs = qs.values_list('name', 'order')
    
    return getattr(result_qs.query, 'values_select', ())


def probe_07_single_query_values_list_preserve_one_col():
    """PRESERVE: Single query values_list with one column should work as before"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs = QuerySet(model=ReservedName)
    result_qs = qs.values_list('order')
    
    return getattr(result_qs.query, 'values_select', ())


def probe_08_intersection_values_list():
    """O03: Composed queries (intersection) should allow different values_list() calls"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    qs2 = QuerySet(model=ReservedName)
    intersection_qs = qs1.intersection(qs2)
    
    qs_two_cols = intersection_qs.values_list('name', 'order')
    qs_one_col = intersection_qs.values_list('order')
    
    return (
        getattr(qs_two_cols.query, 'values_select', ()),
        getattr(qs_one_col.query, 'values_select', ())
    )


def probe_09_difference_values_list():
    """O03: Composed queries (difference) should allow different values_list() calls"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    qs2 = QuerySet(model=ReservedName)
    difference_qs = qs1.difference(qs2)
    
    qs_two_cols = difference_qs.values_list('name', 'order')
    qs_one_col = difference_qs.values_list('order')
    
    return (
        getattr(qs_two_cols.query, 'values_select', ()),
        getattr(qs_one_col.query, 'values_select', ())
    )


def probe_10_composed_query_with_extra_select():
    """O07: Fix should not break existing functionality for non-composed queries or other composed query operations"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Add extra select to test interaction
    union_qs = union_qs.extra(select={'extra_col': '1'})
    
    # Apply values_list
    result_qs = union_qs.values_list('name')
    
    return (
        getattr(union_qs.query, 'extra_select', {}),
        getattr(result_qs.query, 'values_select', ())
    )


def probe_11_composed_query_annotations():
    """O07: Fix should not break existing functionality for composed queries with annotations"""
    from django.db import models
    from django.db.models import QuerySet, Count
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Add annotation
    annotated_qs = union_qs.annotate(count=Count('name'))
    
    # Apply values_list
    result_qs = annotated_qs.values_list('count')
    
    return (
        getattr(annotated_qs.query, 'annotations', {}),
        getattr(result_qs.query, 'values_select', ())
    )


def probe_12_empty_composed_query():
    """O03: Composed queries with empty values_list should be handled"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Empty values_list call
    empty_qs = union_qs.values_list()
    
    return getattr(empty_qs.query, 'values_select', ())


def probe_13_composed_query_distinct():
    """O07: Fix should not break composed queries with distinct"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Apply distinct and values_list
    distinct_qs = union_qs.distinct().values_list('name')
    
    return (
        getattr(union_qs.query, 'distinct', False),
        getattr(distinct_qs.query, 'values_select', ())
    )


def probe_14_composed_query_order_by():
    """O07: Fix should not break composed queries with order_by"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Apply order_by and values_list
    ordered_qs = union_qs.order_by('name').values_list('order')
    
    return (
        getattr(union_qs.query, 'order_by', ()),
        getattr(ordered_qs.query, 'values_select', ())
    )


def probe_15_composed_query_values():
    """O03: Composed queries should allow different values() calls with different column lists"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Test values() instead of values_list()
    values_qs = union_qs.values('name', 'order')
    values_one_col = union_qs.values('order')
    
    return (
        getattr(values_qs.query, 'values_select', ()),
        getattr(values_one_col.query, 'values_select', ())
    )


def probe_16_composed_query_values_flat():
    """O03: Composed queries should handle values_list(flat=True) correctly"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Test flat values_list
    flat_qs = union_qs.values_list('name', flat=True)
    
    return getattr(flat_qs.query, 'values_select', ())


def probe_17_composed_query_named_values_list():
    """O03: Composed queries should handle values_list(named=True) correctly"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Test named values_list
    named_qs = union_qs.values_list('name', 'order', named=True)
    
    return getattr(named_qs.query, 'values_select', ())


def probe_18_composed_query_with_none_fields():
    """O01: set_values should handle None fields correctly in composed queries"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    query = Query(model=ReservedName)
    query.combinator = 'UNION'
    
    # Set values with None
    query.set_values(None)
    none_values = getattr(query, 'values_select', ())
    
    # Set values with actual fields
    query.set_values(['name'])
    actual_values = getattr(query, 'values_select', ())
    
    return (none_values, actual_values)


def probe_19_composed_query_empty_values_list():
    """O03: Composed queries should handle empty values_list() call"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    union_qs = qs1.union(qs1)
    
    # Empty values_list
    empty_qs = union_qs.values_list()
    
    return getattr(empty_qs.query, 'values_select', ())


def probe_20_composed_query_chained_operations():
    """O07: Fix should not break composed queries with chained operations"""
    from django.db import models
    from django.db.models import QuerySet
    
    class ReservedName(models.Model):
        name = models.CharField(max_length=100)
        order = models.IntegerField()
        
        class Meta:
            app_label = 'test'
    
    qs1 = QuerySet(model=ReservedName)
    qs2 = QuerySet(model=ReservedName)
    
    # Chain multiple operations
    chained_qs = qs1.union(qs2).filter(name__isnull=False).values_list('order')
    
    return (
        getattr(chained_qs.query, 'combinator', None),
        getattr(chained_qs.query, 'values_select', ())
    )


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
