def probe_01_exists_non_subscriptable():
    """O01: deconstruct should not raise TypeError when called on Q with single non-subscriptable child (Exists)
    O01 [A vs B vs C vs D]: Patch C and D always use args=tuple(children) which avoids the subscriptable check entirely,
    while A and B add conditional logic that handles non-subscriptable children by putting them in args.
    """
    from django.contrib.auth import get_user_model
    from django.db.models import Q, Exists
    q = Q(Exists(get_user_model().objects.filter(username='jim')))
    return q.deconstruct()


def probe_02_tuple_child():
    """O02: deconstruct should preserve existing behavior for single-child Q with subscriptable 2-element tuple
    O02 [A vs B]: Patch A checks for (list, tuple), Patch B only checks for tuple. Both should handle tuple correctly.
    """
    from django.db.models import Q
    q = Q(('x', 1))
    return q.deconstruct()


def probe_03_list_child():
    """O02: deconstruct should preserve existing behavior for single-child Q with subscriptable 2-element list
    O02 [A vs B]: Patch A accepts list and tuple, Patch B only accepts tuple, so list behavior differs.
    """
    from django.db.models import Q
    q = Q(['x', 1])
    return q.deconstruct()


def probe_04_multi_child():
    """O03: deconstruct should preserve existing behavior for multi-child Q objects
    O03 [A vs B vs C vs D]: All patches should preserve multi-child behavior as they all set args=tuple(children)
    except original code which had special case only for len==1. But C/D change the base behavior.
    """
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2))
    return q.deconstruct()


def probe_05_empty_q():
    """O04: deconstruct should preserve existing behavior for empty Q objects
    PRESERVE: All patches and original should return path, (), {} for empty Q
    """
    from django.db.models import Q
    q = Q()
    return q.deconstruct()


def probe_06_negated_single():
    """O05: deconstruct should preserve behavior for Q with _negated=True and single child
    O05 [A vs B vs C vs D]: Original and A/B preserve _negated in kwargs; C/D also do but their base args handling differs.
    """
    from django.db.models import Q
    q = Q(('x', 1), _negated=True)
    return q.deconstruct()


def probe_07_connector_or_single():
    """O05: deconstruct should preserve behavior for Q with _connector='OR' and single child
    O05 [A vs B vs C vs D]: Original and A/B put _connector in kwargs only when not default; C/D do same but different base logic.
    """
    from django.db.models import Q
    q = Q(('x', 1), _connector='OR')
    return q.deconstruct()


def probe_08_connector_or_multi():
    """O03: deconstruct should preserve behavior for multi-child Q with _connector='OR'
    PRESERVE: All implementations should handle multi-child + connector consistently
    """
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2), _connector='OR')
    return q.deconstruct()


def probe_09_q_child():
    """O03: deconstruct should preserve behavior for Q containing another Q as single child
    PRESERVE: Original code skips the special case when child is Q instance, so all patches should do same.
    """
    from django.db.models import Q
    inner = Q(x=1)
    outer = Q(inner)
    return outer.deconstruct()


def probe_10_mixed_children():
    """O03: deconstruct should preserve behavior for Q with mixed child types (Q and tuple)
    PRESERVE: Original code uses else branch for len!=1 or Q child, so all patches should use args=tuple(children)
    """
    from django.db.models import Q
    q = Q(Q(x=1), ('y', 2))
    return q.deconstruct()


def probe_11_negated_multi():
    """O05: deconstruct should preserve behavior for multi-child Q with _negated=True
    PRESERVE: All patches should include _negated in kwargs when appropriate
    """
    from django.db.models import Q
    q = Q(('x', 1), ('y', 2), _negated=True)
    return q.deconstruct()


def probe_12_connector_and_negated():
    """O05: deconstruct should preserve behavior for Q with both _connector and _negated
    PRESERVE: All patches should include both in kwargs when appropriate
    """
    from django.db.models import Q
    q = Q(('x', 1), _connector='OR', _negated=True)
    return q.deconstruct()


def probe_13_string_key():
    """O02: deconstruct should preserve behavior for single-child Q with string key and value
    O02 [A vs B]: Both should handle string keys in tuples/lists, but B's list handling differs from A's.
    """
    from django.db.models import Q
    q = Q(('username', 'jim'))
    return q.deconstruct()


def probe_14_int_key():
    """O02: deconstruct should preserve behavior for single-child Q with int key and value
    O02 [A vs B]: Both should handle int keys in tuples/lists, but B's list handling differs from A's.
    """
    from django.db.models import Q
    q = Q((1, 'value'))
    return q.deconstruct()


def probe_15_nested_q():
    """O03: deconstruct should preserve behavior for deeply nested Q objects
    PRESERVE: All patches should treat any Q child as non-special-case, using args path
    """
    from django.db.models import Q
    inner = Q(x=1)
    middle = Q(inner)
    outer = Q(middle)
    return outer.deconstruct()


def probe_16_none_value():
    """O02: deconstruct should preserve behavior for single-child Q with None value
    O02 [A vs B]: Both should handle None in tuples/lists, but B's list handling differs from A's.
    """
    from django.db.models import Q
    q = Q(('field', None))
    return q.deconstruct()


def probe_17_empty_tuple():
    """O04: deconstruct should preserve behavior for Q with empty tuple child (edge case)
    O04 [A vs B]: Patch A accepts empty tuple (len==0 != 2), Patch B also rejects it, but behavior may differ on error vs args.
    """
    from django.db.models import Q
    q = Q(())
    return q.deconstruct()


def probe_18_three_element_tuple():
    """O02: deconstruct should preserve behavior for single-child Q with 3-element tuple (should go to args, not kwargs)
    O02 [A vs B]: Patch A checks len==2, Patch B also checks len==2, so both should put 3-element in args.
    """
    from django.db.models import Q
    q = Q(('x', 1, 'extra'))
    return q.deconstruct()


def probe_19_dict_like():
    """O02: deconstruct should preserve behavior for single-child Q with dict-like object that is subscriptable but not tuple/list
    O02 [A vs B]: Neither A nor B handle dict-like objects (only tuple/list), so both should fail similarly, but original fails.
    However, the requirement is about non-subscriptable children - this tests subscriptable but not 2-element.
    """
    from django.db.models import Q
    # Create a minimal subscriptable object with __getitem__ but not tuple/list
    class FakeSubscriptable:
        def __getitem__(self, key):
            if key == 0: return 'x'
            if key == 1: return 1
            raise IndexError
        def __len__(self):
            return 2
    fake = FakeSubscriptable()
    q = Q(fake)
    return q.deconstruct()


def probe_20_q_with_connector_only():
    """O05: deconstruct should preserve behavior for Q with _connector only (no negation, single child)
    PRESERVE: All patches should include _connector in kwargs when not default
    """
    from django.db.models import Q
    q = Q(('x', 1), _connector='AND')  # AND is default, so shouldn't appear in kwargs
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
