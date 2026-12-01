import tempfile
import os
import sys
from unittest.mock import patch

def probe_01_exists_deconstruct():
    """O01: deconstruct method should not raise TypeError when called on a Q object containing a single non-subscriptable child (like Exists)"""
    from django.db.models import Q
    from django.contrib.auth import get_user_model
    from django.db.models import Exists
    
    # Create a minimal Q object with Exists that is non-subscriptable
    # We need to avoid actual database setup, so we'll use a mock for the user model's objects
    # Since we can't create real models in this context, we'll simulate the scenario
    # by creating an Exists instance and wrapping it in Q
    # The key is that Exists is not subscriptable, so child[0] and child[1] would fail
    
    # We'll create a simple Exists-like object that raises TypeError on subscripting
    class MockExists:
        def __getitem__(self, key):
            raise TypeError("'MockExists' object is not subscriptable")
    
    mock_exists = MockExists()
    q_obj = Q(mock_exists)
    
    # This should not raise TypeError in patched version
    return q_obj.deconstruct()

def probe_02_tuple_child_preserves_kwargs():
    """PRESERVE: deconstruct should preserve existing behavior for single-child Q objects where the child is a subscriptable 2-element object (like tuples)"""
    from django.db.models import Q
    
    # Original working case: Q(x=1) -> kwargs with 'x': 1
    q1 = Q(x=1)
    path1, args1, kwargs1 = q1.deconstruct()
    
    # Single-child tuple case: should go to kwargs
    q2 = Q(('x', 1))
    path2, args2, kwargs2 = q2.deconstruct()
    
    return {
        'q_x1_args': args1,
        'q_x1_kwargs': kwargs1,
        'q_tuple_args': args2,
        'q_tuple_kwargs': kwargs2
    }

def probe_03_multi_child_returns_args():
    """PRESERVE: deconstruct should preserve existing behavior for multi-child Q objects by continuing to return all children in args"""
    from django.db.models import Q
    
    # Multi-child case: Q(x=1, y=2) -> args with both items
    q = Q(x=1, y=2)
    path, args, kwargs = q.deconstruct()
    
    return {
        'args_length': len(args),
        'args_content': list(args),
        'kwargs': kwargs
    }

def probe_04_empty_q_returns_empty_args():
    """PRESERVE: deconstruct should preserve existing behavior for empty Q objects"""
    from django.db.models import Q
    
    q = Q()
    path, args, kwargs = q.deconstruct()
    
    return {
        'args': list(args),
        'kwargs': kwargs
    }

def probe_05_negated_q_includes_negated_kwarg():
    """PRESERVE: deconstruct should preserve existing behavior for Q objects with _negated parameters"""
    from django.db.models import Q
    
    q = Q(x=1, _negated=True)
    path, args, kwargs = q.deconstruct()
    
    return {
        'args': list(args),
        'kwargs': kwargs
    }

def probe_06_connector_q_includes_connector_kwarg():
    """PRESERVE: deconstruct should preserve existing behavior for Q objects with _connector parameters"""
    from django.db.models import Q
    
    q = Q(x=1, _connector='OR')
    path, args, kwargs = q.deconstruct()
    
    return {
        'args': list(args),
        'kwargs': kwargs
    }

def probe_07_list_child_preserves_kwargs():
    """PRESERVE: deconstruct should preserve existing behavior for single-child Q objects where the child is a subscriptable 2-element list"""
    from django.db.models import Q
    
    # List case: should go to kwargs like tuple
    q = Q(['x', 1])
    path, args, kwargs = q.deconstruct()
    
    return {
        'args': list(args),
        'kwargs': kwargs
    }

def probe_08_q_with_exists_no_error():
    """O01: deconstruct should not raise TypeError when called on Q(Exists(...))"""
    from django.db.models import Q
    from django.db.models.expressions import Exists
    
    # Create a minimal Exists-like object that is not subscriptable
    # Since we can't create real models, we'll use a simple non-subscriptable object
    class NonSubscriptableExists:
        pass
    
    exists_obj = NonSubscriptableExists()
    q_obj = Q(exists_obj)
    
    # This should not raise TypeError
    return q_obj.deconstruct()

def probe_09_q_with_q_child():
    """PRESERVE: deconstruct should preserve existing behavior for Q objects with Q children (multi-child case)"""
    from django.db.models import Q
    
    # Q inside Q: should go to args
    inner_q = Q(x=1)
    outer_q = Q(inner_q, y=2)
    path, args, kwargs = outer_q.deconstruct()
    
    return {
        'args_length': len(args),
        'args_content': [type(a).__name__ for a in args],
        'kwargs': kwargs
    }

def probe_10_q_with_mixed_children():
    """PRESERVE: deconstruct should preserve existing behavior for Q objects with mixed children (Q and non-Q)"""
    from django.db.models import Q
    
    # Mixed case: Q(Q(x=1), ('y', 2))
    inner_q = Q(x=1)
    q_obj = Q(inner_q, ('y', 2))
    path, args, kwargs = q_obj.deconstruct()
    
    return {
        'args_length': len(args),
        'args_content': [type(a).__name__ if not isinstance(a, tuple) else 'tuple' for a in args],
        'kwargs': kwargs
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
