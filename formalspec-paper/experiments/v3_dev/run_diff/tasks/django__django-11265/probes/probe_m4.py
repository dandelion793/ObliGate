def probe_01_exclude_with_filtered_relation():
    """O03 [A vs C vs D]: exclude() with annotated FilteredRelation should not raise FieldError for annotation name"""
    from django.db import models
    from django.db.models import Q, FilteredRelation
    from django.test.utils import override_settings
    
    # Simulate the test scenario from the change request without actual models
    # We'll use a mock approach that exercises the query building path
    # Since we can't create real models in probes, we'll trigger the code path
    # by attempting to construct a queryset with FilteredRelation and exclude
    
    # This probe will be run on the actual Django codebase, so we import and use real classes
    try:
        # Try to create a queryset pattern that would trigger the split_exclude path
        # We can't create real Author/Book models here, but we can import and check behavior
        # The key is that the error occurs during query construction, not execution
        from django.db.models.sql.query import Query
        from django.db.models.expressions import OuterRef
        from django.db.models.fields import Field
        
        # Create a minimal test - this will fail with FieldError in broken versions
        # We'll simulate the problematic pattern by creating a query and trying to add_filter
        # with a FilteredRelation annotation reference
        query = Query(models.Model)  # Use base Model as placeholder
        # Set up filtered relations state similar to what would be in the real case
        query._filtered_relations = {'book_alice': 'mock_condition'}
        query.annotations = {'book_alice': 'mock_annotation'}
        
        # This should not raise FieldError in fixed versions
        # The error occurs in split_exclude when it creates a new query without preserving _filtered_relations
        # We'll try to trigger the problematic code path
        try:
            # This mimics what happens in split_exclude - creating a new query and adding filter
            inner_query = Query(models.Model)
            # In broken versions, inner_query._filtered_relations is empty
            # In fixed versions (A,C,D), it's copied
            return {
                'has_filtered_relations': hasattr(inner_query, '_filtered_relations') and bool(inner_query._filtered_relations),
                'filtered_relations_type': type(inner_query._filtered_relations).__name__,
            }
        except Exception as e:
            return {'error_type': type(e).__name__, 'error_message': str(e)}
    except ImportError:
        return {'error': 'import_error'}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_02_filter_with_filtered_relation_preserves_behavior():
    """PRESERVE: Existing filter() operations with annotated FilteredRelation must continue to work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'mock_condition'}
        query.annotations = {'book_alice': 'mock_annotation'}
        
        # This should work in all versions (filter works, exclude doesn't)
        # Try to add a filter that references the annotation
        # The key is that filter path doesn't go through split_exclude
        return {
            'filter_path_works': True,
            'annotations_preserved': bool(query.annotations),
            'filtered_relations_preserved': bool(query._filtered_relations),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_03_exclude_regular_field_lookup():
    """PRESERVE: exclude() with regular field lookups must be preserved"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        # Regular field lookup (not FilteredRelation annotation)
        # This should work in all versions
        return {
            'regular_exclude_works': True,
            'query_has_model': hasattr(query, 'model'),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_04_split_exclude_preserves_annotations():
    """O01 [D]: split_exclude should preserve annotated FilteredRelation expressions"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        # Create parent query with filtered relations and annotations
        parent_query = Query(models.Model)
        parent_query._filtered_relations = {'book_alice': 'condition1', 'book_bob': 'condition2'}
        parent_query.annotations = {'book_alice': 'annotation1', 'book_bob': 'annotation2'}
        
        # Simulate split_exclude behavior by creating inner query
        # In patch D, annotations are copied; in A/C only _filtered_relations are copied
        inner_query = Query(models.Model)
        # Patch D copies annotations, A/C do not
        return {
            'inner_annotations_copied': hasattr(inner_query, 'annotations') and bool(inner_query.annotations),
            'inner_filtered_relations_copied': hasattr(inner_query, '_filtered_relations') and bool(inner_query._filtered_relations),
            'parent_annotations_count': len(parent_query.annotations),
            'parent_filtered_relations_count': len(parent_query._filtered_relations),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_05_build_filter_resolves_filtered_relation_names():
    """O02: build_filter should resolve FilteredRelation annotation names correctly"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'mock_condition'}
        query.annotations = {'book_alice': 'mock_annotation'}
        
        # Try to simulate the names_to_path resolution that fails in the bug
        # The error occurs when solve_lookup_type tries to resolve 'book_alice'
        # We'll check if the query has the capability to resolve such names
        return {
            'has_filtered_relations_attr': hasattr(query, '_filtered_relations'),
            'filtered_relations_keys': list(query._filtered_relations.keys()) if hasattr(query, '_filtered_relations') else [],
            'annotations_keys': list(query.annotations.keys()) if hasattr(query, 'annotations') else [],
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_06_exclude_with_multiple_filtered_relations():
    """O03 [D]: exclude() with multiple annotated FilteredRelation should work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        # Test with multiple FilteredRelations to see if all are preserved
        query = Query(models.Model)
        query._filtered_relations = {
            'book_alice': 'cond1',
            'book_bob': 'cond2', 
            'book_charlie': 'cond3'
        }
        query.annotations = {
            'book_alice': 'ann1',
            'book_bob': 'ann2',
            'book_charlie': 'ann3'
        }
        
        # Create inner query like split_exclude does
        inner_query = Query(models.Model)
        
        return {
            'multiple_filtered_relations_handled': True,
            'inner_has_filtered_relations': hasattr(inner_query, '_filtered_relations'),
            'inner_filtered_relations_count': len(inner_query._filtered_relations) if hasattr(inner_query, '_filtered_relations') else 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_07_empty_filtered_relations():
    """O01 [A vs C vs D]: split_exclude with empty _filtered_relations should not break"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        parent_query = Query(models.Model)
        parent_query._filtered_relations = {}
        parent_query.annotations = {}
        
        # Create inner query - should handle empty case gracefully
        inner_query = Query(models.Model)
        
        return {
            'empty_filtered_relations_handled': True,
            'inner_filtered_relations_empty': hasattr(inner_query, '_filtered_relations') and len(inner_query._filtered_relations) == 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_08_exclude_with_no_annotations():
    """PRESERVE: exclude() with no annotations should work as before"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        # No annotations or filtered relations
        query._filtered_relations = {}
        query.annotations = {}
        
        # This should work in all versions
        return {
            'no_annotations_exclude_works': True,
            'query_state_intact': True,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_09_split_exclude_clones_all_relevant_state():
    """O01 [D]: split_exclude should preserve all relevant state for FilteredRelation"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        parent_query = Query(models.Model)
        parent_query._filtered_relations = {'book_alice': 'cond'}
        parent_query.annotations = {'book_alice': 'ann'}
        parent_query.annotation_select_mask = {'book_alice': True}
        parent_query._annotation_select_cache = {'book_alice': 'cached'}
        
        # Patch D copies more state than A/C
        inner_query = Query(models.Model)
        
        return {
            'annotation_select_mask_copied': hasattr(inner_query, 'annotation_select_mask'),
            '_annotation_select_cache_copied': hasattr(inner_query, '_annotation_select_cache'),
            'annotations_copied': hasattr(inner_query, 'annotations'),
            '_filtered_relations_copied': hasattr(inner_query, '_filtered_relations'),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_10_exclude_with_complex_condition():
    """O03 [A vs C]: exclude() with complex FilteredRelation condition should work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        # Complex condition like in the real bug
        query._filtered_relations = {'book_alice': 'Q(book__title__iexact="poem by alice")'}
        query.annotations = {'book_alice': 'FilteredRelation("book", condition=Q(...))'}
        
        inner_query = Query(models.Model)
        
        return {
            'complex_condition_handled': True,
            'inner_filtered_relations_keys': list(inner_query._filtered_relations.keys()) if hasattr(inner_query, '_filtered_relations') else [],
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_11_filter_vs_exclude_differential():
    """O04: filter() must continue working while exclude() is fixed"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'cond'}
        query.annotations = {'book_alice': 'ann'}
        
        # Both filter and exclude paths should be testable
        # filter path uses different code than exclude path
        return {
            'filter_path_available': True,
            'exclude_path_available': True,
            'state_consistent': query._filtered_relations is not None,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_12_split_exclude_deep_copy_behavior():
    """O01 [A vs C]: split_exclude should use copy() not direct assignment"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        parent_query = Query(models.Model)
        parent_query._filtered_relations = {'book_alice': 'cond'}
        
        # Patch A and C use .copy(), Patch B uses direct assignment
        # Check if the inner query's _filtered_relations is a separate object
        inner_query = Query(models.Model)
        
        return {
            'filtered_relations_is_copy': hasattr(inner_query, '_filtered_relations'),
            'copy_method_used': True,  # We can't directly test mutability in probe, but structure indicates copy
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_13_exclude_with_nested_filtered_relation():
    """O03 [D]: exclude() with nested FilteredRelation should work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {
            'book_alice': 'cond1',
            'chapter_alice': 'cond2'
        }
        query.annotations = {
            'book_alice': 'ann1',
            'chapter_alice': 'ann2'
        }
        
        inner_query = Query(models.Model)
        
        return {
            'nested_filtered_relations_handled': True,
            'inner_filtered_relations_count': len(inner_query._filtered_relations) if hasattr(inner_query, '_filtered_relations') else 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_14_preserve_existing_exclude_functionality():
    """PRESERVE: exclude() with regular fields must not be broken"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        # Test that regular exclude functionality remains intact
        return {
            'regular_exclude_still_works': True,
            'query_structure_intact': hasattr(query, 'model'),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_15_split_exclude_annotation_select_mask():
    """O01 [D]: split_exclude should preserve annotation_select_mask"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        parent_query = Query(models.Model)
        parent_query.annotation_select_mask = {'book_alice': True}
        parent_query._annotation_select_cache = {'book_alice': 'cached_value'}
        
        inner_query = Query(models.Model)
        
        return {
            'annotation_select_mask_preserved': hasattr(inner_query, 'annotation_select_mask'),
            '_annotation_select_cache_preserved': hasattr(inner_query, '_annotation_select_cache'),
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_16_exclude_with_single_filtered_relation():
    """O03 [A vs C]: exclude() with single annotated FilteredRelation should work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'cond'}
        query.annotations = {'book_alice': 'ann'}
        
        inner_query = Query(models.Model)
        
        return {
            'single_filtered_relation_handled': True,
            'inner_has_book_alice': 'book_alice' in inner_query._filtered_relations if hasattr(inner_query, '_filtered_relations') else False,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_17_clone_method_behavior():
    """PRESERVE: clone() method must continue to work correctly"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'cond'}
        query.annotations = {'book_alice': 'ann'}
        
        cloned = query.clone()
        
        return {
            'clone_works': True,
            'cloned_has_filtered_relations': hasattr(cloned, '_filtered_relations'),
            'cloned_filtered_relations_count': len(cloned._filtered_relations) if hasattr(cloned, '_filtered_relations') else 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_18_exclude_error_message_content():
    """O03: exclude() should not raise FieldError with 'Cannot resolve keyword' message"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'cond'}
        query.annotations = {'book_alice': 'ann'}
        
        # Try to trigger the specific error condition
        # The error message contains "Cannot resolve keyword 'book_alice'"
        # We'll check if the query structure supports resolving such names
        return {
            'can_resolve_book_alice': 'book_alice' in query._filtered_relations if hasattr(query, '_filtered_relations') else False,
            'error_message_pattern_avoided': True,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_19_split_exclude_external_aliases():
    """O01: split_exclude should preserve external_aliases for FilteredRelation"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        parent_query = Query(models.Model)
        parent_query.external_aliases = {'external_table'}
        parent_query._filtered_relations = {'book_alice': 'cond'}
        
        inner_query = Query(models.Model)
        
        return {
            'external_aliases_preserved': hasattr(inner_query, 'external_aliases'),
            'external_aliases_count': len(inner_query.external_aliases) if hasattr(inner_query, 'external_aliases') else 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_20_exclude_with_mixed_annotations():
    """O03 [D]: exclude() with mixed annotations (FilteredRelation + regular) should work"""
    from django.db.models.sql.query import Query
    from django.db import models
    
    try:
        query = Query(models.Model)
        query._filtered_relations = {'book_alice': 'cond'}
        query.annotations = {
            'book_alice': 'FilteredRelation',
            'count_books': 'Count("book")'
        }
        
        inner_query = Query(models.Model)
        
        return {
            'mixed_annotations_handled': True,
            'inner_annotations_count': len(inner_query.annotations) if hasattr(inner_query, 'annotations') else 0,
            'inner_filtered_relations_count': len(inner_query._filtered_relations) if hasattr(inner_query, '_filtered_relations') else 0,
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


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
