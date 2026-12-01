import django
from django.db import models
from django import forms
from django.test import TestCase


def probe_01_union_none_behavior():
    """O01: QuerySet.none() on combined queries returns no results when used in union()
    O02: When QuerySet.none() is used as one operand in union(), result equals other operand
    O06: union() method handles QuerySet.none() operands correctly as empty sets
    """
    # Set up minimal test models
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    # Create some test data
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    # Create test publications
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
        Publication(id=4, name="Pub4"),
        Publication(id=5, name="Pub5"),
    ])
    
    # Get non-empty querysets
    qs1 = Publication.objects.filter(id__lt=3)  # ids 1,2
    qs2 = Publication.objects.filter(id__gt=4)  # id 5
    
    # Test union behavior with none()
    union_qs = qs1.union(qs2)
    union_none = union_qs.none()
    
    # Return observed results
    return {
        'union_qs_count': union_qs.count(),
        'union_none_count': union_none.count(),
        'union_none_list': list(union_none.values_list('id', flat=True)),
        'union_qs_ids': sorted(list(union_qs.values_list('id', flat=True))),
        'union_none_is_empty': not union_none.exists(),
    }


def probe_02_or_none_behavior():
    """PRESERVE: QuerySet.none() on OR queries must preserve existing behavior - returns empty QuerySet
    O04: Behavior of QuerySet.none() on OR queries must be preserved
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # Test OR query with none()
    qs1 = Publication.objects.filter(id=1)
    qs2 = Publication.objects.filter(id=2)
    or_qs = qs1 | qs2
    or_none = or_qs.none()
    
    return {
        'or_qs_count': or_qs.count(),
        'or_none_count': or_none.count(),
        'or_none_exists': or_none.exists(),
        'or_none_list': list(or_none.values_list('id', flat=True)),
    }


def probe_03_simple_none_behavior():
    """PRESERVE: QuerySet.none() on simple queries must preserve existing behavior - returns empty QuerySet
    O03: Behavior of QuerySet.none() on simple queries must be preserved
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # Test simple queryset none()
    simple_qs = Publication.objects.all()
    simple_none = simple_qs.none()
    
    return {
        'simple_qs_count': simple_qs.count(),
        'simple_none_count': simple_none.count(),
        'simple_none_exists': simple_none.exists(),
        'simple_none_list': list(simple_none.values_list('id', flat=True)),
    }


def probe_04_union_with_none_operand():
    """O02: When QuerySet.none() is used as one operand in union(), result should equal other operand
    O06: union() method should handle QuerySet.none() operands correctly
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
    ])
    
    # Test union where one operand is none()
    qs1 = Publication.objects.filter(id__in=[1, 2])
    qs_none = Publication.objects.none()
    
    # Union with none() as first operand
    union_with_none_first = qs_none.union(qs1)
    # Union with none() as second operand  
    union_with_none_second = qs1.union(qs_none)
    
    return {
        'union_none_first_count': union_with_none_first.count(),
        'union_none_second_count': union_with_none_second.count(),
        'union_none_first_ids': sorted(list(union_with_none_first.values_list('id', flat=True))),
        'union_none_second_ids': sorted(list(union_with_none_second.values_list('id', flat=True))),
        'qs1_count': qs1.count(),
        'qs1_ids': sorted(list(qs1.values_list('id', flat=True))),
    }


def probe_05_form_empty_submission_union():
    """O05: Combined queries using union() with QuerySet.none() should not return all results when form is submitted empty
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class Article(models.Model):
        publications = models.ManyToManyField(Publication, blank=True)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
        schema_editor.create_model(Article)
    
    # Create test publications
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
        Publication(id=4, name="Pub4"),
        Publication(id=5, name="Pub5"),
        Publication(id=6, name="Pub6"),
        Publication(id=7, name="Pub7"),
    ])
    
    # Create form with union queryset
    class ArticleForm(forms.ModelForm):
        publications = forms.ModelMultipleChoiceField(
            Publication.objects.filter(id__lt=2).union(Publication.objects.filter(id__gt=5)),
            required=False,
        )
        
        class Meta:
            model = Article
            fields = ["publications"]
    
    # Test empty form submission
    empty_form = ArticleForm({})
    
    return {
        'form_is_valid': empty_form.is_valid(),
        'form_has_errors': bool(empty_form.errors),
        'form_cleaned_data_exists': 'publications' in empty_form.cleaned_data,
        'form_publications_count': empty_form.cleaned_data.get('publications', Publication.objects.none()).count(),
    }


def probe_06_form_empty_submission_or():
    """PRESERVE: Form behavior with OR queries must be preserved when submitted empty
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    class Article(models.Model):
        publications = models.ManyToManyField(Publication, blank=True)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
        schema_editor.create_model(Article)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
        Publication(id=4, name="Pub4"),
        Publication(id=5, name="Pub5"),
        Publication(id=6, name="Pub6"),
        Publication(id=7, name="Pub7"),
    ])
    
    # Create form with OR queryset
    class ArticleForm(forms.ModelForm):
        publications = forms.ModelMultipleChoiceField(
            Publication.objects.filter(id__lt=2) | Publication.objects.filter(id__gt=5),
            required=False,
        )
        
        class Meta:
            model = Article
            fields = ["publications"]
    
    # Test empty form submission
    empty_form = ArticleForm({})
    
    return {
        'form_is_valid': empty_form.is_valid(),
        'form_has_errors': bool(empty_form.errors),
        'form_cleaned_data_exists': 'publications' in empty_form.cleaned_data,
        'form_publications_count': empty_form.cleaned_data.get('publications', Publication.objects.none()).count(),
    }


def probe_07_union_none_query_structure():
    """O01: QuerySet.none() on combined queries should return empty QuerySet that evaluates to no results
    O06: union() method should handle QuerySet.none() operands correctly
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # Create union queryset and call none() on it
    qs1 = Publication.objects.filter(id=1)
    qs2 = Publication.objects.filter(id=2)
    union_qs = qs1.union(qs2)
    union_none = union_qs.none()
    
    # Check query structure attributes
    return {
        'union_qs_has_combinator': hasattr(union_qs.query, 'combinator'),
        'union_none_has_combinator': hasattr(union_none.query, 'combinator'),
        'union_qs_combinator': getattr(union_qs.query, 'combinator', None),
        'union_none_combinator': getattr(union_none.query, 'combinator', None),
        'union_qs_combined_queries_len': len(getattr(union_qs.query, 'combined_queries', [])),
        'union_none_combined_queries_len': len(getattr(union_none.query, 'combined_queries', [])),
        'union_none_is_empty': union_none.query.is_empty() if hasattr(union_none.query, 'is_empty') else None,
    }


def probe_08_simple_none_query_structure():
    """PRESERVE: QuerySet.none() on simple queries should preserve query structure
    O03: Behavior of QuerySet.none() on simple queries must be preserved
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # Test simple queryset none()
    simple_qs = Publication.objects.all()
    simple_none = simple_qs.none()
    
    return {
        'simple_qs_has_combinator': hasattr(simple_qs.query, 'combinator'),
        'simple_none_has_combinator': hasattr(simple_none.query, 'combinator'),
        'simple_qs_combinator': getattr(simple_qs.query, 'combinator', None),
        'simple_none_combinator': getattr(simple_none.query, 'combinator', None),
        'simple_qs_combined_queries_len': len(getattr(simple_qs.query, 'combined_queries', [])),
        'simple_none_combined_queries_len': len(getattr(simple_none.query, 'combined_queries', [])),
        'simple_none_is_empty': simple_none.query.is_empty() if hasattr(simple_none.query, 'is_empty') else None,
    }


def probe_09_union_of_none_and_none():
    """O02: When QuerySet.none() is used as one operand in union(), result should equal other operand
    Edge case: union of two none() querysets
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # Union of two none() querysets
    qs_none1 = Publication.objects.none()
    qs_none2 = Publication.objects.none()
    union_of_nones = qs_none1.union(qs_none2)
    
    return {
        'union_of_nones_count': union_of_nones.count(),
        'union_of_nones_exists': union_of_nones.exists(),
        'union_of_nones_list': list(union_of_nones.values_list('id', flat=True)),
        'qs_none1_count': qs_none1.count(),
        'qs_none2_count': qs_none2.count(),
    }


def probe_10_or_of_none_and_none():
    """PRESERVE: OR of two none() querysets should remain empty
    O04: Behavior of QuerySet.none() on OR queries must be preserved
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
    ])
    
    # OR of two none() querysets
    qs_none1 = Publication.objects.none()
    qs_none2 = Publication.objects.none()
    or_of_nones = qs_none1 | qs_none2
    
    return {
        'or_of_nones_count': or_of_nones.count(),
        'or_of_nones_exists': or_of_nones.exists(),
        'or_of_nones_list': list(or_of_nones.values_list('id', flat=True)),
        'qs_none1_count': qs_none1.count(),
        'qs_none2_count': qs_none2.count(),
    }


def probe_11_union_none_with_complex_queryset():
    """O01: QuerySet.none() on combined queries should return no results
    O02: When QuerySet.none() is used as one operand in union(), result equals other operand
    Testing with more complex queryset (chained operations)
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
        Publication(id=4, name="Pub4"),
        Publication(id=5, name="Pub5"),
    ])
    
    # Complex queryset: filter + order_by + union
    qs_complex = Publication.objects.filter(id__in=[1, 3, 5]).order_by('id')
    qs_simple = Publication.objects.filter(id__in=[2, 4])
    union_complex = qs_complex.union(qs_simple)
    union_none = union_complex.none()
    
    return {
        'union_complex_count': union_complex.count(),
        'union_none_count': union_none.count(),
        'union_none_exists': union_none.exists(),
        'union_none_list': list(union_none.values_list('id', flat=True)),
        'union_complex_ids': sorted(list(union_complex.values_list('id', flat=True))),
    }


def probe_12_form_field_queryset_comparison():
    """O05: Combined queries using union() with QuerySet.none() should not return all results when form is submitted empty
    Compare union vs OR form field behavior
    """
    class Publication(models.Model):
        id = models.IntegerField(primary_key=True)
        name = models.CharField(max_length=100)
        
        class Meta:
            app_label = 'test'
    
    from django.db import connection
    with connection.schema_editor() as schema_editor:
        schema_editor.create_model(Publication)
    
    Publication.objects.bulk_create([
        Publication(id=1, name="Pub1"),
        Publication(id=2, name="Pub2"),
        Publication(id=3, name="Pub3"),
        Publication(id=4, name="Pub4"),
        Publication(id=5, name="Pub5"),
        Publication(id=6, name="Pub6"),
        Publication(id=7, name="Pub7"),
    ])
    
    # Create both form types
    class ArticleFormUnion(forms.ModelForm):
        publications = forms.ModelMultipleChoiceField(
            Publication.objects.filter(id__lt=2).union(Publication.objects.filter(id__gt=5)),
            required=False,
        )
        
        class Meta:
            model = Article
            fields = ["publications"]
    
    class ArticleFormOR(forms.ModelForm):
        publications = forms.ModelMultipleChoiceField(
            Publication.objects.filter(id__lt=2) | Publication.objects.filter(id__gt=5),
            required=False,
        )
        
        class Meta:
            model = Article
            fields = ["publications"]
    
    # Test empty submissions
    union_form = ArticleFormUnion({})
    or_form = ArticleFormOR({})
    
    return {
        'union_form_valid': union_form.is_valid(),
        'or_form_valid': or_form.is_valid(),
        'union_form_publications_count': union_form.cleaned_data.get('publications', Publication.objects.none()).count() if union_form.is_valid() else 0,
        'or_form_publications_count': or_form.cleaned_data.get('publications', Publication.objects.none()).count() if or_form.is_valid() else 0,
        'union_form_errors': union_form.errors,
        'or_form_errors': or_form.errors,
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
