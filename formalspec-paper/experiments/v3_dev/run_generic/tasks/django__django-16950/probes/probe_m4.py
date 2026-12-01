import uuid
from django import forms
from django.db import models
from django.forms.models import BaseInlineFormSet, inlineformset_factory
from django.contrib.admin import ModelAdmin
from django.contrib.admin.options import ModelAdmin as DjangoModelAdmin


def probe_01_uuid_field_callable_default_in_inline_formset():
    """O01: BaseInlineFormSet._construct_form should set UUIDField default values on the form instance when the field has a callable default like uuid.uuid4 and no value is provided in the form data"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset without any initial data
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data (no id provided for Thing)
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    # Create formset with no instance (new Thing)
    formset = FormSet(data, prefix='subthings')
    
    # Check if formset is valid (should be valid if UUID default is applied)
    # We observe whether the formset can be constructed without errors
    # and whether the underlying form has the UUID field populated
    if formset.is_valid():
        # Return True to indicate successful construction/validation
        return True
    else:
        # Return the errors to observe what's happening
        return formset.errors


def probe_02_non_uuid_field_behavior_preserved():
    """O02: BaseInlineFormSet._construct_form should preserve existing behavior for non-UUID fields and fields with non-callable defaults"""
    # Define test models with non-UUID field with non-callable default
    class Thing(models.Model):
        id = models.AutoField(primary_key=True)
        name = models.CharField(max_length=191, default='default_name')
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    # For non-UUID fields with non-callable defaults, the default should NOT be applied automatically
    # in the form construction - it's handled at model level during save
    # We observe the form's initial data for the non-UUID field
    if formset.forms:
        form = formset.forms[0]
        # Check if the non-UUID field's default appears in initial data
        # It shouldn't be set in the form's initial data for non-callable defaults
        return {
            'form_has_initial_for_name': hasattr(form, 'initial') and 'name' in form.initial,
            'form_initial_name': form.initial.get('name') if hasattr(form, 'initial') else None,
        }
    return {'error': 'no_forms'}


def probe_03_explicit_value_not_overridden():
    """O03: BaseInlineFormSet._construct_form should not override explicitly provided values in form data for UUID fields"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create formset data with explicit UUID value
    explicit_uuid = str(uuid.uuid4())
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
        # Note: We're not providing a UUID in the form data for Thing since it's the parent
        # But we need to test that if UUID were provided in a different context, it wouldn't be overridden
        # For inline formsets, the parent UUID isn't in the form data, so we test the child form behavior
        # Instead, we test that the UUID field in the parent model doesn't get overridden when explicitly set
    }
    
    # Since inline formsets don't include parent model fields in their form data,
    # we test the behavior by creating a formset with an existing instance that has a UUID
    # and verify the UUID is preserved
    thing_instance = Thing.objects.create(name='test')
    formset = FormSet(instance=thing_instance, prefix='subthings')
    
    # Check if the formset's instance UUID is preserved
    return {
        'instance_id_exists': hasattr(thing_instance, 'id') and thing_instance.id is not None,
        'instance_id_type': type(thing_instance.id).__name__,
    }


def probe_04_admin_inline_form_handling_uses_default():
    """O04: The admin inline form handling should use the model field's default attribute to populate missing UUIDField values before form validation"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create a custom BaseInlineFormSet to observe _construct_form behavior
    class TestInlineFormSet(BaseInlineFormSet):
        def _construct_form(self, i, **kwargs):
            # Capture what happens during form construction
            form = super()._construct_form(i, **kwargs)
            # Return some observation about the form's state
            return form
    
    # Create formset factory using our custom formset
    FormSet = inlineformset_factory(
        Thing, 
        SubThing, 
        formset=TestInlineFormSet,
        fields=('name',), 
        extra=1
    )
    
    # Create formset with no data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    # Observe if the formset can be constructed and validated
    # This tests whether the UUID default is applied before validation
    return {
        'formset_is_valid': formset.is_valid(),
        'formset_errors': formset.errors,
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_05_regular_modelform_behavior_preserved():
    """PRESERVE: The behavior must be preserved for existing cases where UUIDField has default=uuid.uuid4 and is used in regular ModelForms (not inlines)"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    # Create a regular ModelForm (not inline)
    class ThingForm(forms.ModelForm):
        class Meta:
            model = Thing
            fields = '__all__'
    
    # Create form with no data
    form = ThingForm()
    
    # Check if the UUID field has a default value in the form's initial data
    # For regular ModelForms, UUIDField with callable default should appear in initial
    return {
        'form_has_uuid_field': 'id' in form.fields,
        'id_field_initial': form.fields['id'].initial if 'id' in form.fields else None,
        'id_field_widget': type(form.fields['id'].widget).__name__ if 'id' in form.fields else None,
    }


def probe_06_uuid_field_with_none_default():
    """O02: BaseInlineFormSet._construct_form should preserve existing behavior for fields with non-callable defaults (None)"""
    # Define test models with UUIDField having None default
    class Thing(models.Model):
        id = models.UUIDField(default=None, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'formset_errors': formset.errors,
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_07_uuid_field_with_string_default():
    """O02: BaseInlineFormSet._construct_form should preserve existing behavior for fields with non-callable defaults (string)"""
    # Define test models with UUIDField having string default (invalid but tests behavior)
    class Thing(models.Model):
        # Using a string default to test non-callable behavior
        id = models.UUIDField(default='00000000-0000-0000-0000-000000000000', editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'formset_errors': formset.errors,
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_08_inline_formset_with_existing_instance():
    """O04: Admin inline form handling should use model field's default for existing instances"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create an instance first
    thing_instance = Thing.objects.create(name='test')
    
    # Create inline formset for existing instance
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    formset = FormSet(instance=thing_instance, prefix='subthings')
    
    # Check if the formset is bound to the instance correctly
    return {
        'instance_id_exists': bool(thing_instance.id),
        'formset_instance_id': getattr(formset.instance, 'id', None),
        'formset_has_forms': len(formset.forms) > 0 if hasattr(formset, 'forms') else False,
    }


def probe_09_uuid_field_with_lambda_default():
    """O01: BaseInlineFormSet._construct_form should handle UUIDField with lambda callable default"""
    # Define test models with lambda default
    class Thing(models.Model):
        id = models.UUIDField(default=lambda: uuid.uuid4(), editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'formset_errors': formset.errors,
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_10_multiple_inline_forms():
    """O01: BaseInlineFormSet._construct_form should set UUIDField defaults for multiple forms"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset with multiple extras
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=2)
    
    # Create formset data for two forms
    data = {
        'subthings-TOTAL_FORMS': '2',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'first subthing',
        'subthings-1-name': 'second subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
        'form_errors': [form.errors for form in formset.forms] if hasattr(formset, 'forms') else [],
    }


def probe_11_uuid_field_with_blank_true():
    """O03: BaseInlineFormSet._construct_form should not override explicitly provided values even when blank=True"""
    # Define test models with blank=True
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True, blank=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create formset with no data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'formset_errors': formset.errors,
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_12_regular_modelform_with_uuid_and_data():
    """PRESERVE: Regular ModelForm behavior with UUIDField and submitted data"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    # Create a regular ModelForm
    class ThingForm(forms.ModelForm):
        class Meta:
            model = Thing
            fields = '__all__'
    
    # Create form with data (should ignore UUID field since it's not in the form data)
    data = {'name': 'test name'}
    form = ThingForm(data)
    
    return {
        'form_is_bound': form.is_bound,
        'form_is_valid': form.is_valid(),
        'form_errors': form.errors,
        'form_cleaned_data': form.cleaned_data if form.is_valid() else None,
    }


def probe_13_inline_formset_with_deletion():
    """O04: Admin inline form handling should handle deletion properly with UUID defaults"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1, can_delete=True)
    
    # Create formset data with deletion flag
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
        'subthings-0-DELETE': 'on',
    }
    
    formset = FormSet(data, prefix='subthings')
    
    return {
        'formset_valid': formset.is_valid(),
        'formset_deleted_forms': [form.cleaned_data.get('DELETE') for form in formset.forms] if hasattr(formset, 'forms') else [],
        'form_count': len(formset.forms) if hasattr(formset, 'forms') else 0,
    }


def probe_14_uuid_field_with_callable_that_raises():
    """O01: BaseInlineFormSet._construct_form should handle callable defaults that raise exceptions"""
    # Define a callable that raises an exception
    def failing_uuid():
        raise ValueError("Failed to generate UUID")
    
    class Thing(models.Model):
        id = models.UUIDField(default=failing_uuid, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create inline formset
    FormSet = inlineformset_factory(Thing, SubThing, fields=('name',), extra=1)
    
    # Create empty formset data
    data = {
        'subthings-TOTAL_FORMS': '1',
        'subthings-INITIAL_FORMS': '0',
        'subthings-MIN_NUM_FORMS': '0',
        'subthings-MAX_NUM_FORMS': '1000',
        'subthings-0-name': 'test subthing',
    }
    
    try:
        formset = FormSet(data, prefix='subthings')
        return {'success': True, 'valid': formset.is_valid()}
    except Exception as e:
        return {'exception_type': type(e).__name__, 'exception_message': str(e)}


def probe_15_admin_model_admin_integration():
    """PRESERVE: Django ModelAdmin integration with UUIDField in inlines"""
    # Define test models
    class Thing(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(Thing, on_delete=models.CASCADE, related_name='subthings')
    
    # Create ModelAdmin classes
    class SubThingInline(DjangoModelAdmin):
        model = SubThing
    
    class ThingAdmin(DjangoModelAdmin):
        inlines = [SubThingInline]
    
    # Create admin instance
    admin = ThingAdmin(Thing, None)
    
    return {
        'admin_has_inlines': hasattr(admin, 'inlines') and len(admin.inlines) > 0,
        'inline_model': admin.inlines[0].model.__name__ if hasattr(admin, 'inlines') and admin.inlines else None,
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
