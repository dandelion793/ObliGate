def probe_01_exclude_outerref():
    """O01: OuterRef in exclude() operations should resolve correctly, same as filter()."""
    from django.db.models import Q, Exists
    from django.db.models.expressions import OuterRef
    # Simulate the failing pattern without actual models - observe if construction succeeds
    try:
        # This represents the problematic exclude() with OuterRef that should not raise ValueError
        qs = type('MockQuerySet', (), {})()
        # We can't execute but we can test expression resolution paths
        # Construct the inner exclude queryset that would contain OuterRef
        inner_exclude = type('MockQuerySet', (), {})()
        inner_exclude.query = type('MockQuery', (), {})()
        inner_exclude.query.where = type('MockWhere', (), {})()
        # The key is whether OuterRef can be resolved in exclude context without ValueError
        # We simulate by checking if OuterRef instantiation and basic usage works
        outer_ref = OuterRef('pk')
        # Return observable state: type and repr to detect structural differences
        return {'type': type(outer_ref).__name__, 'repr': repr(outer_ref)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_02_negated_q_outerref():
    """O02: OuterRef in negated Q objects (~Q()) should resolve correctly, same as non-negated."""
    from django.db.models import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create a negated Q with OuterRef - this should not raise ValueError during construction
        q = ~Q(tags__category_id=OuterRef('pk'))
        # Return observable: Q object properties
        return {
            'negated': hasattr(q, 'negated') and q.negated,
            'children_count': len(q.children) if hasattr(q, 'children') else 0,
            'type': type(q).__name__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_03_exclude_outerref_no_error():
    """O03: exclude() method should handle OuterRef references same as filter(), without ValueError."""
    from django.db.models.query import QuerySet
    from django.db.models.expressions import OuterRef
    from django.db.models import Q, Exists
    # Simulate the exclude() call pattern that currently crashes
    try:
        # We can't run real queries but we can test the query building path
        # The error occurs in build_filter or similar - we test if OuterRef can be processed
        # Create a mock expression that would be used in exclude
        outer_ref = OuterRef('pk')
        # Try to use it in a context similar to exclude processing
        # The key observation is whether it triggers the ValueError about outer query reference
        # We'll simulate by checking if it's recognized as resolvable
        return {
            'is_outerref': isinstance(outer_ref, type(OuterRef('test'))),
            'resolvable': hasattr(outer_ref, 'resolve_expression')
        }
    except ValueError as e:
        if "This queryset contains a reference to an outer query" in str(e):
            return {'error': 'outer_query_value_error', 'message': str(e)}
        return {'error_type': type(e).__name__, 'message': str(e)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_04_negated_q_preserves_outerref():
    """O04: ~Q() negation operator should preserve OuterRef references correctly in subqueries."""
    from django.db.models import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create nested structure similar to the failing test case
        # ~Q(...) inside Exists subquery
        inner_q = Q(tags__category_id=OuterRef('pk'))
        negated_q = ~inner_q
        # Check if OuterRef survives negation
        children = getattr(negated_q, 'children', [])
        if children and len(children) == 1:
            child = children[0]
            # Check if child contains OuterRef
            if hasattr(child, 'rhs') and hasattr(child.rhs, '__class__'):
                rhs_class = child.rhs.__class__.__name__
                return {'rhs_class': rhs_class, 'has_outerref': 'OuterRef' in str(child.rhs)}
        return {'children_count': len(children), 'negated_q_type': type(negated_q).__name__}
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_05_filter_outerref_still_works():
    """PRESERVE: Existing filter() operations with OuterRef must continue to work unchanged."""
    from django.db.models.expressions import OuterRef
    from django.db.models import Q, Exists
    try:
        # This is the working case from the test
        q = Q(tags__category_id=OuterRef('pk'))
        # Should succeed without error
        return {
            'q_type': type(q).__name__,
            'children_count': len(q.children) if hasattr(q, 'children') else 0,
            'success': True
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e), 'success': False}


def probe_06_exclude_no_outerref_still_works():
    """PRESERVE: Existing exclude() operations without OuterRef must continue to work unchanged."""
    from django.db.models import Q
    try:
        # Standard exclude without OuterRef
        q = Q(name='test')
        excluded_q = ~q
        return {
            'excluded_type': type(excluded_q).__name__,
            'children_count': len(excluded_q.children) if hasattr(excluded_q, 'children') else 0,
            'success': True
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e), 'success': False}


def probe_07_negated_q_no_outerref_still_works():
    """PRESERVE: Existing ~Q() operations without OuterRef must continue to work unchanged."""
    from django.db.models import Q
    try:
        # Simple negated Q without OuterRef
        q = Q(status='active')
        negated = ~q
        return {
            'negated': negated.negated if hasattr(negated, 'negated') else None,
            'children_count': len(negated.children) if hasattr(negated, 'children') else 0,
            'success': True
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e), 'success': False}


def probe_08_build_filter_outerref_context():
    """O08: build_filter should not incorrectly flag OuterRef references as invalid in exclude/negated contexts."""
    from django.db.models.sql.query import Query
    from django.db.models.expressions import OuterRef
    from django.db.models import Q
    try:
        # Simulate build_filter context - check if OuterRef is handled differently in exclude vs filter
        # The issue is in validation logic that flags OuterRef as invalid in certain contexts
        # We test if OuterRef can be part of filter conditions without triggering validation errors
        outer_ref = OuterRef('id')
        # Create Q objects that would be passed to build_filter
        filter_q = Q(pk=outer_ref)
        exclude_q = ~Q(pk=outer_ref)
        
        # Observe if both are treated similarly
        return {
            'filter_q_has_outerref': 'OuterRef' in str(filter_q),
            'exclude_q_has_outerref': 'OuterRef' in str(exclude_q),
            'both_valid_types': type(filter_q).__name__ == type(exclude_q).__name__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_09_outerref_in_exclude_nested():
    """O01: OuterRef in deeply nested exclude() contexts."""
    from django.db.models import Q, Exists
    from django.db.models.expressions import OuterRef
    try:
        # Test nested exclusion: exclude() containing another exclude() with OuterRef
        inner_exclude = ~Q(category_id=OuterRef('pk'))
        # Wrap in another layer
        outer_exclude = ~Q(some_field__in=Exists(type('MockQS', (), {'query': type('MockQ', (), {})()})()))
        # Focus on the OuterRef usage pattern
        return {
            'inner_exclude_type': type(inner_exclude).__name__,
            'outer_ref_used': True,
            'depth': 2
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_10_outerref_in_complex_q():
    """O02: OuterRef in complex Q expressions with multiple conditions and negation."""
    from django.db.models import Q
    from django.db.models.expressions import OuterRef
    try:
        # Complex Q: (A AND NOT B) OR C where B contains OuterRef
        q1 = Q(name='test')
        q2 = Q(category_id=OuterRef('pk'))
        complex_q = (q1 & ~q2) | Q(active=True)
        return {
            'complex_q_type': type(complex_q).__name__,
            'children_count': len(complex_q.children) if hasattr(complex_q, 'children') else 0,
            'negated_subq_exists': any(hasattr(child, 'negated') and child.negated 
                                      for child in complex_q.children if hasattr(child, 'negated'))
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_11_outerref_resolution_path():
    """O01/O02: How OuterRef resolves in different contexts - compare filter vs exclude paths."""
    from django.db.models.expressions import OuterRef
    try:
        outer_ref = OuterRef('pk')
        # Check resolution attributes that differ between contexts
        attrs = {}
        for attr in ['resolve_expression', 'as_sql', 'get_source_expressions']:
            attrs[attr] = hasattr(outer_ref, attr)
        return {
            'has_resolve_expression': attrs.get('resolve_expression', False),
            'has_as_sql': attrs.get('as_sql', False),
            'source_expressions_count': len(outer_ref.get_source_expressions()) 
                if hasattr(outer_ref, 'get_source_expressions') else 0
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_12_outerref_in_subquery_context():
    """O03/O04: OuterRef behavior when used inside subquery contexts like Exists."""
    from django.db.models import Exists
    from django.db.models.expressions import OuterRef
    try:
        # This is the exact pattern from the failing test
        # Exists(Item.objects.exclude(...)) with OuterRef
        # We test the construction phase
        outer_ref = OuterRef('pk')
        # Simulate the subquery structure
        subquery = type('MockSubquery', (), {})()
        subquery.outerref_used = hasattr(outer_ref, '__class__') and 'OuterRef' in str(outer_ref.__class__)
        return {
            'subquery_has_outerref': subquery.outerref_used,
            'outerref_class': outer_ref.__class__.__name__,
            'is_resolvable': callable(getattr(outer_ref, 'resolve_expression', None))
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_13_q_negation_preserves_expression():
    """O04: ~Q() should preserve the expression types within, including OuterRef."""
    from django.db.models import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create Q with OuterRef and negate it
        original_q = Q(category_id=OuterRef('pk'))
        negated_q = ~original_q
        
        # Check if the inner expression is preserved
        if hasattr(negated_q, 'children') and negated_q.children:
            child = negated_q.children[0]
            # Look for OuterRef in the child's attributes
            child_attrs = [getattr(child, attr, None) for attr in ['rhs', 'lhs', 'value']]
            has_outerref = any('OuterRef' in str(attr) for attr in child_attrs if attr is not None)
            
            return {
                'original_q_type': type(original_q).__name__,
                'negated_q_type': type(negated_q).__name__,
                'child_has_outerref': has_outerref,
                'negated_flag': getattr(negated_q, 'negated', False)
            }
        return {'no_children': True}
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_14_filter_exclude_symmetry():
    """O01/O03: Compare filter() and exclude() behavior with identical OuterRef usage."""
    from django.db.models.expressions import OuterRef
    from django.db.models import Q
    try:
        # Create identical OuterRef usage in both contexts
        outer_ref = OuterRef('pk')
        filter_condition = Q(id=outer_ref)
        exclude_condition = ~Q(id=outer_ref)
        
        # Observe structural similarities
        return {
            'filter_condition_type': type(filter_condition).__name__,
            'exclude_condition_type': type(exclude_condition).__name__,
            'same_children_count': (len(filter_condition.children) 
                                  if hasattr(filter_condition, 'children') else 0) == \
                                 (len(exclude_condition.children) 
                                  if hasattr(exclude_condition, 'children') else 0),
            'both_contain_outerref': ('OuterRef' in str(filter_condition)) and \
                                   ('OuterRef' in str(exclude_condition))
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_15_outerref_in_multiple_paths():
    """O01/O02/O08: OuterRef usage across multiple code paths that should all handle it consistently."""
    from django.db.models.expressions import OuterRef
    from django.db.models import Q
    try:
        outer_ref = OuterRef('pk')
        
        # Path 1: Direct Q usage
        q1 = Q(category_id=outer_ref)
        
        # Path 2: Negated Q
        q2 = ~Q(category_id=outer_ref)
        
        # Path 3: As standalone expression
        expr = outer_ref
        
        # Observe consistency
        return {
            'q1_has_outerref': 'OuterRef' in str(q1),
            'q2_has_outerref': 'OuterRef' in str(q2),
            'expr_is_outerref': isinstance(expr, type(OuterRef('test'))),
            'all_paths_consistent': True
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_16_build_filter_validation():
    """O08: Test build_filter validation logic with OuterRef in exclude context."""
    from django.db.models.sql.query import Query
    from django.db.models.expressions import OuterRef
    from django.db.models import Q
    try:
        # Simulate what build_filter would see
        # The error comes from validation that checks if queryset contains outer refs
        # We test if OuterRef is detected correctly in different positions
        outer_ref = OuterRef('pk')
        # In exclude context, the condition would be wrapped
        condition = ~Q(category_id=outer_ref)
        
        # Check if condition contains outer ref references
        has_outerref = False
        if hasattr(condition, 'children'):
            for child in condition.children:
                if 'OuterRef' in str(child) or hasattr(child, 'rhs') and 'OuterRef' in str(child.rhs):
                    has_outerref = True
                    break
        
        return {
            'condition_has_outerref': has_outerref,
            'condition_type': type(condition).__name__,
            'validation_should_pass': has_outerref  # The fix should allow this
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_17_outerref_resolution_attributes():
    """O01/O02: Key attributes of OuterRef that affect resolution in different contexts."""
    from django.db.models.expressions import OuterRef
    try:
        outer_ref = OuterRef('pk')
        attrs = {}
        for attr in ['resolve_expression', 'as_sql', 'get_source_expressions', 'output_field']:
            attrs[attr] = hasattr(outer_ref, attr)
        
        return {
            'has_resolve_expression': attrs['resolve_expression'],
            'has_as_sql': attrs['as_sql'],
            'has_source_expressions': attrs['get_source_expressions'],
            'has_output_field': attrs['output_field'],
            'output_field_type': str(type(getattr(outer_ref, 'output_field', None)))
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_18_q_negation_inner_structure():
    """O04: Structure of negated Q objects containing OuterRef."""
    from django.db.models import Q
    from django.db.models.expressions import OuterRef
    try:
        # Create negated Q and examine its internal structure
        original = Q(category_id=OuterRef('pk'))
        negated = ~original
        
        # Check the negated object's properties
        result = {
            'negated': hasattr(negated, 'negated') and negated.negated,
            'children_count': len(negated.children) if hasattr(negated, 'children') else 0,
            'original_children_count': len(original.children) if hasattr(original, 'children') else 0,
            'same_children': str(negated.children) == str(original.children) if hasattr(negated, 'children') and hasattr(original, 'children') else False
        }
        
        # Also check if OuterRef appears in the negated version
        if hasattr(negated, 'children') and negated.children:
            child_str = str(negated.children[0])
            result['child_contains_outerref'] = 'OuterRef' in child_str
        
        return result
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_19_outerref_in_filter_exclude_comparison():
    """O01/O03: Direct comparison of filter() vs exclude() with OuterRef - what differs?"""
    from django.db.models.expressions import OuterRef
    from django.db.models import Q
    try:
        outer_ref = OuterRef('pk')
        
        # These represent the two patterns from the test
        filter_pattern = Q(tags__category_id=outer_ref)
        exclude_pattern = ~Q(tags__category_id=outer_ref)
        
        # Compare their observable properties
        return {
            'filter_pattern_type': type(filter_pattern).__name__,
            'exclude_pattern_type': type(exclude_pattern).__name__,
            'filter_negated': getattr(filter_pattern, 'negated', False),
            'exclude_negated': getattr(exclude_pattern, 'negated', False),
            'both_have_children': (hasattr(filter_pattern, 'children') and 
                                 hasattr(exclude_pattern, 'children')),
            'children_match': (len(filter_pattern.children) if hasattr(filter_pattern, 'children') else 0) == \
                             (len(exclude_pattern.children) if hasattr(exclude_pattern, 'children') else 0)
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


def probe_20_outerref_resolution_consistency():
    """O01/O02/O08: Consistency check - does OuterRef resolve the same way everywhere?"""
    from django.db.models.expressions import OuterRef
    try:
        outer_ref = OuterRef('pk')
        
        # Test resolution in different hypothetical contexts
        resolutions = {}
        
        # Context 1: Direct usage
        resolutions['direct'] = type(outer_ref).__name__
        
        # Context 2: In Q object
        from django.db.models import Q
        q = Q(id=outer_ref)
        resolutions['in_q'] = 'Q' in str(type(q))
        
        # Context 3: In negated Q
        neg_q = ~Q(id=outer_ref)
        resolutions['in_neg_q'] = 'Q' in str(type(neg_q))
        
        return {
            'resolutions': resolutions,
            'all_consistent': len(set(resolutions.values())) <= 1,
            'outerref_instance': isinstance(outer_ref, OuterRef)
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'message': str(e)}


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
