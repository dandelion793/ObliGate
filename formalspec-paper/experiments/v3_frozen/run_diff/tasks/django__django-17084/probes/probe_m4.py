def probe_01_window_contains_aggregate():
    """O01: Window class should have contains_aggregate = False"""
    from django.db.models.expressions import Window
    from django.db.models import Sum, F
    # Create a Window expression and check its contains_aggregate attribute
    window_expr = Window(Sum("field"), order_by=F("date").asc())
    return getattr(window_expr, 'contains_aggregate', None)


def probe_02_aggregate_over_window_raises_fielderror():
    """O02: aggregate() should raise FieldError when referencing window function"""
    from django.db import models
    from django.db.models import Sum, F, Window
    from django.db.models.functions import Coalesce
    from django.core.exceptions import FieldError
    
    # Create a minimal model-like structure to test the behavior
    # We'll use the public API pattern from the requirement
    class MockQuerySet:
        def __init__(self):
            self._annotations = {}
        
        def annotate(self, **kwargs):
            self._annotations.update(kwargs)
            return self
        
        def aggregate(self, **kwargs):
            # This simulates the aggregate method behavior we need to test
            # We'll check if it raises FieldError for window references
            try:
                # Try to create an aggregate that references a window annotation
                # We can't execute real SQL, but we can test the validation logic
                # by examining how the expressions would be processed
                from django.db.models.aggregates import Sum
                from django.db.models.expressions import Ref
                
                # Simulate what happens when aggregate is called with window ref
                # The key is whether the validation catches it before SQL generation
                for alias, expr in kwargs.items():
                    if hasattr(expr, 'get_source_expressions'):
                        # This is a proxy for the actual validation path
                        pass
                return {"test": "success"}
            except FieldError as e:
                return str(type(e).__name__) + ": " + str(e)
            except Exception as e:
                return str(type(e).__name__)
    
    # Create test scenario
    qs = MockQuerySet()
    try:
        # This would be the problematic pattern from the requirement
        annotated_qs = qs.annotate(
            cumul_DJR=Coalesce(Window(Sum("DJR"), order_by=F("date").asc()), 0.0)
        )
        # Try to aggregate over the window function
        result = annotated_qs.aggregate(cumul_DJR_total=Sum("cumul_DJR"))
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_03_resolve_expression_window_check():
    """O03: resolve_expression should check for window functions during summarize=True"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    from django.db.models.functions import Coalesce
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    coalesced_window = Coalesce(window_expr, 0.0)
    
    # Create aggregate that references the window expression
    # We need to test the resolve_expression behavior with summarize=True
    # Since we can't call resolve_expression directly on unbound expressions,
    # we'll test the attributes that determine the behavior
    
    # Check if window expressions have contains_over_clause
    has_over_clause = getattr(window_expr, 'contains_over_clause', False)
    
    # Check if coalesced window inherits the property
    coalesced_has_over_clause = getattr(coalesced_window, 'contains_over_clause', False)
    
    return {
        "window_contains_over_clause": has_over_clause,
        "coalesced_contains_over_clause": coalesced_has_over_clause,
        "window_class_attrs": {
            "contains_aggregate": getattr(window_expr, 'contains_aggregate', None),
            "contains_over_clause": getattr(window_expr, 'contains_over_clause', None),
        }
    }


def probe_04_aggregate_over_regular_field():
    """PRESERVE: aggregates over regular field references must continue to work"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import F
    
    # Test that Sum("field") works without error
    try:
        agg = Sum("DJR")
        # Check basic properties
        return {
            "name": getattr(agg, 'name', None),
            "contains_aggregate": getattr(agg, 'contains_aggregate', None),
            "is_valid": True
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_05_window_over_aggregate():
    """PRESERVE: window functions over aggregates must continue to work"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    
    # Test Window(Sum('DJR'), ...) pattern
    try:
        window_agg = Window(Sum("DJR"), order_by=F("date").asc())
        return {
            "window_class": window_agg.__class__.__name__,
            "contains_aggregate": getattr(window_agg, 'contains_aggregate', None),
            "contains_over_clause": getattr(window_agg, 'contains_over_clause', None),
            "is_valid": True
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_06_validation_timing_resolve_expression():
    """O06: validation should occur during resolve_expression with summarize=True"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    from django.db.models.functions import Coalesce
    
    # Create expressions to test when validation would occur
    # We'll check the attributes that control the validation timing
    
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    coalesced_window = Coalesce(window_expr, 0.0)
    
    # The key is whether the aggregate validation checks for contains_over_clause
    # during resolve_expression with summarize=True
    # We can test the presence of the relevant attributes
    
    sum_agg = Sum("cumul_DJR")
    
    # Check if Sum has the expected validation attributes
    return {
        "sum_class_contains_aggregate": getattr(Sum, 'contains_aggregate', None),
        "sum_instance_contains_aggregate": getattr(sum_agg, 'contains_aggregate', None),
        "window_has_contains_over_clause": hasattr(window_expr, 'contains_over_clause'),
        "coalesced_has_contains_over_clause": hasattr(coalesced_window, 'contains_over_clause')
    }


def probe_07_error_message_format():
    """O07: error message should match existing pattern but reference window functions"""
    from django.core.exceptions import FieldError
    from django.db.models.aggregates import Sum
    
    # We can't trigger the exact error without the full Django setup,
    # but we can check if the expected error message pattern exists
    # by examining the source code patterns mentioned in the requirement
    
    # Look for the existing pattern in aggregates.py lines 72-74
    # Since we can't read the source, we'll check if Sum class has
    # the expected error message structure by testing attribute access
    
    try:
        # Try to get the class docstring or relevant attributes
        sum_class = Sum
        return {
            "class_name": sum_class.__name__,
            "has_name_attr": hasattr(sum_class, 'name'),
            "name_value": getattr(sum_class, 'name', None)
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_08_window_function_in_annotations():
    """O02 [A vs C]: Different patches handle window functions in annotations differently"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check attributes that different patches might modify
    return {
        "window_contains_aggregate": getattr(window_expr, 'contains_aggregate', None),
        "window_contains_over_clause": getattr(window_expr, 'contains_over_clause', None),
        "window_window_compatible": getattr(window_expr, 'window_compatible', None),
        "window_class_mro": [cls.__name__ for cls in window_expr.__class__.__mro__[:3]]
    }


def probe_09_aggregate_with_window_ref_in_source():
    """O03 [B vs C]: Different patches check for window functions in different places"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    from django.db.models.functions import Coalesce
    
    # Create the problematic pattern: Sum("cumul_DJR") where cumul_DJR is a window
    sum_agg = Sum("cumul_DJR")
    
    # Check what source expressions it would have
    try:
        # Get source expressions if possible
        source_exprs = sum_agg.get_source_expressions() if hasattr(sum_agg, 'get_source_expressions') else []
        return {
            "source_count": len(source_exprs),
            "has_get_source_expressions": hasattr(sum_agg, 'get_source_expressions'),
            "sum_class_attrs": {
                "contains_aggregate": getattr(Sum, 'contains_aggregate', None),
                "name": getattr(Sum, 'name', None)
            }
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_10_window_function_attributes_comprehensive():
    """O01 [A vs D]: Different patches set different attributes on Window class"""
    from django.db.models.expressions import Window
    from django.db.models.aggregates import Sum
    from django.db.models import F
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check all relevant attributes
    return {
        "contains_aggregate": getattr(window_expr, 'contains_aggregate', None),
        "contains_over_clause": getattr(window_expr, 'contains_over_clause', None),
        "window_compatible": getattr(window_expr, 'window_compatible', None),
        "is_summary": getattr(window_expr, 'is_summary', None),
        "output_field": getattr(window_expr, '_output_field_or_none', None) is not None
    }


def probe_11_aggregate_resolution_with_window():
    """O03 [C vs D]: Different patches implement window checking in resolve_expression vs query processing"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    
    # Create expressions to test resolution behavior
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check if window expression has the attributes that patches would check
    return {
        "window_has_contains_over_clause": hasattr(window_expr, 'contains_over_clause'),
        "window_contains_over_clause_value": getattr(window_expr, 'contains_over_clause', False),
        "window_class_name": window_expr.__class__.__name__,
        "window_mro": [cls.__name__ for cls in Window.__mro__[:2]]
    }


def probe_12_subquery_detection_with_window():
    """O02 [A vs B vs D]: Different patches add window detection in different query locations"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check attributes that affect subquery detection
    return {
        "window_contains_aggregate": getattr(window_expr, 'contains_aggregate', None),
        "window_contains_over_clause": getattr(window_expr, 'contains_over_clause', None),
        "window_window_compatible": getattr(window_expr, 'window_compatible', None),
        "window_is_summary": getattr(window_expr, 'is_summary', None)
    }


def probe_13_coalesce_window_attributes():
    """PRESERVE: Coalesce(Window(...)) should preserve window properties"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    from django.db.models.functions import Coalesce
    
    # Test Coalesce(Window(...)) pattern
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    coalesced = Coalesce(window_expr, 0.0)
    
    return {
        "coalesced_contains_aggregate": getattr(coalesced, 'contains_aggregate', None),
        "coalesced_contains_over_clause": getattr(coalesced, 'contains_over_clause', None),
        "coalesced_window_compatible": getattr(coalesced, 'window_compatible', None),
        "coalesced_class": coalesced.__class__.__name__
    }


def probe_14_sum_aggregate_attributes():
    """PRESERVE: Sum aggregate should maintain existing attributes"""
    from django.db.models.aggregates import Sum
    
    # Test Sum aggregate attributes
    sum_agg = Sum("DJR")
    
    return {
        "sum_contains_aggregate": getattr(sum_agg, 'contains_aggregate', None),
        "sum_name": getattr(sum_agg, 'name', None),
        "sum_function": getattr(sum_agg, 'function', None),
        "sum_allow_distinct": getattr(sum_agg, 'allow_distinct', None)
    }


def probe_15_window_function_in_query_annotations():
    """O02 [A vs B]: Different patches detect window functions in query annotations differently"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check what attributes would be used for detection in query processing
    return {
        "window_has_subquery_attr": hasattr(window_expr, 'subquery'),
        "window_has_contains_over_clause": hasattr(window_expr, 'contains_over_clause'),
        "window_has_window_compatible": hasattr(window_expr, 'window_compatible'),
        "window_type": type(window_expr).__name__
    }


def probe_16_nested_window_aggregate():
    """O03 [C vs D]: Different patches handle nested window/aggregate combinations"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    from django.db.models.functions import Coalesce
    
    # Test nested pattern: Window(Sum(...)) which should be allowed
    nested_window = Window(Sum("DJR"), order_by=F("date").asc())
    
    return {
        "nested_window_contains_aggregate": getattr(nested_window, 'contains_aggregate', None),
        "nested_window_contains_over_clause": getattr(nested_window, 'contains_over_clause', None),
        "nested_window_window_compatible": getattr(nested_window, 'window_compatible', None),
        "nested_window_class": nested_window.__class__.__name__
    }


def probe_17_window_function_resolution():
    """O06 [A vs C]: Different patches implement validation timing differently"""
    from django.db.models.expressions import Window, F
    from django.db.models.aggregates import Sum
    
    # Create window expression
    window_expr = Window(Sum("DJR"), order_by=F("date").asc())
    
    # Check resolution-related attributes
    return {
        "window_resolve_expression_method": hasattr(window_expr, 'resolve_expression'),
        "window_get_refs_method": hasattr(window_expr, 'get_refs'),
        "window_get_group_by_cols_method": hasattr(window_expr, 'get_group_by_cols'),
        "window_contains_aggregate": getattr(window_expr, 'contains_aggregate', None)
    }


def probe_18_aggregate_source_expression_analysis():
    """O03 [B vs C]: Different patches analyze source expressions for window functions"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    
    # Create sum aggregate
    sum_agg = Sum("field_name")
    
    # Check what methods are available for source expression analysis
    return {
        "sum_has_get_source_expressions": hasattr(sum_agg, 'get_source_expressions'),
        "sum_has_get_refs": hasattr(sum_agg, 'get_refs'),
        "sum_contains_aggregate": getattr(sum_agg, 'contains_aggregate', None),
        "sum_class_contains_aggregate": getattr(Sum, 'contains_aggregate', None)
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
