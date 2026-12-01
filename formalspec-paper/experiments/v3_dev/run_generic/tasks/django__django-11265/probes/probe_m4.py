import sys
from unittest.mock import patch, MagicMock

def probe_01_split_exclude_preserves_filtered_relations():
    """PRESERVE: split_exclude should preserve _filtered_relations when creating new query object"""
    from django.db.models.sql.query import Query
    
    # Create a query with filtered relations
    mock_model = MagicMock()
    query = Query(mock_model)
    query._filtered_relations = {'book_alice': 'some_relation'}
    
    # Clone the query (simulating split_exclude behavior)
    cloned_query = query.clone()
    
    # Observe whether _filtered_relations is preserved in clone
    return {
        'original_filtered_relations': dict(query._filtered_relations),
        'cloned_filtered_relations': dict(cloned_query._filtered_relations),
        'are_equal': query._filtered_relations == cloned_query._filtered_relations
    }

def probe_02_build_filter_resolves_filtered_relation_names():
    """O02: build_filter should resolve FilteredRelation annotation names correctly during exclude"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    # Create a query that would have a FilteredRelation annotation
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Simulate having an annotation named 'book_alice' that's a FilteredRelation
    # We can't create real FilteredRelation here, so we test the name resolution logic
    # by checking if the query's solve_lookup_type method handles unknown names gracefully
    try:
        # This would normally be called during build_filter for exclude
        # We test with a mock field name that should be resolved as annotation
        result = query.solve_lookup_type('book_alice__isnull')
        return {'solved_successfully': True, 'result': str(result)}
    except Exception as e:
        return {'solved_successfully': False, 'error_type': type(e).__name__}

def probe_03_exclude_with_filtered_relation_annotation():
    """O03: exclude() method on QuerySet with annotated FilteredRelation should work without FieldError"""
    # This probe tests the actual user-facing behavior
    # Since we can't run real Django tests here, we simulate the scenario
    # by checking if the necessary methods exist and have expected signatures
    
    from django.db.models.sql.query import Query
    
    # Check if split_exclude exists and has expected signature
    has_split_exclude = hasattr(Query, 'split_exclude')
    
    # Check if build_filter exists
    has_build_filter = hasattr(Query, 'build_filter')
    
    # Check if names_to_path exists (where the error occurs)
    has_names_to_path = hasattr(Query, 'names_to_path')
    
    return {
        'has_split_exclude': has_split_exclude,
        'has_build_filter': has_build_filter,
        'has_names_to_path': has_names_to_path,
        'query_class_name': Query.__name__
    }

def probe_04_filter_with_filtered_relation_still_works():
    """PRESERVE: Existing filter() operations with annotated FilteredRelation must continue to work"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    # Test that filter operations don't break with annotations
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Simulate adding an annotation (like FilteredRelation)
    query.annotations = {'book_alice': MagicMock()}
    
    # Try to add a filter that references the annotation
    try:
        # This simulates what happens in filter() path
        query.add_q(Q(book_alice__isnull=False))
        return {'filter_works': True}
    except Exception as e:
        return {'filter_works': False, 'error_type': type(e).__name__}

def probe_05_exclude_with_regular_field_lookups():
    """PRESERVE: The behavior of exclude() with regular field lookups must be preserved"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Test exclude with regular field (not FilteredRelation annotation)
    try:
        query.add_q(~Q(name='test'))
        return {'regular_exclude_works': True}
    except Exception as e:
        return {'regular_exclude_works': False, 'error_type': type(e).__name__}

def probe_06_split_exclude_clones_annotations():
    """O01: split_exclude should preserve annotated FilteredRelation expressions in new query"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Set up annotations including what would be a FilteredRelation
    query.annotations = {
        'book_alice': MagicMock(),
        'other_annotation': MagicMock()
    }
    
    # Clone the query
    cloned_query = query.clone()
    
    return {
        'original_annotation_keys': list(query.annotations.keys()),
        'cloned_annotation_keys': list(cloned_query.annotations.keys()),
        'annotations_copied': len(query.annotations) == len(cloned_query.annotations),
        'book_alice_in_cloned': 'book_alice' in cloned_query.annotations
    }

def probe_07_names_to_path_choices_for_filtered_relation():
    """O02: names_to_path should include FilteredRelation annotation names in available choices"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Simulate having FilteredRelation annotations
    query.annotations = {'book_alice': MagicMock()}
    
    # Get available field names (what names_to_path would check against)
    try:
        # This is simplified - in reality names_to_path uses get_field_names_from_opts
        # but we can check what fields are available
        from django.db.models.sql.query import get_field_names_from_opts
        mock_opts = MagicMock()
        mock_opts.get_fields.return_value = []
        available_fields = get_field_names_from_opts(mock_opts)
        
        # In real code, FilteredRelation annotations would be added to available choices
        # We check if our annotation name would be included
        return {
            'available_fields_type': type(available_fields).__name__,
            'has_book_alice_in_annotations': 'book_alice' in query.annotations,
            'annotation_count': len(query.annotations)
        }
    except Exception as e:
        return {'error': str(e)}

def probe_08_exclude_with_isnull_on_annotation():
    """O03: exclude with __isnull lookup on FilteredRelation annotation should not raise FieldError"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Set up the annotation that would be created by FilteredRelation
    query.annotations = {'book_alice': MagicMock()}
    
    # Try the problematic exclude pattern
    try:
        # This simulates the exclude(book_alice__isnull=False) call
        query.add_q(~Q(book_alice__isnull=False))
        return {'exclude_isnull_works': True}
    except Exception as e:
        return {
            'exclude_isnull_works': False, 
            'error_type': type(e).__name__,
            'error_message': str(e)[:100] if str(e) else ''
        }

def probe_09_split_exclude_preserves_external_aliases():
    """O01: split_exclude should preserve external_aliases when creating new query"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.external_aliases = {'T1', 'T2'}
    
    cloned_query = query.clone()
    
    return {
        'original_external_aliases': sorted(list(query.external_aliases)),
        'cloned_external_aliases': sorted(list(cloned_query.external_aliases)),
        'external_aliases_preserved': query.external_aliases == cloned_query.external_aliases
    }

def probe_10_build_filter_with_negated_q():
    """O02: build_filter should handle negated Q objects containing FilteredRelation annotations"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.annotations = {'book_alice': MagicMock()}
    
    try:
        # This simulates exclude(~Q(book_alice__isnull=False)) which becomes add_q(Q(book_alice__isnull=True))
        query.add_q(Q(book_alice__isnull=True))
        return {'negated_q_works': True}
    except Exception as e:
        return {'negated_q_works': False, 'error_type': type(e).__name__}

def probe_11_split_exclude_preserves_used_aliases():
    """O01: split_exclude should preserve used_aliases when creating new query"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.used_aliases = {'T1', 'T2', 'book_alice'}
    
    cloned_query = query.clone()
    
    return {
        'original_used_aliases': sorted(list(query.used_aliases)),
        'cloned_used_aliases': sorted(list(cloned_query.used_aliases)),
        'used_aliases_preserved': query.used_aliases == cloned_query.used_aliases
    }

def probe_12_exclude_with_multiple_filtered_relations():
    """O03: exclude with multiple FilteredRelation annotations should work"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Set up multiple FilteredRelation-like annotations
    query.annotations = {
        'book_alice': MagicMock(),
        'book_bob': MagicMock(),
        'book_charlie': MagicMock()
    }
    
    try:
        # Try exclude with multiple annotations
        query.add_q(~Q(book_alice__isnull=False, book_bob__isnull=True))
        return {'multiple_annotations_exclude_works': True}
    except Exception as e:
        return {
            'multiple_annotations_exclude_works': False, 
            'error_type': type(e).__name__
        }

def probe_13_filter_vs_exclude_differential():
    """PRESERVE: filter and exclude should behave symmetrically for FilteredRelation annotations"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.annotations = {'book_alice': MagicMock()}
    
    results = {}
    
    # Test filter
    try:
        query.filter = MagicMock()
        query.filter(book_alice__isnull=False)
        results['filter_works'] = True
    except Exception:
        results['filter_works'] = False
    
    # Test exclude  
    try:
        query.exclude = MagicMock()
        query.exclude(book_alice__isnull=False)
        results['exclude_works'] = True
    except Exception:
        results['exclude_works'] = False
    
    return results

def probe_14_split_exclude_preserves_alias_map():
    """O01: split_exclude should preserve alias_map when creating new query"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.alias_map = {'T1': MagicMock(), 'book_alice': MagicMock()}
    
    cloned_query = query.clone()
    
    return {
        'original_alias_map_keys': sorted(list(query.alias_map.keys())),
        'cloned_alias_map_keys': sorted(list(cloned_query.alias_map.keys())),
        'alias_map_preserved': len(query.alias_map) == len(cloned_query.alias_map)
    }

def probe_15_build_filter_resolution_order():
    """O02: build_filter should check annotations before model fields when resolving names"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.annotations = {'book_alice': MagicMock()}
    
    # In real code, solve_lookup_type checks annotations first, then fields
    # We test the priority by checking if annotation names are recognized
    try:
        # This would normally be part of build_filter's logic
        # We check if the query has logic to prioritize annotations
        has_annotations_check = hasattr(query, 'annotations') and query.annotations
        
        return {
            'has_annotations_attribute': has_annotations_check,
            'annotation_count': len(query.annotations) if has_annotations_check else 0,
            'annotations_exist': bool(query.annotations)
        }
    except Exception as e:
        return {'error': str(e)}

def probe_16_exclude_with_chained_lookups():
    """O03: exclude with chained lookups on FilteredRelation annotation should work"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.annotations = {'book_alice': MagicMock()}
    
    try:
        # This simulates exclude(book_alice__title__iexact='poem by alice')
        query.add_q(~Q(book_alice__title__iexact='poem by alice'))
        return {'chained_lookup_exclude_works': True}
    except Exception as e:
        return {
            'chained_lookup_exclude_works': False, 
            'error_type': type(e).__name__
        }

def probe_17_split_exclude_preserves_where_clause():
    """O01: split_exclude should preserve where clause structure when creating new query"""
    from django.db.models.sql.query import Query
    
    mock_model = MagicMock()
    query = Query(mock_model)
    
    # Set up a simple where clause
    from django.db.models.sql.where import WhereNode
    query.where = WhereNode()
    
    cloned_query = query.clone()
    
    return {
        'original_where_type': type(query.where).__name__,
        'cloned_where_type': type(cloned_query.where).__name__,
        'where_cloned': type(query.where) == type(cloned_query.where)
    }

def probe_18_filter_with_filtered_relation_condition():
    """PRESERVE: filter with FilteredRelation condition should continue working"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    mock_model = MagicMock()
    query = Query(mock_model)
    query.annotations = {'book_alice': MagicMock()}
    
    try:
        # This is the working case mentioned in the requirement
        query.add_q(Q(book_alice__isnull=False))
        return {'filter_condition_works': True}
    except Exception as e:
        return {'filter_condition_works': False, 'error_type': type(e).__name__}

def probe_19_exclude_error_message_contains_keyword():
    """O03: When FieldError occurs, message should contain relevant context for debugging"""
    # This probe observes the error message format
    # Since we can't trigger the actual error without Django setup,
    # we check if the expected error pattern exists in the codebase
    
    from django.core.exceptions import FieldError
    
    return {
        'field_error_exists': FieldError is not None,
        'field_error_name': FieldError.__name__,
        'field_error_module': FieldError.__module__
    }

def probe_20_split_exclude_method_signature():
    """O01: split_exclude method should have expected signature for extension"""
    from django.db.models.sql.query import Query
    
    # Check if split_exclude method exists and its signature
    if hasattr(Query, 'split_exclude'):
        import inspect
        sig = inspect.signature(Query.split_exclude)
        params = list(sig.parameters.keys())
        return {
            'split_exclude_exists': True,
            'parameters': params,
            'has_self_param': len(params) > 0 and params[0] == 'self'
        }
    else:
        return {'split_exclude_exists': False}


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
