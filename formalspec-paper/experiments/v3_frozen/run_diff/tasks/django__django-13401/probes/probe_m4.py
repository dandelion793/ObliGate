def probe_01_abstract_field_equality_different_models():
    """O01: Field instances from different models should compare unequal even with same creation_counter.
    Tests the core issue: abstract base class fields on different concrete models.
    """
    from django.db import models
    
    class A(models.Model):
        class Meta:
            abstract = True
        myfield = models.IntegerField()
    
    class B(A):
        pass
    
    class C(A):
        pass
    
    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    
    return field_b == field_c


def probe_02_abstract_field_equality_same_model():
    """O02: Field instances from same model with same creation_counter should compare equal.
    Tests that fields on the same model still compare equal as before.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
        field2 = models.IntegerField()
    
    field1 = A._meta.get_field('field1')
    field2 = A._meta.get_field('field2')
    
    # They have different creation_counters, so test same field twice
    field_a = A._meta.get_field('field1')
    field_b = A._meta.get_field('field1')
    
    return field_a == field_b


def probe_03_field_hash_different_models():
    """O03: __hash__ should return different values for fields from different models with same creation_counter.
    O03 [A vs C]: Patch A uses (creation_counter, self.model) while Patch C uses (creation_counter, getattr(self, 'model', None))
    """
    from django.db import models
    
    class A(models.Model):
        class Meta:
            abstract = True
        myfield = models.IntegerField()
    
    class B(A):
        pass
    
    class C(A):
        pass
    
    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    
    return (hash(field_b), hash(field_c))


def probe_04_field_lt_different_models():
    """O04: __lt__ should compare first by creation_counter then by model identity.
    O04 [A vs B vs C vs D]: Different patches use different tiebreakers (model name strings, id(), etc.)
    """
    from django.db import models
    
    class A(models.Model):
        class Meta:
            abstract = True
        myfield = models.IntegerField()
    
    class B(A):
        pass
    
    class C(A):
        pass
    
    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    
    return (field_b < field_c, field_c < field_b)


def probe_05_field_lt_same_model_stability():
    """O05: Existing behavior preserved for same-model fields - should order by creation_counter only.
    PRESERVE: This tests that ordering within same model is unchanged.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
        field2 = models.IntegerField()
        field3 = models.IntegerField()
    
    fields = [A._meta.get_field('field1'), A._meta.get_field('field2'), A._meta.get_field('field3')]
    # Sort and check order matches field definition order
    sorted_fields = sorted(fields)
    names = [f.name for f in sorted_fields]
    
    return names


def probe_06_field_equality_no_model_attribute():
    """O01/O02/O06: Fields without model attribute should be handled consistently.
    O01 [A vs B vs C vs D]: Different patches handle missing 'model' attribute differently (hasattr vs getattr, None handling).
    """
    from django.db import models
    
    # Create a field without attaching it to a model
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    
    # These fields won't have 'model' attribute yet
    has_model1 = hasattr(field1, 'model')
    has_model2 = hasattr(field2, 'model')
    
    return (has_model1, has_model2, field1 == field2)


def probe_07_field_hash_no_model_attribute():
    """O03: Hash behavior for fields without model attribute.
    O03 [A vs B vs C vs D]: Different patches handle hashing of fields without model differently.
    """
    from django.db import models
    
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    
    # Check if they have model attribute and their hashes
    has_model1 = hasattr(field1, 'model')
    has_model2 = hasattr(field2, 'model')
    
    return (has_model1, has_model2, hash(field1) == hash(field2))


def probe_08_field_lt_no_model_attribute():
    """O04: __lt__ behavior for fields without model attribute.
    O04 [A vs B vs C vs D]: Different tiebreaking strategies when model is missing.
    """
    from django.db import models
    
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    
    has_model1 = hasattr(field1, 'model')
    has_model2 = hasattr(field2, 'model')
    
    try:
        result = field1 < field2
    except Exception as e:
        result = f"ERROR: {type(e).__name__}"
    
    return (has_model1, has_model2, result)


def probe_09_field_equality_mixed_model_status():
    """O01/O06: One field has model, other doesn't - should be unequal.
    O01 [A vs B vs C vs D]: Different patches handle mixed model presence differently.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
    
    # Get field from model
    field_with_model = A._meta.get_field('field1')
    # Create field without model
    field_without_model = models.IntegerField()
    
    return field_with_model == field_without_model


def probe_10_field_hash_mixed_model_status():
    """O03: Hash for mixed model status fields.
    O03 [A vs B vs C vs D]: Different hashing approaches for mixed cases.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
    
    field_with_model = A._meta.get_field('field1')
    field_without_model = models.IntegerField()
    
    return (hash(field_with_model), hash(field_without_model))


def probe_11_field_lt_mixed_model_status():
    """O04: __lt__ for mixed model status fields.
    O04 [A vs B vs C vs D]: Different ordering strategies when one has model and one doesn't.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
    
    field_with_model = A._meta.get_field('field1')
    field_without_model = models.IntegerField()
    
    try:
        lt_result = field_without_model < field_with_model
        gt_result = field_with_model < field_without_model
    except Exception as e:
        lt_result = gt_result = f"ERROR: {type(e).__name__}"
    
    return (lt_result, gt_result)


def probe_12_field_set_deduplication_abstract():
    """O01/O06: Set deduplication behavior with abstract model fields.
    This is the original motivating example from the change request.
    """
    from django.db import models
    
    class A(models.Model):
        class Meta:
            abstract = True
        myfield = models.IntegerField()
    
    class B(A):
        pass
    
    class C(A):
        pass
    
    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    
    field_set = {field_b, field_c}
    
    return len(field_set)


def probe_13_field_equality_concrete_inheritance():
    """O01/O06: Fields from concrete inheritance hierarchy.
    Tests fields from parent and child classes (not abstract).
    """
    from django.db import models
    
    class Parent(models.Model):
        parent_field = models.IntegerField()
    
    class Child(Parent):
        child_field = models.IntegerField()
    
    parent_field = Parent._meta.get_field('parent_field')
    child_field = Child._meta.get_field('parent_field')  # inherited field
    
    return parent_field == child_field


def probe_14_field_hash_concrete_inheritance():
    """O03: Hash for fields from concrete inheritance.
    O03 [A vs C]: Different patches may hash inherited fields differently.
    """
    from django.db import models
    
    class Parent(models.Model):
        parent_field = models.IntegerField()
    
    class Child(Parent):
        child_field = models.IntegerField()
    
    parent_field = Parent._meta.get_field('parent_field')
    child_field = Child._meta.get_field('parent_field')
    
    return (hash(parent_field), hash(child_field))


def probe_15_field_lt_concrete_inheritance():
    """O04: __lt__ for fields from concrete inheritance.
    O04 [A vs B vs C vs D]: Different tiebreakers for inherited fields.
    """
    from django.db import models
    
    class Parent(models.Model):
        parent_field = models.IntegerField()
    
    class Child(Parent):
        child_field = models.IntegerField()
    
    parent_field = Parent._meta.get_field('parent_field')
    child_field = Child._meta.get_field('parent_field')
    
    return (parent_field < child_field, child_field < parent_field)


def probe_16_field_equality_same_creation_counter():
    """O01/O02: Fields with identical creation_counter values (edge case).
    Tests behavior when creation_counter is forced to be same.
    """
    from django.db import models
    
    # Manually set creation_counter to same value
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    field1.creation_counter = 42
    field2.creation_counter = 42
    
    # Neither has model yet
    return field1 == field2


def probe_17_field_hash_same_creation_counter():
    """O03: Hash for fields with same creation_counter but different model status.
    O03 [A vs B vs C vs D]: Different patches handle this edge case differently.
    """
    from django.db import models
    
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    field1.creation_counter = 42
    field2.creation_counter = 42
    
    # Give one a model
    class A(models.Model):
        pass
    
    # Attach field2 to model
    A.add_to_class('test_field', field2)
    
    return (hash(field1), hash(field2))


def probe_18_field_lt_same_creation_counter():
    """O04: __lt__ for fields with same creation_counter.
    O04 [A vs B vs C vs D]: Different tiebreakers used when creation_counter matches.
    """
    from django.db import models
    
    field1 = models.IntegerField()
    field2 = models.IntegerField()
    field1.creation_counter = 42
    field2.creation_counter = 42
    
    # Give one a model
    class A(models.Model):
        pass
    
    A.add_to_class('test_field', field2)
    
    try:
        result = field1 < field2
    except Exception as e:
        result = f"ERROR: {type(e).__name__}"
    
    return result


def probe_19_preserve_field_ordering_same_model():
    """PRESERVE: Field ordering within same model must be preserved.
    Tests that get_fields() returns fields in expected order.
    """
    from django.db import models
    
    class A(models.Model):
        z_field = models.IntegerField()
        a_field = models.IntegerField()
        m_field = models.IntegerField()
    
    # Get all fields and check their creation_counter order
    fields = A._meta.get_fields()
    names = [f.name for f in fields]
    
    # The order should be by creation_counter, which follows definition order
    return names


def probe_20_preserve_field_equality_same_instance():
    """PRESERVE: Same field instance should always compare equal to itself.
    Basic sanity check for equality contract.
    """
    from django.db import models
    
    class A(models.Model):
        field1 = models.IntegerField()
    
    field = A._meta.get_field('field1')
    
    return field == field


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
