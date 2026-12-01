import sys
import tempfile
import os
from unittest.mock import patch, MagicMock

def probe_01_multiple_o2o_no_parent_link():
    """O02: Error raised when no OneToOneField has parent_link=True.
    O06: Should not raise error when at least one has parent_link=True.
    O07: Error only when zero parent_link fields exist.
    """
    # Simulate model definition with two OneToOneFields, neither with parent_link=True
    # We'll use Django's model creation machinery to trigger setup_pk logic
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
    
    # Try to access _meta to trigger setup (which calls setup_pk)
    try:
        # This will trigger the problematic code path in options._prepare()
        _ = Picking._meta.pk
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_02_multiple_o2o_first_has_parent_link():
    """O04: Works correctly when exactly one OneToOneField with parent_link=True exists first.
    O05: Should scan all fields regardless of declaration order.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
    
    try:
        _ = Picking._meta.pk
        return "pk_set_correctly"
    except Exception as e:
        return type(e).__name__

def probe_03_multiple_o2o_second_has_parent_link():
    """O01: Should work regardless of declaration order.
    O04: Existing MTI behavior preserved when exactly one parent_link field exists.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
    
    try:
        _ = Picking._meta.pk
        return "pk_set_correctly"
    except Exception as e:
        return type(e).__name__

def probe_04_multiple_o2o_both_have_parent_link():
    """O03: Should identify parent link by examining all OneToOneFields with parent_link=True.
    O06: Should use field with parent_link=True without raising error.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', parent_link=True, on_delete=models.PROTECT)
    
    try:
        _ = Picking._meta.pk
        return "pk_set_correctly"
    except Exception as e:
        return type(e).__name__

def probe_05_multiple_o2o_both_no_parent_link():
    """O02: Error should be raised when no OneToOneField has parent_link=True.
    O07: Error only when zero parent_link fields exist.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
    
    try:
        _ = Picking._meta.pk
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_06_abstract_model_with_o2o():
    """PRESERVE: Abstract models should not trigger the parent_link validation.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class AbstractBase(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        
        class Meta:
            abstract = True
    
    try:
        _ = AbstractBase._meta.pk
        return "abstract_no_error"
    except Exception as e:
        return type(e).__name__

def probe_07_proxy_model_with_o2o():
    """PRESERVE: Proxy models should not trigger the parent_link validation.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Base(models.Model):
        pass
    
    class Proxy(Base):
        class Meta:
            proxy = True
    
    try:
        _ = Proxy._meta.pk
        return "proxy_no_error"
    except Exception as e:
        return type(e).__name__

def probe_08_single_o2o_with_parent_link():
    """PRESERVE: Single OneToOneField with parent_link=True should work.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
    
    try:
        _ = Picking._meta.pk
        return "single_o2o_works"
    except Exception as e:
        return type(e).__name__

def probe_09_multiple_o2o_first_no_parent_link_second_yes():
    """O01 [A vs C vs D]: Different patches handle ordering differently.
    When first field has no parent_link and second has parent_link=True,
    patches may differ in which field is selected as parent link.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', parent_link=True, on_delete=models.PROTECT)
    
    try:
        pk_field = Picking._meta.pk
        if pk_field and hasattr(pk_field, 'remote_field') and hasattr(pk_field.remote_field, 'parent_link'):
            return "pk_is_origin" if pk_field.name == 'origin' else "pk_is_document_ptr"
        return "pk_not_found"
    except Exception as e:
        return type(e).__name__

def probe_10_multiple_o2o_first_yes_second_no():
    """O01 [A vs C vs D]: Different patches handle ordering differently.
    When first field has parent_link=True and second doesn't, patches may differ
    in whether they override or keep the first field.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        origin = models.OneToOneField(Document, related_name='picking', parent_link=True, on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
    
    try:
        pk_field = Picking._meta.pk
        if pk_field and hasattr(pk_field, 'name'):
            return f"pk_name_{pk_field.name}"
        return "pk_not_found"
    except Exception as e:
        return type(e).__name__

def probe_11_multiple_o2o_same_parent_model():
    """O03 [B vs others]: Patch B raises FieldError for multiple parent_link fields to same model.
    Others may handle this differently.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        ptr1 = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='ptr1')
        ptr2 = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='ptr2')
    
    try:
        _ = Picking._meta.pk
        return "multiple_parent_links_allowed"
    except Exception as e:
        return type(e).__name__

def probe_12_o2o_with_swapped_model():
    """PRESERVE: Swapped models should not break the logic.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(
            'self', 
            on_delete=models.CASCADE, 
            parent_link=True, 
            related_name='+'
        )
    
    try:
        _ = Picking._meta.pk
        return "swapped_model_handled"
    except Exception as e:
        return type(e).__name__

def probe_13_multiple_o2o_different_parent_models():
    """O05: Should scan all fields to find any OneToOneField with parent_link=True.
    Tests with different parent models to ensure scanning works.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class OtherDocument(models.Model):
        pass
    
    class Picking(models.Model):
        doc_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
        other_doc_ptr = models.OneToOneField(OtherDocument, on_delete=models.CASCADE, parent_link=True, related_name='picking')
    
    try:
        pk_field = Picking._meta.pk
        if pk_field and hasattr(pk_field, 'name'):
            return f"different_parents_{pk_field.name}"
        return "pk_not_found"
    except Exception as e:
        return type(e).__name__

def probe_14_concrete_parent_with_o2o():
    """O04: Concrete parent classes should be handled correctly.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Base(models.Model):
        pass
    
    class Picking(Base):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
    
    try:
        _ = Picking._meta.pk
        return "concrete_parent_handled"
    except Exception as e:
        return type(e).__name__

def probe_15_multiple_o2o_one_parent_link_one_not():
    """O06 [A vs C vs D]: Different patches may handle mixed cases differently.
    When one field has parent_link=True and another doesn't, patches may differ
    in whether they use the parent_link field or raise an error.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', parent_link=True, on_delete=models.PROTECT)
    
    try:
        pk_field = Picking._meta.pk
        if pk_field and hasattr(pk_field, 'name'):
            return f"mixed_case_{pk_field.name}"
        return "pk_not_found"
    except Exception as e:
        return type(e).__name__

def probe_16_abstract_base_with_o2o():
    """O04: Abstract base classes with parent_link should work.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class AbstractBase(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        
        class Meta:
            abstract = True
    
    class ConcreteChild(AbstractBase):
        pass
    
    try:
        _ = ConcreteChild._meta.pk
        return "abstract_base_works"
    except Exception as e:
        return type(e).__name__

def probe_17_multiple_o2o_both_with_parent_link_different_models():
    """O03: Should handle multiple parent_link fields to different models.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class OtherDocument(models.Model):
        pass
    
    class Picking(models.Model):
        doc_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='picking_doc')
        other_doc_ptr = models.OneToOneField(OtherDocument, on_delete=models.CASCADE, parent_link=True, related_name='picking_other')
    
    try:
        pk_field = Picking._meta.pk
        if pk_field and hasattr(pk_field, 'name'):
            return f"different_models_{pk_field.name}"
        return "pk_not_found"
    except Exception as e:
        return type(e).__name__

def probe_18_o2o_with_custom_manager():
    """PRESERVE: Custom managers should not interfere with parent_link detection.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class PickingManager(models.Manager):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        objects = PickingManager()
    
    try:
        _ = Picking._meta.pk
        return "custom_manager_handled"
    except Exception as e:
        return type(e).__name__

def probe_19_multiple_o2o_one_parent_link_inherited():
    """O04: Inherited parent_link fields should be detected.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Base(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
    
    class Picking(Base):
        pass
    
    try:
        _ = Picking._meta.pk
        return "inherited_parent_link_works"
    except Exception as e:
        return type(e).__name__

def probe_20_o2o_with_related_name_plus():
    """O02: Related name '+' should not affect parent_link detection.
    """
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='+', on_delete=models.PROTECT)
    
    try:
        _ = Picking._meta.pk
        return "related_name_plus_handled"
    except Exception as e:
        return type(e).__name__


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
