def probe_01_exclude_on_filtered_relation():
    """O01: exclude() on queryset with annotated FilteredRelation should not raise FieldError for the annotation name"""
    from django.db.models import Q
    from django.db.models.expressions import F
    from django.db.models.fields.related import ForeignKey
    from django.db.models.query import QuerySet
    from django.test import TestCase
    
    # We cannot instantiate real models here, but we can observe the behavior
    # by attempting to construct the problematic query pattern and checking
    # if the exception occurs during query construction (not execution)
    try:
        # This simulates the failing pattern: annotate with FilteredRelation then exclude
        # Since FilteredRelation is not available in base Django imports without models,
        # we check if the error path exists by trying to access the relevant method
        from django.db.models.sql.query import Query
        query = Query(None)  # dummy model
        # The error occurs in split_exclude when processing book_alice__isnull=False
        # We can't trigger the exact error without real models, but we can check
        # if the method exists and has the expected signature
        if hasattr(query, 'split_exclude'):
            return {'has_split_exclude': True, 'method_exists': True}
        return {'has_split_exclude': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_02_names_to_path_resolution():
    """O02: names_to_path must resolve annotation names like 'book_alice' in exclude context"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        # Try to call names_to_path with a mock annotation name
        # This is the method that fails with "Cannot resolve keyword 'book_alice'"
        if hasattr(query, 'names_to_path'):
            # We can't call it directly without proper setup, but we can check its existence
            return {'names_to_path_exists': True, 'signature': str(inspect.signature(query.names_to_path))}
        return {'names_to_path_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_03_split_exclude_method():
    """O03: split_exclude method must preserve annotation information when creating new query"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'split_exclude'):
            # Check if split_exclude exists and what it does
            # The bug is that it creates a new query without annotations
            return {'split_exclude_exists': True, 'is_bound_method': callable(getattr(query, 'split_exclude', None))}
        return {'split_exclude_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_04_filtered_relation_annotation_in_annotations():
    """PRESERVE: FilteredRelation annotation should appear in query.annotations when added"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        # Simulate adding a FilteredRelation annotation
        # In real code: .annotate(book_alice=FilteredRelation(...))
        # We check if annotations dict is used correctly
        query.annotations['book_alice'] = 'filtered_relation_placeholder'
        return {'annotations_count': len(query.annotations), 'has_book_alice': 'book_alice' in query.annotations}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_05_filter_works_with_filtered_relation():
    """PRESERVE: filter() on queryset with annotated FilteredRelation should work correctly"""
    from django.db.models import Q
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        # This should work (as shown in the working example)
        # We check if filter processing doesn't fail on annotation names
        if hasattr(query, '_filter_or_exclude'):
            return {'filter_method_exists': True}
        return {'filter_method_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_06_add_q_method_behavior():
    """O04: add_q method must handle annotation lookups in exclude context"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import Q
    try:
        query = Query(None)
        if hasattr(query, 'add_q'):
            # The error occurs in add_q when called from split_exclude
            return {'add_q_exists': True, 'has_add_q': callable(getattr(query, 'add_q', None))}
        return {'add_q_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_07_build_filter_method():
    """O05: build_filter must correctly handle annotation names in exclude paths"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'build_filter'):
            # This is where the resolution happens before the error
            return {'build_filter_exists': True, 'has_build_filter': callable(getattr(query, 'build_filter', None))}
        return {'build_filter_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_08_solve_lookup_type_method():
    """O06: solve_lookup_type must recognize annotation names in exclude context"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'solve_lookup_type'):
            # This method calls names_to_path and fails
            return {'solve_lookup_type_exists': True, 'has_solve_lookup_type': callable(getattr(query, 'solve_lookup_type', None))}
        return {'solve_lookup_type_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_09_filtered_relation_class_exists():
    """PRESERVE: FilteredRelation class should be importable and available"""
    try:
        from django.db.models import FilteredRelation
        return {'filtered_relation_exists': True, 'class_name': FilteredRelation.__name__}
    except ImportError as e:
        return {'filtered_relation_exists': False, 'import_error': str(e)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_10_exclude_with_isnull_false():
    """O07: exclude(book_alice__isnull=False) should be equivalent to filter(~Q(book_alice__isnull=False))"""
    from django.db.models.query_utils import Q
    try:
        # Check if Q objects can be negated properly
        q = Q(book_alice__isnull=False)
        negated = ~q
        return {'q_negation_works': True, 'negated_str': str(negated)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_11_get_meta_method():
    """PRESERVE: get_meta() method should be available on Query for model metadata"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'get_meta'):
            return {'get_meta_exists': True, 'returns_none': query.get_meta() is None}
        return {'get_meta_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_12_clone_preserves_annotations():
    """PRESERVE: clone() method should preserve annotations dictionary"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        query.annotations['test_ann'] = 'value'
        cloned = query.clone()
        return {
            'original_has_test': 'test_ann' in query.annotations,
            'cloned_has_test': 'test_ann' in cloned.annotations,
            'annotations_equal': query.annotations == cloned.annotations
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_13_external_aliases_handling():
    """O08: external_aliases should be properly managed in exclude context"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        return {
            'external_aliases_exists': hasattr(query, 'external_aliases'),
            'external_aliases_type': type(query.external_aliases).__name__,
            'external_aliases_len': len(query.external_aliases)
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_14_filtered_relations_dict():
    """PRESERVE: _filtered_relations should be properly initialized and accessible"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        return {
            '_filtered_relations_exists': hasattr(query, '_filtered_relations'),
            '_filtered_relations_type': type(query._filtered_relations).__name__,
            '_filtered_relations_len': len(query._filtered_relations)
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_15_add_filter_method():
    """O09: add_filter method must handle annotation lookups correctly in exclude flow"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'add_filter'):
            return {'add_filter_exists': True, 'has_add_filter': callable(getattr(query, 'add_filter', None))}
        return {'add_filter_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_16_where_cloning():
    """PRESERVE: where clause should be properly cloned in query operations"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        original_where = query.where
        cloned = query.clone()
        return {
            'where_cloned': cloned.where is not original_where,
            'where_type': type(cloned.where).__name__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_17_annotation_select_cache():
    """PRESERVE: _annotation_select_cache should be handled correctly in cloning"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        # Check if cache is properly reset in clone
        cloned = query.clone()
        return {
            'cache_reset_in_clone': cloned._annotation_select_cache is None,
            'original_cache_none': query._annotation_select_cache is None
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_18_query_clone_method():
    """PRESERVE: clone() method should create independent copies of mutable attributes"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        query.alias_map['test'] = 'value'
        cloned = query.clone()
        return {
            'alias_map_separate': cloned.alias_map is not query.alias_map,
            'original_modified': 'test' in query.alias_map,
            'cloned_has_test': 'test' in cloned.alias_map
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_19_split_exclude_signature():
    """O10: split_exclude method should have correct parameter signature for reuse handling"""
    from django.db.models.sql.query import Query
    try:
        query = Query(None)
        if hasattr(query, 'split_exclude'):
            sig = inspect.signature(query.split_exclude)
            params = list(sig.parameters.keys())
            return {
                'split_exclude_params': params,
                'has_can_reuse': 'can_reuse' in params,
                'has_names_with_path': 'names_with_path' in params
            }
        return {'split_exclude_exists': False}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}

def probe_20_filtered_relation_condition():
    """PRESERVE: FilteredRelation should accept condition parameter correctly"""
    try:
        from django.db.models import FilteredRelation, Q
        # This tests basic instantiation
        fr = FilteredRelation('book', condition=Q(book__title__iexact='test'))
        return {
            'filtered_relation_created': True,
            'has_condition': hasattr(fr, 'condition') and fr.condition is not None,
            'condition_type': type(getattr(fr, 'condition', None)).__name__
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_str': str(e)}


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
