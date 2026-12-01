"""
PROBES for model formset 'edit only' functionality change request.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_has_edit_only_parameter():
    """PRESERVE: modelformset_factory accepts no edit_only parameter in current code."""
    from django.forms.models import modelformset_factory
    import inspect
    sig = inspect.signature(modelformset_factory)
    return list(sig.parameters.keys())


def probe_02_base_model_formset_has_edit_only_attr():
    """PRESERVE: BaseModelFormSet does not have edit_only attribute in current code."""
    from django.forms.models import BaseModelFormSet
    return hasattr(BaseModelFormSet, 'edit_only')


def probe_03_modelformset_factory_signature():
    """PRESERVE: modelformset_factory signature includes expected parameters but not edit_only."""
    from django.forms.models import modelformset_factory
    import inspect
    sig = inspect.signature(modelformset_factory)
    params = list(sig.parameters.keys())
    # Expected core parameters
    expected = ['form', 'formset', 'extra', 'can_delete', 'can_order', 'max_num', 'fields', 'exclude', 'widgets']
    present = {p: p in params for p in expected}
    return present


def probe_04_base_formset_total_form_count_with_extra_zero():
    """PRESERVE: BaseFormSet.total_form_count() behavior with extra=0 and initial data."""
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    
    class TestForm(Form):
        pass
    
    # Simulate formset with extra=0 and some initial forms
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            self.extra = 0
            self.min_num = 0
            self.max_num = 1000
            self.absolute_max = 2000
            super().__init__(*args, **kwargs)
        
        def initial_form_count(self):
            return 3
        
        def total_form_count(self):
            # Override to test logic path
            if self.is_bound:
                return 5
            else:
                initial_forms = self.initial_form_count()
                total_forms = max(initial_forms, self.min_num) + self.extra
                if initial_forms > self.max_num >= 0:
                    total_forms = initial_forms
                elif total_forms > self.max_num >= 0:
                    total_forms = self.max_num
                return total_forms
    
    fs = TestFormSet()
    return fs.total_form_count()


def probe_05_modelformset_factory_returns_class():
    """PRESERVE: modelformset_factory returns a class that inherits from BaseModelFormSet."""
    from django.forms.models import modelformset_factory
    from django.forms.formsets import BaseFormSet
    
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    FormSetClass = modelformset_factory(MockModel, extra=0)
    return issubclass(FormSetClass, BaseFormSet)


def probe_06_base_model_formset_init_parameters():
    """PRESERVE: BaseModelFormSet.__init__ signature does not include edit_only."""
    from django.forms.models import BaseModelFormSet
    import inspect
    sig = inspect.signature(BaseModelFormSet.__init__)
    return list(sig.parameters.keys())


def probe_07_formset_factory_signature():
    """PRESERVE: formset_factory signature does not include edit_only."""
    from django.forms.formsets import formset_factory
    import inspect
    sig = inspect.signature(formset_factory)
    return list(sig.parameters.keys())


def probe_08_modelformset_factory_with_fields():
    """PRESERVE: modelformset_factory works with fields parameter in current code."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    try:
        FormSetClass = modelformset_factory(MockModel, fields=['name'], extra=1)
        return {'has_fields': True, 'extra': 1}
    except Exception as e:
        return {'has_fields': False, 'error': type(e).__name__}


def probe_09_base_formset_management_form_fields():
    """PRESERVE: ManagementForm fields are fixed and do not include edit_only."""
    from django.forms.formsets import ManagementForm
    form = ManagementForm()
    return list(form.fields.keys())


def probe_10_modelformset_factory_can_delete_behavior():
    """PRESERVE: can_delete parameter behavior in modelformset_factory."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    FormSetClass = modelformset_factory(MockModel, can_delete=True, extra=0)
    instance = FormSetClass()
    return {'can_delete': getattr(instance, 'can_delete', None)}


def probe_11_base_formset_extra_forms_property():
    """PRESERVE: BaseFormSet.extra_forms property behavior with extra=0."""
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    
    class TestForm(Form):
        pass
    
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            self.extra = 0
            self.min_num = 0
            self.max_num = 1000
            self.absolute_max = 2000
            self.form = TestForm
            super().__init__(*args, **kwargs)
        
        def initial_form_count(self):
            return 2
        
        def total_form_count(self):
            return 2  # With extra=0, should be just initial
    
    fs = TestFormSet()
    # Force forms creation
    _ = fs.forms
    return len(fs.extra_forms)


def probe_12_modelformset_factory_with_exclude():
    """PRESERVE: modelformset_factory works with exclude parameter."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    try:
        FormSetClass = modelformset_factory(MockModel, exclude=['id'], extra=1)
        return {'has_exclude': True, 'extra': 1}
    except Exception as e:
        return {'has_exclude': False, 'error': type(e).__name__}


def probe_13_base_formset_initial_forms_property():
    """PRESERVE: BaseFormSet.initial_forms property behavior."""
    from django.forms.formsets import BaseFormSet
    from django.forms import Form
    
    class TestForm(Form):
        pass
    
    class TestFormSet(BaseFormSet):
        def __init__(self, *args, **kwargs):
            self.extra = 1
            self.min_num = 0
            self.max_num = 1000
            self.absolute_max = 2000
            self.form = TestForm
            super().__init__(*args, **kwargs)
        
        def initial_form_count(self):
            return 3
        
        def total_form_count(self):
            return 4
    
    fs = TestFormSet()
    # Force forms creation
    _ = fs.forms
    return len(fs.initial_forms)


def probe_14_modelformset_factory_with_max_num():
    """PRESERVE: modelformset_factory respects max_num parameter."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    FormSetClass = modelformset_factory(MockModel, max_num=5, extra=10)
    instance = FormSetClass()
    return {'max_num': getattr(instance, 'max_num', None), 'extra': getattr(instance, 'extra', None)}


def probe_15_base_formset_deletion_field_name():
    """PRESERVE: DELETION_FIELD_NAME constant value."""
    from django.forms.formsets import DELETION_FIELD_NAME
    return DELETION_FIELD_NAME


def probe_16_modelformset_factory_with_can_order():
    """PRESERVE: modelformset_factory respects can_order parameter."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    FormSetClass = modelformset_factory(MockModel, can_order=True, extra=0)
    instance = FormSetClass()
    return {'can_order': getattr(instance, 'can_order', None)}


def probe_17_base_formset_min_num_default():
    """PRESERVE: BaseFormSet min_num default value."""
    from django.forms.formsets import BaseFormSet
    fs = BaseFormSet()
    return getattr(fs, 'min_num', None)


def probe_18_modelformset_factory_with_widgets():
    """PRESERVE: modelformset_factory accepts widgets parameter."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    try:
        FormSetClass = modelformset_factory(MockModel, widgets={}, extra=0)
        return {'has_widgets': True}
    except Exception as e:
        return {'has_widgets': False, 'error': type(e).__name__}


def probe_19_base_formset_absolute_max_default():
    """PRESERVE: BaseFormSet absolute_max default value."""
    from django.forms.formsets import BaseFormSet
    fs = BaseFormSet()
    return getattr(fs, 'absolute_max', None)


def probe_20_modelformset_factory_with_error_messages():
    """PRESERVE: modelformset_factory accepts error_messages parameter."""
    from django.forms.models import modelformset_factory
    # Use minimal mock model-like object
    class MockModel:
        pass
    
    try:
        FormSetClass = modelformset_factory(MockModel, error_messages={}, extra=0)
        return {'has_error_messages': True}
    except Exception as e:
        return {'has_error_messages': False, 'error': type(e).__name__}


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
