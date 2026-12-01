import django
from django.db import models
from django.db.models import Q, F, Case, When, Value
from django.db.models.query_utils import FilteredRelation
from django.test import TestCase


def probe_01_multiple_filtered_relations_same_relation():
    """O01: add_filtered_relation should store multiple FilteredRelation objects with same relation_name but different aliases"""
    # Create a mock query to test the internal behavior without requiring real models
    # We'll use the Query class directly and inspect _filtered_relations
    from django.db.models.sql.query import Query
    
    # Create a simple model-like structure for testing
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    # Add two FilteredRelation with same relation_name but different aliases
    fr1 = FilteredRelation("myrelation__nested", condition=Q(zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    
    # Check that both are stored in _filtered_relations
    return {
        "relation_zone": "relation_zone" in query._filtered_relations,
        "relation_all": "relation_all" in query._filtered_relations,
        "count": len(query._filtered_relations),
        "keys": sorted(query._filtered_relations.keys()),
    }


def probe_02_no_overwrite_different_aliases():
    """O02: add_filtered_relation should not overwrite existing FilteredRelation when called with different aliases"""
    from django.db.models.sql.query import Query
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("myrelation__nested", condition=Q(zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    
    # Verify both are present and distinct
    fr_zone = query._filtered_relations.get("relation_zone")
    fr_all = query._filtered_relations.get("relation_all")
    
    return {
        "both_present": fr_zone is not None and fr_all is not None,
        "same_relation_name": (fr_zone and fr_all and 
                              fr_zone.relation_name == fr_all.relation_name == "myrelation__nested"),
        "different_conditions": (fr_zone and fr_all and 
                               str(fr_zone.condition) != str(fr_all.condition)),
    }


def probe_03_separate_joins_generated():
    """O03: Multiple FilteredRelation with same relation_name but different aliases should generate separate SQL JOIN clauses"""
    # This tests the actual SQL generation behavior by examining the query string
    from django.db.models.sql.query import Query
    from django.db.models.expressions import F
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("myrelation__nested", condition=Q(zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    
    # Simulate the SQL generation process by checking how many joins would be created
    # We'll count the number of filtered relations that would lead to joins
    # In Django's query compilation, each FilteredRelation with unique alias creates a join
    return {
        "filtered_relations_count": len(query._filtered_relations),
        "has_relation_zone": "relation_zone" in query._filtered_relations,
        "has_relation_all": "relation_all" in query._filtered_relations,
    }


def probe_04_unique_aliases_preserved():
    """PRESERVE: Existing behavior of FilteredRelation with unique aliases must be preserved"""
    from django.db.models.sql.query import Query
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel1", condition=Q(a=1))
    fr2 = FilteredRelation("rel2", condition=Q(b=2))
    
    query.add_filtered_relation("alias1", fr1)
    query.add_filtered_relation("alias2", fr2)
    
    return {
        "alias1_exists": "alias1" in query._filtered_relations,
        "alias2_exists": "alias2" in query._filtered_relations,
        "count": len(query._filtered_relations),
    }


def probe_05_same_alias_overwrite():
    """PRESERVE: Existing behavior of FilteredRelation with the same alias should be preserved (overwriting)"""
    from django.db.models.sql.query import Query
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel1", condition=Q(a=1))
    fr2 = FilteredRelation("rel1", condition=Q(a=2))
    
    query.add_filtered_relation("same_alias", fr1)
    query.add_filtered_relation("same_alias", fr2)  # This should overwrite
    
    fr = query._filtered_relations.get("same_alias")
    
    return {
        "exists": fr is not None,
        "condition_value": getattr(fr, 'condition', None).__dict__ if fr else None,
        "condition_str": str(fr.condition) if fr else None,
    }


def probe_06_filtered_relation_interface_unchanged():
    """O06: FilteredRelation class should maintain current interface and behavior for single instances"""
    # Test basic FilteredRelation construction and attributes
    fr = FilteredRelation("test_relation", condition=Q(active=True))
    
    return {
        "relation_name": fr.relation_name,
        "condition": str(fr.condition),
        "has_condition": hasattr(fr, 'condition'),
        "has_relation_name": hasattr(fr, 'relation_name'),
    }


def probe_07_multiple_filtered_relations_with_complex_conditions():
    """O01 [A vs D]: Multiple FilteredRelation with complex conditions should be stored separately"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    # Complex conditions that should be distinguishable
    fr1 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    fr3 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__status="active"))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    query.add_filtered_relation("relation_active", fr3)
    
    return {
        "count": len(query._filtered_relations),
        "keys": sorted(query._filtered_relations.keys()),
        "conditions": [
            str(query._filtered_relations[key].condition) 
            for key in sorted(query._filtered_relations.keys())
        ],
    }


def probe_08_join_reuse_behavior():
    """O03 [D vs others]: Join reuse behavior should respect filtered_relation identity"""
    # This tests whether joins are reused appropriately based on filtered_relation
    from django.db.models.sql.query import Query
    from django.db.models.sql.datastructures import Join
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    # Create joins with different filtered_relations
    fr1 = FilteredRelation("rel", condition=Q(a=1))
    fr2 = FilteredRelation("rel", condition=Q(a=2))
    
    # Simulate join creation - we'll check if the query would create separate joins
    # Based on the patch logic, we need to see if the join equality considers filtered_relation
    join1 = Join("table", "alias1", "LHS", "RHS", "INNER", filtered_relation=fr1)
    join2 = Join("table", "alias2", "LHS", "RHS", "INNER", filtered_relation=fr2)
    
    # The key difference is in the equals() method behavior
    # We'll test the Join.equals method directly since it's what determines reuse
    return {
        "join1_equals_join2": join1.equals(join2),
        "join1_identity_length": len(join1.identity),
        "join2_identity_length": len(join2.identity),
        "join1_has_fr": join1.filtered_relation is not None,
        "join2_has_fr": join2.filtered_relation is not None,
    }


def probe_09_filtered_relation_equality_check():
    """O03 [B vs C vs D]: How Join.equals handles filtered_relation comparison"""
    from django.db.models.sql.datastructures import Join
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    fr1 = FilteredRelation("rel", condition=Q(a=1))
    fr2 = FilteredRelation("rel", condition=Q(a=2))
    
    join1 = Join("table", "alias1", "LHS", "RHS", "INNER", filtered_relation=fr1)
    join2 = Join("table", "alias2", "LHS", "RHS", "INNER", filtered_relation=fr2)
    join3 = Join("table", "alias3", "LHS", "RHS", "INNER", filtered_relation=None)
    
    return {
        "join1_equals_join2": join1.equals(join2),
        "join1_equals_join3": join1.equals(join3),
        "join2_equals_join3": join2.equals(join3),
        "join1_identity": join1.identity,
        "join2_identity": join2.identity,
        "join3_identity": join3.identity,
    }


def probe_10_add_filtered_relation_returns_none():
    """PRESERVE: add_filtered_relation should return None (consistent with other methods)"""
    from django.db.models.sql.query import Query
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr = FilteredRelation("test", condition=Q(x=1))
    
    result = query.add_filtered_relation("test_alias", fr)
    
    return result


def probe_11_filtered_relation_with_no_condition():
    """O01: FilteredRelation with None condition should be handled correctly"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel", condition=None)
    fr2 = FilteredRelation("rel", condition=Q(x=1))
    
    query.add_filtered_relation("no_condition", fr1)
    query.add_filtered_relation("with_condition", fr2)
    
    return {
        "no_condition_exists": "no_condition" in query._filtered_relations,
        "with_condition_exists": "with_condition" in query._filtered_relations,
        "no_condition_condition": query._filtered_relations["no_condition"].condition,
        "with_condition_condition": str(query._filtered_relations["with_condition"].condition),
    }


def probe_12_multiple_filtered_relations_same_alias_different_conditions():
    """O05: Same alias with different conditions should overwrite correctly"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel", condition=Q(a=1))
    fr2 = FilteredRelation("rel", condition=Q(a=2))
    
    query.add_filtered_relation("same_alias", fr1)
    query.add_filtered_relation("same_alias", fr2)
    
    fr = query._filtered_relations["same_alias"]
    
    return {
        "final_condition": str(fr.condition),
        "condition_value": fr.condition.children[0][1] if fr.condition.children else None,
    }


def probe_13_filtered_relation_relation_name_access():
    """O06: FilteredRelation relation_name attribute access should work"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    fr = FilteredRelation("my_nested_relation", condition=Q(active=True))
    
    return {
        "relation_name": fr.relation_name,
        "type": type(fr.relation_name).__name__,
        "is_string": isinstance(fr.relation_name, str),
    }


def probe_14_query_clone_preserves_filtered_relations():
    """PRESERVE: Query.clone should preserve _filtered_relations correctly"""
    from django.db.models.sql.query import Query
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel1", condition=Q(x=1))
    fr2 = FilteredRelation("rel2", condition=Q(y=2))
    
    query.add_filtered_relation("alias1", fr1)
    query.add_filtered_relation("alias2", fr2)
    
    cloned = query.clone()
    
    return {
        "original_count": len(query._filtered_relations),
        "cloned_count": len(cloned._filtered_relations),
        "original_keys": sorted(query._filtered_relations.keys()),
        "cloned_keys": sorted(cloned._filtered_relations.keys()),
        "keys_match": sorted(query._filtered_relations.keys()) == sorted(cloned._filtered_relations.keys()),
    }


def probe_15_filtered_relation_with_empty_condition():
    """O01: FilteredRelation with empty Q() condition should be stored"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("rel", condition=Q())  # Empty Q object
    fr2 = FilteredRelation("rel", condition=Q(active=True))
    
    query.add_filtered_relation("empty_cond", fr1)
    query.add_filtered_relation("active_cond", fr2)
    
    return {
        "empty_cond_exists": "empty_cond" in query._filtered_relations,
        "active_cond_exists": "active_cond" in query._filtered_relations,
        "empty_cond_str": str(query._filtered_relations["empty_cond"].condition),
        "active_cond_str": str(query._filtered_relations["active_cond"].condition),
    }


def probe_16_join_identity_includes_filtered_relation():
    """O03 [B vs C]: Join.identity should include filtered_relation when present"""
    from django.db.models.sql.datastructures import Join
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    fr = FilteredRelation("rel", condition=Q(x=1))
    join = Join("table", "alias", "lhs", "rhs", "INNER", filtered_relation=fr)
    
    # Check if filtered_relation appears in identity tuple
    identity = join.identity
    has_fr_in_identity = any(isinstance(item, FilteredRelation) for item in identity) or len(identity) > 6
    
    return {
        "identity_length": len(identity),
        "has_filtered_relation_in_identity": has_fr_in_identity,
        "identity_contains_fr": fr in identity or (len(identity) > 6 and identity[6] == fr),
        "identity": identity,
    }


def probe_17_filtered_relation_with_complex_nested_relation():
    """O01: FilteredRelation with deeply nested relation names should be stored correctly"""
    from django.db.models.sql.query import Query
    from django.db.models import Q
    from django.db.models.query_utils import FilteredRelation
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr1 = FilteredRelation("a__b__c__d", condition=Q(x=1))
    fr2 = FilteredRelation("a__b__c__d", condition=Q(y=2))
    
    query.add_filtered_relation("nested1", fr1)
    query.add_filtered_relation("nested2", fr2)
    
    return {
        "nested1_exists": "nested1" in query._filtered_relations,
        "nested2_exists": "nested2" in query._filtered_relations,
        "relation_names_match": (
            query._filtered_relations["nested1"].relation_name == 
            query._filtered_relations["nested2"].relation_name == 
            "a__b__c__d"
        ),
    }


def probe_18_filtered_relation_condition_type_preservation():
    """O06: FilteredRelation condition should preserve original Q object type"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    fr = FilteredRelation("test", condition=Q(active=True))
    
    return {
        "condition_type": type(fr.condition).__name__,
        "is_q_instance": isinstance(fr.condition, Q),
        "condition_children_count": len(fr.condition.children) if hasattr(fr.condition, 'children') else 0,
    }


def probe_19_add_filtered_relation_with_none_alias():
    """O01: add_filtered_relation should handle None alias gracefully"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    class MockModel:
        pass
    
    query = Query(MockModel)
    
    fr = FilteredRelation("rel", condition=Q(x=1))
    
    # Test behavior when alias is None (should not crash)
    try:
        query.add_filtered_relation(None, fr)
        has_none_alias = True
    except (TypeError, ValueError):
        has_none_alias = False
    
    return {
        "none_alias_handled": has_none_alias,
        "filtered_relations_count": len(query._filtered_relations),
    }


def probe_20_filtered_relation_with_custom_condition_class():
    """O06: FilteredRelation should work with custom condition classes"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    
    # Create a simple custom condition that's not a Q object
    class CustomCondition:
        def __init__(self, expr):
            self.expr = expr
        
        def __str__(self):
            return f"Custom({self.expr})"
    
    custom_cond = CustomCondition("x=1")
    fr = FilteredRelation("rel", condition=custom_cond)
    
    return {
        "condition_type": type(fr.condition).__name__,
        "condition_str": str(fr.condition),
        "has_custom_condition": hasattr(fr.condition, 'expr'),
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
