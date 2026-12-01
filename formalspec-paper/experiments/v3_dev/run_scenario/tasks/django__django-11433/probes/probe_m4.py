import tempfile
import os
import django
from django.conf import settings
from django.db import models
from django import forms
from django.forms.models import construct_instance, BaseModelForm
from django.core.exceptions import ValidationError


def probe_01_cleaned_data_overwrites_model_defaults():
    """
    O01: full_clean should populate self.cleaned_data with values from cleaned_data even for fields not present in submitted data when those fields have default values in the model.
    Reproduces scenario where a form field is not in submitted data but has a model default, and cleaned_data sets it.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Define a simple model with a default value
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        status = models.CharField(max_length=20, default='pending')

        class Meta:
            app_label = 'test'

    # Define a form that doesn't include the 'status' field in its HTML
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']  # status is excluded from form fields

        def clean(self):
            cleaned_data = super().clean()
            # Manually set status in cleaned_data even though it's not in submitted data
            cleaned_data['status'] = 'completed'
            return cleaned_data

    # Create form with only 'name' in data (status is missing)
    form = TestForm(data={'name': 'test'})
    form.full_clean()  # This should populate cleaned_data['status'] with 'completed'
    
    return form.cleaned_data.get('status')


def probe_02_cleaned_data_preserved_for_missing_fields():
    """
    O02: _clean_fields should not skip setting self.cleaned_data[name] for fields not in submitted data but set in cleaned_data by custom clean methods.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Simple model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        category = models.CharField(max_length=20, default='general')

        class Meta:
            app_label = 'test'

    # Form without category field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # Set category in cleaned_data even though not in form submission
            cleaned_data['category'] = 'special'
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return form.cleaned_data.get('category')


def probe_03_clean_method_returns_extra_fields():
    """
    O03: clean method should allow returning a cleaned_data dictionary that includes fields not present in original form submission, and these should be preserved.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Simple model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        priority = models.IntegerField(default=0)

        class Meta:
            app_label = 'test'

    # Form without priority field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # Add priority to cleaned_data even though not submitted
            cleaned_data['priority'] = 5
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return form.cleaned_data.get('priority')


def probe_04_construct_instance_uses_cleaned_data_for_defaults():
    """
    O04: construct_instance should use values from form.cleaned_data for fields present in cleaned_data even if not in original form submission data, when those fields have model defaults.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Simple model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        state = models.CharField(max_length=20, default='draft')

        class Meta:
            app_label = 'test'

    # Form without state field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # Set state in cleaned_data
            cleaned_data['state'] = 'published'
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    # Create instance and construct it
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return constructed.state


def probe_05_basemodelform_preserves_submitted_with_defaults():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are in the submitted data and have model defaults (they should be processed normally).
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model with default
    class TestModel(models.Model):
        title = models.CharField(max_length=100)
        visibility = models.CharField(max_length=20, default='public')

        class Meta:
            app_label = 'test'

    # Form includes visibility field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['title', 'visibility']

    # Submit data including visibility
    form = TestForm(data={'title': 'test', 'visibility': 'private'})
    form.full_clean()
    
    return form.cleaned_data.get('visibility')


def probe_06_basemodelform_preserves_missing_no_cleaned_data():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are not in cleaned_data and not in submitted data (they should retain their model default values).
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model with default
    class TestModel(models.Model):
        title = models.CharField(max_length=100)
        mode = models.CharField(max_length=20, default='auto')

        class Meta:
            app_label = 'test'

    # Form excludes mode field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['title']

    # Submit data without mode and don't set it in clean
    form = TestForm(data={'title': 'test'})
    form.full_clean()
    
    # Since mode is not in cleaned_data and not in submitted data, it should be absent from cleaned_data
    # The requirement says it should retain model default, but cleaned_data won't contain it
    # So we check that it's not in cleaned_data (which is the current behavior that must be preserved)
    return 'mode' not in form.cleaned_data


def probe_07_basemodelform_preserves_submitted_no_defaults():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are in the submitted data but have no model defaults (they should be processed normally).
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model without default for some field
    class TestModel(models.Model):
        title = models.CharField(max_length=100)
        description = models.TextField()  # no default

        class Meta:
            app_label = 'test'

    # Form includes description
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['title', 'description']

    form = TestForm(data={'title': 'test', 'description': 'test desc'})
    form.full_clean()
    
    return form.cleaned_data.get('description')


def probe_08_cleaned_data_overwrite_with_custom_clean():
    """
    O01/O02/O03: Combined scenario showing cleaned_data overwrite through custom clean method for field with model default.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        status = models.CharField(max_length=20, default='new')

        class Meta:
            app_label = 'test'

    # Form without status field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # Override status in cleaned_data
            cleaned_data['status'] = 'active'
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    # Check both that it's in cleaned_data and that construct_instance uses it
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {
        'cleaned_data_status': form.cleaned_data.get('status'),
        'constructed_status': constructed.status
    }


def probe_09_cleaned_data_overwrite_with_field_in_form():
    """
    O01: Verify that when a field with model default IS in the form, it still works normally (preservation test).
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        status = models.CharField(max_length=20, default='pending')

        class Meta:
            app_label = 'test'

    # Form includes status field
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'status']

    # Submit with status explicitly provided
    form = TestForm(data={'name': 'test', 'status': 'done'})
    form.full_clean()
    
    return form.cleaned_data.get('status')


def probe_10_cleaned_data_overwrite_with_empty_submission():
    """
    O01/O02: Scenario where no data is submitted for a field with model default, but clean() sets it.
    """
    # Configure Django settings
    if not settings.configured:
        settings.configure(
            DEBUG=True,
            SECRET_KEY='test-key',
            DATABASES={
                'default': {
                    'ENGINE': 'django.db.backends.sqlite3',
                    'NAME': ':memory:',
                }
            },
            USE_TZ=True,
        )
        django.setup()

    # Model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        category = models.CharField(max_length=20, default='misc')

        class Meta:
            app_label = 'test'

    # Form without category
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # Set category even though no data was submitted for it
            cleaned_data['category'] = 'important'
            return cleaned_data

    # Empty data for category field (not included at all)
    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return form.cleaned_data.get('category')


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
