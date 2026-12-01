import tempfile
import os
import sys
import uuid
from unittest import mock
import django
from django.conf import settings
from django.db import models
from django import forms
from django.contrib import admin
from django.forms.models import BaseInlineFormSet, inlineformset_factory
from django.test import TestCase


def probe_01_uuid_inline_formset_default_population():
    """
    O01: BaseInlineFormSet._construct_form should set UUIDField default values on the form instance when the field has a callable default like uuid.uuid4 and no value is provided in the form data
    Reproduces the core scenario: UUIDModel with UUIDField(default=uuid.uuid4) used in inline formset
    """
    # Configure Django settings minimally
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

    # Define models as in the bug report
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

    # Create inline formset factory - this is what gets used in admin
    # We need to simulate the admin inline behavior by creating a formset
    # with no initial data (like when adding a new inline)
    FormSet = inlineformset_factory(
        Thing,
        SubThing,
        fields=('name',),
        can_delete=True,
        extra=1,
    )

    # Create a Thing instance to use as parent
    thing = Thing.objects.create(name="Test Thing")

    # Create formset with no POST data (simulating empty inline form)
    # This is the critical case: no data provided for the inline, so UUIDField default should be applied
    formset = FormSet(instance=thing, data=None)

    # Get the first form (the extra one)
    form = formset.forms[0]

    # The UUIDField 'id' on Thing should have been populated with a default value
    # But in the bug, it's None/null because _construct_form doesn't handle UUIDField defaults
    # We observe what happens when we try to access the form's initial data or clean it
    # The key observation is whether the form's instance has a non-None id value
    return form.instance.thing_id if hasattr(form.instance, 'thing_id') else None


def probe_02_uuid_inline_formset_preserves_explicit_values():
    """
    O03: BaseInlineFormSet._construct_form should not override explicitly provided values in form data for UUID fields
    Tests that when form data explicitly provides a value for the UUID field, it's preserved
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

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

    FormSet = inlineformset_factory(
        Thing,
        SubThing,
        fields=('name',),
        can_delete=True,
        extra=1,
    )

    thing = Thing.objects.create(name="Test Thing")

    # Simulate form data where the thing_id is explicitly provided
    # In admin, this would come from the hidden input field
    data = {
        'subthing_set-TOTAL_FORMS': '1',
        'subthing_set-INITIAL_FORMS': '0',
        'subthing_set-MIN_NUM_FORMS': '0',
        'subthing_set-MAX_NUM_FORMS': '1000',
        'subthing_set-0-name': 'SubThing Name',
        'subthing_set-0-thing': str(thing.id),  # Explicitly provided UUID
    }

    formset = FormSet(instance=thing, data=data)
    form = formset.forms[0]

    # The form should use the explicitly provided thing_id, not generate a new one
    return form.instance.thing_id if hasattr(form.instance, 'thing_id') else None


def probe_03_non_uuid_field_behavior_unchanged():
    """
    O02: BaseInlineFormSet._construct_form should preserve existing behavior for non-UUID fields and fields with non-callable defaults
    Tests that regular CharField with default string works as before
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

    class RegularModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        description = models.TextField(blank=True)

    class RelatedModel(models.Model):
        title = models.CharField(max_length=100)
        regular = models.ForeignKey(RegularModel, on_delete=models.CASCADE)

    FormSet = inlineformset_factory(
        RegularModel,
        RelatedModel,
        fields=('title',),
        can_delete=True,
        extra=1,
    )

    regular = RegularModel.objects.create(name="Test Regular")

    # Empty formset - should use default for RegularModel.name but not affect RelatedModel
    formset = FormSet(instance=regular, data=None)
    form = formset.forms[0]

    # The RelatedModel instance should have no title initially (blank), but RegularModel should have default
    # We observe the state of the form's instance
    return form.instance.title if hasattr(form.instance, 'title') else None


def probe_04_uuid_field_callable_default_handling():
    """
    O01: BaseInlineFormSet._construct_form should set UUIDField default values on the form instance when the field has a callable default
    Tests specifically with callable default (uuid.uuid4) vs non-callable
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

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

    FormSet = inlineformset_factory(
        Thing,
        SubThing,
        fields=('name',),
        can_delete=True,
        extra=1,
    )

    thing = Thing.objects.create(name="Test Thing")

    # Create formset without data - this triggers _construct_form
    formset = FormSet(instance=thing, data=None)
    
    # The key observation: does the form's instance have a non-None thing_id?
    # In buggy behavior, it would be None; in fixed behavior, it should be the UUID
    form = formset.forms[0]
    return hasattr(form.instance, 'thing') and form.instance.thing is not None


def probe_05_regular_modelform_uuid_behavior_preserved():
    """
    O05: The behavior must be preserved for existing cases where UUIDField has default=uuid.uuid4 and is used in regular ModelForms (not inlines)
    Tests that regular ModelForm (not inline) still works correctly with UUIDField defaults
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

    class UUIDModel(models.Model):
        pkid = models.BigAutoField(primary_key=True, editable=False)
        id = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)

        class Meta:
            abstract = True

    class Thing(UUIDModel):
        name = models.CharField(max_length=191)

    # Regular ModelForm (not inline)
    class ThingForm(forms.ModelForm):
        class Meta:
            model = Thing
            fields = '__all__'

    # Create form without data - should get UUID default
    form = ThingForm(data=None)
    
    # The form's instance should have a non-None id
    return form.instance.id is not None


def probe_06_admin_inline_with_uuid_foreignkey():
    """
    O04: The admin inline form handling should use the model field's default attribute to populate missing UUIDField values before form validation
    Tests the exact admin scenario described: ThingAdmin with SubThingInline
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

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

    # Simulate the admin inline setup
    class SubThingInline(admin.StackedInline):
        model = SubThing

    class ThingAdmin(admin.ModelAdmin):
        list_display = ('name',)
        ordering = ('pkid',)
        inlines = (SubThingInline,)

    # Create formset manually as admin would do it
    # This is the core path that goes through BaseInlineFormSet._construct_form
    FormSet = inlineformset_factory(
        Thing,
        SubThing,
        fields=('name',),
        can_delete=True,
        extra=1,
    )

    thing = Thing.objects.create(name="Admin Test Thing")

    # This is the critical case: empty form data for inline
    formset = FormSet(instance=thing, data=None)
    
    # Check if the formset can be validated without error
    # The bug causes validation failure due to null UUIDField
    try:
        is_valid = formset.is_valid()
        return is_valid
    except Exception as e:
        return str(type(e).__name__)


def probe_07_uuid_field_non_callable_default():
    """
    O02: BaseInlineFormSet._construct_form should preserve existing behavior for fields with non-callable defaults
    Tests UUIDField with non-callable default (string) to ensure it's not affected
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

    # UUIDField with string default instead of callable
    class StringDefaultModel(models.Model):
        id = models.UUIDField(default='00000000-0000-0000-0000-000000000000', editable=False, unique=True)
        name = models.CharField(max_length=100)

    class RelatedModel(models.Model):
        title = models.CharField(max_length=100)
        string_default = models.ForeignKey(StringDefaultModel, on_delete=models.CASCADE)

    FormSet = inlineformset_factory(
        StringDefaultModel,
        RelatedModel,
        fields=('title',),
        can_delete=True,
        extra=1,
    )

    string_default = StringDefaultModel.objects.create(name="Test String Default")

    # Empty formset - should work with non-callable default
    formset = FormSet(instance=string_default, data=None)
    form = formset.forms[0]

    # Should not crash and should have proper foreign key relationship
    return hasattr(form.instance, 'string_default') and form.instance.string_default is not None


def probe_08_uuid_field_editable_false_handling():
    """
    O01: BaseInlineFormSet._construct_form should set UUIDField default values on the form instance when the field has a callable default
    Tests the exact configuration from the bug report: editable=False
    """
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-secret-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
                'django.contrib.admin',
                'django.contrib.sessions',
                'django.contrib.messages',
            ],
            USE_TZ=True,
        )
        django.setup()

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

    FormSet = inlineformset_factory(
        Thing,
        SubThing,
        fields=('name',),
        can_delete=True,
        extra=1,
    )

    thing = Thing.objects.create(name="Editable False Test")

    # Create formset - this triggers _construct_form which should handle editable=False UUIDField
    formset = FormSet(instance=thing, data=None)
    
    # The key observation: does the form's instance have a properly set thing reference?
    # In the bug, thing_id becomes null, causing validation errors
    form = formset.forms[0]
    return form.instance.thing_id if hasattr(form.instance, 'thing_id') else None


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
