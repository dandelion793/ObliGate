import tempfile
import os
import sys
from unittest import mock

def probe_01_meta_callback_inherited():
    """
    O01: modelform_factory should use the formfield_callback from the base form's Meta class when the formfield_callback parameter is None (the default value) and the base form has a Meta.formfield_callback attribute.
    """
    # Set up minimal Django settings
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    # Define model
    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    # Define callback
    def all_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    # Define base form with Meta.formfield_callback
    class MyForm(forms.ModelForm):
        class Meta:
            model = MyModel
            formfield_callback = all_required
            fields = ['active', 'name']

    # Create factory form without explicit formfield_callback (should inherit from Meta)
    FactoryForm = forms.modelform_factory(MyModel, form=MyForm)
    
    # Check if the generated form uses the callback by inspecting field requiredness
    # We'll create an instance and check the fields
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_02_explicit_callback_overrides_meta():
    """
    O02: modelform_factory should preserve the existing behavior when an explicit formfield_callback parameter is provided (non-None value), using that callback instead of the base form's Meta callback.
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    def all_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    def none_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = False
        return formfield

    class MyForm(forms.ModelForm):
        class Meta:
            model = MyModel
            formfield_callback = all_required
            fields = ['active', 'name']

    # Create factory form with explicit callback (should override Meta)
    FactoryForm = forms.modelform_factory(MyModel, form=MyForm, formfield_callback=none_required)
    
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_03_no_meta_class_fallbacks_to_none():
    """
    O03: modelform_factory should not change the behavior when no base form Meta class exists or when the base form's Meta class does not have a formfield_callback attribute (should continue to use None).
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    # Base form without Meta.formfield_callback
    class MyForm(forms.ModelForm):
        class Meta:
            model = MyModel
            fields = ['active', 'name']

    # Create factory form - should use None callback (default behavior)
    FactoryForm = forms.modelform_factory(MyModel, form=MyForm)
    
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_04_explicit_none_preserves_none():
    """
    O07: The modelform_factory function should not break existing functionality where formfield_callback=None is explicitly passed - this should still result in None being used, not the base form's Meta callback.
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    def all_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class MyForm(forms.ModelForm):
        class Meta:
            model = MyModel
            formfield_callback = all_required
            fields = ['active', 'name']

    # Explicitly pass None - should ignore Meta callback
    FactoryForm = forms.modelform_factory(MyModel, form=MyForm, formfield_callback=None)
    
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_05_metaclass_inheritance_unchanged():
    """
    O05: The ModelFormMetaclass should continue to work as before, with its current logic for inheriting formfield_callback from parent classes.
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    def all_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    # Parent form with formfield_callback in Meta
    class ParentForm(forms.ModelForm):
        class Meta:
            model = MyModel
            formfield_callback = all_required
            fields = ['active']

    # Child form inheriting from ParentForm
    class ChildForm(ParentForm):
        class Meta:
            model = MyModel
            fields = ['active', 'name']

    # Check if child form inherits the callback
    form_instance = ChildForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_06_meta_callback_used_when_none_parameter():
    """
    O06: When modelform_factory creates the new Meta class, it should inherit the formfield_callback from the base form's Meta class if the formfield_callback parameter is None, rather than only setting it when the parameter is truthy.
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    def all_required(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class MyForm(forms.ModelForm):
        class Meta:
            model = MyModel
            formfield_callback = all_required
            fields = ['active', 'name']

    # This is the core scenario from the change request: default parameter (None) should inherit from Meta
    FactoryForm = forms.modelform_factory(MyModel, form=MyForm)  # No formfield_callback parameter
    
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
    }


def probe_07_backward_compatibility_explicit_callback():
    """
    O04: modelform_factory should maintain backward compatibility for all existing use cases where the formfield_callback parameter is explicitly provided.
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    def custom_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        # Mark with a custom attribute to verify it was called
        formfield._custom_callback_used = True
        return formfield

    # Use explicit callback - should work as before
    FactoryForm = forms.modelform_factory(MyModel, formfield_callback=custom_callback)
    
    form_instance = FactoryForm()
    # Check if custom callback was used by looking for the marker
    active_field = form_instance.fields['active']
    name_field = form_instance.fields['name']
    return {
        'active_has_custom': getattr(active_field, '_custom_callback_used', False),
        'name_has_custom': getattr(name_field, '_custom_callback_used', False),
    }


def probe_08_no_base_form_meta():
    """
    O03: modelform_factory should not change the behavior when no base form Meta class exists (should continue to use None).
    """
    import django
    from django.conf import settings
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
            INSTALLED_APPS=[
                'django.contrib.contenttypes',
                'django.contrib.auth',
            ],
        )
        django.setup()

    from django import forms
    from django.db import models

    class MyModel(models.Model):
        active = models.BooleanField()
        name = models.CharField(max_length=64, blank=True, null=True)

        class Meta:
            app_label = 'test'

    # Base form without any Meta class at all
    class MyForm(forms.ModelForm):
        pass

    # This should fail because no Meta.model is defined, but let's provide one via parameters
    # Instead, create a form with Meta but no formfield_callback
    class MyFormWithMeta(forms.ModelForm):
        class Meta:
            model = MyModel
            fields = ['active', 'name']

    # Create factory form - should use None callback
    FactoryForm = forms.modelform_factory(MyModel, form=MyFormWithMeta)
    
    form_instance = FactoryForm()
    return {
        'active_required': form_instance.fields['active'].required,
        'name_required': form_instance.fields['name'].required,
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
