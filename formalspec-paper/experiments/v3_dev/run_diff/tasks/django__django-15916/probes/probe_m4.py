"""
PROBES for modelform_factory formfield_callback behavior change.
Each probe observes behavior without asserting; returns plain data.
"""

def probe_01_meta_callback_inherited_when_none():
    """
    O01: modelform_factory should use Meta.formfield_callback when formfield_callback=None (default)
    and base form has Meta.formfield_callback.
    """
    from django import forms
    from django.db import models

    # Define test model
    class TestModel(models.Model):
        name = models.CharField(max_length=100)
        active = models.BooleanField()

    # Define base form with Meta.formfield_callback
    def callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name', 'active']
            formfield_callback = callback

    # Create factory form with default (None) formfield_callback
    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm)

    # Observe: check if fields are required (indicating callback was used)
    form_instance = FactoryForm()
    name_required = form_instance.fields['name'].required
    active_required = form_instance.fields['active'].required
    return {'name_required': name_required, 'active_required': active_required}


def probe_02_explicit_callback_overrides_meta():
    """
    O02: modelform_factory should preserve existing behavior when explicit formfield_callback provided
    (non-None), using that instead of Meta callback.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    def explicit_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = False
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    # Use explicit callback that makes fields NOT required
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=explicit_callback)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_03_no_meta_no_callback():
    """
    O03: modelform_factory should not change behavior when no base form Meta exists
    or Meta lacks formfield_callback (should continue to use None).
    PRESERVE: This is existing behavior that must be maintained.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    class BaseForm(forms.ModelForm):
        # No Meta class at all
        pass

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm)

    form_instance = FactoryForm()
    # Should be same as default behavior: fields not required unless model says so
    # Check that field is NOT required (since CharField default is required=True, but we want to see
    # if callback was applied - if callback was applied with None, it wouldn't change requirement)
    # Better: check if formfield_callback was used by seeing if field has been modified
    # Since no callback is applied, field should have default required=True for CharField
    return {'name_required': form_instance.fields['name'].required}


def probe_04_meta_without_formfield_callback():
    """
    O03: modelform_factory should not change behavior when base form's Meta exists but lacks formfield_callback.
    """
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

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_05_backward_compatibility_explicit_none():
    """
    O07: modelform_factory should not break existing functionality where formfield_callback=None is explicitly passed.
    Should still result in None being used, not the base form's Meta callback.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    # Explicitly pass None - should NOT use meta_callback
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=None)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_06_formfield_callback_attribute_on_class():
    """
    O04: modelform_factory should maintain backward compatibility for all existing use cases
    where formfield_callback parameter is explicitly provided.
    PRESERVE: Ensure explicit non-None callback works as before.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def explicit_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = False
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=explicit_callback)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_07_metaclass_inheritance_preserved():
    """
    O05: ModelFormMetaclass should continue to work as before, with current logic for inheriting
    formfield_callback from parent classes.
    PRESERVE: Test that inheritance from parent forms still works.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def parent_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class ParentForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = parent_callback

    class ChildForm(ParentForm):
        pass

    # ChildForm should inherit formfield_callback from ParentForm.Meta
    form_instance = ChildForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_08_modelform_factory_meta_inheritance():
    """
    O06: When modelform_factory creates new Meta class, it should inherit formfield_callback
    from base form's Meta if formfield_callback parameter is None.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm)

    # Check if the generated form's Meta has the callback
    # We can't access Meta directly on instance, but we can check if the callback was used
    # by examining field properties
    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_09_formfield_callback_none_vs_falsey():
    """
    O01 [A vs B vs C vs D]: Different patches handle falsy values differently.
    Test with formfield_callback=[] (falsy but not None) to see which patches treat it as explicit.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    # Pass empty list - falsy but not None. Should be treated as explicit value, not trigger Meta fallback.
    try:
        FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=[])
        form_instance = FactoryForm()
        return {'name_required': form_instance.fields['name'].required, 'error': None}
    except Exception as e:
        return {'name_required': None, 'error': type(e).__name__}


def probe_10_formfield_callback_zero():
    """
    O01 [A vs B vs C vs D]: Test with formfield_callback=0 (falsy but not None).
    Patch A uses `if formfield_callback:` which would skip 0, while others use `is not None`.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    # Pass integer 0 - falsy but not None
    try:
        FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=0)
        form_instance = FactoryForm()
        return {'name_required': form_instance.fields['name'].required, 'error': None}
    except Exception as e:
        return {'name_required': None, 'error': type(e).__name__}


def probe_11_no_base_form():
    """
    O03 [A vs B vs C vs D]: Behavior when no base form is provided (only model).
    All patches should behave the same as original, but verify.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_12_meta_callback_from_parent_class():
    """
    O05 [B vs C vs D]: ModelFormMetaclass inheritance behavior with multiple inheritance levels.
    Test that formfield_callback is inherited from grandparent Meta when parent doesn't have it.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def grandparent_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class GrandParentForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = grandparent_callback

    class ParentForm(GrandParentForm):
        # No Meta, so should inherit from GrandParent
        pass

    class ChildForm(ParentForm):
        pass

    form_instance = ChildForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_13_formfield_callback_attribute_on_form_class():
    """
    O01 [A vs B vs C vs D]: Test when formfield_callback is set as class attribute (not in Meta).
    Original behavior uses class attribute, patches may differ in priority.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def class_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = False
        return formfield

    class BaseForm(forms.ModelForm):
        formfield_callback = class_callback  # class attribute

        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback  # Meta attribute

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_14_explicit_none_with_meta_present():
    """
    O07 [A vs B vs C vs D]: Explicit formfield_callback=None with Meta present.
    Should use None, not Meta callback. Patches differ in how they handle this.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=None)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_15_formfield_callback_empty_string():
    """
    O01 [A vs B vs C vs D]: Test with formfield_callback='' (falsy string).
    Patch A would skip it, others would use it as explicit value.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def meta_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = meta_callback

    from django.forms.models import modelform_factory
    try:
        FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback='')
        form_instance = FactoryForm()
        return {'name_required': form_instance.fields['name'].required, 'error': None}
    except Exception as e:
        return {'name_required': None, 'error': type(e).__name__}


def probe_16_modelform_factory_with_no_form_arg():
    """
    O03 [A vs B vs C vs D]: modelform_factory called without form argument at all.
    Should work as before (create fresh ModelForm).
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_17_formfield_callback_none_in_meta_only():
    """
    O03 [A vs B vs C vs D]: Base form has Meta with formfield_callback=None.
    Should use None, not try to inherit from parents.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def parent_callback(field, **kwargs):
        formfield = field.formfield(**kwargs)
        formfield.required = True
        return formfield

    class ParentForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = parent_callback

    class BaseForm(ParentForm):
        class Meta:
            model = TestModel
            fields = ['name']
            formfield_callback = None  # Explicit None in Meta

    from django.forms.models import modelform_factory
    FactoryForm = modelform_factory(TestModel, form=BaseForm)

    form_instance = FactoryForm()
    return {'name_required': form_instance.fields['name'].required}


def probe_18_formfield_callback_callable_false():
    """
    O02 [A vs B vs C vs D]: Test with formfield_callback=bool (callable that returns False).
    Should be treated as explicit callable, not None.
    """
    from django import forms
    from django.db import models

    class TestModel(models.Model):
        name = models.CharField(max_length=100)

    def false_callback(field, **kwargs):
        return None  # returns None, but is callable

    class BaseForm(forms.ModelForm):
        class Meta:
            model = TestModel
            fields = ['name']

    from django.forms.models import modelform_factory
    try:
        FactoryForm = modelform_factory(TestModel, form=BaseForm, formfield_callback=false_callback)
        form_instance = FactoryForm()
        return {'name_required': form_instance.fields['name'].required, 'error': None}
    except Exception as e:
        return {'name_required': None, 'error': type(e).__name__}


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
