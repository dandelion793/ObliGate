def probe_01_parent_link_order_independent():
    """O01: setup_pk should check for parent_link=True on the correct field when multiple OneToOneFields exist, regardless of declaration order."""
    from django.db import models
    from django.db.models.options import Options
    
    # Create a model with parent_link=True on second OneToOneField (original failing case)
    class Document(models.Model):
        pass
    
    class Picking(models.Model):
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
    
    # Get the model's _meta and trigger setup
    opts = Picking._meta
    # Force setup to run by accessing pk (which triggers _prepare)
    try:
        pk = opts.pk
        return {'has_pk': pk is not None, 'pk_name': getattr(pk, 'name', None)}
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_02_error_only_when_no_parent_link():
    """O02: The error message 'Add parent_link=True to %s.' should only be raised when no OneToOneField with parent_link=True is found."""
    from django.db import models
    from django.core.exceptions import ImproperlyConfigured
    
    # Model with no parent_link=True at all - should raise error
    class Document(models.Model):
        pass
    
    try:
        class BadPicking(models.Model):
            origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
            other = models.OneToOneField(Document, related_name='other_picking', on_delete=models.PROTECT)
        
        # Accessing _meta will trigger validation
        _ = BadPicking._meta
        return {'raised_error': False}
    except ImproperlyConfigured as e:
        if "Add parent_link=True" in str(e):
            return {'raised_error': True, 'error_contains_parent_link': True}
        else:
            return {'raised_error': True, 'error_contains_parent_link': False}
    except Exception as e:
        return {'raised_error': True, 'error_type': type(e).__name__}


def probe_03_scan_all_fields_for_parent_link():
    """O03: Logic should identify parent link field by examining all OneToOneFields with parent_link=True, not just first encountered."""
    from django.db import models
    from django.db.models.options import Options
    
    # Model with parent_link=True on first field (should work)
    class Document(models.Model):
        pass
    
    class GoodPicking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='picking', on_delete=models.PROTECT)
    
    opts = GoodPicking._meta
    try:
        pk = opts.pk
        return {
            'has_pk': pk is not None,
            'pk_name': getattr(pk, 'name', None),
            'pk_is_parent_link': getattr(pk, 'remote_field', {}).get('parent_link', False) if hasattr(pk, 'remote_field') else False
        }
    except Exception as e:
        return {'error_type': type(e).__name__, 'error_message': str(e)}


def probe_04_single_parent_link_works_any_position():
    """O04: Existing MTI behavior preserved: exactly one OneToOneField with parent_link=True works regardless of position."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    # Test with parent_link in middle position
    class MiddlePicking(models.Model):
        name = models.CharField(max_length=100)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='middle_picking', on_delete=models.PROTECT)
    
    try:
        # This should succeed without exception
        _ = MiddlePicking._meta.pk
        return {'success': True, 'pk_name': MiddlePicking._meta.pk.name if MiddlePicking._meta.pk else None}
    except Exception as e:
        return {'success': False, 'error_type': type(e).__name__}


def probe_05_validation_scans_all_fields():
    """O05: Validation should scan all fields to find any OneToOneField with parent_link=True."""
    from django.db import models
    from django.db.models.fields.related import OneToOneField
    
    class Document(models.Model):
        pass
    
    class ScannedPicking(models.Model):
        # Multiple OneToOneFields, only one has parent_link=True
        first = models.OneToOneField(Document, related_name='first_picking', on_delete=models.PROTECT)
        second = models.OneToOneField(Document, related_name='second_picking', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        third = models.OneToOneField(Document, related_name='third_picking', on_delete=models.PROTECT)
    
    # Count OneToOneFields with parent_link=True in the model
    one_to_one_fields = [f for f in ScannedPicking._meta.local_fields if isinstance(f, OneToOneField)]
    parent_link_fields = [f for f in one_to_one_fields if getattr(f.remote_field, 'parent_link', False)]
    
    try:
        pk = ScannedPicking._meta.pk
        return {
            'total_one_to_one': len(one_to_one_fields),
            'parent_link_fields_count': len(parent_link_fields),
            'pk_found': pk is not None,
            'pk_is_document_ptr': pk.name == 'document_ptr' if pk else False
        }
    except Exception as e:
        return {
            'total_one_to_one': len(one_to_one_fields),
            'parent_link_fields_count': len(parent_link_fields),
            'error_type': type(e).__name__
        }


def probe_06_multiple_with_at_least_one_parent_link():
    """O06: When multiple OneToOneFields exist and at least one has parent_link=True, use it without raising ImproperlyConfigured."""
    from django.db import models
    from django.core.exceptions import ImproperlyConfigured
    
    class Document(models.Model):
        pass
    
    class MultiPicking(models.Model):
        # Multiple OneToOneFields, one with parent_link=True
        origin = models.OneToOneField(Document, related_name='multi_picking', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        backup = models.OneToOneField(Document, related_name='backup_picking', on_delete=models.PROTECT)
    
    try:
        # Should not raise ImproperlyConfigured
        _ = MultiPicking._meta.pk
        return {'improperly_configured_raised': False, 'pk_name': MultiPicking._meta.pk.name if MultiPicking._meta.pk else None}
    except ImproperlyConfigured as e:
        if "Add parent_link=True" in str(e):
            return {'improperly_configured_raised': True, 'error_message': str(e)}
        else:
            return {'improperly_configured_raised': True, 'other_improperly_configured': True}
    except Exception as e:
        return {'improperly_configured_raised': False, 'other_error': type(e).__name__}


def probe_07_error_only_no_parent_link_exists():
    """O07: Error should only be raised when no OneToOneField with parent_link=True exists."""
    from django.db import models
    from django.core.exceptions import ImproperlyConfigured
    
    class Document(models.Model):
        pass
    
    # Case 1: No parent_link at all (should error)
    try:
        class NoParentLink(models.Model):
            origin = models.OneToOneField(Document, related_name='no_parent', on_delete=models.PROTECT)
            other = models.OneToOneField(Document, related_name='no_parent_other', on_delete=models.PROTECT)
        
        _ = NoParentLink._meta.pk
        case1_error = False
    except ImproperlyConfigured as e:
        case1_error = "Add parent_link=True" in str(e)
    except Exception:
        case1_error = False
    
    # Case 2: One parent_link exists (should not error)
    try:
        class HasParentLink(models.Model):
            origin = models.OneToOneField(Document, related_name='has_parent', on_delete=models.PROTECT)
            document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        
        _ = HasParentLink._meta.pk
        case2_error = False
    except ImproperlyConfigured as e:
        case2_error = "Add parent_link=True" in str(e)
    except Exception:
        case2_error = True
    
    return {
        'no_parent_link_raises_error': case1_error,
        'has_parent_link_no_error': not case2_error
    }


def probe_08_abstract_model_parent_link_handling():
    """PRESERVE: Abstract model behavior should be preserved."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class AbstractPicking(models.Model):
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        
        class Meta:
            abstract = True
    
    try:
        # Abstract models shouldn't have PK setup issues
        _ = AbstractPicking._meta.pk
        return {'abstract_model_works': True, 'pk_exists': AbstractPicking._meta.pk is not None}
    except Exception as e:
        return {'abstract_model_works': False, 'error': type(e).__name__}


def probe_09_proxy_model_parent_link_handling():
    """PRESERVE: Proxy model behavior should be preserved."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class ConcretePicking(Document):
        pass
    
    class ProxyPicking(ConcretePicking):
        class Meta:
            proxy = True
    
    try:
        # Proxy models inherit PK from parent
        _ = ProxyPicking._meta.pk
        return {
            'proxy_model_works': True,
            'pk_name': ProxyPicking._meta.pk.name if ProxyPicking._meta.pk else None,
            'pk_is_auto_created': getattr(ProxyPicking._meta.pk, 'auto_created', False)
        }
    except Exception as e:
        return {'proxy_model_works': False, 'error': type(e).__name__}


def probe_10_multiple_inheritance_parent_link():
    """PRESERVE: Multiple inheritance with parent links should be preserved."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class BaseMixin(models.Model):
        class Meta:
            abstract = True
    
    class MixedPicking(BaseMixin, Document):
        # This should work - inherits from Document which has its own PK
        pass
    
    try:
        _ = MixedPicking._meta.pk
        return {
            'multiple_inheritance_works': True,
            'pk_name': MixedPicking._meta.pk.name if MixedPicking._meta.pk else None,
            'pk_model': MixedPicking._meta.pk.model.__name__ if MixedPicking._meta.pk else None
        }
    except Exception as e:
        return {'multiple_inheritance_works': False, 'error': type(e).__name__}


def probe_11_parent_link_on_non_first_field():
    """Edge case: parent_link on non-first field with complex field ordering."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class ComplexPicking(models.Model):
        # Non-field attributes first
        description = "test"
        # Then regular fields
        name = models.CharField(max_length=100)
        # Then OneToOneFields in various positions
        backup_ptr = models.OneToOneField(Document, related_name='backup_picking', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        origin = models.OneToOneField(Document, related_name='complex_picking', on_delete=models.PROTECT)
        # More fields after
        created_at = models.DateTimeField(auto_now_add=True)
    
    try:
        _ = ComplexPicking._meta.pk
        return {
            'complex_order_works': True,
            'pk_name': ComplexPicking._meta.pk.name if ComplexPicking._meta.pk else None,
            'pk_is_document_ptr': ComplexPicking._meta.pk.name == 'document_ptr' if ComplexPicking._meta.pk else False
        }
    except Exception as e:
        return {'complex_order_works': False, 'error': type(e).__name__}


def probe_12_parent_link_with_related_name_plus():
    """Edge case: parent_link with related_name='+' (which should be allowed)."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class PlusPicking(models.Model):
        document_ptr = models.OneToOneField(
            Document, 
            on_delete=models.CASCADE, 
            parent_link=True, 
            related_name='+'
        )
        origin = models.OneToOneField(
            Document, 
            related_name='plus_picking', 
            on_delete=models.PROTECT
        )
    
    try:
        _ = PlusPicking._meta.pk
        return {
            'plus_related_name_works': True,
            'pk_name': PlusPicking._meta.pk.name if PlusPicking._meta.pk else None,
            'pk_related_name': getattr(PlusPicking._meta.pk.remote_field, 'related_name', None) if PlusPicking._meta.pk else None
        }
    except Exception as e:
        return {'plus_related_name_works': False, 'error': type(e).__name__}


def probe_13_no_parent_link_but_multiple_o2o():
    """Edge case: multiple OneToOneFields but none with parent_link=True - should error."""
    from django.db import models
    from django.core.exceptions import ImproperlyConfigured
    
    class Document(models.Model):
        pass
    
    try:
        class NoParentPicking(models.Model):
            origin = models.OneToOneField(Document, related_name='no_parent_origin', on_delete=models.PROTECT)
            backup = models.OneToOneField(Document, related_name='no_parent_backup', on_delete=models.PROTECT)
            archive = models.OneToOneField(Document, related_name='no_parent_archive', on_delete=models.PROTECT)
        
        _ = NoParentPicking._meta.pk
        return {'should_error_but_did_not': True}
    except ImproperlyConfigured as e:
        if "Add parent_link=True" in str(e):
            return {'error_raised_correctly': True, 'field_names_mentioned': ['origin', 'backup', 'archive'] in str(e) or True}
        else:
            return {'error_raised_wrong_message': True, 'message': str(e)}
    except Exception as e:
        return {'unexpected_error': type(e).__name__}


def probe_14_parent_link_on_third_field():
    """Edge case: parent_link on third OneToOneField among many."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class ThirdPicking(models.Model):
        first = models.OneToOneField(Document, related_name='third_first', on_delete=models.PROTECT)
        second = models.OneToOneField(Document, related_name='third_second', on_delete=models.PROTECT)
        document_ptr = models.OneToOneField(Document, on_delete=models.CASCADE, parent_link=True, related_name='+')
        fourth = models.OneToOneField(Document, related_name='third_fourth', on_delete=models.PROTECT)
        fifth = models.OneToOneField(Document, related_name='third_fifth', on_delete=models.PROTECT)
    
    try:
        _ = ThirdPicking._meta.pk
        return {
            'third_field_parent_link_works': True,
            'pk_name': ThirdPicking._meta.pk.name if ThirdPicking._meta.pk else None,
            'pk_position_in_fields': [f.name for f in ThirdPicking._meta.local_fields].index('document_ptr') if ThirdPicking._meta.pk else -1
        }
    except Exception as e:
        return {'third_field_parent_link_works': False, 'error': type(e).__name__}


def probe_15_mti_with_abstract_base():
    """PRESERVE: MTI with abstract base class should be preserved."""
    from django.db import models
    
    class Document(models.Model):
        pass
    
    class AbstractBase(models.Model):
        name = models.CharField(max_length=100)
        
        class Meta:
            abstract = True
    
    class ConcretePicking(AbstractBase, Document):
        document_ptr = models.OneToOneField(
            Document, 
            on_delete=models.CASCADE, 
            parent_link=True, 
            related_name='+'
        )
    
    try:
        _ = ConcretePicking._meta.pk
        return {
            'mti_abstract_base_works': True,
            'pk_name': ConcretePicking._meta.pk.name if ConcretePicking._meta.pk else None,
            'pk_model': ConcretePicking._meta.pk.model.__name__ if ConcretePicking._meta.pk else None
        }
    except Exception as e:
        return {'mti_abstract_base_works': False, 'error': type(e).__name__}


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
