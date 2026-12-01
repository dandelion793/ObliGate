import pickle
from django.db.models import Sum
from django.test import TestCase

def probe_01_values_query_iterable_class():
    """O01: After assigning a values() query to queryset.query, __iter__ should yield dicts not model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    # Create a simple model dynamically
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    # Create a base queryset
    qs = QuerySet(model=Toy)
    
    # Create a values query
    values_qs = Toy.objects.values('material')
    
    # Assign the values query to our base queryset
    qs.query = values_qs.query
    
    # Check what type the first item is when iterating
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_values_list_query_iterable_class():
    """O01: After assigning a values_list() query to queryset.query, __iter__ should yield tuples not model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    values_list_qs = Toy.objects.values_list('material')
    qs.query = values_list_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_iterator_method_determines_iterable_class():
    """O03: QuerySet.iterator() should determine iterable class by examining query properties, not just _iterable_class."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    # Create a regular queryset and manually set its _iterable_class to ModelIterable
    # but assign it a values query - iterator() should still use ValuesIterable
    qs = QuerySet(model=Toy)
    qs._iterable_class = type('ModelIterable', (), {})  # dummy class
    values_qs = Toy.objects.values('material')
    qs.query = values_qs.query
    
    try:
        # Get iterator and check what class it uses
        iterator_obj = qs.iterator()
        return type(iterator_obj).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_values_annotate_query_after_pickle():
    """O05: After recreating QuerySet from pickled query with values()/annotate(), first item should be dict."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    # Create values+annotate query
    prices = Toy.objects.values('material').annotate(total_price=Sum('price'))
    
    # Pickle and unpickle the query
    pickled_query = pickle.dumps(prices.query)
    unpickled_query = pickle.loads(pickled_query)
    
    # Create new queryset and assign unpickled query
    prices2 = QuerySet(model=Toy)
    prices2.query = unpickled_query
    
    try:
        first_item = next(iter(prices2))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_regular_model_query_after_pickle():
    """O06: Regular model query (without values/values_list) after pickle should still yield model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    # Create regular query
    regular = Toy.objects.all()
    
    # Pickle and unpickle
    pickled_query = pickle.dumps(regular.query)
    unpickled_query = pickle.loads(pickled_query)
    
    # Assign to new queryset
    qs = QuerySet(model=Toy)
    qs.query = unpickled_query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_values_select_nonempty_detection():
    """O02: _iterable_class should be updated when query.values_select is non-empty."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # Initially _iterable_class should be ModelIterable
    initial_class = qs._iterable_class
    
    # Create values query
    values_qs = Toy.objects.values('material')
    
    # Assign query and check if _iterable_class changed
    qs.query = values_qs.query
    
    # Return both classes for comparison
    return {
        'initial': initial_class.__name__,
        'after_assignment': qs._iterable_class.__name__,
        'values_select_nonempty': bool(values_qs.query.values_select)
    }

def probe_07_empty_values_select():
    """O02: When query.values_select is empty but annotations exist, should still use ValuesIterable for values+annotate."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # Create values+annotate query which has values_select but also annotations
    values_annotate_qs = Toy.objects.values('material').annotate(total_price=Sum('price'))
    
    # Check values_select length
    values_select_len = len(values_annotate_qs.query.values_select)
    
    # Assign query
    qs.query = values_annotate_qs.query
    
    try:
        first_item = next(iter(qs))
        return {
            'values_select_len': values_select_len,
            'first_item_type': type(first_item).__name__
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_values_list_flat_query():
    """O05: values_list(flat=True) should yield single values, not model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    flat_qs = Toy.objects.values_list('material', flat=True)
    qs.query = flat_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_values_list_named_query():
    """O05: values_list(named=True) should yield namedtuples, not model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    named_qs = Toy.objects.values_list('material', named=True)
    qs.query = named_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_regular_queryset_without_values():
    """PRESERVE: Regular QuerySet without values() should continue to yield model instances."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    regular_qs = Toy.objects.all()
    qs.query = regular_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_values_queryset_direct():
    """PRESERVE: Direct values() QuerySet should yield dicts."""
    from django.db import models
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    try:
        qs = Toy.objects.values('material')
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_values_list_queryset_direct():
    """PRESERVE: Direct values_list() QuerySet should yield tuples."""
    from django.db import models
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    try:
        qs = Toy.objects.values_list('material')
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_annotation_only_query():
    """O01: Query with annotations but no values_select should still use ModelIterable."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # Annotate without values() - should still be ModelIterable
    annotate_qs = Toy.objects.annotate(total=Sum('price'))
    qs.query = annotate_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_extra_select_query():
    """O01: Query with extra_select should use ValuesIterable."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # Query with extra select
    extra_qs = Toy.objects.extra(select={'custom': '1'})
    qs.query = extra_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_values_select_empty_tuple():
    """O02: When values_select is empty tuple, _iterable_class should remain ModelIterable."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # Create a query that might have empty values_select
    regular_qs = Toy.objects.all()
    
    # Manually check values_select state
    values_select = getattr(regular_qs.query, 'values_select', ())
    
    # Assign query
    qs.query = regular_qs.query
    
    return {
        'values_select': type(values_select).__name__,
        'values_select_len': len(values_select),
        'iterable_class': qs._iterable_class.__name__
    }

def probe_16_values_list_with_fields():
    """O05: values_list with specific fields should yield tuples."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    # values_list with multiple fields
    multi_field_qs = Toy.objects.values_list('name', 'material')
    qs.query = multi_field_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_values_query_with_distinct():
    """O04: values() with distinct should still yield dicts."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    distinct_qs = Toy.objects.values('material').distinct()
    qs.query = distinct_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_values_list_flat_with_annotate():
    """O05: values_list(flat=True) with annotate should yield single values."""
    from django.db import models
    from django.db.models.query import QuerySet
    
    class Toy(models.Model):
        name = models.CharField(max_length=16)
        material = models.CharField(max_length=16)
        price = models.PositiveIntegerField()
        
        class Meta:
            app_label = 'tests'
    
    qs = QuerySet(model=Toy)
    flat_annotate_qs = Toy.objects.values_list('material', flat=True).annotate(total=Sum('price'))
    qs.query = flat_annotate_qs.query
    
    try:
        first_item = next(iter(qs))
        return type(first_item).__name__
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
