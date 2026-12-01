def probe_01_single_kwarg_q():
    """O01: Q(x=1).deconstruct() returns path, args, kwargs where args is empty and kwargs contains the filter"""
    from django.db.models import Q
    result = Q(x=1).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_keys': sorted(result[2].keys()),
        'kwargs_values': list(result[2].values()),
    }


def probe_02_double_kwarg_q():
    """O01: Q(x=1, y=2).deconstruct() returns path, args, kwargs where args is empty and kwargs contains both filters"""
    from django.db.models import Q
    result = Q(x=1, y=2).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_keys': sorted(result[2].keys()),
        'kwargs_values': list(result[2].values()),
    }


def probe_03_single_arg_q():
    """O01: Q(('x', 1)).deconstruct() returns path, args, kwargs where args contains the tuple and kwargs is empty"""
    from django.db.models import Q
    result = Q(('x', 1)).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'args_first': result[1][0] if result[1] else None,
        'kwargs_len': len(result[2]),
    }


def probe_04_mixed_args_kwargs_q():
    """O01: Q(('x', 1), y=2).deconstruct() returns path, args, kwargs where args contains tuple and kwargs contains kwarg"""
    from django.db.models import Q
    result = Q(('x', 1), y=2).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'args_first': result[1][0] if result[1] else None,
        'kwargs_len': len(result[2]),
        'kwargs_keys': sorted(result[2].keys()),
    }


def probe_05_negated_q():
    """O01: Q(x=1, _negated=True).deconstruct() includes _negated in kwargs"""
    from django.db.models import Q
    result = Q(x=1, _negated=True).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_contains_negated': '_negated' in result[2],
        'kwargs_negated_value': result[2].get('_negated'),
    }


def probe_06_connector_q():
    """O01: Q(x=1, _connector='OR').deconstruct() includes _connector in kwargs when not default"""
    from django.db.models import Q
    result = Q(x=1, _connector='OR').deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_contains_connector': '_connector' in result[2],
        'kwargs_connector_value': result[2].get('_connector'),
    }


def probe_07_empty_q():
    """O01: Q().deconstruct() returns path, args, kwargs with empty args and kwargs (except possibly _negated)"""
    from django.db.models import Q
    result = Q().deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'kwargs_keys': sorted(result[2].keys()),
    }


def probe_08_nested_q():
    """O01: Q(Q(x=1)).deconstruct() treats nested Q as child, so args contains Q object"""
    from django.db.models import Q
    result = Q(Q(x=1)).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
        'kwargs_len': len(result[2]),
    }


def probe_09_exists_in_q():
    """O01: Q(Exists(...)) should not crash in deconstruct() - tests the specific crash scenario"""
    from django.db.models import Q, Exists
    from django.contrib.auth import get_user_model
    # We don't need to actually run the query, just construct the objects
    user_model = get_user_model()
    exists_obj = Exists(user_model.objects.filter(username='jim'))
    # This should not raise TypeError: 'Exists' object is not subscriptable
    result = Q(exists_obj).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
        'kwargs_len': len(result[2]),
    }


def probe_10_complex_child_q():
    """O01: Q with non-tuple, non-Q child (like Exists) should go to args, not kwargs"""
    from django.db.models import Q, Exists
    from django.contrib.auth import get_user_model
    user_model = get_user_model()
    exists_obj = Exists(user_model.objects.filter(username='jim'))
    result = Q(exists_obj).deconstruct()
    # Before patch: would try to do exists_obj[0] and fail
    # After patch: should put exists_obj in args
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'uses_args_for_complex_child': len(result[1]) > 0 and len(result[2]) == 0,
    }


def probe_11_combined_q():
    """PRESERVE: Q(x=1) & Q(y=2) creates a combined Q with connector AND"""
    from django.db.models import Q
    combined = Q(x=1) & Q(y=2)
    result = combined.deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_contains_connector': '_connector' in result[2],
        'connector_value': result[2].get('_connector'),
    }


def probe_12_inverted_q():
    """PRESERVE: ~Q(x=1) creates a negated Q"""
    from django.db.models import Q
    inverted = ~Q(x=1)
    result = inverted.deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_contains_negated': '_negated' in result[2],
        'negated_value': result[2].get('_negated'),
    }


def probe_13_q_with_list_child():
    """O01: Q with list child [1, 2] should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    # Lists are not subscriptable in the same way as tuples for unpacking
    result = Q([1, 2]).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_14_q_with_dict_child():
    """O01: Q with dict child {'x': 1} should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    result = Q({'x': 1}).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_15_q_with_none_child():
    """O01: Q with None child should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    result = Q(None).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_is_none': result[1][0] is None if result[1] else False,
    }


def probe_16_q_with_custom_object():
    """O01: Q with custom non-subscriptable object should go to args, not kwargs"""
    from django.db.models import Q
    
    class NonSubscriptableObject:
        pass
    
    obj = NonSubscriptableObject()
    result = Q(obj).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_17_q_with_string_child():
    """O01: Q with string child 'hello' should go to args, not kwargs (non-subscriptable for unpacking)"""
    from django.db.models import Q
    result = Q('hello').deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_18_q_with_int_child():
    """O01: Q with int child 42 should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    result = Q(42).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_19_q_with_bool_child():
    """O01: Q with bool child True should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    result = Q(True).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
    }


def probe_20_q_with_float_child():
    """O01: Q with float child 3.14 should go to args, not kwargs (non-subscriptable)"""
    from django.db.models import Q
    result = Q(3.14).deconstruct()
    return {
        'path': result[0],
        'args_len': len(result[1]),
        'kwargs_len': len(result[2]),
        'args_first_type': type(result[1][0]).__name__ if result[1] else None,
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
