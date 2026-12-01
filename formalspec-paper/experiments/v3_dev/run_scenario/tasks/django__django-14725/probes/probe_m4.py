import tempfile
import os
import django
from django.conf import settings
from django.test.utils import setup_test_environment
from django.db import models
from django import forms
from django.forms.models import BaseModelFormSet, modelformset_factory
from django.forms.formsets import BaseFormSet


def probe_01_edit_only_prevents_new_objects():
    """
    O01: BaseModelFormSet should prevent creation of new objects when edit_only=True
    Scenario: Create a formset with edit_only=True and attempt to submit data for a new object.
    Expected: The new object should not be saved, only existing objects should be processed.
    """
    # Setup Django test environment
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    # Define a simple model
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    # Create tables
    with tempfile.NamedTemporaryFile() as tmp:
        from django.core.management import call_command
        # We'll create the model dynamically and test without migrations
        pass

    # Create some initial data
    existing_obj = TestModel.objects.create(name="existing", value=42)

    # Create a formset factory with edit_only=True
    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=1)
    
    # Get initial data for existing object
    initial_data = [{'id': existing_obj.id, 'name': 'existing', 'value': 42}]
    
    # Create formset with edit_only=True - this should be possible in patched version
    try:
        # Try to instantiate with edit_only=True
        formset = FormSet(
            data={
                'form-TOTAL_FORMS': '2',
                'form-INITIAL_FORMS': '1',
                'form-MIN_NUM_FORMS': '0',
                'form-MAX_NUM_FORMS': '1000',
                'form-0-id': str(existing_obj.id),
                'form-0-name': 'updated',
                'form-0-value': '100',
                'form-1-name': 'new_object',  # This should be ignored when edit_only=True
                'form-1-value': '200',
            },
            initial=initial_data,
            edit_only=True,  # This parameter should be accepted
        )
        
        # Save the formset
        instances = formset.save()
        
        # Check that only the existing object was updated, no new object created
        # Return count of objects after save
        return {
            'object_count': TestModel.objects.count(),
            'updated_name': TestModel.objects.get(id=existing_obj.id).name,
            'has_new_object': TestModel.objects.filter(name='new_object').exists(),
        }
    except TypeError as e:
        # If edit_only parameter is not accepted yet, this will fail
        # We want to observe the behavior, so let it raise
        raise
    except Exception as e:
        # Any other exception is also observed
        raise


def probe_02_save_new_objects_skipped():
    """
    O02: BaseModelFormSet.save_new_objects should skip saving new objects when edit_only=True
    Scenario: Call save_new_objects directly on a formset with edit_only=True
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    # Create initial data
    existing_obj = TestModel.objects.create(name="existing", value=42)

    # Create formset factory
    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=1)
    
    # Create formset with edit_only=True
    try:
        formset = FormSet(
            data={
                'form-TOTAL_FORMS': '2',
                'form-INITIAL_FORMS': '1',
                'form-MIN_NUM_FORMS': '0',
                'form-MAX_NUM_FORMS': '1000',
                'form-0-id': str(existing_obj.id),
                'form-0-name': 'updated',
                'form-0-value': '100',
                'form-1-name': 'new_object',
                'form-1-value': '200',
            },
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=True,
        )
        
        # Try to access save_new_objects method
        # Since we can't call internal methods directly per instructions, 
        # we observe the behavior through save() which calls save_new_objects
        instances = formset.save()
        
        return {
            'saved_count': len(instances),
            'object_count': TestModel.objects.count(),
        }
    except Exception as e:
        raise


def probe_03_construct_form_excludes_new():
    """
    O03: BaseModelFormSet._construct_form should not construct forms for new objects when edit_only=True
    Scenario: Create a formset with edit_only=True and check how many forms are constructed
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    existing_obj = TestModel.objects.create(name="existing", value=42)

    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=2)
    
    try:
        formset = FormSet(
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=True,
        )
        
        # The forms property will trigger _construct_form calls
        # With edit_only=True, it should only construct forms for initial objects
        form_count = len(formset.forms)
        
        return {
            'form_count': form_count,
            'initial_form_count': formset.initial_form_count(),
            'extra': getattr(formset, 'extra', None),
        }
    except Exception as e:
        raise


def probe_04_total_form_count_excludes_extra():
    """
    O04: BaseModelFormSet.total_form_count should return only initial form count when edit_only=True
    Scenario: Check total_form_count() behavior with edit_only=True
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    existing_obj = TestModel.objects.create(name="existing", value=42)

    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=3)
    
    try:
        formset = FormSet(
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=True,
        )
        
        # Get total form count
        total_count = formset.total_form_count()
        initial_count = formset.initial_form_count()
        
        return {
            'total_form_count': total_count,
            'initial_form_count': initial_count,
            'extra': getattr(formset, 'extra', None),
        }
    except Exception as e:
        raise


def probe_05_edit_only_false_preserves_behavior():
    """
    O05: BaseModelFormSet should preserve existing behavior when edit_only=False or not specified
    PRESERVE: Existing behavior with edit_only=False must work the same as before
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    # Create initial data
    existing_obj = TestModel.objects.create(name="existing", value=42)

    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=1)
    
    # Test without edit_only parameter (should work as before)
    try:
        formset_no_param = FormSet(
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
        )
        
        # Test with edit_only=False explicitly
        formset_false = FormSet(
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=False,
        )
        
        return {
            'no_param_form_count': len(formset_no_param.forms),
            'false_param_form_count': len(formset_false.forms),
            'no_param_total': formset_no_param.total_form_count(),
            'false_param_total': formset_false.total_form_count(),
        }
    except Exception as e:
        raise


def probe_06_editing_and_deletion_still_work():
    """
    O06: BaseModelFormSet should still allow editing and deletion of existing objects when edit_only=True
    Scenario: Submit data to update an existing object and mark it for deletion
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    existing_obj = TestModel.objects.create(name="existing", value=42)

    FormSet = modelformset_factory(
        TestModel, 
        fields=('name', 'value'), 
        can_delete=True,
        extra=0
    )
    
    try:
        # Edit existing object and mark for deletion
        formset = FormSet(
            data={
                'form-TOTAL_FORMS': '1',
                'form-INITIAL_FORMS': '1',
                'form-MIN_NUM_FORMS': '0',
                'form-MAX_NUM_FORMS': '1000',
                'form-0-id': str(existing_obj.id),
                'form-0-name': 'updated_name',
                'form-0-value': '999',
                'form-0-DELETE': 'on',  # Mark for deletion
            },
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=True,
        )
        
        # Save should process the deletion
        instances = formset.save()
        
        return {
            'object_count_after_save': TestModel.objects.count(),
            'deleted': not TestModel.objects.filter(id=existing_obj.id).exists(),
            'formset_valid': formset.is_valid(),
        }
    except Exception as e:
        raise


def probe_07_uniqueness_constraints_still_validated():
    """
    O07: BaseModelFormSet should still validate uniqueness constraints when edit_only=True
    Scenario: Try to submit duplicate data that violates uniqueness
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100, unique=True)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    # Create initial data
    existing_obj = TestModel.objects.create(name="existing", value=42)

    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=1)
    
    try:
        # Try to submit the same name again (should cause validation error)
        formset = FormSet(
            data={
                'form-TOTAL_FORMS': '2',
                'form-INITIAL_FORMS': '1',
                'form-MIN_NUM_FORMS': '0',
                'form-MAX_NUM_FORMS': '1000',
                'form-0-id': str(existing_obj.id),
                'form-0-name': 'existing',  # Same name - should be allowed for edit
                'form-0-value': '100',
                'form-1-name': 'existing',  # Duplicate name - should cause error
                'form-1-value': '200',
            },
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
            edit_only=True,
        )
        
        # Check if formset is valid
        is_valid = formset.is_valid()
        
        # Get errors if any
        errors = []
        if not is_valid:
            errors = formset.errors
        
        return {
            'is_valid': is_valid,
            'errors': str(errors),
            'error_count': len(errors) if not is_valid else 0,
        }
    except Exception as e:
        raise


def probe_08_extra_zero_not_reliable():
    """
    PRESERVE: Users trying to use extra=0 to accomplish edit-only should not be reliable
    Scenario: Demonstrate that extra=0 doesn't prevent new object creation via POST data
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
                '__main__',
            ],
            USE_TZ=True,
        )
        django.setup()
        setup_test_environment()

    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        value = models.IntegerField()

        class Meta:
            app_label = 'test'

    existing_obj = TestModel.objects.create(name="existing", value=42)

    # Formset with extra=0 (the unreliable approach mentioned in the request)
    FormSet = modelformset_factory(TestModel, fields=('name', 'value'), extra=0)
    
    try:
        # Submit data with more forms than initial (bypassing extra=0 limitation)
        formset = FormSet(
            data={
                'form-TOTAL_FORMS': '2',  # More than initial forms
                'form-INITIAL_FORMS': '1',
                'form-MIN_NUM_FORMS': '0',
                'form-MAX_NUM_FORMS': '1000',
                'form-0-id': str(existing_obj.id),
                'form-0-name': 'updated',
                'form-0-value': '100',
                'form-1-name': 'hacked_new_object',  # This should be created with extra=0
                'form-1-value': '200',
            },
            initial=[{'id': existing_obj.id, 'name': 'existing', 'value': 42}],
        )
        
        # Save should create the new object despite extra=0
        instances = formset.save()
        
        return {
            'object_count_after_extra_zero': TestModel.objects.count(),
            'new_object_created': TestModel.objects.filter(name='hacked_new_object').exists(),
            'extra_zero_used': True,
        }
    except Exception as e:
        raise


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
