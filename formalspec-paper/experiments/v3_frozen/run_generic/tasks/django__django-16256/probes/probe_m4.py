import asyncio
from django.db import models
from django.test import TestCase
from asgiref.sync import sync_to_async


def probe_01_reverse_m2o_acreate_signature():
    """O01: Check that acreate on reverse many-to-one manager has correct signature and wraps create"""
    # Import inside function to avoid early import errors
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    # Create a mock superclass and rel to simulate the manager creation context
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    # Create manager class
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    # Check if acreate exists and has alters_data=True
    if hasattr(manager_class, 'acreate'):
        acreate_func = getattr(manager_class, 'acreate')
        return {
            'exists': True,
            'alters_data': getattr(acreate_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(acreate_func),
        }
    return {'exists': False}


def probe_02_reverse_m2o_aget_or_create_signature():
    """O02: Check that aget_or_create on reverse many-to-one manager has correct signature and wraps get_or_create"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    if hasattr(manager_class, 'aget_or_create'):
        aget_func = getattr(manager_class, 'aget_or_create')
        return {
            'exists': True,
            'alters_data': getattr(aget_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(aget_func),
        }
    return {'exists': False}


def probe_03_reverse_m2o_aupdate_or_create_signature():
    """O03: Check that aupdate_or_create on reverse many-to-one manager has correct signature and wraps update_or_create"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    if hasattr(manager_class, 'aupdate_or_create'):
        aupdate_func = getattr(manager_class, 'aupdate_or_create')
        return {
            'exists': True,
            'alters_data': getattr(aupdate_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(aupdate_func),
        }
    return {'exists': False}


def probe_04_forward_m2m_acreate_signature():
    """O04: Check that acreate on forward many-to-many manager has correct signature and wraps create"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    # reverse=False for forward m2m
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    if hasattr(manager_class, 'acreate'):
        acreate_func = getattr(manager_class, 'acreate')
        return {
            'exists': True,
            'alters_data': getattr(acreate_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(acreate_func),
        }
    return {'exists': False}


def probe_05_forward_m2m_aget_or_create_signature():
    """O05: Check that aget_or_create on forward many-to-many manager has correct signature and wraps get_or_create"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    if hasattr(manager_class, 'aget_or_create'):
        aget_func = getattr(manager_class, 'aget_or_create')
        return {
            'exists': True,
            'alters_data': getattr(aget_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(aget_func),
        }
    return {'exists': False}


def probe_06_forward_m2m_aupdate_or_create_signature():
    """O06: Check that aupdate_or_create on forward many-to-many manager has correct signature and wraps update_or_create"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    if hasattr(manager_class, 'aupdate_or_create'):
        aupdate_func = getattr(manager_class, 'aupdate_or_create')
        return {
            'exists': True,
            'alters_data': getattr(aupdate_func, 'alters_data', False),
            'is_async': asyncio.iscoroutinefunction(aupdate_func),
        }
    return {'exists': False}


def probe_07_reverse_m2o_create_preserves_behavior():
    """PRESERVE: Check that synchronous create on reverse many-to-one manager still works as before"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def create(self, **kwargs):
            return f"created_with_{list(kwargs.keys())}"
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    instance = manager_class()
    
    # Call synchronous create
    result = instance.create(test_field="value")
    return {'result': result, 'type': type(result).__name__}


def probe_08_forward_m2m_get_or_create_preserves_behavior():
    """PRESERVE: Check that synchronous get_or_create on forward many-to-many manager still works as before"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def get_or_create(self, **kwargs):
            return (f"obj_{list(kwargs.keys())}", True)
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    instance = manager_class()
    
    # Call synchronous get_or_create
    result = instance.get_or_create(name="test")
    return {'result': result, 'type': type(result).__name__}


def probe_09_reverse_m2o_update_or_create_preserves_behavior():
    """PRESERVE: Check that synchronous update_or_create on reverse many-to-one manager still works as before"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def update_or_create(self, **kwargs):
            return (f"obj_{list(kwargs.keys())}", False)
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    instance = manager_class()
    
    # Call synchronous update_or_create
    result = instance.update_or_create(name="test", defaults={"field": "value"})
    return {'result': result, 'type': type(result).__name__}


def probe_10_async_methods_wrap_sync_calls():
    """O10: Check that async methods properly wrap synchronous counterparts with sync_to_async"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    from asgiref.sync import sync_to_async
    
    class MockSuperclass(Manager):
        def create(self, **kwargs):
            return {"sync_called": True, "kwargs": list(kwargs.keys())}
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    instance = manager_class()
    
    # Check if acreate uses sync_to_async by inspecting its code object
    if hasattr(instance, 'acreate'):
        acreate_func = getattr(instance, 'acreate')
        # We can't execute it without proper setup, but we can check if it contains sync_to_async
        import inspect
        source = inspect.getsource(acreate_func) if hasattr(acreate_func, '__code__') else ""
        return {
            'has_sync_to_async': 'sync_to_async' in source,
            'source_length': len(source),
        }
    return {'has_sync_to_async': False}


def probe_11_reverse_m2o_acreate_alters_data():
    """O08: Check that acreate on reverse many-to-one manager has alters_data=True"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    if hasattr(manager_class, 'acreate'):
        return {'alters_data': getattr(manager_class.acreate, 'alters_data', None)}
    return {'alters_data': None}


def probe_12_forward_m2m_aget_or_create_alters_data():
    """O08: Check that aget_or_create on forward many-to-many manager has alters_data=True"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    if hasattr(manager_class, 'aget_or_create'):
        return {'alters_data': getattr(manager_class.aget_or_create, 'alters_data', None)}
    return {'alters_data': None}


def probe_13_reverse_m2o_manager_contains_all_async_methods():
    """O09: Check that reverse many-to-one manager has all three async methods"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    methods = ['acreate', 'aget_or_create', 'aupdate_or_create']
    present = {method: hasattr(manager_class, method) for method in methods}
    
    return {
        'all_present': all(present.values()),
        'methods': present,
    }


def probe_14_forward_m2m_manager_contains_all_async_methods():
    """O09: Check that forward many-to-many manager has all three async methods"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    methods = ['acreate', 'aget_or_create', 'aupdate_or_create']
    present = {method: hasattr(manager_class, method) for method in methods}
    
    return {
        'all_present': all(present.values()),
        'methods': present,
    }


def probe_15_reverse_m2o_acreate_wraps_create_correctly():
    """O01: Check that acreate calls the manager's create, not QuerySet's create"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def create(self, **kwargs):
            return {"called_on_manager": True, "kwargs_keys": sorted(kwargs.keys())}
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    instance = manager_class()
    
    # Since we can't actually run async in this probe without event loop,
    # we check the function structure instead
    if hasattr(instance, 'acreate'):
        # The function should contain a call to self.create
        import inspect
        try:
            source = inspect.getsource(instance.acreate)
            return {
                'calls_self_create': 'self.create' in source or '.create(' in source,
                'source_lines': len(source.split('\n')),
            }
        except (OSError, TypeError):
            return {'calls_self_create': False, 'error': 'no_source'}
    return {'calls_self_create': False}


def probe_16_forward_m2m_aupdate_or_create_wraps_update_or_create():
    """O06: Check that aupdate_or_create on forward m2m calls manager's update_or_create"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def update_or_create(self, **kwargs):
            return {"called_on_manager": True, "kwargs_keys": sorted(kwargs.keys())}
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    instance = manager_class()
    
    if hasattr(instance, 'aupdate_or_create'):
        import inspect
        try:
            source = inspect.getsource(instance.aupdate_or_create)
            return {
                'calls_self_update_or_create': 'self.update_or_create' in source,
                'source_contains_sync_to_async': 'sync_to_async' in source,
            }
        except (OSError, TypeError):
            return {'calls_self_update_or_create': False}
    return {'calls_self_update_or_create': False}


def probe_17_reverse_m2o_async_method_signatures_match_sync():
    """O10: Check that async method signatures match synchronous counterparts"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def create(self, **kwargs): pass
        def get_or_create(self, **kwargs): pass
        def update_or_create(self, **kwargs): pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    sync_methods = ['create', 'get_or_create', 'update_or_create']
    async_methods = ['acreate', 'aget_or_create', 'aupdate_or_create']
    
    signatures = {}
    for sync_name, async_name in zip(sync_methods, async_methods):
        sync_sig = getattr(MockSuperclass, sync_name, None)
        async_sig = getattr(manager_class, async_name, None)
        signatures[f"{async_name}_matches"] = (
            sync_sig is not None and async_sig is not None
        )
    
    return signatures


def probe_18_forward_m2m_async_method_signatures_match_sync():
    """O10: Check that forward m2m async method signatures match synchronous counterparts"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        def create(self, **kwargs): pass
        def get_or_create(self, **kwargs): pass
        def update_or_create(self, **kwargs): pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    sync_methods = ['create', 'get_or_create', 'update_or_create']
    async_methods = ['acreate', 'aget_or_create', 'aupdate_or_create']
    
    signatures = {}
    for sync_name, async_name in zip(sync_methods, async_methods):
        sync_sig = getattr(MockSuperclass, sync_name, None)
        async_sig = getattr(manager_class, async_name, None)
        signatures[f"{async_name}_matches"] = (
            sync_sig is not None and async_sig is not None
        )
    
    return signatures


def probe_19_reverse_m2o_acreate_is_coroutine_function():
    """O01: Verify acreate is a proper coroutine function"""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    if hasattr(manager_class, 'acreate'):
        func = manager_class.acreate
        return {
            'is_coroutine_function': asyncio.iscoroutinefunction(func),
            'is_callable': callable(func),
            'name': func.__name__,
        }
    return {'is_coroutine_function': False}


def probe_20_forward_m2m_aget_or_create_is_coroutine_function():
    """O05: Verify aget_or_create is a proper coroutine function"""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    if hasattr(manager_class, 'aget_or_create'):
        func = manager_class.aget_or_create
        return {
            'is_coroutine_function': asyncio.iscoroutinefunction(func),
            'is_callable': callable(func),
            'name': func.__name__,
        }
    return {'is_coroutine_function': False}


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
