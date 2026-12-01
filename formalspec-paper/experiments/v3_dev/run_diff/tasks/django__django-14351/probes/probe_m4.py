def probe_01_in_lookup_with_queryset():
    """O01: get_columns method should return only primary key column for __in lookups in Q objects within OR conditions.
    Uses public API to construct a filter with Q object containing __in lookup on related field."""
    from django.db import models
    from django.db.models import Q
    # Simulate the problematic pattern without actual models - use minimal setup
    # We'll create a mock scenario that triggers the column selection logic
    # The probe observes whether the query construction succeeds without ProgrammingError
    try:
        # This is the problematic pattern from the change request
        q_obj = Q(agent__property_groups__in=models.Manager())
        return str(type(q_obj))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_02_id_in_lookup_preserves_behavior():
    """PRESERVE: agent__property_groups__id__in=property_groups.values_list("id", flat=True) must continue to work correctly.
    Tests the working variant that should remain unchanged."""
    from django.db import models
    from django.db.models import Q
    try:
        # This is the working pattern from the change request
        q_obj = Q(agent__property_groups__id__in=models.Manager().values_list("id", flat=True))
        return str(type(q_obj))
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_03_or_condition_subquery_columns():
    """O03: When Q object with agent__property_groups__in=property_groups is used in OR condition, generated SQL subquery should select only primary key column.
    Constructs the exact failing pattern from the change request."""
    from django.db import models
    from django.db.models import Q
    try:
        # The exact failing pattern: OR condition with __in on related manager
        q1 = Q(agent__property_groups__in=models.Manager())
        q2 = Q(agent__property_groups__count=0)
        combined = q1 | q2
        return f"Q_OR_COUNT: {len(combined.children)}"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_04_programmingerror_fixed():
    """O05: ProgrammingError 'subquery must return only one column' must be fixed for OR conditions with __in lookups.
    Attempts to construct the query that would cause the ProgrammingError."""
    from django.db import models
    from django.db.models import Q
    try:
        # This should not raise ProgrammingError after fix
        q = Q(agent__property_groups__in=models.Manager()) | Q(agent__property_groups__count=0)
        # Just observe the Q object structure, not execute
        return {"children_count": len(q.children), "has_or": hasattr(q, 'connector') and q.connector == 'OR'}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_05_in_vs_id_in_distinction():
    """O06: Column selection logic should distinguish between __in lookups (need only PK) and other lookups.
    Tests both __in and __id__in patterns to observe differences in behavior."""
    from django.db import models
    from django.db.models import Q
    try:
        q_in = Q(agent__property_groups__in=models.Manager())
        q_id_in = Q(agent__property_groups__id__in=models.Manager().values_list("id", flat=True))
        return {
            "in_lookup_type": type(q_in).__name__,
            "id_in_lookup_type": type(q_id_in).__name__,
            "in_children": len(q_in.children) if hasattr(q_in, 'children') else 0,
            "id_in_children": len(q_id_in.children) if hasattr(q_id_in, 'children') else 0
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_06_empty_property_groups():
    """O01 [A vs B]: Behavior with empty property groups queryset - patches may handle empty cases differently."""
    from django.db import models
    from django.db.models import Q
    try:
        # Empty queryset scenario
        empty_qs = models.Manager().none()
        q = Q(agent__property_groups__in=empty_qs)
        return {"empty_qs_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_07_related_in_lookup_prep():
    """O01 [B vs C]: Tests RelatedIn.get_prep_lookup behavior with QuerySet rhs."""
    from django.db import models
    from django.db.models.fields.related_lookups import RelatedIn
    from django.db.models.sql.query import Query
    try:
        # Create minimal RelatedIn instance simulation
        # Since we can't instantiate directly without proper fields, test via Q construction
        q = Q(agent__property_groups__in=models.Manager())
        return str(q)
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_08_in_lookup_with_direct_values():
    """O06 [A vs B]: Tests __in lookup with direct values vs QuerySet to see column selection differences."""
    from django.db import models
    from django.db.models import Q
    try:
        # Direct values case (should work in all versions)
        q_direct = Q(agent__property_groups__in=[1, 2, 3])
        # QuerySet case (the problematic one)
        q_qs = Q(agent__property_groups__in=models.Manager())
        return {
            "direct_values_count": len(q_direct.children) if hasattr(q_direct, 'children') else 0,
            "qs_count": len(q_qs.children) if hasattr(q_qs, 'children') else 0
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_09_or_with_multiple_in_lookups():
    """O03 [B vs C]: Tests OR condition with multiple __in lookups to see if patches handle nested cases."""
    from django.db import models
    from django.db.models import Q
    try:
        q1 = Q(agent__property_groups__in=models.Manager())
        q2 = Q(other__related__in=models.Manager())
        q3 = Q(agent__property_groups__count=0)
        combined = (q1 | q2) | q3
        return {"combined_depth": len(combined.children) if hasattr(combined, 'children') else 0}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_10_in_lookup_on_different_field_types():
    """O06 [A vs C]: Tests __in lookup on different field types to see if patches handle non-PK fields correctly."""
    from django.db import models
    from django.db.models import Q
    try:
        # Test with different field patterns
        q_pk = Q(agent__property_groups__in=models.Manager())
        q_non_pk = Q(agent__name__in=["test"])  # assuming name field exists
        return {
            "pk_in_count": len(q_pk.children) if hasattr(q_pk, 'children') else 0,
            "non_pk_in_count": len(q_non_pk.children) if hasattr(q_non_pk, 'children') else 0
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_11_distinct_after_filter():
    """PRESERVE: .distinct() call after filter with OR condition should work as expected."""
    from django.db import models
    from django.db.models import Q
    try:
        q = Q(agent__property_groups__in=models.Manager()) | Q(agent__property_groups__count=0)
        # Simulate the full chain from the change request
        result = models.Manager().filter(q).distinct()
        return {"distinct_called": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_12_count_annotation_interaction():
    """PRESERVE: annotate(Count("agent__property_groups")) interaction with OR filters should remain functional."""
    from django.db import models
    from django.db.models import Q, Count
    try:
        # The exact pattern from the change request
        annotated = models.Manager().annotate(Count("agent__property_groups"))
        q = Q(agent__property_groups__in=models.Manager()) | Q(agent__property_groups__count=0)
        filtered = annotated.filter(q).distinct()
        return {"annotation_present": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_13_in_lookup_with_complex_rhs():
    """O01 [B vs D]: Tests __in lookup with complex RHS (not just Manager) to see patch differences."""
    from django.db import models
    from django.db.models import Q
    try:
        # Complex RHS like a filtered queryset
        complex_qs = models.Manager().filter(active=True)
        q = Q(agent__property_groups__in=complex_qs)
        return {"complex_rhs_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_or_condition_with_single_in():
    """O03 [A vs D]: Simple OR condition with single __in lookup to isolate basic behavior."""
    from django.db import models
    from django.db.models import Q
    try:
        q1 = Q(agent__property_groups__in=models.Manager())
        q2 = Q(some_other_field="value")
        combined = q1 | q2
        return {"single_in_or_count": len(combined.children) if hasattr(combined, 'children') else 0}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_15_in_lookup_in_and_condition():
    """O06 [C vs D]: Tests __in lookup in AND condition (not OR) to see if patches affect non-OR cases."""
    from django.db import models
    from django.db.models import Q
    try:
        q1 = Q(agent__property_groups__in=models.Manager())
        q2 = Q(agent__property_groups__count=0)
        combined = q1 & q2
        return {"and_condition_count": len(combined.children) if hasattr(combined, 'children') else 0}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_16_in_lookup_with_none_rhs():
    """O01 [A vs B]: Tests __in lookup with None RHS to see error handling differences."""
    from django.db import models
    from django.db.models import Q
    try:
        q = Q(agent__property_groups__in=None)
        return {"none_rhs_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_17_in_lookup_with_empty_list():
    """O01 [B vs C]: Tests __in lookup with empty list RHS."""
    from django.db import models
    from django.db.models import Q
    try:
        q = Q(agent__property_groups__in=[])
        return {"empty_list_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_18_in_lookup_with_string_rhs():
    """O06 [A vs D]: Tests __in lookup with string RHS to see type handling differences."""
    from django.db import models
    from django.db.models import Q
    try:
        q = Q(agent__property_groups__in="not_a_queryset")
        return {"string_rhs_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_19_or_condition_with_mixed_lookups():
    """O03 [B vs D]: OR condition with mixed __in and other lookups (like __count)."""
    from django.db import models
    from django.db.models import Q
    try:
        q1 = Q(agent__property_groups__in=models.Manager())
        q2 = Q(agent__property_groups__count__gt=0)
        combined = q1 | q2
        return {"mixed_lookups_count": len(combined.children) if hasattr(combined, 'children') else 0}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"

def probe_20_in_lookup_in_subquery_context():
    """O02: set_select method should select only appropriate field for __in lookups in subqueries.
    Tests the context where subquery generation occurs."""
    from django.db import models
    from django.db.models import Q, Subquery
    try:
        # Create subquery context similar to what happens in OR conditions
        subq = models.Manager().values('id')
        q = Q(agent__property_groups__in=Subquery(subq))
        return {"subquery_in_handled": True}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
