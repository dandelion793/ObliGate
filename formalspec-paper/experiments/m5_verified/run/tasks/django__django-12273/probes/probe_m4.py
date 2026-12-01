import uuid
from django.db import models
from django.test import TestCase
from django.core.exceptions import ValidationError


def probe_01_reset_pk_on_concrete_model():
    """O01: Resetting primary key to None on a concrete model with AutoField should mark it as new for save()"""
    # Create minimal concrete model with AutoField PK
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        
        def reset(self):
            self.uid = None
            self.f = False
    
    # Simulate the behavior without actually saving to DB (we'll observe state)
    obj = ProbeItem(f=True)
    original_pk = obj.pk
    obj.reset()
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'uid_attr': getattr(obj, 'uid', None),
    }


def probe_02_reset_pk_on_inherited_model():
    """O02: Resetting primary key to None on an inherited (multi-table) model should mark it as new for save()"""
    # Create inheritance hierarchy like in the bug report
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class ProbeDerived(ProbeItem):
        pass
    
    # Create instance and reset
    obj = ProbeDerived(f=True)
    obj.reset()
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'uid_attr': getattr(obj, 'uid', None),
        'model_name': obj.__class__.__name__,
    }


def probe_03_reset_pk_on_concrete_with_uuid():
    """PRESERVE: Resetting PK to None on UUID-based model behaves differently than AutoField but is not the bug"""
    class ProbeUUIDItem(models.Model):
        uid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeUUIDItem(f=True)
    original_pk = obj.pk
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'uid_attr': getattr(obj, 'uid', None),
    }


def probe_04_state_adding_before_reset():
    """PRESERVE: Newly created unsaved object has _state.adding=True"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    return {'state_adding': getattr(obj._state, 'adding', None)}


def probe_05_state_adding_after_save():
    """PRESERVE: After save(), _state.adding becomes False"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    # We can't actually save without DB setup, but we can observe what happens in memory
    # In real Django, after save() this would be False
    # We'll simulate by manually setting state like Django does
    obj._state.adding = False
    return {'state_adding': getattr(obj._state, 'adding', None)}


def probe_06_reset_pk_on_saved_instance():
    """O03: Resetting PK to None on already-saved instance should set _state.adding=True"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    # Simulate that it was saved (so _state.adding=False initially)
    obj._state.adding = False
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'uid_attr': getattr(obj, 'uid', None),
    }


def probe_07_reset_pk_on_derived_saved_instance():
    """O04: Resetting PK to None on derived model instance should affect _state.adding correctly"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class ProbeDerived(ProbeItem):
        pass
    
    obj = ProbeDerived(f=True)
    obj._state.adding = False  # Simulate previously saved
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'model_class': obj.__class__.__name__,
        'base_class': obj.__class__.__bases__[0].__name__,
    }


def probe_08_pk_assignment_to_none():
    """O05: Assigning None to primary key field should update both field value and _state.adding"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj.uid = None
    return {
        'uid_value': obj.uid,
        'pk_value': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
    }


def probe_09_pk_assignment_to_none_twice():
    """O06: Assigning None to primary key field twice should maintain consistent state"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj.uid = None
    first_state = {
        'uid_value': obj.uid,
        'pk_value': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
    }
    obj.uid = None
    second_state = {
        'uid_value': obj.uid,
        'pk_value': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
    }
    return {'first': first_state, 'second': second_state}


def probe_10_reset_pk_on_abstract_base():
    """PRESERVE: Abstract base classes don't have PK handling logic applied"""
    class ProbeAbstract(models.Model):
        f = models.BooleanField(default=False)
        
        class Meta:
            abstract = True
    
    class ProbeConcrete(ProbeAbstract):
        uid = models.AutoField(primary_key=True, editable=False)
    
    obj = ProbeConcrete(f=True)
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'is_abstract': ProbeAbstract._meta.abstract,
    }


def probe_11_reset_pk_on_proxy_model():
    """PRESERVE: Proxy models inherit PK behavior from concrete parent"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class ProbeProxy(ProbeItem):
        class Meta:
            proxy = True
    
    obj = ProbeProxy(f=True)
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'is_proxy': ProbeProxy._meta.proxy,
    }


def probe_12_reset_pk_with_custom_pk_name():
    """O07: Resetting non-default PK name (e.g., 'id' vs 'uid') should work identically"""
    class ProbeItem(models.Model):
        id = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj.id = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'id_attr': getattr(obj, 'id', None),
    }


def probe_13_reset_pk_on_model_with_multiple_pks():
    """PRESERVE: Django doesn't support multiple PKs, but assignment to any PK field should behave consistently"""
    # This is invalid Django but we test the assignment behavior
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        alt_id = models.IntegerField(primary_key=False)  # Not actually a PK
    
    obj = ProbeItem(f=True)
    obj.uid = None
    return {
        'uid_value': obj.uid,
        'pk_value': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
    }


def probe_14_reset_pk_and_check_field_values():
    """O08: Resetting PK should not interfere with other field values being set"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        text = models.CharField(max_length=10, default='')
    
    obj = ProbeItem(f=True, text='test')
    obj.uid = None
    obj.f = False
    obj.text = 'modified'
    return {
        'uid_value': obj.uid,
        'f_value': obj.f,
        'text_value': obj.text,
        'state_adding': getattr(obj._state, 'adding', None),
    }


def probe_15_reset_pk_on_model_with_default_pk():
    """O09: Resetting PK on model with implicit 'id' AutoField should work"""
    class ProbeItem(models.Model):
        f = models.BooleanField(default=False)
        # No explicit PK - Django adds 'id' AutoField
    
    obj = ProbeItem(f=True)
    # In Django, obj.id would be the PK field
    # We'll access via _meta.pk
    pk_field = obj._meta.pk
    obj._state.adding = False  # Simulate saved
    setattr(obj, pk_field.attname, None)
    return {
        'pk_field_name': pk_field.name,
        'pk_attname': pk_field.attname,
        'pk_value_after_reset': getattr(obj, pk_field.attname, None),
        'state_adding': getattr(obj._state, 'adding', None),
    }


def probe_16_reset_pk_on_child_with_parent_link():
    """O10: Resetting PK on multi-table inheritance child should handle parent link correctly"""
    class ProbeParent(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    class ProbeChild(ProbeParent):
        extra = models.CharField(max_length=10, default='')
    
    obj = ProbeChild(f=True, extra='test')
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'extra_value': obj.extra,
        'parent_link_field': getattr(ProbeChild._meta, 'parents', {}).get(ProbeParent, None),
    }


def probe_17_reset_pk_and_validate():
    """O11: Resetting PK should allow validation to proceed without PK-related errors"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj.uid = None
    # Try to validate - should not raise PK validation errors
    try:
        obj.full_clean()
        validated = True
    except ValidationError:
        validated = False
    return {
        'validated_successfully': validated,
        'pk_value': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
    }


def probe_18_reset_pk_on_model_with_custom_manager():
    """PRESERVE: Custom managers don't affect PK reset behavior"""
    class ProbeManager(models.Manager):
        pass
    
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
        objects = ProbeManager()
    
    obj = ProbeItem(f=True)
    obj.uid = None
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'manager_type': type(obj.__class__.objects).__name__,
    }


def probe_19_reset_pk_and_get_db_prep_save():
    """O12: Resetting PK should result in correct db_prep_save behavior (None -> None)"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj.uid = None
    pk_field = obj._meta.pk
    # Simulate what db_prep_save would do
    try:
        db_prep_value = pk_field.get_db_prep_save(None, connection=None)
        prep_worked = True
    except Exception:
        db_prep_value = None
        prep_worked = False
    return {
        'db_prep_value': db_prep_value,
        'prep_worked': prep_worked,
        'pk_value': obj.pk,
    }


def probe_20_reset_pk_on_model_with_explicit_adding_state():
    """O13: Explicitly setting _state.adding should be overridden by PK assignment"""
    class ProbeItem(models.Model):
        uid = models.AutoField(primary_key=True, editable=False)
        f = models.BooleanField(default=False)
    
    obj = ProbeItem(f=True)
    obj._state.adding = False  # Explicitly set
    obj.uid = None  # This should override adding=False
    return {
        'pk_after_reset': obj.pk,
        'state_adding': getattr(obj._state, 'adding', None),
        'uid_attr': getattr(obj, 'uid', None),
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
