import copy
from django.core.exceptions import ValidationError
from django.db import models
from django.forms import Form, ModelForm, BaseModelForm
from django.forms.fields import CharField, IntegerField
from django.forms.models import construct_instance
from django.test import TestCase


def probe_01_full_clean_populates_missing_default_fields():
    """O01: `full_clean` in `django/forms/forms.py` should populate `self.cleaned_data` with values from `cleaned_data` even for fields not present in the submitted data when those fields have default values in the model, after the change."""
    # Create a simple model with a default field
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    # Create a form that doesn't include 'age' in submitted data but has clean method that sets it
    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            # This field is not in submitted data but we set it in cleaned_data
            cleaned_data['age'] = 30
            return cleaned_data

    # Simulate form submission without 'age' in data
    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'cleaned_data_contains_age': 'age' in form.cleaned_data, 'age_value': form.cleaned_data.get('age')}


def probe_02_clean_fields_sets_missing_in_cleaned_data():
    """O02: `_clean_fields` in `django/forms/forms.py` should not skip setting `self.cleaned_data[name]` for fields that are not in the submitted data but have been set in `cleaned_data` by custom clean methods, after the change."""
    # Create a simple form with a field that has a default
    class TestForm(Form):
        name = CharField()
        age = IntegerField(required=False, initial=25)

        def clean(self):
            cleaned_data = super().clean()
            # Set age in cleaned_data even though it's not in submitted data
            cleaned_data['age'] = 42
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'age_in_cleaned_data': 'age' in form.cleaned_data, 'age_value': form.cleaned_data.get('age')}


def probe_03_clean_method_preserves_extra_fields():
    """O03: `clean` method in `django/forms/forms.py` should allow returning a `cleaned_data` dictionary that includes fields not present in the original form submission, and these fields should be preserved in `self.cleaned_data`, after the change."""
    class TestForm(Form):
        name = CharField()

        def clean(self):
            cleaned_data = super().clean()
            # Add a field not in the form definition
            cleaned_data['extra_field'] = 'test_value'
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'extra_field_in_cleaned_data': 'extra_field' in form.cleaned_data, 'extra_value': form.cleaned_data.get('extra_field')}


def probe_04_construct_instance_uses_cleaned_data_for_defaults():
    """O04: `construct_instance` in `django/forms/models.py` should use values from `form.cleaned_data` for fields that are present in `cleaned_data` even if they were not in the original form submission data, when those fields have model defaults, after the change."""
    # Create a simple model with a default field
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    # Create a form that doesn't submit 'age' but sets it in clean
    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['age'] = 99
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    
    # Create instance and construct
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {'constructed_age': constructed.age, 'instance_age': instance.age}


def probe_05_basemodelform_preserves_submitted_default_behavior():
    """PRESERVE: `BaseModelForm` in `django/forms/models.py` should preserve existing behavior for fields that are in the submitted data and have model defaults (they should be processed normally), after the change."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'age']

    # Submit both fields
    form = TestForm(data={'name': 'John', 'age': '30'})
    form.full_clean()
    return {'name_in_cleaned_data': 'name' in form.cleaned_data, 'age_in_cleaned_data': 'age' in form.cleaned_data, 'age_value': form.cleaned_data.get('age')}


def probe_06_basemodelform_preserves_missing_cleaned_data_behavior():
    """PRESERVE: `BaseModelForm` in `django/forms/models.py` should preserve existing behavior for fields that are not in `cleaned_data` and not in the submitted data (they should retain their model default values), after the change."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
        # No clean method that adds 'age'

    # Submit only name
    form = TestForm(data={'name': 'John'})
    form.full_clean()
    
    # Check what happens in construct_instance
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {'constructed_age': constructed.age, 'instance_age': instance.age, 'age_in_cleaned_data': 'age' in form.cleaned_data}


def probe_07_basemodelform_preserves_submitted_no_default_behavior():
    """PRESERVE: `BaseModelForm` in `django/forms/models.py` should preserve existing behavior for fields that are in the submitted data but have no model defaults (they should be processed normally), after the change."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        description = models.CharField(max_length=200)  # no default

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'description']

    form = TestForm(data={'name': 'John', 'description': 'test desc'})
    form.full_clean()
    return {'name_in_cleaned_data': 'name' in form.cleaned_data, 'description_in_cleaned_data': 'description' in form.cleaned_data, 'description_value': form.cleaned_data.get('description')}


def probe_08_full_clean_with_empty_cleaned_data():
    """O01: Edge case - full_clean with empty cleaned_data dictionary returned from clean method."""
    class TestForm(Form):
        name = CharField()

        def clean(self):
            return {}  # empty dict

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'cleaned_data_keys': list(form.cleaned_data.keys())}


def probe_09_clean_fields_with_disabled_field():
    """O02: Edge case - _clean_fields with disabled field that gets set in clean method."""
    class TestForm(Form):
        name = CharField()
        age = IntegerField(disabled=True, required=False, initial=25)

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['age'] = 42
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'age_in_cleaned_data': 'age' in form.cleaned_data, 'age_value': form.cleaned_data.get('age')}


def probe_10_clean_method_overwrites_model_default():
    """O03: Edge case - clean method overwrites a model default field with None."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['age'] = None
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'age_value': form.cleaned_data.get('age'), 'age_is_none': form.cleaned_data.get('age') is None}


def probe_11_construct_instance_with_partial_cleaned_data():
    """O04: Edge case - construct_instance with partial cleaned_data containing some but not all model fields."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)
        email = models.EmailField(default='default@example.com')

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['age'] = 50
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {
        'constructed_age': constructed.age,
        'constructed_email': constructed.email,
        'age_in_cleaned_data': 'age' in form.cleaned_data,
        'email_in_cleaned_data': 'email' in form.cleaned_data
    }


def probe_12_basemodelform_with_custom_clean_and_excluded_field():
    """PRESERVE: BaseModelForm with excluded field behavior remains unchanged."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)
        secret = models.CharField(max_length=100, default='secret')

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'age']
            exclude = ['secret']

        def clean(self):
            cleaned_data = super().clean()
            # Try to add excluded field - should not affect behavior
            cleaned_data['secret'] = 'new_secret'
            return cleaned_data

    form = TestForm(data={'name': 'John', 'age': '30'})
    form.full_clean()
    
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {
        'secret_in_cleaned_data': 'secret' in form.cleaned_data,
        'constructed_secret': constructed.secret,
        'instance_secret': instance.secret
    }


def probe_13_full_clean_with_validation_error():
    """O01: Behavior when full_clean encounters validation errors - does it still process cleaned_data properly?"""
    class TestForm(Form):
        name = CharField(min_length=5)

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['extra'] = 'value'
            return cleaned_data

    form = TestForm(data={'name': 'hi'})  # too short
    try:
        form.full_clean()
        return {'has_errors': bool(form.errors), 'cleaned_data_keys': list(form.cleaned_data.keys()) if hasattr(form, 'cleaned_data') else []}
    except ValidationError:
        return {'raised_validation_error': True}


def probe_14_clean_fields_with_file_field():
    """O02: _clean_fields behavior with FileField that's not in submitted data but set in clean."""
    # Since we can't easily create file data in probes, simulate with regular field
    class TestForm(Form):
        name = CharField()
        avatar = CharField(required=False)

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['avatar'] = 'uploaded_avatar.jpg'
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'avatar_in_cleaned_data': 'avatar' in form.cleaned_data, 'avatar_value': form.cleaned_data.get('avatar')}


def probe_15_construct_instance_with_foreign_key():
    """O04: construct_instance behavior with foreign key field that has default."""
    # Create simple model with FK-like field (using IntegerField for simplicity)
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        category_id = models.IntegerField(default=1)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['category_id'] = 99
            return cleaned_data

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {'constructed_category_id': constructed.category_id, 'category_id_in_cleaned_data': 'category_id' in form.cleaned_data}


def probe_16_basemodelform_with_multiple_defaults():
    """PRESERVE: BaseModelForm behavior with multiple fields having defaults."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)
        score = models.FloatField(default=0.0)
        active = models.BooleanField(default=True)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    
    instance = TestModel()
    constructed = construct_instance(form, instance)
    
    return {
        'age_default': constructed.age,
        'score_default': constructed.score,
        'active_default': constructed.active,
        'cleaned_data_keys': list(form.cleaned_data.keys())
    }


def probe_17_clean_method_returns_none():
    """O03: Edge case - clean method returns None instead of dict."""
    class TestForm(Form):
        name = CharField()

        def clean(self):
            super().clean()
            # Don't return anything (returns None implicitly)

    form = TestForm(data={'name': 'John'})
    form.full_clean()
    return {'cleaned_data_keys': list(form.cleaned_data.keys()) if hasattr(form, 'cleaned_data') else []}


def probe_18_full_clean_with_empty_permitted():
    """O01: full_clean behavior with empty_permitted=True and missing fields."""
    class TestForm(Form):
        name = CharField()
        age = IntegerField(required=False, initial=25)

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['age'] = 42
            return cleaned_data

    form = TestForm(data={'name': 'John'}, empty_permitted=True)
    form.full_clean()
    return {'age_in_cleaned_data': 'age' in form.cleaned_data, 'age_value': form.cleaned_data.get('age')}


def probe_19_construct_instance_with_exclude_param():
    """O04: construct_instance behavior when exclude parameter is used."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)
        secret = models.CharField(max_length=100, default='shh')

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'age']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['secret'] = 'overridden'
            return cleaned_data

    form = TestForm(data={'name': 'John', 'age': '30'})
    form.full_clean()
    
    instance = TestModel()
    # Call construct_instance with exclude
    constructed = construct_instance(form, instance, exclude=['secret'])
    
    return {
        'constructed_secret': constructed.secret,
        'secret_in_cleaned_data': 'secret' in form.cleaned_data,
        'exclude_used': True
    }


def probe_20_basemodelform_with_initial_data():
    """PRESERVE: BaseModelForm behavior with initial data for fields that have defaults."""
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        age = models.IntegerField(default=25)

    class TestForm(ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'age']

    form = TestForm(initial={'name': 'InitialName', 'age': 10})
    # Not bound, so full_clean won't run, but we can check initial behavior
    return {
        'initial_name': form.initial.get('name'),
        'initial_age': form.initial.get('age'),
        'is_bound': form.is_bound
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
