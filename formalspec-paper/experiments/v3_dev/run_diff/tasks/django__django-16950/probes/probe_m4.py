import uuid
from django import forms
from django.db import models
from django.contrib.admin import ModelAdmin, StackedInline
from django.forms.models import BaseInlineFormSet, inlineformset_factory
from django.test import TestCase


def probe_01_uuidfield_default_in_inline_formset():
    """O01: BaseInlineFormSet._construct_form should set UUIDField default values when field has callable default and no value provided in form data"""
    # Define test models mimicking the bug report
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset for SubThing with Thing as parent
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    # Create a Thing instance without saving (no pk yet)
    thing = Thing(name="test")
    
    # Create formset with empty POST data (simulating new inline form submission)
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    # Create formset instance
    formset = FormSet(data, instance=thing)
    
    # Check if formset is valid (should be valid if UUID default is applied correctly)
    # The key observation is whether the formset can be validated without error about null UUID
    try:
        is_valid = formset.is_valid()
        # Also check if the form instance has a non-None id after construction
        if formset.forms and len(formset.forms) > 0:
            form_instance = formset.forms[0].instance
            id_value = getattr(form_instance, 'id', None)
            return {'is_valid': is_valid, 'id_value': str(id_value) if id_value else None}
        return {'is_valid': is_valid, 'id_value': None}
    except Exception as e:
        return {'is_valid': False, 'error': str(type(e).__name__)}


def probe_02_non_uuid_field_behavior():
    """O02: BaseInlineFormSet._construct_form should preserve existing behavior for non-UUID fields"""
    # Test with IntegerField default instead of UUIDField
    class Thing(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_count': len(formset.forms) if formset.forms else 0}


def probe_03_explicit_uuid_value_not_overridden():
    """O03: BaseInlineFormSet._construct_form should not override explicitly provided values in form data for UUID fields"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    # Provide explicit UUID in form data
    explicit_uuid = str(uuid.uuid4())
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
        'subthing_set-0-id': explicit_uuid,
    }
    
    formset = FormSet(data, instance=thing)
    if formset.forms and len(formset.forms) > 0:
        form_instance = formset.forms[0].instance
        id_value = getattr(form_instance, 'id', None)
        return {'id_value': str(id_value) if id_value else None, 'explicit_uuid_used': str(id_value) == explicit_uuid}
    return {'id_value': None, 'explicit_uuid_used': False}


def probe_04_admin_inline_handling_before_validation():
    """O04: The admin inline form handling should use the model field's default attribute to populate missing UUIDField values before form validation"""
    # This tests the admin inline behavior specifically
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    class SubThingInline(StackedInline):
        model = SubThing
    
    class ThingAdmin(ModelAdmin):
        inlines = [SubThingInline]
    
    # Get the formset class used by the admin
    admin = ThingAdmin(Thing, None)
    # Get the inline formset factory
    FormSet = admin.get_formset(None, Thing)
    
    # Create instance and formset with empty data
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'errors': formset.errors if not is_valid else []}


def probe_05_regular_modelform_preservation():
    """O05: Behavior must be preserved for existing cases where UUIDField has default=uuid.uuid4 and is used in regular ModelForms"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class ThingForm(forms.ModelForm):
        class Meta:
            model = Thing
            fields = '__all__'
    
    # Test regular ModelForm (not inline)
    form = ThingForm(data={'name': 'test'})
    is_valid = form.is_valid()
    # Check if the form instance gets a UUID when saved
    if is_valid:
        instance = form.save(commit=False)
        id_value = getattr(instance, 'id', None)
        return {'is_valid': is_valid, 'id_value_present': id_value is not None}
    return {'is_valid': is_valid, 'id_value_present': False}


def probe_06_uuidfield_with_non_callable_default():
    """O02: Preserve behavior for UUID fields with non-callable defaults"""
    class Thing(models.Model):
        id = models.UUIDField(default='00000000-0000-0000-0000-000000000000', editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    if formset.forms and len(formset.forms) > 0:
        form_instance = formset.forms[0].instance
        id_value = getattr(form_instance, 'id', None)
        return {'is_valid': is_valid, 'id_value': str(id_value) if id_value else None}
    return {'is_valid': is_valid, 'id_value': None}


def probe_07_foreignkey_to_uuid_field():
    """O01 [B vs others]: Patch B specifically handles foreign key to field_name that is UUIDField"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, to_field='id', on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_errors': formset.errors if not is_valid else []}


def probe_08_initial_none_handling():
    """O04 [C vs D]: Patches C and D change initial=None behavior in InlineForeignKeyField"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    # Empty form data - no initial values provided
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': '',
    }
    
    formset = FormSet(data, instance=thing)
    # Check if the form has initial data set
    if formset.forms and len(formset.forms) > 0:
        form = formset.forms[0]
        # Check if the foreign key field has initial=None or some other value
        fk_field = form.fields.get('thing')
        if fk_field and hasattr(fk_field, 'initial'):
            return {'fk_initial': fk_field.initial}
    return {'fk_initial': None}


def probe_09_auto_field_vs_uuid_field():
    """O01 [A vs others]: Patch A specifically checks for auto_field, which would exclude UUIDField"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_count': len(formset.forms) if formset.forms else 0}


def probe_10_blank_uuid_field():
    """O03 [B vs others]: Patch B sets field value directly on instance, which may affect blank handling"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    # Submit with blank UUID field (though it's not in the form by default)
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    if formset.forms and len(formset.forms) > 0:
        form_instance = formset.forms[0].instance
        id_value = getattr(form_instance, 'id', None)
        return {'id_value_is_none': id_value is None, 'id_type': type(id_value).__name__ if id_value else 'None'}
    return {'id_value_is_none': True, 'id_type': 'None'}


def probe_11_multiple_forms_in_inline():
    """O01: Test with multiple inline forms to ensure consistent behavior"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=2
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '2',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
        'subthing_set-1-name': 'subthing2',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    form_ids = []
    for form in formset.forms:
        id_value = getattr(form.instance, 'id', None)
        form_ids.append(str(id_value) if id_value else None)
    
    return {'is_valid': is_valid, 'form_ids': form_ids}


def probe_12_uuidfield_with_editable_true():
    """PRESERVE: Ensure UUIDField with editable=True still works as before"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=True, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_count': len(formset.forms) if formset.forms else 0}


def probe_13_non_uuid_callable_default():
    """PRESERVE: Ensure other callable defaults (like datetime) still work"""
    from django.utils import timezone
    
    class Thing(models.Model):
        id = models.AutoField(primary_key=True)
        created_at = models.DateTimeField(default=timezone.now, editable=False)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_count': len(formset.forms) if formset.forms else 0}


def probe_14_empty_formset():
    """PRESERVE: Empty formset should still validate"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=0
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '0',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'total_forms': int(data['subthing_set-TOTAL_FORMS'])}


def probe_15_uuidfield_with_null_true():
    """PRESERVE: UUIDField with null=True should still work"""
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, null=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    FormSet = inlineformset_factory(
        Thing, SubThing, fields=('name',), can_delete=False, extra=1
    )
    
    thing = Thing(name="test")
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subthing1',
    }
    
    formset = FormSet(data, instance=thing)
    is_valid = formset.is_valid()
    return {'is_valid': is_valid, 'form_count': len(formset.forms) if formset.forms else 0}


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
