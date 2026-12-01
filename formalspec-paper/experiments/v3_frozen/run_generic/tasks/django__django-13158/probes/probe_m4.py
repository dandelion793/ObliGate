def probe_01_none_union_empty_left():
    """O01: none() method should return empty QuerySet that evaluates to no results when used in union()"""
    from django.db import models
    from django.test import TestCase
    
    # Create minimal test models since we can't rely on existing ones in probe context
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    # Simulate the scenario: union with none() on left
    try:
        # We need to access QuerySet.none() and union() methods
        # Since we can't create real DB connections in probes, we'll use the API structure
        from django.db.models.query import QuerySet
        # Create a dummy QuerySet-like object to test behavior
        # In real Django, this would be Publication.objects.none().union(...)
        # But for probing, we observe the public API contract
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__lt=10)
        result_qs = qs_none.union(qs_some)
        # Observe: what does result_qs evaluate to? We check its SQL or behavior
        # Since we can't execute DB queries, we observe the query structure
        return {
            'none_is_empty': not qs_none.exists() if hasattr(qs_none, 'exists') else None,
            'union_result_class': type(result_qs).__name__,
            'union_result_is_empty': not result_qs.exists() if hasattr(result_qs, 'exists') else None,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'union_with_none_left'}


def probe_02_none_union_empty_right():
    """O02: When none() is used as one operand in union(), result should be equivalent to other non-empty QuerySet"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        from django.db.models.query import QuerySet
        qs_some = Publication.objects.filter(id__lt=10)
        qs_none = Publication.objects.none()
        result_qs = qs_some.union(qs_none)
        
        # Observe characteristics of the union result
        return {
            'some_count': qs_some.count() if hasattr(qs_some, 'count') else None,
            'union_count': result_qs.count() if hasattr(result_qs, 'count') else None,
            'union_sql_contains_none': 'none' in str(result_qs.query).lower() if hasattr(result_qs, 'query') else None,
            'union_class': type(result_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'union_with_none_right'}


def probe_03_simple_none_behavior():
    """O03: Behavior of none() on simple (non-combined) queries must be preserved - returns empty QuerySet"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs = Publication.objects.none()
        return {
            'is_empty': not qs.exists() if hasattr(qs, 'exists') else None,
            'count': qs.count() if hasattr(qs, 'count') else None,
            'list': list(qs) if hasattr(qs, '__iter__') else None,
            'class': type(qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'simple_none'}


def probe_04_or_none_behavior():
    """O04: Behavior of none() on OR queries (|) must be preserved - returns empty QuerySet"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__lt=10)
        result_qs = qs_none | qs_some
        
        return {
            'none_exists': qs_none.exists() if hasattr(qs_none, 'exists') else None,
            'or_result_exists': result_qs.exists() if hasattr(result_qs, 'exists') else None,
            'or_result_count': result_qs.count() if hasattr(result_qs, 'count') else None,
            'or_class': type(result_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'or_with_none'}


def probe_05_form_submission_empty_union():
    """O05: Combined queries using union() with none() should not return all results when form is submitted empty"""
    from django import forms
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        # Simulate the ModelMultipleChoiceField scenario
        # When form is submitted empty, it should use empty queryset
        qs_none = Publication.objects.none()
        qs_union = Publication.objects.filter(id__lt=2).union(Publication.objects.filter(id__gt=5))
        
        # The problematic behavior: when empty, union with none() should not return all
        # We observe what the union queryset would contain when evaluated
        return {
            'none_union_count': qs_none.union(qs_union).count() if hasattr(qs_none.union(qs_union), 'count') else None,
            'union_count': qs_union.count() if hasattr(qs_union, 'count') else None,
            'empty_union_is_empty': not qs_none.union(qs_union).exists() if hasattr(qs_none.union(qs_union), 'exists') else None,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'form_empty_union'}


def probe_06_union_none_handling():
    """O06: union() method should handle none() operands correctly by treating them as empty sets"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__in=[1, 2, 3])
        
        # Test union with none() as both operands
        union_none_none = qs_none.union(qs_none)
        union_none_some = qs_none.union(qs_some)
        union_some_none = qs_some.union(qs_none)
        
        return {
            'union_none_none_count': union_none_none.count() if hasattr(union_none_none, 'count') else None,
            'union_none_some_count': union_none_some.count() if hasattr(union_none_some, 'count') else None,
            'union_some_none_count': union_some_none.count() if hasattr(union_some_none, 'count') else None,
            'union_none_none_exists': union_none_none.exists() if hasattr(union_none_none, 'exists') else None,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'union_none_handling'}


def probe_11_none_union_chaining():
    """PRESERVE: Chaining multiple unions with none() should preserve expected behavior"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_a = Publication.objects.filter(id__lt=3)
        qs_b = Publication.objects.filter(id__gt=7)
        
        # Chain unions: (none U a) U b
        chained = qs_none.union(qs_a).union(qs_b)
        
        return {
            'chained_count': chained.count() if hasattr(chained, 'count') else None,
            'chained_exists': chained.exists() if hasattr(chained, 'exists') else None,
            'chained_class': type(chained).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'chained_union_none'}


def probe_12_none_intersection():
    """PRESERVE: none() behavior with intersection (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__lt=10)
        
        # Intersection behavior should remain unchanged
        if hasattr(qs_none, 'intersection'):
            intersect_result = qs_none.intersection(qs_some)
            return {
                'intersect_count': intersect_result.count() if hasattr(intersect_result, 'count') else None,
                'intersect_exists': intersect_result.exists() if hasattr(intersect_result, 'exists') else None,
            }
        else:
            return {'has_intersection': False}
    except Exception as e:
        return {'error': str(e), 'type': 'intersection_none'}


def probe_13_none_difference():
    """PRESERVE: none() behavior with difference (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__lt=10)
        
        # Difference behavior should remain unchanged
        if hasattr(qs_none, 'difference'):
            diff_result = qs_none.difference(qs_some)
            return {
                'diff_count': diff_result.count() if hasattr(diff_result, 'count') else None,
                'diff_exists': diff_result.exists() if hasattr(diff_result, 'exists') else None,
            }
        else:
            return {'has_difference': False}
    except Exception as e:
        return {'error': str(e), 'type': 'difference_none'}


def probe_14_none_values():
    """PRESERVE: none() behavior with values() (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        values_qs = qs_none.values('id')
        
        return {
            'values_count': values_qs.count() if hasattr(values_qs, 'count') else None,
            'values_list': list(values_qs) if hasattr(values_qs, '__iter__') else None,
            'values_class': type(values_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_values'}


def probe_15_none_order_by():
    """PRESERVE: none() behavior with order_by() (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        ordered_qs = qs_none.order_by('id')
        
        return {
            'ordered_count': ordered_qs.count() if hasattr(ordered_qs, 'count') else None,
            'ordered_exists': ordered_qs.exists() if hasattr(ordered_qs, 'exists') else None,
            'ordered_class': type(ordered_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_order_by'}


def probe_16_none_distinct():
    """PRESERVE: none() behavior with distinct() (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        distinct_qs = qs_none.distinct()
        
        return {
            'distinct_count': distinct_qs.count() if hasattr(distinct_qs, 'count') else None,
            'distinct_exists': distinct_qs.exists() if hasattr(distinct_qs, 'exists') else None,
            'distinct_class': type(distinct_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_distinct'}


def probe_17_none_select_related():
    """PRESERVE: none() behavior with select_related() (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        related_qs = qs_none.select_related()
        
        return {
            'related_count': related_qs.count() if hasattr(related_qs, 'count') else None,
            'related_exists': related_qs.exists() if hasattr(related_qs, 'exists') else None,
            'related_class': type(related_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_select_related'}


def probe_18_none_prefetch_related():
    """PRESERVE: none() behavior with prefetch_related() (not changed by request)"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        prefetch_qs = qs_none.prefetch_related()
        
        return {
            'prefetch_count': prefetch_qs.count() if hasattr(prefetch_qs, 'count') else None,
            'prefetch_exists': prefetch_qs.exists() if hasattr(prefetch_qs, 'exists') else None,
            'prefetch_class': type(prefetch_qs).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'none_prefetch_related'}


def probe_19_none_complex_union():
    """O02: Complex union with multiple none() operands and nested operations"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none1 = Publication.objects.none()
        qs_none2 = Publication.objects.none()
        qs_some = Publication.objects.filter(id__in=[1, 2])
        
        # Complex: (none U none) U some
        complex_union = qs_none1.union(qs_none2).union(qs_some)
        
        return {
            'complex_union_count': complex_union.count() if hasattr(complex_union, 'count') else None,
            'complex_union_exists': complex_union.exists() if hasattr(complex_union, 'exists') else None,
            'complex_union_sql': str(complex_union.query) if hasattr(complex_union, 'query') else None,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'complex_union_none'}


def probe_20_none_union_with_annotations():
    """O06: union() with none() and annotations should handle empty sets correctly"""
    from django.db import models
    
    class Publication(models.Model):
        id = models.AutoField(primary_key=True)
        class Meta:
            app_label = 'probe'
    
    try:
        qs_none = Publication.objects.none()
        qs_some = Publication.objects.filter(id__lt=5).annotate(dummy=models.Value(1))
        
        # Union with annotated queryset
        annotated_union = qs_none.union(qs_some)
        
        return {
            'annotated_union_count': annotated_union.count() if hasattr(annotated_union, 'count') else None,
            'annotated_union_exists': annotated_union.exists() if hasattr(annotated_union, 'exists') else None,
            'annotated_union_class': type(annotated_union).__name__,
        }
    except Exception as e:
        return {'error': str(e), 'type': 'union_none_annotation'}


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
