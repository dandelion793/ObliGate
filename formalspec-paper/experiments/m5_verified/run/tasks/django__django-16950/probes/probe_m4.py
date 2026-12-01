import uuid
from django.db import models
from django.contrib import admin
from django.test import TestCase
from django.test.utils import override_settings
from django.core.exceptions import ValidationError


def probe_01_uuid_field_default_behavior():
    """PRESERVE: UUIDField with default=uuid.uuid4 should generate non-null values when instantiated"""
    # Create a simple model with UUIDField default
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False)
    
    instance = TestModel()
    return str(instance.id) if instance.id else None


def probe_02_uuid_field_editable_false():
    """PRESERVE: UUIDField with editable=False should not appear in form fields"""
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False)
        name = models.CharField(max_length=100)
    
    # Get the model form and check fields
    from django.forms import ModelForm
    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = '__all__'
    
    form = TestForm()
    return list(form.fields.keys())


def probe_03_inline_formset_uuid_foreign_key():
    """O03: When using ForeignKey to UUID-based model in inline, the UUID field should not be set to null during save"""
    # Simulate the problematic scenario: UUIDModel with pkid and id fields
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Create inline admin structure
    class SubThingInline(admin.StackedInline):
        model = SubThing
    
    class ThingAdmin(admin.ModelAdmin):
        inlines = (SubThingInline,)
    
    # Get the inline formset factory
    from django.forms.models import inlineformset_factory
    FormSet = inlineformset_factory(
        Thing, 
        SubThing, 
        fields=('name', 'thing'),
        can_delete=False,
        extra=1
    )
    
    # Create a Thing instance first
    thing = Thing.objects.create(name="test")
    
    # Create formset with data that would trigger the bug
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subtest',
        'subthing_set-0-thing': str(thing.id),  # This should be the UUID
    }
    
    # Try to create formset - this should not fail with null UUID
    formset = FormSet(data, instance=thing)
    return {
        'is_valid': formset.is_valid(),
        'errors': formset.errors if not formset.is_valid() else [],
        'cleaned_data': [f.cleaned_data for f in formset if f.cleaned_data] if formset.is_valid() else []
    }


def probe_04_uuid_foreign_key_to_field():
    """O04: ForeignKey with to_field='id' pointing to UUIDField should work correctly in admin inlines"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Test the foreign key relationship directly
    thing = Thing.objects.create(name="test")
    subthing = SubThing(name="subtest", thing=thing)
    
    # Check that the foreign key value is the UUID, not None
    return {
        'thing_id_value': str(subthing.thing_id),
        'thing_instance_id': str(subthing.thing.id),
        'ids_match': str(subthing.thing_id) == str(subthing.thing.id)
    }


def probe_05_admin_inline_form_initialization():
    """O05: Admin inline form initialization should preserve UUID primary key values"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Create a Thing instance
    thing = Thing.objects.create(name="test")
    
    # Get the inline form
    from django.contrib.admin import StackedInline
    from django.forms import ModelForm
    
    class SubThingInline(StackedInline):
        model = SubThing
    
    # Create form for the inline
    class SubThingForm(ModelForm):
        class Meta:
            model = SubThing
            fields = '__all__'
    
    form = SubThingForm(initial={'thing': thing.id})
    return {
        'initial_thing_value': form.initial.get('thing'),
        'form_thing_field_value': form['thing'].value() if 'thing' in form.fields else None
    }


def probe_06_uuid_field_default_callable():
    """PRESERVE: UUIDField default=uuid.uuid4 should be callable and return different values each time"""
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False)
    
    instance1 = TestModel()
    instance2 = TestModel()
    
    return {
        'instance1_id': str(instance1.id) if instance1.id else None,
        'instance2_id': str(instance2.id) if instance2.id else None,
        'different_ids': str(instance1.id) != str(instance2.id) if instance1.id and instance2.id else False
    }


def probe_07_admin_model_form_uuid_field():
    """O07: ModelAdmin form generation should handle UUIDField correctly in both main and inline forms"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Get the ModelAdmin form for Thing
    class ThingAdmin(admin.ModelAdmin):
        pass
    
    # Get the form class
    form_class = ThingAdmin().get_form(None)
    form = form_class()
    
    # Check if UUID field appears in form
    return {
        'form_fields': list(form.fields.keys()),
        'id_field_in_form': 'id' in form.fields,
        'pkid_field_in_form': 'pkid' in form.fields
    }


def probe_08_inline_formset_save_with_uuid_fk():
    """O08: Saving inline formset with UUID foreign key should not set UUID to null"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Create formset factory
    from django.forms.models import inlineformset_factory
    FormSet = inlineformset_factory(
        Thing, 
        SubThing, 
        fields=('name',),
        can_delete=False,
        extra=1
    )
    
    # Create a Thing
    thing = Thing.objects.create(name="test")
    
    # Data for saving with inline
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'subtest',
    }
    
    formset = FormSet(data, instance=thing)
    
    # Try to save
    try:
        if formset.is_valid():
            instances = formset.save()
            return {
                'saved_count': len(instances),
                'first_instance_thing_id': str(instances[0].thing.id) if instances else None,
                'success': True
            }
        else:
            return {
                'errors': formset.errors,
                'success': False
            }
    except Exception as e:
        return {
            'exception_type': type(e).__name__,
            'exception_message': str(e),
            'success': False
        }


def probe_09_uuid_field_db_column_handling():
    """PRESERVE: UUIDField should handle database column operations correctly"""
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=100)
    
    # Check field attributes
    field = TestModel._meta.get_field('id')
    return {
        'default_callable': callable(field.default),
        'editable': field.editable,
        'unique': field.unique,
        'db_column': field.db_column
    }


def probe_10_admin_inline_foreign_key_widget():
    """O10: Admin inline foreign key widget should handle UUIDField to_field correctly"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Get the form field for the foreign key in inline context
    from django.contrib.admin.options import BaseModelAdmin
    admin_obj = BaseModelAdmin()
    
    # Simulate request object
    class MockRequest:
        pass
    
    request = MockRequest()
    
    # Get form field for the foreign key
    try:
        field = SubThing._meta.get_field('thing')
        formfield = admin_obj.formfield_for_foreignkey(field, request)
        return {
            'widget_type': type(formfield.widget).__name__,
            'has_choices': hasattr(formfield, 'choices') and bool(formfield.choices),
            'required': not field.null
        }
    except Exception as e:
        return {
            'exception_type': type(e).__name__,
            'exception_message': str(e)
        }


def probe_11_uuid_field_validation():
    """PRESERVE: UUIDField validation should accept valid UUIDs and reject invalid ones"""
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    
    field = TestModel._meta.get_field('id')
    
    # Test valid UUID
    try:
        valid_uuid = uuid.uuid4()
        field.clean(valid_uuid, None)
        valid_clean = True
    except Exception:
        valid_clean = False
    
    # Test invalid string
    try:
        field.clean("invalid-uuid", None)
        invalid_clean = False
    except ValidationError:
        invalid_clean = True
    except Exception:
        invalid_clean = False
    
    return {
        'valid_uuid_clean': valid_clean,
        'invalid_string_rejected': invalid_clean
    }


def probe_12_admin_inline_formset_initial_data():
    """O12: Inline formset initial data should preserve UUID values when editing existing objects"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Create objects
    thing = Thing.objects.create(name="test")
    subthing = SubThing.objects.create(name="subtest", thing=thing)
    
    # Create formset for editing
    from django.forms.models import inlineformset_factory
    FormSet = inlineformset_factory(
        Thing, 
        SubThing, 
        fields=('name',),
        can_delete=True,
        extra=0
    )
    
    formset = FormSet(instance=thing)
    
    # Check initial data
    return {
        'formset_total_forms': formset.total_form_count(),
        'formset_initial_forms': formset.initial_form_count(),
        'first_form_initial': formset.forms[0].initial if formset.forms else {}
    }


def probe_13_uuid_field_default_none_handling():
    """O13: UUIDField with default=uuid.uuid4 should not be set to None during admin inline processing"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    # Create a Thing
    thing = Thing.objects.create(name="test")
    
    # Simulate the admin save process that might set id to None
    # Check what happens when we try to assign None to the UUID field
    try:
        thing.id = None
        thing.full_clean()  # This should fail
        clean_success = False
    except ValidationError:
        clean_success = False
    except Exception:
        clean_success = False
    
    return {
        'uuid_field_accepts_none': clean_success,
        'thing_id_after_assignment': str(thing.id) if thing.id else None
    }


def probe_14_admin_inline_formset_management_form():
    """O14: Inline formset management form should handle UUID-based parent models correctly"""
    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        
        class Meta:
            abstract = True
    
    class Thing(UUIDModel):
        name = models.CharField(max_length=191)
    
    class SubThing(models.Model):
        name = models.CharField(max_length=191)
        thing = models.ForeignKey(
            Thing,
            to_field='id',
            on_delete=models.CASCADE,
            related_name='subthings',
        )
    
    from django.forms.models import inlineformset_factory
    FormSet = inlineformset_factory(
        Thing, 
        SubThing, 
        fields=('name',),
        can_delete=False,
        extra=1
    )
    
    # Get management form
    formset = FormSet()
    management_form = formset.management_form
    
    return {
        'management_form_fields': list(management_form.fields.keys()),
        'total_forms_value': management_form['TOTAL_FORMS'].value(),
        'initial_forms_value': management_form['INITIAL_FORMS'].value()
    }


def probe_15_uuid_field_admin_display():
    """PRESERVE: UUIDField should display correctly in Django admin"""
    class TestModel(models.Model):
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
        name = models.CharField(max_length=100)
    
    # Get the admin form field for UUID
    from django.contrib.admin.options import BaseModelAdmin
    admin_obj = BaseModelAdmin()
    
    class MockRequest:
        pass
    
    request = MockRequest()
    field = TestModel._meta.get_field('id')
    
    try:
        formfield = admin_obj.formfield_for_dbfield(field, request)
        return {
            'widget_type': type(formfield.widget).__name__,
            'widget_attrs': getattr(formfield.widget, 'attrs', {}),
            'required': not field.null
        }
    except Exception as e:
        return {
            'exception_type': type(e).__name__,
            'exception_message': str(e)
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
