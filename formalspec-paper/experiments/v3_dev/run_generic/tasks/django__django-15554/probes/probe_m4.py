"""
PROBES for FilteredRelation multiple alias behavior change request.
Each probe observes; none asserts. Probes are run on unchanged code and all patches.
"""

def probe_01_multiple_filtered_relations_stored():
    """O01: add_filtered_relation stores multiple FilteredRelation objects with same relation_name but different aliases in _filtered_relations"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q
    from django.test import TestCase

    # Create a mock query (we don't need a real model)
    query = Query(TestCase)
    
    # Add two FilteredRelation with same relation_name but different aliases
    fr1 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone__isnull=False))
    fr2 = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr1)
    query.add_filtered_relation("relation_all", fr2)
    
    # Return the stored relations as a dict of alias -> (relation_name, condition)
    result = {}
    for alias, fr in query._filtered_relations.items():
        result[alias] = (fr.relation_name, str(fr.condition))
    
    return result


def probe_02_different_aliases_no_overwrite():
    """O02: add_filtered_relation does not overwrite existing FilteredRelation when called with different alias arguments"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add first filtered relation
    fr1 = FilteredRelation("myrelation__nested", condition=Q(zone__gt=0))
    query.add_filtered_relation("first_alias", fr1)
    
    # Add second with different alias
    fr2 = FilteredRelation("myrelation__nested", condition=Q(is_all=True))
    query.add_filtered_relation("second_alias", fr2)
    
    # Check both are present and distinct
    keys = sorted(query._filtered_relations.keys())
    values = [
        (fr.relation_name, str(fr.condition)) 
        for fr in query._filtered_relations.values()
    ]
    
    return {"keys": keys, "values": values}


def probe_03_multiple_joins_in_sql():
    """O03: Multiple FilteredRelation with same relation_name but different aliases generate separate SQL JOIN clauses"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q, F
    from django.test import TestCase

    # We'll construct a minimal query that would generate JOINs
    # Since we can't execute without models, we inspect the internal state
    query = Query(TestCase)
    
    # Add two filtered relations
    fr_zone = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__zone=F("zone")))
    fr_all = FilteredRelation("myrelation__nested", condition=Q(myrelation__nested__is_all=True))
    
    query.add_filtered_relation("relation_zone", fr_zone)
    query.add_filtered_relation("relation_all", fr_all)
    
    # Count how many filtered relations are stored - should be 2
    # Also check they have the same relation_name
    relation_names = [fr.relation_name for fr in query._filtered_relations.values()]
    
    return {
        "count": len(query._filtered_relations),
        "relation_names": relation_names,
        "aliases": list(query._filtered_relations.keys())
    }


def probe_04_unique_aliases_preserved():
    """PRESERVE: Existing behavior of FilteredRelation with unique aliases must be preserved"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add three different aliases with different relation names
    fr1 = FilteredRelation("rel1", condition=Q(a=1))
    fr2 = FilteredRelation("rel2", condition=Q(b=2))
    fr3 = FilteredRelation("rel3", condition=Q(c=3))
    
    query.add_filtered_relation("alias1", fr1)
    query.add_filtered_relation("alias2", fr2)
    query.add_filtered_relation("alias3", fr3)
    
    return {
        "count": len(query._filtered_relations),
        "aliases": sorted(query._filtered_relations.keys()),
        "relation_names": [fr.relation_name for fr in query._filtered_relations.values()]
    }


def probe_05_same_alias_overwrite():
    """PRESERVE: Existing behavior of FilteredRelation with the same alias should be preserved (overwriting)"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add first filtered relation
    fr1 = FilteredRelation("rel1", condition=Q(first=True))
    query.add_filtered_relation("same_alias", fr1)
    
    # Overwrite with second
    fr2 = FilteredRelation("rel2", condition=Q(second=True))
    query.add_filtered_relation("same_alias", fr2)
    
    # Should have only one entry, with the second relation
    return {
        "count": len(query._filtered_relations),
        "relation_name": query._filtered_relations["same_alias"].relation_name,
        "condition": str(query._filtered_relations["same_alias"].condition)
    }


def probe_06_filtered_relation_interface_unchanged():
    """PRESERVE: FilteredRelation class maintains current interface and behavior for single instances"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    # Test basic construction and attributes
    fr = FilteredRelation("test_relation", condition=Q(active=True))
    
    return {
        "relation_name": fr.relation_name,
        "condition": str(fr.condition),
        "repr": repr(fr),
        "str": str(fr)
    }


def probe_07_empty_condition_handled():
    """O01/O02: add_filtered_relation handles empty/None condition correctly with multiple aliases"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add with empty condition (Q())
    fr1 = FilteredRelation("myrelation__nested", condition=Q())
    query.add_filtered_relation("empty_cond", fr1)
    
    # Add with None condition
    fr2 = FilteredRelation("myrelation__nested", condition=None)
    query.add_filtered_relation("none_cond", fr2)
    
    return {
        "count": len(query._filtered_relations),
        "empty_cond_exists": "empty_cond" in query._filtered_relations,
        "none_cond_exists": "none_cond" in query._filtered_relations,
        "empty_cond_condition": str(query._filtered_relations["empty_cond"].condition),
        "none_cond_condition": query._filtered_relations["none_cond"].condition
    }


def probe_08_nested_relation_names():
    """O03: Multiple FilteredRelation with nested relation names (e.g., 'a__b__c') work correctly"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    fr1 = FilteredRelation("a__b__c", condition=Q(a__b__c__x=1))
    fr2 = FilteredRelation("a__b__c", condition=Q(a__b__c__y=2))
    
    query.add_filtered_relation("nested1", fr1)
    query.add_filtered_relation("nested2", fr2)
    
    return {
        "count": len(query._filtered_relations),
        "relation_names": [fr.relation_name for fr in query._filtered_relations.values()],
        "aliases": list(query._filtered_relations.keys())
    }


def probe_09_duplicate_alias_overwrite_behavior():
    """O05: Same alias overwrite behavior is consistent and predictable"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add first
    fr1 = FilteredRelation("rel", condition=Q(first=True))
    query.add_filtered_relation("duplicate", fr1)
    
    # Add second with same alias
    fr2 = FilteredRelation("rel", condition=Q(second=True))
    query.add_filtered_relation("duplicate", fr2)
    
    # Add third with same alias
    fr3 = FilteredRelation("rel", condition=Q(third=True))
    query.add_filtered_relation("duplicate", fr3)
    
    # Should only have the last one
    return {
        "count": len(query._filtered_relations),
        "final_condition": str(query._filtered_relations["duplicate"].condition),
        "final_relation_name": query._filtered_relations["duplicate"].relation_name
    }


def probe_10_mixed_relation_names():
    """O01/O02: Multiple FilteredRelation with both same and different relation_names coexist"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Same relation name, different aliases
    fr1 = FilteredRelation("shared", condition=Q(a=1))
    fr2 = FilteredRelation("shared", condition=Q(b=2))
    
    # Different relation name
    fr3 = FilteredRelation("unique", condition=Q(c=3))
    
    query.add_filtered_relation("shared1", fr1)
    query.add_filtered_relation("shared2", fr2)
    query.add_filtered_relation("unique", fr3)
    
    return {
        "count": len(query._filtered_relations),
        "shared_count": sum(1 for fr in query._filtered_relations.values() if fr.relation_name == "shared"),
        "unique_count": sum(1 for fr in query._filtered_relations.values() if fr.relation_name == "unique"),
        "aliases": sorted(query._filtered_relations.keys())
    }


def probe_11_filtered_relation_equality():
    """PRESERVE: FilteredRelation instances maintain expected equality behavior"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    fr1 = FilteredRelation("rel", condition=Q(x=1))
    fr2 = FilteredRelation("rel", condition=Q(x=1))
    fr3 = FilteredRelation("rel", condition=Q(x=2))
    
    return {
        "fr1_eq_fr2": fr1 == fr2,
        "fr1_eq_fr3": fr1 == fr3,
        "fr1_hash": hash(fr1),
        "fr2_hash": hash(fr2),
        "fr3_hash": hash(fr3)
    }


def probe_12_add_filtered_relation_return_value():
    """O01/O02: add_filtered_relation returns appropriate value (should be None or self)"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    fr = FilteredRelation("rel", condition=Q(x=1))
    
    # Capture return value
    result1 = query.add_filtered_relation("alias1", fr)
    result2 = query.add_filtered_relation("alias2", fr)
    
    return {
        "result1": result1,
        "result2": result2,
        "type1": type(result1).__name__,
        "type2": type(result2).__name__
    }


def probe_13_filtered_relation_copy_behavior():
    """PRESERVE: FilteredRelation copy behavior remains unchanged"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    fr = FilteredRelation("rel", condition=Q(x=1))
    
    # Test copy method exists and works
    copied = fr.copy()
    
    return {
        "original_type": type(fr).__name__,
        "copied_type": type(copied).__name__,
        "original_eq_copied": fr == copied,
        "original_condition": str(fr.condition),
        "copied_condition": str(copied.condition)
    }


def probe_14_query_clone_preserves_filtered_relations():
    """O01/O02: Query.clone() preserves multiple FilteredRelation entries correctly"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    fr1 = FilteredRelation("rel", condition=Q(a=1))
    fr2 = FilteredRelation("rel", condition=Q(b=2))
    
    query.add_filtered_relation("alias1", fr1)
    query.add_filtered_relation("alias2", fr2)
    
    cloned = query.clone()
    
    return {
        "original_count": len(query._filtered_relations),
        "cloned_count": len(cloned._filtered_relations),
        "original_aliases": sorted(query._filtered_relations.keys()),
        "cloned_aliases": sorted(cloned._filtered_relations.keys()),
        "cloned_equal_original": query._filtered_relations.keys() == cloned._filtered_relations.keys()
    }


def probe_15_filtered_relation_with_complex_condition():
    """O03: Complex conditions (with nested Q objects) are handled correctly with multiple aliases"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Complex condition with OR
    cond1 = Q(zone__isnull=False) | Q(zone__gt=0)
    cond2 = Q(is_all=True) & Q(active=True)
    
    fr1 = FilteredRelation("myrelation__nested", condition=cond1)
    fr2 = FilteredRelation("myrelation__nested", condition=cond2)
    
    query.add_filtered_relation("complex1", fr1)
    query.add_filtered_relation("complex2", fr2)
    
    return {
        "count": len(query._filtered_relations),
        "complex1_condition": str(query._filtered_relations["complex1"].condition),
        "complex2_condition": str(query._filtered_relations["complex2"].condition),
        "relation_names": [fr.relation_name for fr in query._filtered_relations.values()]
    }


def probe_16_filtered_relation_str_repr_consistency():
    """PRESERVE: FilteredRelation __str__ and __repr__ remain consistent and informative"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    fr = FilteredRelation("test__path", condition=Q(x=1, y__gt=2))
    
    return {
        "str": str(fr),
        "repr": repr(fr),
        "contains_relation": "test__path" in str(fr),
        "contains_condition": "x=1" in str(fr) or "y__gt=2" in str(fr)
    }


def probe_17_add_filtered_relation_idempotent():
    """O02: Calling add_filtered_relation with same alias twice produces same result as calling once"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    fr = FilteredRelation("rel", condition=Q(x=1))
    
    # Call twice
    query.add_filtered_relation("test", fr)
    query.add_filtered_relation("test", fr)
    
    # Should have exactly one entry
    return {
        "count": len(query._filtered_relations),
        "has_test": "test" in query._filtered_relations,
        "condition": str(query._filtered_relations["test"].condition) if "test" in query._filtered_relations else None
    }


def probe_18_filtered_relation_with_no_condition():
    """O01/O02: FilteredRelation with no condition (None) is stored correctly with multiple aliases"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation

    query = Query(None)
    
    fr1 = FilteredRelation("rel", condition=None)
    fr2 = FilteredRelation("rel", condition=None)
    
    query.add_filtered_relation("no_cond1", fr1)
    query.add_filtered_relation("no_cond2", fr2)
    
    return {
        "count": len(query._filtered_relations),
        "no_cond1_exists": "no_cond1" in query._filtered_relations,
        "no_cond2_exists": "no_cond2" in query._filtered_relations,
        "no_cond1_condition": query._filtered_relations["no_cond1"].condition,
        "no_cond2_condition": query._filtered_relations["no_cond2"].condition
    }


def probe_19_filtered_relation_equality_with_conditions():
    """O06: FilteredRelation equality considers both relation_name and condition"""
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    fr1 = FilteredRelation("rel", condition=Q(x=1))
    fr2 = FilteredRelation("rel", condition=Q(x=1))
    fr3 = FilteredRelation("rel", condition=Q(x=2))
    fr4 = FilteredRelation("other", condition=Q(x=1))
    
    return {
        "same_rel_same_cond": fr1 == fr2,
        "same_rel_diff_cond": fr1 == fr3,
        "diff_rel_same_cond": fr1 == fr4,
        "fr1_hash": hash(fr1),
        "fr2_hash": hash(fr2),
        "fr3_hash": hash(fr3),
        "fr4_hash": hash(fr4)
    }


def probe_20_query_filtered_relations_dict_structure():
    """O01/O02: _filtered_relations is always a dict mapping alias -> FilteredRelation"""
    from django.db.models.sql.query import Query
    from django.db.models.query_utils import FilteredRelation
    from django.db.models import Q

    query = Query(None)
    
    # Add some entries
    fr1 = FilteredRelation("rel1", condition=Q(a=1))
    fr2 = FilteredRelation("rel2", condition=Q(b=2))
    
    query.add_filtered_relation("alias1", fr1)
    query.add_filtered_relation("alias2", fr2)
    
    # Check structure
    return {
        "type": type(query._filtered_relations).__name__,
        "is_dict": isinstance(query._filtered_relations, dict),
        "keys_type": type(list(query._filtered_relations.keys())[0]).__name__ if query._filtered_relations else "empty",
        "values_type": type(list(query._filtered_relations.values())[0]).__name__ if query._filtered_relations else "empty"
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
