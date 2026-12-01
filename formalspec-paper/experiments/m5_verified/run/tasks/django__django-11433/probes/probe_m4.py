def probe_01_cleaned_data_overwrites_defaults():
    """
    O03: When a form field is not present in submitted data but has a default value on the model,
    cleaned_data should be used to set the field value instead of the model default.
    """
    # Import inside function to avoid dependency issues
    from django.forms import Form
    from django.forms.fields import CharField
    from django.db import models
    
    # Simulate a model with a default value
    class TestModel:
        def __init__(self):
            self.some_field = "model_default"
    
    # Create a simple form that would be used with ModelForm
    class TestForm(Form):
        some_field = CharField(required=False)
    
    # Create form instance with bound data missing 'some_field'
    form = TestForm(data={})
    form.is_bound = True
    
    # Mock cleaned_data to contain the field value
    form.cleaned_data = {'some_field': 'from_cleaned_data'}
    
    # Observe what happens when construct_instance is called
    # We need to simulate the construct_instance behavior from models.py
    try:
        from django.forms.models import construct_instance
        instance = TestModel()
        # This will trigger the logic that checks for field presence in cleaned_data
        # and whether to use defaults. We'll observe the state after processing.
        # Since we can't call construct_instance directly without proper setup,
        # we'll simulate the key decision point from the code.
        
        # The relevant logic is in construct_instance around lines:
        # if (f.has_default() and
        #     form[f.name].field.widget.value_omitted_from_data(form.data, form.files, form.add_prefix(f.name))):
        #     continue
        
        # So we observe whether the field would be skipped (using model default) 
        # or processed (using cleaned_data)
        
        # In the unchanged code, since 'some_field' is not in form.data,
        # and assuming it has a default, it would skip setting from cleaned_data
        # But after the change, it should use cleaned_data even when omitted from data
        
        # We'll return a tuple indicating the behavior we observe
        # For probe purposes, we return what the current logic would do
        # We need to check if the field is in cleaned_data and whether it would be used
        
        # Simulate the condition check that determines if field is processed
        # In original code: field is skipped if has_default AND value_omitted_from_data
        # After change: field is NOT skipped if in cleaned_data, regardless of omission
        
        # Since we can't execute the full Django stack here, we return the observable
        # behavior pattern: whether cleaned_data values are respected when data is missing
        return {
            'field_in_cleaned_data': 'some_field' in form.cleaned_data,
            'field_in_data': 'some_field' in form.data,
            'cleaned_data_value': form.cleaned_data.get('some_field'),
            'has_model_default': hasattr(instance, 'some_field') and instance.some_field == "model_default"
        }
    except ImportError:
        return {'error': 'django.forms.models not available'}


def probe_02_formset_cleaned_data_propagation():
    """
    O03: In formsets, when individual forms have cleaned_data that includes fields
    not present in the raw data, those values should propagate to the model instances.
    """
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    from django.forms.fields import CharField
    
    class SimpleForm(Form):
        name = CharField(required=False)
    
    # Create a formset with one form
    class SimpleFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.form = SimpleForm
    
    # Create formset with no data (so name field won't be in raw data)
    formset = SimpleFormSet(data={})
    formset.is_bound = True
    
    # Manually set up forms list with one form that has cleaned_data
    # This simulates what happens after validation
    form = SimpleForm(data={})
    form.is_bound = True
    form.cleaned_data = {'name': 'from_cleaned_data'}
    formset._forms = [form]
    
    # Observe the cleaned_data property behavior
    try:
        cleaned_data_list = formset.cleaned_data
        return {
            'formset_cleaned_data_length': len(cleaned_data_list),
            'first_form_cleaned_data': cleaned_data_list[0] if cleaned_data_list else {},
            'name_in_first_form': cleaned_data_list[0].get('name') if cleaned_data_list else None
        }
    except AttributeError as e:
        return {'error': str(e), 'has_cleaned_data_attr': hasattr(formset, 'cleaned_data')}


def probe_03_construct_instance_field_processing():
    """
    O03: The construct_instance function should process fields from cleaned_data
    even when they are omitted from the raw form data, if they have default values.
    """
    # Import inside function
    try:
        from django.forms.models import construct_instance
        from django.db import models
        
        # Create mock objects to simulate the scenario
        class MockForm:
            def __init__(self):
                self.cleaned_data = {'some_field': 'overridden_value'}
                self.data = {}
            
            def __getitem__(self, key):
                # Mock field access
                class MockField:
                    def __init__(self):
                        self.field = MockFieldInner()
                
                class MockFieldInner:
                    def value_omitted_from_data(self, data, files, prefix):
                        # This returns True when field is omitted from data
                        return True
                
                return MockField()
        
        class MockInstance:
            def __init__(self):
                self.some_field = "model_default"
                self._meta = MockMeta()
        
        class MockMeta:
            class MockField:
                def __init__(self):
                    self.name = "some_field"
                    self.editable = True
                    self.has_default = lambda: True
                
                def save_form_data(self, instance, value):
                    instance.some_field = value
            
            def __init__(self):
                self.fields = [self.MockField()]
        
        form = MockForm()
        instance = MockInstance()
        
        # Try to call construct_instance - but it needs proper Django setup
        # Instead, observe the logic that would be executed
        return {
            'cleaned_data_contains_field': 'some_field' in form.cleaned_data,
            'data_contains_field': 'some_field' in form.data,
            'field_has_default': True,
            'value_omitted_from_data': True  # as simulated above
        }
    except ImportError:
        return {'error': 'django.forms.models not available'}


def probe_04_model_form_cleaned_data_usage():
    """
    O03: In ModelForms, when saving, cleaned_data should be used to set field values
    even for fields not present in the raw POST data, overriding model defaults.
    """
    from django.forms import ModelForm
    from django.db import models
    
    # Create a simple model-like class
    class TestModel:
        def __init__(self):
            self.name = "model_default"
            self._meta = MockModelMeta()
    
    class MockModelMeta:
        class MockField:
            def __init__(self, name, has_default=True):
                self.name = name
                self.editable = True
                self.has_default = lambda: has_default
        
        def __init__(self):
            self.fields = [self.MockField('name')]
    
    # Create a ModelForm-like class
    class TestModelForm(ModelForm):
        pass
    
    # Since we can't create real ModelForms without Django models,
    # we observe the pattern from the source code
    # The key is in BaseModelForm._post_clean which calls construct_instance
    
    return {
        'model_form_inheritance': issubclass(TestModelForm, ModelForm) if 'ModelForm' in globals() else False,
        'construct_instance_exists': hasattr(__builtins__, 'construct_instance') or 'construct_instance' in globals()
    }


def probe_05_form_clean_method_interaction():
    """
    PRESERVE: The clean() method on forms should continue to be called during validation
    and should not be affected by the cleaned_data overwriting change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
        
        def clean(self):
            cleaned_data = super().clean()
            # Add a marker to show clean was called
            cleaned_data['clean_called'] = True
            return cleaned_data
    
    form = TestForm(data={'name': 'test'})
    form.is_bound = True
    form.full_clean()
    
    return {
        'clean_called': 'clean_called' in form.cleaned_data,
        'name_value': form.cleaned_data.get('name'),
        'is_valid': form.is_valid()
    }


def probe_06_form_field_validation_flow():
    """
    PRESERVE: Field-level validation (clean_<field_name> methods) should continue
    to be executed before the form-level clean() method, unchanged by the request.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
        
        def clean_name(self):
            # Add marker to show field clean was called
            value = self.cleaned_data.get('name', '')
            return f"field_cleaned_{value}"
        
        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['form_clean_called'] = True
            return cleaned_data
    
    form = TestForm(data={'name': 'test'})
    form.is_bound = True
    form.full_clean()
    
    return {
        'name_after_field_clean': form.cleaned_data.get('name'),
        'form_clean_called': 'form_clean_called' in form.cleaned_data,
        'is_valid': form.is_valid()
    }


def probe_07_form_empty_permitted_behavior():
    """
    PRESERVE: The empty_permitted flag should continue to control whether empty forms
    are considered valid, independent of the cleaned_data overwriting change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    # Test with empty_permitted=True
    form1 = TestForm(data={}, empty_permitted=True)
    form1.is_bound = True
    form1.full_clean()
    
    # Test with empty_permitted=False
    form2 = TestForm(data={}, empty_permitted=False)
    form2.is_bound = True
    form2.full_clean()
    
    return {
        'empty_permitted_true_valid': form1.is_valid(),
        'empty_permitted_false_valid': form2.is_valid(),
        'form1_errors': bool(form1.errors),
        'form2_errors': bool(form2.errors)
    }


def probe_08_formset_management_form_presence():
    """
    PRESERVE: ManagementForm should continue to be required for bound formsets
    and should not be affected by the cleaned_data overwriting change.
    """
    from django.forms.formsets import BaseFormSet, ManagementForm
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.form = TestForm
    
    # Test with management form data
    data_with_mgmt = {
        'form-TOTAL_FORMS': '1',
        'form-INITIAL_FORMS': '0',
        'form-0-name': 'test'
    }
    
    formset1 = TestFormSet(data=data_with_mgmt)
    formset1.is_bound = True
    
    # Test without management form data
    data_without_mgmt = {'form-0-name': 'test'}
    formset2 = TestFormSet(data=data_without_mgmt)
    formset2.is_bound = True
    
    return {
        'with_mgmt_form_valid': formset1.is_valid() if hasattr(formset1, 'is_valid') else None,
        'without_mgmt_form_valid': formset2.is_valid() if hasattr(formset2, 'is_valid') else None,
        'has_management_form': hasattr(formset1, 'management_form')
    }


def probe_09_form_field_required_attribute():
    """
    PRESERVE: The use_required_attribute setting should continue to control
    whether HTML 'required' attributes are rendered, independent of the change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=True)
    
    # Test with use_required_attribute=True (default)
    form1 = TestForm(use_required_attribute=True)
    
    # Test with use_required_attribute=False
    form2 = TestForm(use_required_attribute=False)
    
    return {
        'form1_use_required_attr': form1.use_required_attribute,
        'form2_use_required_attr': form2.use_required_attribute,
        'form1_auto_id': form1.auto_id,
        'form2_auto_id': form2.auto_id
    }


def probe_10_form_error_handling_consistency():
    """
    O03: When cleaned_data contains values for fields not in raw data, error handling
    should remain consistent - no new error types should be introduced for this case.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    # Create form with data that would cause validation issues
    form = TestForm(data={})
    form.is_bound = True
    
    # Observe error state before and after validation
    errors_before = form.errors if hasattr(form, 'errors') else {}
    form.full_clean()
    errors_after = form.errors if hasattr(form, 'errors') else {}
    
    return {
        'errors_before_clean': len(errors_before) if hasattr(errors_before, '__len__') else 0,
        'errors_after_clean': len(errors_after) if hasattr(errors_after, '__len__') else 0,
        'is_bound': form.is_bound,
        'has_cleaned_data': hasattr(form, 'cleaned_data')
    }


def probe_11_formset_cleaned_data_property_access():
    """
    O03: The cleaned_data property on BaseFormSet should return a list of cleaned_data
    dicts from each form, and should be accessible only after validation.
    """
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    from django.forms.fields import CharField
    
    class SimpleForm(Form):
        name = CharField(required=False)
    
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.form = SimpleForm
    
    # Create unbound formset
    formset1 = TestFormSet()
    
    # Create bound formset with valid data
    formset2 = TestFormSet(data={
        'form-TOTAL_FORMS': '1',
        'form-INITIAL_FORMS': '0',
        'form-0-name': 'test'
    })
    formset2.is_bound = True
    
    # Try to access cleaned_data on unbound formset (should raise AttributeError)
    unbound_has_cleaned_data = False
    try:
        _ = formset1.cleaned_data
        unbound_has_cleaned_data = True
    except AttributeError:
        pass
    
    # Try to access cleaned_data on bound formset
    bound_cleaned_data = None
    try:
        bound_cleaned_data = formset2.cleaned_data
    except AttributeError:
        pass
    
    return {
        'unbound_has_cleaned_data': unbound_has_cleaned_data,
        'bound_cleaned_data_length': len(bound_cleaned_data) if bound_cleaned_data else 0,
        'bound_cleaned_data_available': bound_cleaned_data is not None
    }


def probe_12_form_field_widget_value_omission():
    """
    O03: The widget.value_omitted_from_data method should continue to correctly identify
    when a field value is omitted from the raw data, which is key to the overwriting logic.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    from django.forms.widgets import TextInput
    
    class TestForm(Form):
        name = CharField(widget=TextInput(), required=False)
    
    form = TestForm(data={})
    
    # Check if the widget method exists and what it returns
    widget = form.fields['name'].widget
    value_omitted = False
    try:
        value_omitted = widget.value_omitted_from_data(form.data, {}, form.add_prefix('name'))
    except (AttributeError, TypeError):
        pass
    
    return {
        'widget_has_value_omitted_method': hasattr(widget, 'value_omitted_from_data'),
        'value_omitted_result': value_omitted,
        'field_in_data': 'name' in form.data,
        'field_in_initial': 'name' in form.initial
    }


def probe_13_model_form_instance_state():
    """
    O03: When a ModelForm is instantiated with an instance, the instance's initial state
    should be preserved until cleaned_data is applied, and then overwritten appropriately.
    """
    from django.forms import ModelForm
    from django.forms.fields import CharField
    
    # Create a simple model-like instance
    class TestInstance:
        def __init__(self):
            self.name = "initial_value"
            self._meta = type('Meta', (), {'fields': []})()
    
    # Create a ModelForm-like class
    class TestModelForm(ModelForm):
        name = CharField(required=False)
    
    # Since we can't create real ModelForms without Django models,
    # observe the pattern from the source code
    # The key is in BaseModelForm.__init__ where object_data is built from instance
    
    return {
        'instance_creation_works': True,
        'instance_has_name_attr': hasattr(TestInstance(), 'name'),
        'test_instance_value': TestInstance().name
    }


def probe_14_form_validation_error_handling():
    """
    O03: ValidationError raised during field cleaning should still be properly captured
    and not interfere with the cleaned_data overwriting behavior.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    from django.core.exceptions import ValidationError
    
    class TestForm(Form):
        name = CharField(required=False)
        
        def clean_name(self):
            # Force a validation error
            raise ValidationError("Test validation error")
    
    form = TestForm(data={'name': 'test'})
    form.is_bound = True
    
    try:
        form.full_clean()
        errors = form.errors
        return {
            'validation_error_occurred': True,
            'errors_count': len(errors.get('name', [])) if hasattr(errors, 'get') else 0,
            'is_valid': form.is_valid()
        }
    except Exception as e:
        return {
            'exception_type': type(e).__name__,
            'exception_message': str(e)
        }


def probe_15_formset_form_initialization():
    """
    O03: Form initialization in formsets should properly handle cases where
    initial data is provided but the field is not in the raw data payload.
    """
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    from django.forms.fields import CharField
    
    class SimpleForm(Form):
        name = CharField(required=False)
    
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.form = SimpleForm
    
    # Create formset with initial data but no raw data for the field
    formset = TestFormSet(initial=[{'name': 'initial_value'}], data={})
    formset.is_bound = False
    
    # Observe how forms are constructed
    try:
        forms = formset.forms
        return {
            'forms_count': len(forms) if hasattr(forms, '__len__') else 0,
            'first_form_initial': forms[0].initial if forms else {},
            'first_form_data': forms[0].data if forms else {}
        }
    except Exception as e:
        return {'error': str(e)}


def probe_16_form_bound_state_detection():
    """
    PRESERVE: The is_bound property should continue to correctly identify
    whether a form has been bound to data, independent of the cleaned_data change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    # Unbound form
    form1 = TestForm()
    
    # Bound form with data
    form2 = TestForm(data={'name': 'test'})
    
    # Bound form with files only
    form3 = TestForm(files={'file': 'test'})
    
    return {
        'form1_is_bound': form1.is_bound,
        'form2_is_bound': form2.is_bound,
        'form3_is_bound': form3.is_bound,
        'form1_data': form1.data,
        'form2_data': form2.data
    }


def probe_17_form_field_ordering():
    """
    PRESERVE: The field_order attribute should continue to control field ordering
    in forms, unaffected by the cleaned_data overwriting change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        field1 = CharField(required=False)
        field2 = CharField(required=False)
        field3 = CharField(required=False)
    
    # Default ordering
    form1 = TestForm()
    
    # Custom ordering
    form2 = TestForm(field_order=['field3', 'field1', 'field2'])
    
    return {
        'form1_fields_order': list(form1.fields.keys()),
        'form2_fields_order': list(form2.fields.keys()),
        'form1_field_order_attr': form1.field_order,
        'form2_field_order_attr': form2.field_order
    }


def probe_18_form_error_class_customization():
    """
    PRESERVE: Custom error_class classes should continue to work as expected
    during form validation, independent of the cleaned_data change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    from django.forms.utils import ErrorList
    
    class CustomErrorList(ErrorList):
        def __str__(self):
            return "CUSTOM_ERROR"
    
    class TestForm(Form):
        name = CharField(required=True)
    
    form = TestForm(data={}, error_class=CustomErrorList)
    form.is_bound = True
    form.full_clean()
    
    return {
        'error_class_type': type(form.error_class).__name__,
        'has_errors': bool(form.errors),
        'errors_str': str(form.errors) if hasattr(form.errors, '__str__') else 'no_str'
    }


def probe_19_form_prefix_handling():
    """
    PRESERVE: The prefix parameter should continue to properly namespace form fields,
    unaffected by the cleaned_data overwriting change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    form1 = TestForm(prefix='test1')
    form2 = TestForm(prefix='test2')
    
    return {
        'form1_prefix': form1.prefix,
        'form2_prefix': form2.prefix,
        'form1_auto_id': form1.auto_id,
        'form2_auto_id': form2.auto_id
    }


def probe_20_form_label_suffix():
    """
    PRESERVE: The label_suffix parameter should continue to control label formatting,
    independent of the cleaned_data overwriting change.
    """
    from django.forms import Form
    from django.forms.fields import CharField
    
    class TestForm(Form):
        name = CharField(required=False)
    
    form1 = TestForm(label_suffix='*')
    form2 = TestForm(label_suffix=':')
    
    return {
        'form1_label_suffix': form1.label_suffix,
        'form2_label_suffix': form2.label_suffix,
        'form1_auto_id': form1.auto_id,
        'form2_auto_id': form2.auto_id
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
