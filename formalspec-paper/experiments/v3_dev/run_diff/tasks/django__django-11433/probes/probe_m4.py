import copy
from django import forms
from django.db import models
from django.core.exceptions import ValidationError


def probe_01_full_clean_overwrites_default():
    """
    O01: full_clean should populate self.cleaned_data with values from cleaned_data even for fields not present in submitted data when those fields have default values in the model.
    """
    # Create a simple model with a default value
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        age = models.IntegerField(default=42)

    # Create a form for it
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'age']

    # Create form with no data (so fields are omitted from submission)
    form = TestForm(data={})  # Empty data means no fields submitted
    
    # Before full_clean, cleaned_data doesn't exist
    # After full_clean, we check if cleaned_data contains the defaults
    form.full_clean()
    
    # Observe what's in cleaned_data
    return {
        'name_in_cleaned': 'name' in form.cleaned_data,
        'age_in_cleaned': 'age' in form.cleaned_data,
        'name_value': form.cleaned_data.get('name'),
        'age_value': form.cleaned_data.get('age'),
    }


def probe_02_clean_fields_sets_missing_field():
    """
    O02: _clean_fields should not skip setting self.cleaned_data[name] for fields that are not in the submitted data but have been set in cleaned_data by custom clean methods.
    """
    class TestForm(forms.Form):
        name = forms.CharField()
        
        def clean(self):
            # Manually add a field not in submitted data
            self.cleaned_data['extra_field'] = 'from_clean_method'
            return self.cleaned_data

    # Submit form with only 'name' field
    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return {
        'extra_field_in_cleaned': 'extra_field' in form.cleaned_data,
        'extra_field_value': form.cleaned_data.get('extra_field'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_03_clean_returns_extra_fields():
    """
    O03: clean method should allow returning a cleaned_data dictionary that includes fields not present in the original form submission, and these fields should be preserved in self.cleaned_data.
    """
    class TestForm(forms.Form):
        name = forms.CharField()
        
        def clean(self):
            # Return a dict with extra field
            cleaned_data = super().clean()
            cleaned_data['extra_field'] = 'added_in_clean'
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return {
        'extra_field_in_cleaned': 'extra_field' in form.cleaned_data,
        'extra_field_value': form.cleaned_data.get('extra_field'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_04_construct_instance_uses_cleaned_data():
    """
    O04: construct_instance should use values from form.cleaned_data for fields that are present in cleaned_data even if they were not in the original form submission data, when those fields have model defaults.
    """
    # Create model with default
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="original_default")
        status = models.CharField(max_length=20, default="pending")

    # Create form that will set status in clean() but not submit it
    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add status to cleaned_data even though not in form submission
            cleaned_data['status'] = 'completed'
            return cleaned_data

    # Create form with only name submitted
    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    # Construct instance and observe status value
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'status_value': getattr(constructed, 'status', None),
        'name_value': getattr(constructed, 'name', None),
    }


def probe_05_preserve_submitted_with_default():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are in the submitted data and have model defaults (they should be processed normally).
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    # Submit with explicit value - should override default
    form = TestForm(data={'name': 'submitted_value'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'name_value': getattr(constructed, 'name', None),
        'cleaned_name': form.cleaned_data.get('name'),
    }


def probe_06_preserve_not_in_cleaned_or_submitted():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are not in cleaned_data and not in the submitted data (they should retain their model default values).
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        age = models.IntegerField(default=42)

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']  # age is not in fields, so won't be in submitted data or cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'name_value': getattr(constructed, 'name', None),
        'age_value': getattr(constructed, 'age', None),
    }


def probe_07_preserve_submitted_no_default():
    """
    PRESERVE: BaseModelForm should preserve existing behavior for fields that are in the submitted data but have no model defaults (they should be processed normally).
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100)  # no default

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    form = TestForm(data={'name': 'submitted_value'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'name_value': getattr(constructed, 'name', None),
        'cleaned_name': form.cleaned_data.get('name'),
    }


def probe_08_cleaned_data_contains_custom_field():
    """
    O02 [A vs D]: _clean_fields should not skip setting self.cleaned_data[name] for fields that are not in the submitted data but have been set in cleaned_data by custom clean methods.
    Test with field that has model default but is not submitted, then added in clean().
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="model_default")
        status = models.CharField(max_length=20, default="model_status")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add status to cleaned_data even though not in form
            cleaned_data['status'] = 'custom_status'
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    return {
        'status_in_cleaned': 'status' in form.cleaned_data,
        'status_value': form.cleaned_data.get('status'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_09_construct_instance_skips_empty_values():
    """
    O04 [B vs D]: construct_instance should use values from form.cleaned_data for fields that are present in cleaned_data even if they were not in the original form submission data, when those fields have model defaults.
    Test with empty value in cleaned_data to see if patches differ on skipping logic.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        status = models.CharField(max_length=20, default="default_status")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add status with empty value (should trigger different behavior in patches)
            cleaned_data['status'] = ''  # empty string is in empty_values for CharField
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'status_value': getattr(constructed, 'status', None),
        'status_in_cleaned': 'status' in form.cleaned_data,
        'status_cleaned_value': form.cleaned_data.get('status'),
    }


def probe_10_clean_method_overwrites_default():
    """
    O03 [A vs C]: clean method should allow returning a cleaned_data dictionary that includes fields not present in the original form submission, and these fields should be preserved in self.cleaned_data.
    Test with model field that has default but is not in form fields.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        category = models.CharField(max_length=50, default="default_category")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add category which is not in form fields but has model default
            cleaned_data['category'] = 'overridden_category'
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    return {
        'category_in_cleaned': 'category' in form.cleaned_data,
        'category_value': form.cleaned_data.get('category'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_11_full_clean_with_custom_clean():
    """
    O01 [C vs D]: full_clean should populate self.cleaned_data with values from cleaned_data even for fields not present in submitted data when those fields have default values in the model.
    Test with custom clean method that adds field with same value as default - see if patches treat it as "modified" or not.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add name back with default value - should be preserved
            cleaned_data['name'] = "default_name"
            return cleaned_data

    form = TestForm(data={})  # No data submitted
    form.full_clean()
    
    return {
        'name_in_cleaned': 'name' in form.cleaned_data,
        'name_value': form.cleaned_data.get('name'),
        'name_is_default': form.cleaned_data.get('name') == "default_name",
    }


def probe_12_construct_instance_file_field():
    """
    O04 [A vs B]: construct_instance should use values from form.cleaned_data for fields that are present in cleaned_data even if they were not in the original form submission data, when those fields have model defaults.
    Test with FileField to see if patches handle file fields differently.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        document = models.FileField(upload_to='test/', blank=True, null=True)

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add document field to cleaned_data
            cleaned_data['document'] = 'fake_file.txt'
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'document_value': getattr(constructed, 'document', None),
        'name_value': getattr(constructed, 'name', None),
    }


def probe_13_clean_fields_with_disabled_field():
    """
    O02 [B vs C]: _clean_fields should not skip setting self.cleaned_data[name] for fields that are not in the submitted data but have been set in cleaned_data by custom clean methods.
    Test with disabled field that gets value in clean().
    """
    class TestForm(forms.Form):
        name = forms.CharField()
        status = forms.CharField(disabled=True)
        
        def clean(self):
            cleaned_data = super().clean()
            # Add status even though disabled and not in submitted data
            cleaned_data['status'] = 'from_clean'
            return cleaned_data

    form = TestForm(data={'name': 'test'})
    form.full_clean()
    
    return {
        'status_in_cleaned': 'status' in form.cleaned_data,
        'status_value': form.cleaned_data.get('status'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_14_construct_instance_boolean_field():
    """
    O04 [A vs D]: construct_instance should use values from form.cleaned_data for fields that are present in cleaned_data even if they were not in the original form submission data, when those fields have model defaults.
    Test with BooleanField which has special empty value handling.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        active = models.BooleanField(default=True)

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add active field to cleaned_data
            cleaned_data['active'] = False
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'active_value': getattr(constructed, 'active', None),
        'name_value': getattr(constructed, 'name', None),
    }


def probe_15_full_clean_empty_permitted():
    """
    O01 [C vs D]: full_clean should populate self.cleaned_data with values from cleaned_data even for fields not present in submitted data when those fields have default values in the model.
    Test with empty_permitted form to see interaction.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    # Create empty-permitted form with no data
    form = TestForm(data={}, empty_permitted=True)
    form.full_clean()
    
    return {
        'name_in_cleaned': 'name' in form.cleaned_data,
        'name_value': form.cleaned_data.get('name'),
        'is_valid': form.is_valid(),
    }


def probe_16_clean_method_none_value():
    """
    O03 [A vs B]: clean method should allow returning a cleaned_data dictionary that includes fields not present in the original form submission, and these fields should be preserved in self.cleaned_data.
    Test with None value in cleaned_data for field with default.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        description = models.TextField(default="default_desc")

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Add description with None value
            cleaned_data['description'] = None
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    return {
        'description_in_cleaned': 'description' in form.cleaned_data,
        'description_value': form.cleaned_data.get('description'),
        'name_value': form.cleaned_data.get('name'),
    }


def probe_17_construct_instance_multiple_defaults():
    """
    O04 [B vs D]: construct_instance should use values from form.cleaned_data for fields that are present in cleaned_data even if they were not in the original form submission data, when those fields have model defaults.
    Test with multiple fields having defaults, some modified, some not.
    """
    class TestModel(models.Model):
        name = models.CharField(max_length=100, default="default_name")
        status = models.CharField(max_length=20, default="default_status")
        priority = models.IntegerField(default=0)

    class TestForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            
        def clean(self):
            cleaned_data = super().clean()
            # Modify some defaults, leave others
            cleaned_data['status'] = 'high_priority'
            # Don't set priority - should keep default
            return cleaned_data

    form = TestForm(data={'name': 'test_name'})
    form.full_clean()
    
    instance = TestModel()
    from django.forms.models import construct_instance
    constructed = construct_instance(form, instance)
    
    return {
        'name_value': getattr(constructed, 'name', None),
        'status_value': getattr(constructed, 'status', None),
        'priority_value': getattr(constructed, 'priority', None),
    }


def probe_18_clean_fields_raw_vs_cleaned():
    """
    O02 [C vs D]: _clean_fields should not skip setting self.cleaned_data[name] for fields that are not in the submitted data but have been set in cleaned_data by custom clean methods.
    Test where raw value would be empty but cleaned value is not.
    """
    class TestForm(forms.Form):
        name = forms.CharField()
        
        def clean_name(self):
            # Custom clean that transforms empty to non-empty
            value = self.cleaned_data.get('name', '')
            if not value:
                return 'transformed_empty'
            return value
            
        def clean(self):
            cleaned_data = super().clean()
            # Add extra field
            cleaned_data['extra'] = 'from_clean'
            return cleaned_data

    form = TestForm(data={})  # Empty data
    form.full_clean()
    
    return {
        'name_value': form.cleaned_data.get('name'),
        'extra_value': form.cleaned_data.get('extra'),
        'name_in_cleaned': 'name' in form.cleaned_data,
        'extra_in_cleaned': 'extra' in form.cleaned_data,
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
