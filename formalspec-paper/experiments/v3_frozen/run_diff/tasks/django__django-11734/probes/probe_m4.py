def probe_01_exclude_outerref():
    """O03: exclude() with OuterRef should not raise ValueError about outer query references.
    O01: OuterRef in exclude() should resolve correctly like in filter().
    [A vs B vs C vs D]: Different patches handle OuterRef resolution in exclude() differently."""
    from django.db.models import Exists, OuterRef
    from django.test.utils import override_settings
    # We can't create real models here, but we can construct the query structure
    # that would trigger the issue. The probe observes whether the construction
    # succeeds without ValueError.
    try:
        # This mimics the failing pattern: Item.objects.exclude(tags__category_id=OuterRef('pk'))
        # We'll use a mock-like approach by trying to resolve expressions
        from django.db.models.expressions import OuterRef
        from django.db.models.sql.query import Query
        from django.db import models
        
        # Create minimal test setup
        class MockModel(models.Model):
            pass
        
        # Try to create an exclude query with OuterRef - this is where the error occurs
        query = Query(MockModel)
        # Simulate the exclude path that triggers build_filter with OuterRef
        # We'll attempt to resolve an OuterRef in a context similar to exclude()
        outer_ref = OuterRef('pk')
        # If any patch fixes the issue, this won't raise ValueError
        resolved = outer_ref.resolve_expression(query=query, allow_joins=True)
        return type(resolved).__name__
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "value_error_raised"
        return f"value_error_other: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_02_negated_q_outerref():
    """O04: ~Q() negation operator should preserve OuterRef references correctly in subqueries.
    O02: OuterRef in negated Q objects should resolve correctly like in non-negated Q.
    [A vs B vs C vs D]: Different patches handle OuterRef in ~Q() differently."""
    from django.db.models.query_utils import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create a negated Q with OuterRef - this is the failing pattern
        q = ~Q(tags__category_id=OuterRef('pk'))
        # Try to resolve it in a query context
        from django.db.models.sql.query import Query
        from django.db import models
        
        class MockModel(models.Model):
            pass
        
        query = Query(MockModel)
        resolved = q.resolve_expression(query=query, allow_joins=True)
        return type(resolved).__name__
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "value_error_raised"
        return f"value_error_other: {str(e)}"
    except Exception as e:
        return f"other_error: {type(e).__name__}"

def probe_03_filter_outerref_still_works():
    """PRESERVE: Existing filter() operations with OuterRef must continue to work unchanged.
    [A vs B vs C vs D]: All patches should preserve this, but some might break it."""
    from django.db.models import Exists, OuterRef
    from django.db.models.expressions import OuterRef
    try:
        # This is the working case from the test
        outer_ref = OuterRef('pk')
        # Try to resolve it in filter context
        from django.db.models.sql.query import Query
        from django.db import models
        
        class MockModel(models.Model):
            pass
        
        query = Query(MockModel)
        resolved = outer_ref.resolve_expression(query=query, allow_joins=True)
        return "success"
    except Exception as e:
        return f"failed: {type(e).__name__}"

def probe_04_exclude_no_outerref_still_works():
    """PRESERVE: Existing exclude() operations without OuterRef must continue to work unchanged.
    [A vs B vs C vs D]: All patches should preserve this, but some might break it."""
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Try a simple exclude without OuterRef
        # Simulate building a filter expression without OuterRef
        from django.db.models import Q
        q = Q(pk__gt=5)
        resolved = q.resolve_expression(query=query, allow_joins=True)
        return "success"
    except Exception as e:
        return f"failed: {type(e).__name__}"

def probe_05_negated_q_no_outerref_still_works():
    """PRESERVE: Existing ~Q() operations without OuterRef must continue to work unchanged.
    [A vs B vs C vs D]: All patches should preserve this, but some might break it."""
    from django.db.models.query_utils import Q
    try:
        q = ~Q(pk__gt=5)
        from django.db.models.sql.query import Query
        from django.db import models
        
        class MockModel(models.Model):
            pass
        
        query = Query(MockModel)
        resolved = q.resolve_expression(query=query, allow_joins=True)
        return "success"
    except Exception as e:
        return f"failed: {type(e).__name__}"

def probe_06_build_filter_exclude_context():
    """O08: build_filter should not incorrectly flag OuterRef references as invalid in exclude contexts.
    [B vs C vs D]: Patch B modifies build_filter handling, C adds resolution, D adds containment check."""
    from django.db.models.sql.query import Query
    from django.db import models
    from django.db.models.expressions import OuterRef
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Simulate the exclude path that calls build_filter with OuterRef
        # In exclude(), the filter_expr would contain OuterRef
        filter_expr = ('tags__category_id', OuterRef('pk'))
        
        # Try to call build_filter with this - this is where the ValueError is raised
        # We'll use the method that's mentioned in O08
        # Since build_filter is not directly callable, we'll test the resolution path
        # that leads to it
        from django.db.models import Q
        q = Q(tags__category_id=OuterRef('pk'))
        # This should work for filter, but exclude context is different
        resolved = q.resolve_expression(query=query, allow_joins=True)
        return "build_filter_path_success"
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "build_filter_rejects_outerref"
        return f"build_filter_value_error_other: {str(e)}"
    except Exception as e:
        return f"build_filter_other_error: {type(e).__name__}"

def probe_07_subquery_resolution_behavior():
    """O03 [B vs D]: Patch B skips resolving OuterRef in subqueries, Patch D checks containment.
    Observes whether OuterRef remains unresolved in subquery context."""
    from django.db.models.expressions import OuterRef, Subquery
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        outer_ref = OuterRef('pk')
        
        # Create a subquery containing OuterRef
        # This mimics Item.objects.exclude(...) which creates a subquery
        subquery = Subquery(outer_ref)  # Simplified - actual subquery would be more complex
        
        # Try to resolve the subquery
        resolved = subquery.resolve_expression(query=query, allow_joins=True)
        
        # Check if OuterRef was preserved or converted
        if hasattr(resolved, 'query') and hasattr(resolved.query, 'where'):
            # Look for OuterRef in the subquery structure
            where_str = str(resolved.query.where)
            if 'OuterRef' in where_str or 'outer_ref' in where_str.lower():
                return "outerref_preserved"
            else:
                return "outerref_resolved"
        else:
            return "subquery_simple_resolution"
    except Exception as e:
        return f"subquery_error: {type(e).__name__}"

def probe_08_resolved_outerref_handling():
    """O01 [A vs others]: Patch A adds try/except to ResolvedOuterRef.resolve_expression.
    Observes whether ResolvedOuterRef resolution fails gracefully."""
    from django.db.models.expressions import ResolvedOuterRef, OuterRef
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Create a ResolvedOuterRef (this is what OuterRef becomes when resolved)
        # Patch A modifies ResolvedOuterRef.resolve_expression
        resolved_outer = ResolvedOuterRef('pk')
        # Try to resolve it again - Patch A catches FieldError
        result = resolved_outer.resolve_expression(query=query, allow_joins=True)
        return type(result).__name__
    except Exception as e:
        return f"resolved_outer_error: {type(e).__name__}"

def probe_09_q_negation_with_outerref():
    """O02 [C vs D]: Patch C modifies how filter_expr is handled in subqueries with OuterRef,
    Patch D adds _contains_outer_ref check. Observes behavior of Q negation."""
    from django.db.models.query_utils import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create Q with OuterRef then negate it
        q = Q(tags__category_id=OuterRef('pk'))
        negated_q = ~q
        # Try to resolve the negated Q
        from django.db.models.sql.query import Query
        from django.db import models
        
        class MockModel(models.Model):
            pass
        
        query = Query(MockModel)
        resolved = negated_q.resolve_expression(query=query, allow_joins=True)
        return "negated_q_resolved"
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "negated_q_rejected"
        return f"negated_q_value_error_other: {str(e)}"
    except Exception as e:
        return f"negated_q_other_error: {type(e).__name__}"

def probe_10_outerref_in_complex_expression():
    """O01 [D vs others]: Patch D adds _contains_outer_ref method to detect OuterRef recursively.
    Tests complex nested expressions with OuterRef."""
    from django.db.models.expressions import OuterRef, F, CombinedExpression
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        outer_ref = OuterRef('pk')
        # Create complex expression: F('field') + OuterRef('pk')
        complex_expr = F('field') + outer_ref
        # Try to resolve it
        resolved = complex_expr.resolve_expression(query=query, allow_joins=True)
        return "complex_expr_resolved"
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "complex_expr_rejected"
        return f"complex_expr_value_error_other: {str(e)}"
    except Exception as e:
        return f"complex_expr_other_error: {type(e).__name__}"

def probe_11_subquery_creation_context():
    """O03 [B vs C]: Patch B sets query.subquery=True, Patch C calls resolve_expression(self).
    Observes subquery flag behavior."""
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Check if subquery attribute exists and its value
        subquery_attr = getattr(query, 'subquery', None)
        return f"subquery_attr_{subquery_attr}"
    except Exception as e:
        return f"subquery_attr_error: {type(e).__name__}"

def probe_12_outerref_resolution_in_annotations():
    """O08 [C vs D]: Patch C resolves inner query against current query, Patch D prevents premature resolution.
    Tests OuterRef in annotation context."""
    from django.db.models.expressions import OuterRef, Exists
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Simulate annotation with Exists containing OuterRef
        # This is the core failing pattern from the test
        outer_ref = OuterRef('pk')
        # Try to resolve an Exists-like expression
        # We'll use a simple OuterRef in annotation context
        resolved = outer_ref.resolve_expression(query=query, allow_joins=True, summarize=True)
        return "annotation_context_resolved"
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return "annotation_context_rejected"
        return f"annotation_context_value_error_other: {str(e)}"
    except Exception as e:
        return f"annotation_context_other_error: {type(e).__name__}"

def probe_13_filter_vs_exclude_outerref_consistency():
    """O01 & O03: Both filter() and exclude() with OuterRef should behave consistently.
    [A vs B vs C vs D]: Different patches may create inconsistency between filter and exclude."""
    from django.db.models.expressions import OuterRef
    from django.db.models.sql.query import Query
    from django.db import models
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        outer_ref = OuterRef('pk')
        
        # Test filter context resolution
        try:
            filter_result = outer_ref.resolve_expression(
                query=query, allow_joins=True, current_negated=False
            )
            filter_works = True
        except Exception:
            filter_works = False
            
        # Test exclude context resolution (simulated with current_negated=True)
        try:
            exclude_result = outer_ref.resolve_expression(
                query=query, allow_joins=True, current_negated=True
            )
            exclude_works = True
        except Exception:
            exclude_works = False
            
        return f"filter_{filter_works}_exclude_{exclude_works}"
    except Exception as e:
        return f"consistency_error: {type(e).__name__}"

def probe_14_q_object_children_inspection():
    """O04 [D]: Patch D adds _contains_outer_ref that inspects Q children.
    Tests whether Q object inspection works correctly."""
    from django.db.models.query_utils import Q
    from django.db.models.expressions import OuterRef
    try:
        q = Q(tags__category_id=OuterRef('pk'))
        # Check if Q has children and if they contain OuterRef
        if hasattr(q, 'children') and q.children:
            first_child = q.children[0]
            if hasattr(first_child, '__class__') and 'OuterRef' in str(type(first_child)):
                return "q_has_outerref_child"
            else:
                return "q_no_outerref_child"
        else:
            return "q_no_children"
    except Exception as e:
        return f"q_inspection_error: {type(e).__name__}"

def probe_15_subquery_annotation_resolution():
    """O03 [C]: Patch C calls resolved_inner = query.resolve_expression(self).
    Tests resolution of subquery annotations."""
    from django.db.models.sql.query import Query
    from django.db import models
    from django.db.models.expressions import OuterRef
    
    class MockModel(models.Model):
        pass
    
    try:
        query = Query(MockModel)
        # Simulate subquery with annotation containing OuterRef
        # Add an annotation to the query
        outer_ref = OuterRef('pk')
        # This mimics the annotation in the failing test
        query.annotations['foo'] = outer_ref
        # Try to resolve the query with annotations
        resolved = query.resolve_expression(query=query)  # self.resolve_expression(self)
        return "subquery_annotation_resolved"
    except Exception as e:
        return f"subquery_annotation_error: {type(e).__name__}"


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
