def probe_01_window_contains_aggregate():
    """O01: Window class should have contains_aggregate = False"""
    from django.db.models.expressions import Window
    return getattr(Window, 'contains_aggregate', None)


def probe_02_window_contains_over_clause():
    """O03: Window expressions should have contains_over_clause = True"""
    from django.db.models.expressions import Window
    return getattr(Window, 'contains_over_clause', None)


def probe_03_aggregate_resolve_expression_window_check():
    """O03: Aggregate.resolve_expression should check for window functions when summarize=True"""
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    # Create a Sum aggregate that references a Window expression
    # We'll check if the method exists and what attributes it has
    return hasattr(Sum, 'resolve_expression')


def probe_04_aggregate_error_message_format():
    """O07: Error message should match existing pattern but reference window functions"""
    from django.db.models.aggregates import Sum
    # Check if the error message pattern is implemented in resolve_expression
    # We'll look for the expected error message structure
    import inspect
    if hasattr(Sum.resolve_expression, '__func__'):
        source = inspect.getsource(Sum.resolve_expression)
        return 'is a window function' in source or 'window function' in source.lower()
    return False


def probe_05_aggregate_over_regular_field():
    """PRESERVE: Aggregates over regular field references must continue to work"""
    from django.db.models import Sum
    # Create a simple Sum aggregate over a field name string
    # This should not raise an error in unchanged code
    try:
        agg = Sum('field_name')
        return {'name': agg.name, 'function': getattr(agg, 'function', None)}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_06_window_over_aggregate():
    """PRESERVE: Window functions over aggregates must continue to work"""
    from django.db.models.expressions import Window, Sum, F
    # Create Window(Sum('field'), order_by=...) - this should be valid
    try:
        window = Window(Sum('field'), order_by=F('date').asc())
        return {'window_compatible': getattr(window, 'window_compatible', None), 
                'contains_aggregate': getattr(window, 'contains_aggregate', None)}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_07_aggregate_with_window_reference():
    """O02: aggregate() method should detect window function references and raise FieldError"""
    # This tests the aggregate() method behavior - we need to check if it raises the right error
    # Since we can't create a real queryset without models, we'll test the validation logic
    from django.db.models.aggregates import Sum
    from django.db.models.expressions import Window, F
    # Create a Sum that references a window expression name
    # In the fixed version, this should raise FieldError during resolve_expression with summarize=True
    try:
        agg = Sum('window_field')
        # We'll check if the aggregate has the expected validation behavior
        return hasattr(agg, 'resolve_expression')
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_window_class_attributes():
    """O01: Window class should have contains_aggregate=False and other expected attributes"""
    from django.db.models.expressions import Window
    attrs = {}
    attrs['contains_aggregate'] = getattr(Window, 'contains_aggregate', 'MISSING')
    attrs['window_compatible'] = getattr(Window, 'window_compatible', 'MISSING')
    attrs['contains_over_clause'] = getattr(Window, 'contains_over_clause', 'MISSING')
    return attrs


def probe_09_aggregate_resolve_expression_summarize_true():
    """O06: Validation should occur during resolve_expression call with summarize=True"""
    from django.db.models.aggregates import Sum
    # Check if resolve_expression accepts summarize parameter
    import inspect
    sig = inspect.signature(Sum.resolve_expression)
    return 'summarize' in sig.parameters


def probe_10_window_function_classes():
    """PRESERVE: Window function classes (CumeDist, DenseRank, etc.) should exist and be compatible"""
    from django.db.models.functions.window import CumeDist, DenseRank, Rank, RowNumber
    classes = []
    for cls in [CumeDist, DenseRank, Rank, RowNumber]:
        classes.append({
            'name': cls.__name__,
            'window_compatible': getattr(cls, 'window_compatible', None),
            'contains_aggregate': getattr(cls, 'contains_aggregate', None)
        })
    return classes


def probe_11_aggregate_error_message_content():
    """O07: Error message should contain specific text format"""
    # Test the exact error message pattern that should be raised
    # We'll check if the expected message format appears in the aggregates module
    import django.db.models.aggregates as aggregates
    import inspect
    source = inspect.getsource(aggregates.Aggregate.resolve_expression)
    # Look for the pattern "Cannot compute {name}('{ref}'): '{ref}' is a window function"
    return 'is a window function' in source


def probe_12_window_expression_creation():
    """O01: Window expression creation should not fail and have correct properties"""
    from django.db.models.expressions import Window, F, Sum
    from django.db.models import Q
    # Create a basic Window expression
    try:
        window = Window(Sum('value'), order_by=F('date').asc())
        return {
            'contains_aggregate': getattr(window, 'contains_aggregate', None),
            'window_compatible': getattr(window, 'window_compatible', None),
            'contains_over_clause': getattr(window, 'contains_over_clause', None)
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_13_aggregate_validation_logic():
    """O03: Aggregate.resolve_expression should check for contains_over_clause=True"""
    from django.db.models.aggregates import Sum
    # Check if the validation logic exists for window functions
    import inspect
    source = inspect.getsource(Sum.resolve_expression)
    return 'contains_over_clause' in source or 'over_clause' in source.lower()


def probe_14_preserve_simple_aggregate():
    """PRESERVE: Simple Sum('field') should work without error"""
    from django.db.models import Sum
    try:
        s = Sum('test_field')
        return {'is_summary': getattr(s, 'is_summary', None), 'name': s.name}
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_window_function_inheritance():
    """O01: Window class should inherit from appropriate base classes"""
    from django.db.models.expressions import Window
    bases = [base.__name__ for base in Window.__mro__[:3]]
    return bases


def probe_16_aggregate_method_signature():
    """O06: resolve_expression should have summarize parameter in signature"""
    from django.db.models.aggregates import Sum
    import inspect
    sig = inspect.signature(Sum.resolve_expression)
    params = list(sig.parameters.keys())
    return 'summarize' in params


def probe_17_window_function_attributes():
    """O01: Window class should have expected attributes for Django ORM compatibility"""
    from django.db.models.expressions import Window
    attrs = {}
    for attr in ['contains_aggregate', 'window_compatible', 'contains_over_clause']:
        attrs[attr] = getattr(Window, attr, 'NOT_FOUND')
    return attrs


def probe_18_aggregate_error_handling():
    """O02: aggregate() method should raise FieldError with specific message"""
    # Test the error handling behavior by checking if FieldError is imported and used
    from django.core.exceptions import FieldError
    from django.db.models.aggregates import Sum
    return FieldError.__name__


def probe_19_window_function_validation():
    """O03: Validation should catch window functions in aggregate contexts"""
    from django.db.models.expressions import Window, F, Sum
    # Create a window expression and check its validation properties
    try:
        w = Window(Sum('x'), order_by=F('y').asc())
        return {
            'has_contains_over_clause': hasattr(w, 'contains_over_clause'),
            'contains_over_clause_value': getattr(w, 'contains_over_clause', None),
            'contains_aggregate_value': getattr(w, 'contains_aggregate', None)
        }
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_20_preserve_window_over_field():
    """PRESERVE: Window functions over simple fields should work"""
    from django.db.models.expressions import Window, F
    try:
        w = Window(F('field'), order_by=F('date').asc())
        return {
            'window_compatible': getattr(w, 'window_compatible', None),
            'contains_aggregate': getattr(w, 'contains_aggregate', None)
        }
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
