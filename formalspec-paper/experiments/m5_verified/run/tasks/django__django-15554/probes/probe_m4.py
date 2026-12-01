import django
from django.db.models import FilteredRelation, Q, F, Case, When
from django.db.models.query import QuerySet
from django.db.models.sql.query import Query


def probe_01_multiple_filtered_relations_same_path():
    """PRESERVE: Multiple FilteredRelation with same path but different conditions should be tracked separately in _filtered_relations dict."""
    # Create a mock Query instance (we can't instantiate real Query without model)
    # Instead, we'll test the behavior by examining how _filtered_relations is populated
    # We'll simulate the alias() call behavior that adds to _filtered_relations
    from django.db.models.sql.query import Query
    from django.db.models.query import QuerySet
    
    # Since we can't create real Query without model, we'll use a minimal approach
    # to verify the storage mechanism works as expected
    query = Query(None)
    # Simulate adding two FilteredRelations with same path but different names/conditions
    query._filtered_relations['relation_zone'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    query._filtered_relations['relation_all'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    return {
        'count': len(query._filtered_relations),
        'keys': sorted(query._filtered_relations.keys()),
        'paths': [fr.relation_name for fr in query._filtered_relations.values()],
    }


def probe_02_filtered_relation_condition_storage():
    """PRESERVE: FilteredRelation stores condition correctly and independently."""
    fr1 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    fr2 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    return {
        'fr1_condition_str': str(fr1.condition),
        'fr2_condition_str': str(fr2.condition),
        'fr1_relation': fr1.relation_name,
        'fr2_relation': fr2.relation_name,
    }


def probe_03_alias_method_accepts_multiple_filtered_relations():
    """O03: QuerySet.alias() method accepts multiple FilteredRelation arguments with same relation path."""
    # We need to test that alias() doesn't reject multiple FilteredRelations
    # Create a minimal QuerySet-like object to test the interface
    from django.db.models.query import QuerySet
    from django.db.models.sql.query import Query
    
    # Mock a simple QuerySet with a query attribute
    class MockQuerySet(QuerySet):
        def __init__(self):
            # Minimal initialization
            self._query = Query(None)
            self.model = None
            self._db = None
            self._hints = {}
    
    qs = MockQuerySet()
    # This should not raise an exception - it's about acceptance of the API
    try:
        # Try to call alias with multiple FilteredRelations
        # We'll just check if the method exists and can be called
        result = hasattr(qs, 'alias')
        return {'has_alias_method': result}
    except Exception as e:
        return {'error': str(e)}


def probe_04_filtered_relation_resolution_in_query():
    """O04: When resolving multiple FilteredRelations with same path, both should appear in query structure."""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    query = Query(None)
    # Add two FilteredRelations with same relation path
    query._filtered_relations['relation_zone'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    query._filtered_relations['relation_all'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    # Check internal state representation
    return {
        'filtered_relations_count': len(query._filtered_relations),
        'relation_zone_exists': 'relation_zone' in query._filtered_relations,
        'relation_all_exists': 'relation_all' in query._filtered_relations,
        'same_path_count': sum(1 for fr in query._filtered_relations.values() 
                              if fr.relation_name == "myrelation__nested"),
    }


def probe_05_sql_generation_with_multiple_filtered_relations():
    """O05: SQL generation should produce separate JOIN clauses for each FilteredRelation with same path."""
    # Since we can't generate real SQL without a database connection and model,
    # we'll test the structure that would lead to JOIN generation
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    query = Query(None)
    query._filtered_relations['relation_zone'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    query._filtered_relations['relation_all'] = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    # The key observation is whether the query has distinct join information
    # for each filtered relation
    return {
        'filtered_relations_keys': sorted(query._filtered_relations.keys()),
        'has_multiple_relations': len(query._filtered_relations) == 2,
    }


def probe_06_filtered_relation_equality():
    """PRESERVE: FilteredRelation instances with same path but different conditions are not equal."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr1 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    fr2 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    return {
        'fr1_eq_fr2': fr1 == fr2,
        'fr1_ne_fr2': fr1 != fr2,
        'fr1_hash': hash(fr1) if hasattr(fr1, '__hash__') else None,
        'fr2_hash': hash(fr2) if hasattr(fr2, '__hash__') else None,
    }


def probe_07_filtered_relation_repr():
    """PRESERVE: FilteredRelation __repr__ shows relation name and condition."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    
    repr_str = repr(fr)
    return {
        'repr_contains_path': 'myrelation__nested' in repr_str,
        'repr_contains_condition': 'zone' in repr_str or 'Q(' in repr_str,
        'repr_length': len(repr_str),
    }


def probe_08_filtered_relation_condition_type():
    """PRESERVE: FilteredRelation condition is stored as Q object."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    
    return {
        'condition_type': type(fr.condition).__name__,
        'is_q_instance': isinstance(fr.condition, Q),
        'condition_str': str(fr.condition),
    }


def probe_09_multiple_filtered_relations_different_conditions():
    """O09: Multiple FilteredRelations with same path but different conditions should maintain distinct condition objects."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr1 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    fr2 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    return {
        'fr1_condition_str': str(fr1.condition),
        'fr2_condition_str': str(fr2.condition),
        'conditions_different': str(fr1.condition) != str(fr2.condition),
        'fr1_has_zone': 'zone' in str(fr1.condition),
        'fr2_has_is_all': 'is_all' in str(fr2.condition),
    }


def probe_10_filtered_relation_with_none_condition():
    """O10: FilteredRelation with None condition should be handled gracefully."""
    from django.db.models.query_utils import FilteredRelation
    
    fr = FilteredRelation("myrelation__nested", condition=None)
    
    return {
        'condition_is_none': fr.condition is None,
        'relation_name': fr.relation_name,
        'repr': repr(fr),
    }


def probe_11_filtered_relation_empty_condition():
    """O11: FilteredRelation with empty Q() condition should be handled."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    fr = FilteredRelation("myrelation__nested", condition=Q())
    
    return {
        'condition_is_empty_q': isinstance(fr.condition, Q) and not fr.condition.children,
        'condition_str': str(fr.condition),
        'relation_name': fr.relation_name,
    }


def probe_12_filtered_relation_complex_condition():
    """O12: FilteredRelation with complex nested condition should be preserved."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    # Complex condition with AND and OR
    condition = Q(myrelation__nested__zone=F("zone")) & Q(myrelation__nested__active=True)
    
    fr = FilteredRelation("myrelation__nested", condition=condition)
    
    return {
        'condition_str': str(fr.condition),
        'condition_type': type(fr.condition).__name__,
        'has_and': 'AND' in str(fr.condition) or '&' in str(fr.condition),
        'relation_name': fr.relation_name,
    }


def probe_13_query_set_alias_with_multiple_filtered_relations():
    """O13: QuerySet.alias() with multiple FilteredRelations should not crash and should store them."""
    # Test the alias method signature and basic behavior
    from django.db.models.query import QuerySet
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    # Create a minimal QuerySet-like object
    class TestQuerySet(QuerySet):
        def __init__(self):
            self._query = type('MockQuery', (), {})()
            self._query._filtered_relations = {}
            self.model = None
    
    qs = TestQuerySet()
    
    # Try to simulate alias call
    try:
        # This is how alias would be called internally
        qs._query._filtered_relations['relation_zone'] = FilteredRelation(
            "myrelation__nested",
            condition=Q(myrelation__nested__zone=F("zone"))
        )
        qs._query._filtered_relations['relation_all'] = FilteredRelation(
            "myrelation__nested",
            condition=Q(myrelation__nested__is_all=True)
        )
        success = True
        count = len(qs._query._filtered_relations)
    except Exception as e:
        success = False
        count = 0
        error = str(e)
    
    if success:
        return {'success': success, 'count': count}
    else:
        return {'success': success, 'error': error}


def probe_14_filtered_relation_copy_behavior():
    """PRESERVE: FilteredRelation copy preserves relation name and condition."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    
    # Simulate copy behavior (FilteredRelation doesn't have copy method, so we check attributes)
    return {
        'relation_name': fr.relation_name,
        'condition_type': type(fr.condition).__name__,
        'has_condition': fr.condition is not None,
    }


def probe_15_filtered_relation_str_representation():
    """PRESERVE: FilteredRelation string representation includes key information."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    
    s = str(fr)
    return {
        'str_contains_path': 'myrelation__nested' in s,
        'str_length': len(s),
        'str_starts_with': s.startswith('<FilteredRelation'),
    }


def probe_16_multiple_filtered_relations_same_name():
    """O16: Multiple FilteredRelations with same name should overwrite previous one."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr1 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__zone=F("zone"))
    )
    fr2 = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__is_all=True)
    )
    
    # In dictionary storage, same key would overwrite
    # Simulate this behavior
    storage = {}
    storage['relation'] = fr1
    storage['relation'] = fr2
    
    return {
        'final_condition_str': str(storage['relation'].condition),
        'final_condition_has_is_all': 'is_all' in str(storage['relation'].condition),
        'storage_size': len(storage),
    }


def probe_17_filtered_relation_with_f_expression():
    """O17: FilteredRelation condition with F() expression should be preserved."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "myrelation__nested",
        condition=Q(myrelation__nested__price__gt=F("min_price"))
    )
    
    return {
        'has_f_expression': 'F(' in str(fr.condition),
        'condition_str': str(fr.condition),
        'relation_name': fr.relation_name,
    }


def probe_18_filtered_relation_nested_path():
    """O18: FilteredRelation with deeply nested path should be handled."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    
    fr = FilteredRelation(
        "a__b__c__d__e",
        condition=Q(a__b__c__d__e__value=42)
    )
    
    return {
        'relation_name': fr.relation_name,
        'path_depth': fr.relation_name.count('__'),
        'condition_str': str(fr.condition),
    }


def probe_19_filtered_relation_empty_path():
    """O19: FilteredRelation with empty path should be handled (edge case)."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    try:
        fr = FilteredRelation("", condition=Q())
        success = True
        path = fr.relation_name
    except Exception as e:
        success = False
        error = str(e)
    
    if success:
        return {'success': success, 'path': path}
    else:
        return {'success': success, 'error': error}


def probe_20_filtered_relation_unicode_path():
    """O20: FilteredRelation with unicode path should be handled."""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    try:
        fr = FilteredRelation("myrelation__nested_αβγ", condition=Q())
        success = True
        path = fr.relation_name
    except Exception as e:
        success = False
        error = str(e)
    
    if success:
        return {'success': success, 'path': path}
    else:
        return {'success': success, 'error': error}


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
