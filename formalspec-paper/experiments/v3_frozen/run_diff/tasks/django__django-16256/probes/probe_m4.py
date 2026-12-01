"""
PROBES for async related manager methods change request.

Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_reverse_m2o_acreate_signature():
    """O01: acreate() on reverse many-to-one manager should have same signature as create() [A vs C vs D]: 
    Check that acreate accepts **kwargs (not through_defaults) for reverse relations."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    # Create a mock manager class to inspect the method signature
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    # Get the acreate method and check its signature
    import inspect
    sig = inspect.signature(manager_class.acreate)
    return str(sig)


def probe_02_reverse_m2o_aget_or_create_signature():
    """O02: aget_or_create() on reverse many-to-one manager should have same signature as get_or_create() [A vs C]: 
    Check parameter names - C adds 'defaults=None' while A uses **kwargs only."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    import inspect
    sig = inspect.signature(manager_class.aget_or_create)
    return str(sig)


def probe_03_reverse_m2o_aupdate_or_create_signature():
    """O03: aupdate_or_create() on reverse many-to-one manager should have same signature as update_or_create() [A vs C]: 
    Check parameter names - C adds 'defaults=None' while A uses **kwargs only."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    import inspect
    sig = inspect.signature(manager_class.aupdate_or_create)
    return str(sig)


def probe_04_forward_m2m_acreate_signature():
    """O04: acreate() on forward many-to-many manager should have same signature as create() [all patches]: 
    Check that acreate accepts through_defaults parameter."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    import inspect
    sig = inspect.signature(manager_class.acreate)
    return str(sig)


def probe_05_forward_m2m_aget_or_create_signature():
    """O05: aget_or_create() on forward many-to-many manager should have same signature as get_or_create() [all patches]: 
    Check that aget_or_create accepts through_defaults parameter."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    import inspect
    sig = inspect.signature(manager_class.aget_or_create)
    return str(sig)


def probe_06_forward_m2m_aupdate_or_create_signature():
    """O06: aupdate_or_create() on forward many-to-many manager should have same signature as update_or_create() [all patches]: 
    Check that aupdate_or_create accepts through_defaults parameter."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    import inspect
    sig = inspect.signature(manager_class.aupdate_or_create)
    return str(sig)


def probe_07_reverse_m2o_acreate_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that acreate has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return getattr(manager_class.acreate, 'alters_data', None)


def probe_08_reverse_m2o_aget_or_create_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that aget_or_create has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return getattr(manager_class.aget_or_create, 'alters_data', None)


def probe_09_reverse_m2o_aupdate_or_create_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that aupdate_or_create has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return getattr(manager_class.aupdate_or_create, 'alters_data', None)


def probe_10_forward_m2m_acreate_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that forward m2m acreate has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return getattr(manager_class.acreate, 'alters_data', None)


def probe_11_forward_m2m_aget_or_create_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that forward m2m aget_or_create has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return getattr(manager_class.aget_or_create, 'alters_data', None)


def probe_12_forward_m2m_aupdate_or_create_alters_data():
    """O08: async methods must have alters_data = True [all patches]: 
    Check that forward m2m aupdate_or_create has alters_data attribute set to True."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return getattr(manager_class.aupdate_or_create, 'alters_data', None)


def probe_13_reverse_m2o_manager_has_acreate():
    """O09: async methods must be added to create_reverse_many_to_one_manager() [all patches]: 
    Check that reverse m2o manager has acreate method."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return hasattr(manager_class, 'acreate')


def probe_14_forward_m2m_manager_has_acreate():
    """O09: async methods must be added to create_forward_many_to_many_manager() [all patches]: 
    Check that forward m2m manager has acreate method."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return hasattr(manager_class, 'acreate')


def probe_15_reverse_m2o_manager_has_aget_or_create():
    """O09: async methods must be added to create_reverse_many_to_one_manager() [all patches]: 
    Check that reverse m2o manager has aget_or_create method."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return hasattr(manager_class, 'aget_or_create')


def probe_16_forward_m2m_manager_has_aget_or_create():
    """O09: async methods must be added to create_forward_many_to_many_manager() [all patches]: 
    Check that forward m2m manager has aget_or_create method."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return hasattr(manager_class, 'aget_or_create')


def probe_17_reverse_m2o_manager_has_aupdate_or_create():
    """O09: async methods must be added to create_reverse_many_to_one_manager() [all patches]: 
    Check that reverse m2o manager has aupdate_or_create method."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    return hasattr(manager_class, 'aupdate_or_create')


def probe_18_forward_m2m_manager_has_aupdate_or_create():
    """O09: async methods must be added to create_forward_many_to_many_manager() [all patches]: 
    Check that forward m2m manager has aupdate_or_create method."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    return hasattr(manager_class, 'aupdate_or_create')


def probe_19_preserve_reverse_m2o_create_signature():
    """PRESERVE: reverse many-to-one create() method signature remains unchanged [all patches]: 
    Check that synchronous create still accepts **kwargs."""
    from django.db.models.fields.related_descriptors import create_reverse_many_to_one_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        field = type('field', (), {'name': 'test_field'})()
    
    manager_class = create_reverse_many_to_one_manager(MockSuperclass, MockRel())
    
    import inspect
    sig = inspect.signature(manager_class.create)
    return str(sig)


def probe_20_preserve_forward_m2m_create_signature():
    """PRESERVE: forward many-to-many create() method signature remains unchanged [all patches]: 
    Check that synchronous create still accepts through_defaults parameter."""
    from django.db.models.fields.related_descriptors import create_forward_many_to_many_manager
    from django.db.models import Manager
    
    class MockSuperclass(Manager):
        pass
    
    class MockRel:
        pass
    
    manager_class = create_forward_many_to_many_manager(MockSuperclass, MockRel(), reverse=False)
    
    import inspect
    sig = inspect.signature(manager_class.create)
    return str(sig)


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
