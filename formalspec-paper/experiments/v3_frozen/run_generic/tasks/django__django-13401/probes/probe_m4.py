def probe_01_eq_different_models():
    """O01: __eq__ returns False when comparing Field instances from different models, same creation_counter"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        pass

    class C(A):
        pass

    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    return field_b == field_c


def probe_02_eq_same_model_same_counter():
    """O02: __eq__ returns True when comparing Field instances from same model with same creation_counter"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        myfield1 = IntegerField()
        myfield2 = IntegerField()  # Will have different creation_counter, so we need same field instance

    # Get the same field twice (not possible directly, so use identity comparison via set behavior)
    # Instead, create two identical fields on same model and ensure they compare equal
    # But note: each field gets unique creation_counter, so we need to test field identity
    # Actually, the requirement is about same model + same creation_counter - but Django doesn't allow duplicate creation_counter
    # So we test that field equals itself
    field_a1 = A._meta.get_field('myfield1')
    return field_a1 == field_a1


def probe_03_hash_different_models():
    """O03: __hash__ returns different hash values for Field instances from different models with same creation_counter"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        pass

    class C(A):
        pass

    field_b = B._meta.get_field('myfield')
    field_c = C._meta.get_field('myfield')
    return (hash(field_b), hash(field_c))


def probe_04_lt_ordering_stability():
    """O04: __lt__ compares first by creation_counter, then by model identity"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        field1 = IntegerField()
        field2 = IntegerField()

    class C(A):
        field1 = IntegerField()
        field2 = IntegerField()

    # Get fields with same creation_counter order (field1 before field2 in both)
    b_field1 = B._meta.get_field('field1')
    b_field2 = B._meta.get_field('field2')
    c_field1 = C._meta.get_field('field1')
    c_field2 = C._meta.get_field('field2')

    # Within same model: field1 < field2 should be True
    same_model_order = b_field1 < b_field2

    # Cross-model: compare field1 from B vs field1 from C - should depend on model identity if creation_counter same
    # But creation_counter is per-class, so they'll have different counters. We need to check ordering stability.
    # Instead, verify that fields from same model maintain relative order
    b_fields = [b_field1, b_field2]
    c_fields = [c_field1, c_field2]
    b_sorted = sorted(b_fields)
    c_sorted = sorted(c_fields)
    
    # Check if original order is preserved in sorted result
    b_preserved = (b_sorted[0] is b_field1 and b_sorted[1] is b_field2)
    c_preserved = (c_sorted[0] is c_field1 and c_sorted[1] is c_field2)
    return (same_model_order, b_preserved, c_preserved)


def probe_05_eq_same_model_preserve():
    """PRESERVE: __eq__ behavior preserved for same-model fields (based on creation_counter)"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        field1 = IntegerField()
        field2 = IntegerField()
        field3 = IntegerField()

    f1 = A._meta.get_field('field1')
    f2 = A._meta.get_field('field2')
    f3 = A._meta.get_field('field3')
    
    # Fields from same model should compare based on creation_counter
    # Since field1 created first, field2 second, field3 third
    # They should not be equal to each other
    return (f1 == f2, f1 == f3, f2 == f3)


def probe_06_eq_different_models_not_equal():
    """O06: Field instances from different models not considered equal even with same field class and parameters"""
    from django.db import models
    from django.db.models.fields import IntegerField, CharField

    class A(models.Model):
        class Meta:
            abstract = True
        myint = IntegerField()
        mychar = CharField(max_length=10)

    class B(A):
        pass

    class C(A):
        pass

    b_int = B._meta.get_field('myint')
    c_int = C._meta.get_field('myint')
    b_char = B._meta.get_field('mychar')
    c_char = C._meta.get_field('mychar')
    
    return (b_int == c_int, b_char == c_char)


def probe_07_ordering_within_model():
    """O07: Field ordering within same model preserved (e.g., B._meta.get_fields() order)"""
    from django.db import models
    from django.db.models.fields import IntegerField, CharField

    class B(models.Model):
        field1 = IntegerField()
        field2 = CharField(max_length=10)
        field3 = IntegerField()

    # Get fields in order of definition
    fields = B._meta.get_fields()
    # Extract field names in order
    field_names = [f.name for f in fields if hasattr(f, 'name') and not f.name.startswith('_')]
    return field_names


def probe_08_hash_same_model_same_counter():
    """PRESERVE: __hash__ behavior preserved for same-model fields (based on creation_counter)"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        field1 = IntegerField()
        field2 = IntegerField()

    f1 = A._meta.get_field('field1')
    f2 = A._meta.get_field('field2')
    
    # Hashes should be different for different fields in same model
    return (hash(f1), hash(f2))


def probe_09_eq_abstract_base_fields():
    """O01/O06: Fields from abstract base classes in different concrete models compare unequal"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class Base(models.Model):
        class Meta:
            abstract = True
        base_field = IntegerField()

    class ModelA(Base):
        pass

    class ModelB(Base):
        pass

    a_field = ModelA._meta.get_field('base_field')
    b_field = ModelB._meta.get_field('base_field')
    
    # They should not be equal despite coming from same abstract base
    return a_field == b_field


def probe_10_set_deduplication():
    """O01/O06: Fields from different models not deduplicated in sets"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        pass

    class C(A):
        pass

    b_field = B._meta.get_field('myfield')
    c_field = C._meta.get_field('myfield')
    
    # Before fix: len({b_field, c_field}) == 1
    # After fix: len({b_field, c_field}) == 2
    return len({b_field, c_field})


def probe_11_lt_cross_model_ordering():
    """O04: __lt__ ordering between fields from different models uses model identity as tiebreaker"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        pass

    class C(A):
        pass

    b_field = B._meta.get_field('myfield')
    c_field = C._meta.get_field('myfield')
    
    # Compare cross-model fields - should be deterministic and based on model identity
    # Since creation_counter may differ, we can't guarantee which is less, but they shouldn't be equal
    # So either b_field < c_field or c_field < b_field, but not both and not equal
    return (b_field < c_field, c_field < b_field)


def probe_12_eq_concrete_vs_abstract():
    """O06: Field from concrete model vs field from abstract model (if accessible)"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class AbstractBase(models.Model):
        class Meta:
            abstract = True
        abstract_field = IntegerField()

    class ConcreteModel(AbstractBase):
        concrete_field = IntegerField()

    # Get field from concrete model that inherits from abstract
    concrete_abstract_field = ConcreteModel._meta.get_field('abstract_field')
    # The abstract base itself doesn't have _meta.get_field, so we can't get it directly
    # Instead, test that the field from concrete model compares unequal to itself from another concrete model
    class AnotherConcrete(AbstractBase):
        another_field = IntegerField()

    another_abstract_field = AnotherConcrete._meta.get_field('abstract_field')
    
    return concrete_abstract_field == another_abstract_field


def probe_13_preserve_lt_same_model():
    """PRESERVE: __lt__ behavior preserved for same-model fields (creation_counter ordering)"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        first = IntegerField()
        second = IntegerField()
        third = IntegerField()

    fields = [A._meta.get_field('first'), A._meta.get_field('second'), A._meta.get_field('third')]
    
    # Check that ordering is by creation_counter: first < second < third
    return (fields[0] < fields[1], fields[1] < fields[2], fields[0] < fields[2])


def probe_14_eq_different_field_types():
    """O06: Fields of different types from different models still compare unequal"""
    from django.db import models
    from django.db.models.fields import IntegerField, CharField

    class A(models.Model):
        class Meta:
            abstract = True
        int_field = IntegerField()

    class B(models.Model):
        class Meta:
            abstract = True
        char_field = CharField(max_length=10)

    class C(A):
        pass

    class D(B):
        pass

    c_int = C._meta.get_field('int_field')
    d_char = D._meta.get_field('char_field')
    
    return c_int == d_char


def probe_15_hash_consistency():
    """PRESERVE: hash() consistency - same object yields same hash"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        field = IntegerField()

    f = A._meta.get_field('field')
    return (hash(f), hash(f))


def probe_16_eq_none_model():
    """Edge case: Field without model attribute (should not happen in normal use, but test robustness)"""
    from django.db.models.fields import IntegerField

    # Create field without attaching to model
    field = IntegerField()
    # It won't have model attribute, so accessing field.model would raise AttributeError
    # But __eq__ should handle this gracefully
    try:
        return field == field
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_17_lt_reflexive():
    """PRESERVE: __lt__ is irreflexive (x < x is always False)"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        field = IntegerField()

    f = A._meta.get_field('field')
    return f < f


def probe_18_eq_transitive():
    """PRESERVE: __eq__ is transitive (if a==b and b==c then a==c) - test with same model"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        f1 = IntegerField()
        f2 = IntegerField()
        f3 = IntegerField()

    f1 = A._meta.get_field('f1')
    f2 = A._meta.get_field('f2')
    f3 = A._meta.get_field('f3')
    
    # They should all be unequal to each other, so transitivity holds vacuously
    # But we can test reflexivity and symmetry
    return (f1 == f1, f1 == f2, f2 == f1)


def probe_19_abstract_field_identity():
    """O01/O06: Multiple inheritance from same abstract base - fields should be unequal"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class Base(models.Model):
        class Meta:
            abstract = True
        base_field = IntegerField()

    class A(Base):
        pass

    class B(Base):
        pass

    class C(A, B):  # Multiple inheritance
        pass

    # C inherits base_field from both A and B, but should have only one instance
    # However, the field from A's lineage vs B's lineage should be the same field
    # So this tests the edge case of multiple inheritance
    try:
        c_field = C._meta.get_field('base_field')
        # We can't easily get fields from A and B separately in this context
        # So instead test that C has the field and it's consistent
        return c_field.name
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_20_eq_subclass_fields():
    """O06: Fields from subclass and grandchild class"""
    from django.db import models
    from django.db.models.fields import IntegerField

    class A(models.Model):
        class Meta:
            abstract = True
        myfield = IntegerField()

    class B(A):
        pass

    class C(B):
        pass

    b_field = B._meta.get_field('myfield')
    c_field = C._meta.get_field('myfield')
    
    return b_field == c_field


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
