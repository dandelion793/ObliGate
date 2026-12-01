import sys

def probe_01_exists_non_subscriptable():
    """O01: deconstruct should not raise TypeError when called on a Q object containing a single non-subscriptable child (like Exists)"""
    from django.db.models import Q
    from django.contrib.auth import get_user_model
    from django.db.models import Exists
    # This should not raise TypeError
    q = Q(Exists(get_user_model().objects.filter(username='jim')))
    return q.deconstruct()

def probe_02_single_tuple_child():
    """O02: deconstruct should preserve existing behavior for single-child Q objects where the child is a subscriptable 2-element tuple"""
    from django.db.models import Q
    q = Q(('x', 1))
    return q.deconstruct()

def probe_03_single_list_child():
    """O02: deconstruct should preserve existing behavior for single-child Q objects where the child is a subscriptable 2-element list"""
    from django.db.models import Q
    q = Q(['y', 2])
    return q.deconstruct()

def probe_04_multi_child():
    """O03: deconstruct should preserve existing behavior for multi-child Q objects by returning all children in args"""
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2))
    return q.deconstruct()

def probe_05_multi_child_mixed():
    """O03: deconstruct should preserve existing behavior for multi-child Q objects with mixed child types"""
    from django.db.models import Q
    q = Q(('x', 1), Q(y=2))
    return q.deconstruct()

def probe_06_empty_q():
    """O04: deconstruct should preserve existing behavior for empty Q objects"""
    from django.db.models import Q
    q = Q()
    return q.deconstruct()

def probe_07_negated_single_child():
    """O05: deconstruct should preserve existing behavior for Q objects with _negated parameter"""
    from django.db.models import Q
    q = Q(('x', 1), _negated=True)
    return q.deconstruct()

def probe_08_connector_or():
    """O05: deconstruct should preserve existing behavior for Q objects with _connector parameter (OR)"""
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2), _connector=Q.OR)
    return q.deconstruct()

def probe_09_connector_and_explicit():
    """O05: deconstruct should preserve existing behavior for Q objects with _connector parameter (AND, explicit)"""
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2), _connector=Q.AND)
    return q.deconstruct()

def probe_10_negated_and_connector():
    """O05: deconstruct should preserve existing behavior for Q objects with both _negated and _connector parameters"""
    from django.db.models import Q
    q = Q(('x', 1), _connector=Q.OR, _negated=True)
    return q.deconstruct()

def probe_11_single_q_child():
    """PRESERVE: deconstruct should preserve existing behavior for single-child Q objects where the child is a Q instance"""
    from django.db.models import Q
    q = Q(Q(x=1))
    return q.deconstruct()

def probe_12_multi_q_children():
    """PRESERVE: deconstruct should preserve existing behavior for Q objects with multiple Q children"""
    from django.db.models import Q
    q = Q(Q(x=1), Q(y=2))
    return q.deconstruct()

def probe_13_single_dict_child():
    """O02: deconstruct should preserve existing behavior for single-child Q objects where the child is a subscriptable 2-element dict (as items)"""
    from django.db.models import Q
    # Note: Q(**dict) creates keyword args, but we want a single dict child
    # So we construct it manually as a child
    q = Q({'x': 1}.items())
    # But items() returns dict_items which isn't subscriptable like a tuple
    # Instead test with a dict converted to list of items
    q2 = Q(list({'x': 1}.items())[0])
    return q2.deconstruct()

def probe_14_nested_q_with_negation():
    """PRESERVE: deconstruct should preserve existing behavior for nested Q objects with negation"""
    from django.db.models import Q
    q = Q(~Q(x=1))
    return q.deconstruct()

def probe_15_single_child_with_connector():
    """O05: deconstruct should preserve existing behavior for single-child Q objects with _connector (non-default)"""
    from django.db.models import Q
    q = Q(('x', 1), _connector=Q.OR)
    return q.deconstruct()

def probe_16_empty_with_negation():
    """O04: deconstruct should preserve existing behavior for empty Q objects with _negated=True"""
    from django.db.models import Q
    q = Q(_negated=True)
    return q.deconstruct()

def probe_17_empty_with_connector():
    """O04: deconstruct should preserve existing behavior for empty Q objects with _connector"""
    from django.db.models import Q
    q = Q(_connector=Q.OR)
    return q.deconstruct()

def probe_18_single_child_complex_key():
    """O02: deconstruct should preserve existing behavior for single-child Q objects with complex subscriptable key-value"""
    from django.db.models import Q
    # Test with a custom subscriptable object that has __getitem__
    class SubscriptablePair:
        def __init__(self, key, value):
            self.key = key
            self.value = value
        def __getitem__(self, index):
            if index == 0:
                return self.key
            elif index == 1:
                return self.value
            else:
                raise IndexError
    pair = SubscriptablePair('complex_key', 42)
    q = Q(pair)
    return q.deconstruct()

def probe_19_multi_child_with_mixed_negation():
    """PRESERVE: deconstruct should preserve existing behavior for multi-child Q objects with mixed negation states"""
    from django.db.models import Q
    q = Q(Q(x=1), ~Q(y=2))
    return q.deconstruct()

def probe_20_single_child_none_value():
    """O02: deconstruct should preserve existing behavior for single-child Q objects with None as value"""
    from django.db.models import Q
    q = Q(('x', None))
    return q.deconstruct()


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
