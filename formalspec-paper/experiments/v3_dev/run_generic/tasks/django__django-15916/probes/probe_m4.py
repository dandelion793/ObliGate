def probe_01_meta_callback_inherited_when_none():
    """O01: modelform_factory uses base form's Meta.formfield_callback when formfield_callback=None"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = callback
    
    # Import inside function to avoid early import issues
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    # Check if the generated form's Meta has the callback
    return getattr(FactoryForm._meta, 'formfield_callback', None) is callback


def probe_02_explicit_callback_overrides_meta():
    """O02: modelform_factory preserves explicit formfield_callback parameter over Meta"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    def explicit_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=explicit_callback)
    return getattr(FactoryForm._meta, 'formfield_callback', None) is explicit_callback


def probe_03_no_meta_class_falls_back_to_none():
    """O03: modelform_factory uses None when no base form Meta class exists"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    # Base form without Meta class
    class BaseForm(forms.ModelForm):
        pass
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', 'MISSING') is None


def probe_04_meta_without_formfield_callback_falls_back_to_none():
    """O03: modelform_factory uses None when base form's Meta lacks formfield_callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            # No formfield_callback attribute
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', 'MISSING') is None


def probe_05_backward_compatibility_explicit_none():
    """O07: modelform_factory respects explicit formfield_callback=None (not fallback to Meta)"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=None)
    return getattr(FactoryForm._meta, 'formfield_callback', 'MISSING') is None


def probe_06_formfield_callback_propagation_to_fields():
    """O01: When Meta callback is inherited, it's actually used in field creation"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        active = models.BooleanField()
    
    # Track how many times callback is called
    call_count = 0
    
    def counting_callback(field, **kwargs):
        nonlocal call_count
        call_count += 1
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'active']
            formfield_callback = counting_callback
    
    from django.forms.models import modelform_factory
    
    # Create factory form - this should trigger callback for each field
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    
    # Instantiate to trigger field creation
    form_instance = FactoryForm()
    
    # Count actual field creation calls by checking if fields exist and were created with callback
    # We can't directly observe internal calls, but we can check that fields are present
    # and that the callback was used during form instantiation
    return call_count


def probe_07_modelform_metaclass_inheritance_preserved():
    """PRESERVE: ModelFormMetaclass continues to inherit formfield_callback from parent classes"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def parent_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class ParentForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = parent_callback
    
    class ChildForm(ParentForm):
        pass
    
    # Check that ChildForm inherits the callback from ParentForm's Meta
    return getattr(ChildForm._meta, 'formfield_callback', None) is parent_callback


def probe_08_modelform_metaclass_no_parent_callback():
    """PRESERVE: ModelFormMetaclass uses None when no parent has Meta.formfield_callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            # No formfield_callback
    
    class ChildForm(BaseForm):
        pass
    
    return getattr(ChildForm._meta, 'formfield_callback', 'MISSING') is None


def probe_09_modelform_metaclass_explicit_override():
    """PRESERVE: ModelFormMetaclass allows explicit formfield_callback override"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def parent_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    def child_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class ParentForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = parent_callback
    
    class ChildForm(ParentForm):
        formfield_callback = child_callback
    
    return getattr(ChildForm._meta, 'formfield_callback', None) is child_callback


def probe_10_modelform_factory_with_no_base_form():
    """O03: modelform_factory works without base form (uses default behavior)"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    from django.forms.models import modelform_factory
    
    # Call without form parameter
    FactoryForm = modelform_factory(TestModel)
    return getattr(FactoryForm._meta, 'formfield_callback', 'MISSING') is None


def probe_11_modelform_factory_explicit_callback_none_vs_omitted():
    """O07: Distinguish between omitted parameter (should use Meta) vs explicit None (should not)"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    # Case 1: parameter omitted (should use Meta callback)
    FactoryForm1 = modelform_factory(TestModel, form=BaseForm)
    callback1 = getattr(FactoryForm1._meta, 'formfield_callback', None)
    
    # Case 2: parameter explicitly None (should use None)
    FactoryForm2 = modelform_factory(TestModel, form=BaseForm, formfield_callback=None)
    callback2 = getattr(FactoryForm2._meta, 'formfield_callback', None)
    
    return (callback1 is meta_callback, callback2 is None)


def probe_12_modelform_factory_inheritance_chain():
    """O06: modelform_factory creates new Meta inheriting formfield_callback from base form's Meta"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    
    # Check that the new Meta class has the inherited callback
    # Also verify it's not just the same object reference but properly inherited
    return hasattr(FactoryForm._meta, 'formfield_callback') and FactoryForm._meta.formfield_callback is meta_callback


def probe_13_modelform_factory_multiple_inheritance():
    """O03: modelform_factory handles case where base form has multiple parents but only one has Meta.formfield_callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def callback1(field, **kwargs):
        return field.formfield(**kwargs)
    
    def callback2(field, **kwargs):
        return field.formfield(**kwargs)
    
    class Parent1(forms.Form):
        pass
    
    class Parent2(forms.Form):
        pass
    
    class BaseForm(Parent1, Parent2, forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = callback1
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', None) is callback1


def probe_14_modelform_factory_empty_fields():
    """O03: modelform_factory handles empty fields list with Meta callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = []  # Empty fields
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', None) is meta_callback


def probe_15_modelform_factory_all_fields():
    """O06: modelform_factory handles ALL_FIELDS with Meta callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = '__all__'
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', None) is meta_callback


def probe_16_modelform_factory_exclude_used():
    """O03: modelform_factory handles exclude parameter with Meta callback"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        active = models.BooleanField()
    
    def meta_callback(field, **kwargs):
        return field.formfield(**kwargs)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            exclude = ['active']
            formfield_callback = meta_callback
    
    from django.forms.models import modelform_factory
    
    FactoryForm = modelform_factory(TestModel, form=BaseForm)
    return getattr(FactoryForm._meta, 'formfield_callback', None) is meta_callback


def probe_17_modelform_factory_widgets_parameter():
    """PRESERVE: modelform_factory maintains backward compatibility with widgets parameter"""
    from django import forms
    from django.db import models
    from django.forms.widgets import TextInput
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
    
    from django.forms.models import modelform_factory
    
    # Use widgets parameter - should work regardless of formfield_callback changes
    FactoryForm = modelform_factory(TestModel, form=BaseForm, widgets={'name': TextInput})
    return 'name' in FactoryForm.base_fields and isinstance(FactoryForm.base_fields['name'].widget, TextInput)


def probe_18_modelform_factory_localized_fields():
    """PRESERVE: modelform_factory maintains backward compatibility with localized_fields parameter"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
    
    from django.forms.models import modelform_factory
    
    # Use localized_fields parameter - should work regardless of formfield_callback changes
    FactoryForm = modelform_factory(TestModel, form=BaseForm, localized_fields=['name'])
    return 'name' in FactoryForm.base_fields


def probe_19_modelform_factory_error_messages():
    """PRESERVE: modelform_factory maintains backward compatibility with error_messages parameter"""
    from django import forms
    from django.db import models
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
    
    from django.forms.models import modelform_factory
    
    # Use error_messages parameter - should work regardless of formfield_callback changes
    FactoryForm = modelform_factory(
        TestModel, 
        form=BaseForm, 
        error_messages={'name': {'required': 'Custom required message'}}
    )
    return 'name' in FactoryForm.base_fields


def probe_20_modelform_factory_field_classes():
    """PRESERVE: modelform_factory maintains backward compatibility with field_classes parameter"""
    from django import forms
    from django.db import models
    from django.forms.fields import CharField
    
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
    
    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
    
    from django.forms.models import modelform_factory
    
    # Use field_classes parameter - should work regardless of formfield_callback changes
    FactoryForm = modelform_factory(
        TestModel, 
        form=BaseForm, 
        field_classes={'name': CharField}
    )
    return 'name' in FactoryForm.base_fields and isinstance(FactoryForm.base_fields['name'], CharField)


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
