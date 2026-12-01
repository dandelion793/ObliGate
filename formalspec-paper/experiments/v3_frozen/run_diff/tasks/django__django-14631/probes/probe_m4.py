import datetime
from django import forms
from django.forms import DateTimeField, CharField, FileField
from django.core.exceptions import ValidationError


def probe_01_disabled_field_initial_access():
    """O02: BaseForm._clean_fields() accesses initial values via BoundField.initial property when field is disabled.
    O01 [A vs B vs C vs D]: All patches access bf.initial for disabled fields, but unchanged code calls get_initial_for_field directly.
    """
    class TestForm(forms.Form):
        disabled_field = CharField(disabled=True, initial="disabled_initial")
    
    form = TestForm({})
    # Trigger _clean_fields by accessing cleaned_data
    try:
        _ = form.cleaned_data
    except Exception:
        pass
    # Observe that BoundField.initial was accessed (we can't observe internal calls directly,
    # but we can check that the value used matches what BoundField.initial returns)
    bf = form['disabled_field']
    return {
        'bound_field_initial': bf.initial,
        'form_get_initial_for_field': form.get_initial_for_field(bf.field, 'disabled_field'),
        'is_bound': form.is_bound,
    }


def probe_02_non_disabled_field_data_access():
    """O01: BaseForm._clean_fields() accesses field values via BoundField.data when field is not disabled.
    O03 [A vs B vs C vs D]: All patches use bf.data for non-disabled fields, unchanged uses _field_data_value.
    """
    class TestForm(forms.Form):
        regular_field = CharField()
    
    form = TestForm({'regular_field': 'submitted_value'})
    # Trigger _clean_fields
    try:
        _ = form.cleaned_data
    except Exception:
        pass
    bf = form['regular_field']
    return {
        'bound_field_data': bf.data,
        'field_data_value_result': form._field_data_value(bf.field, form.add_prefix('regular_field')),
        'is_bound': form.is_bound,
    }


def probe_03_changed_data_via_boundfield():
    """O03: BaseForm.changed_data accesses field values via BoundField.data method.
    O04 [A vs B vs C vs D]: All patches use BoundField methods for changed_data, unchanged uses _field_data_value.
    """
    class TestForm(forms.Form):
        test_field = CharField()
    
    form = TestForm({'test_field': 'new_value'})
    # Access changed_data to trigger computation
    changed = form.changed_data
    bf = form['test_field']
    return {
        'changed_data': changed,
        'bound_field_data': bf.data,
        'bound_field_initial': bf.initial,
        'is_bound': form.is_bound,
    }


def probe_04_disabled_field_in_changed_data():
    """O05: Behavior preserved for disabled fields in changed_data.
    PRESERVE [A vs B vs C vs D]: All patches should preserve that disabled fields never appear in changed_data.
    """
    class TestForm(forms.Form):
        disabled_field = CharField(disabled=True, initial="initial_value")
    
    form = TestForm({})
    return {
        'changed_data': form.changed_data,
        'is_bound': form.is_bound,
        'field_disabled': form.fields['disabled_field'].disabled,
    }


def probe_05_hidden_initial_field_behavior():
    """O05: Behavior preserved for hidden initial fields (show_hidden_initial=True).
    O04 [A vs B vs C vs D]: Different patches handle hidden initial fields differently in _did_change/has_changed.
    """
    class TestForm(forms.Form):
        hidden_field = CharField(show_hidden_initial=True, initial="initial_value")
    
    # Submit data that differs from initial
    form = TestForm({'hidden_field': 'different_value', 'initial-hidden_field': 'initial_value'})
    return {
        'changed_data': form.changed_data,
        'field_show_hidden_initial': form.fields['hidden_field'].show_hidden_initial,
        'is_bound': form.is_bound,
    }


def probe_06_datetime_microsecond_handling():
    """O05: Behavior preserved for datetime fields with microseconds handling.
    PRESERVE [A vs B vs C vs D]: All patches must preserve microsecond truncation logic from BoundField.initial.
    """
    now = datetime.datetime(2006, 10, 25, 14, 30, 45, 123456)
    
    class TestForm(forms.Form):
        dt_field = DateTimeField(initial=now)
    
    form = TestForm({})
    bf = form['dt_field']
    return {
        'bound_field_initial': bf.initial,
        'microsecond_truncated': getattr(bf.initial, 'microsecond', None) != 123456,
        'original_microsecond': 123456,
        'initial_microsecond': getattr(bf.initial, 'microsecond', None),
    }


def probe_07_file_field_clean_with_initial():
    """O07: BaseForm._clean_fields() continues to call field.clean() with appropriate value for FileField.
    O01/O02 [A vs B vs C]: Patches A, B, C all use bf.initial for FileField clean(), unchanged uses get_initial_for_field.
    """
    class TestForm(forms.Form):
        file_field = FileField()
    
    # Create form with no data to trigger initial path
    form = TestForm({})
    try:
        _ = form.cleaned_data
    except Exception:
        pass
    bf = form['file_field']
    return {
        'bound_field_initial': bf.initial,
        'get_initial_for_field_result': form.get_initial_for_field(bf.field, 'file_field'),
        'is_bound': form.is_bound,
    }


def probe_08_validation_error_handling_in_changed_data():
    """O05: Behavior preserved when validation fails in changed_data computation.
    O04 [A vs B vs C vs D]: Different patches handle ValidationError in hidden initial case differently.
    """
    class BrokenWidget(forms.widgets.TextInput):
        def value_from_datadict(self, data, files, name):
            raise ValidationError("Simulated widget error")
    
    class TestForm(forms.Form):
        broken_field = CharField(widget=BrokenWidget(), show_hidden_initial=True, initial="initial")
    
    form = TestForm({'broken_field': 'data', 'initial-broken_field': 'initial'})
    try:
        changed = form.changed_data
        error_occurred = False
    except ValidationError:
        error_occurred = True
        changed = []
    return {
        'changed_data': changed,
        'validation_error_occurred': error_occurred,
        'field_show_hidden_initial': form.fields['broken_field'].show_hidden_initial,
    }


def probe_09_boundfield_did_change_method_exists():
    """O06: BoundField gains a new method did_change() or equivalent.
    O06 [A vs B vs C vs D]: Patches A and C add _did_change(), patch B adds has_changed(), patch D adds _did_change().
    """
    class TestForm(forms.Form):
        test_field = CharField()
    
    form = TestForm({})
    bf = form['test_field']
    # Check if method exists and is callable
    has_did_change = hasattr(bf, '_did_change') and callable(getattr(bf, '_did_change'))
    has_has_changed = hasattr(bf, 'has_changed') and callable(getattr(bf, 'has_changed'))
    return {
        'has_did_change': has_did_change,
        'has_has_changed': has_has_changed,
        'bound_field_type': type(bf).__name__,
    }


def probe_10_disabled_field_clean_call():
    """O07: BaseForm._clean_fields() calls field.clean() with initial value for disabled fields.
    O02 [A vs B vs C]: All patches use bf.initial for disabled field clean(), unchanged uses get_initial_for_field.
    """
    class TestForm(forms.Form):
        disabled_field = CharField(disabled=True, initial="disabled_initial")
    
    form = TestForm({})
    # Trigger clean to see what value gets passed to field.clean
    # We'll capture the behavior by checking if clean succeeds with initial value
    try:
        _ = form.cleaned_data
        clean_succeeded = True
        cleaned_value = form.cleaned_data.get('disabled_field')
    except Exception as e:
        clean_succeeded = False
        cleaned_value = None
    bf = form['disabled_field']
    return {
        'clean_succeeded': clean_succeeded,
        'cleaned_value': cleaned_value,
        'bound_field_initial': bf.initial,
        'field_disabled': bf.field.disabled,
    }


def probe_11_field_has_changed_called():
    """O08: BaseForm.changed_data continues to use field.has_changed() but obtains values through BoundField methods.
    O03/O04 [A vs B vs C vs D]: All patches delegate to field.has_changed() but with different value sourcing.
    """
    class TestForm(forms.Form):
        test_field = CharField()
    
    form = TestForm({'test_field': 'new_value'})
    # We can't observe internal calls, but we can check the result matches expected has_changed behavior
    bf = form['test_field']
    # Simulate what has_changed would be called with
    try:
        has_changed_result = bf.field.has_changed(bf.initial, bf.data)
    except Exception:
        has_changed_result = None
    return {
        'changed_data': form.changed_data,
        'has_changed_result': has_changed_result,
        'bound_field_initial': bf.initial,
        'bound_field_data': bf.data,
        'field_name': 'test_field',
    }


def probe_12_unbound_form_changed_data():
    """PRESERVE: changed_data should be empty for unbound forms.
    O05 [A vs B vs C vs D]: All patches should preserve empty changed_data for unbound forms.
    """
    class TestForm(forms.Form):
        test_field = CharField()
    
    form = TestForm()
    return {
        'changed_data': form.changed_data,
        'is_bound': form.is_bound,
        'field_count': len(form.fields),
    }


def probe_13_empty_permitted_form():
    """PRESERVE: Behavior preserved for empty_permitted forms.
    O05 [A vs B vs C vs D]: All patches should preserve short-circuit behavior for empty_permitted.
    """
    class TestForm(forms.Form):
        test_field = CharField()
    
    form = TestForm({}, empty_permitted=True)
    return {
        'changed_data': form.changed_data,
        'is_bound': form.is_bound,
        'empty_permitted': form.empty_permitted,
        'has_changed_result': form.has_changed(),
    }


def probe_14_disabled_field_with_callable_initial():
    """O02: BaseForm._clean_fields() accesses initial values via BoundField.initial property for disabled fields with callable initial.
    O01/O02 [A vs B vs C vs D]: All patches use bf.initial which handles callable initial correctly.
    """
    def callable_initial():
        return "callable_result"
    
    class TestForm(forms.Form):
        disabled_field = CharField(disabled=True, initial=callable_initial)
    
    form = TestForm({})
    bf = form['disabled_field']
    return {
        'bound_field_initial': bf.initial,
        'is_callable_initial_used': bf.initial == "callable_result",
        'field_disabled': bf.field.disabled,
    }


def probe_15_hidden_initial_field_with_mismatched_data():
    """O05: Behavior preserved for hidden initial fields where submitted data differs from initial.
    O04 [A vs B vs C vs D]: Different patches may compute _did_change differently for hidden initial.
    """
    class TestForm(forms.Form):
        hidden_field = CharField(show_hidden_initial=True, initial="initial_value")
    
    # Submit different value and matching initial hidden value
    form = TestForm({
        'hidden_field': 'modified_value',
        'initial-hidden_field': 'initial_value'
    })
    return {
        'changed_data': form.changed_data,
        'field_in_changed_data': 'hidden_field' in form.changed_data,
        'is_bound': form.is_bound,
        'show_hidden_initial': form.fields['hidden_field'].show_hidden_initial,
    }


def probe_16_datetime_disabled_field():
    """O02: BaseForm._clean_fields() accesses initial values via BoundField.initial for disabled datetime fields.
    O05 [A vs B vs C vs D]: Microsecond handling must be consistent for disabled datetime fields.
    """
    now = datetime.datetime(2006, 10, 25, 14, 30, 45, 123456)
    
    class TestForm(forms.Form):
        dt_field = DateTimeField(disabled=True, initial=now)
    
    form = TestForm({})
    bf = form['dt_field']
    return {
        'bound_field_initial': bf.initial,
        'initial_microsecond': getattr(bf.initial, 'microsecond', None),
        'original_microsecond': 123456,
        'field_disabled': bf.field.disabled,
    }


def probe_17_field_clean_exception_handling():
    """O07: BaseForm._clean_fields() handles ValidationError exceptions as before.
    PRESERVE [A vs B vs C vs D]: All patches should preserve exception handling in _clean_fields.
    """
    class FailingField(CharField):
        def clean(self, value):
            raise ValidationError("Simulated clean error")
    
    class TestForm(forms.Form):
        failing_field = FailingField()
    
    form = TestForm({'failing_field': 'value'})
    try:
        _ = form.cleaned_data
        exception_handled = False
    except ValidationError:
        exception_handled = True
    return {
        'validation_error_handled': exception_handled,
        'errors_present': bool(form.errors),
        'is_bound': form.is_bound,
    }


def probe_18_multiple_fields_changed_data():
    """O03/O04: BaseForm.changed_data accesses values via BoundField methods for multiple fields.
    O05 [A vs B vs C vs D]: All patches should produce same changed_data list for multiple fields.
    """
    class TestForm(forms.Form):
        field1 = CharField()
        field2 = CharField()
        field3 = CharField()
    
    form = TestForm({'field1': 'val1', 'field2': 'val2', 'field3': 'val3'})
    return {
        'changed_data': form.changed_data,
        'field_count': len(form.fields),
        'is_bound': form.is_bound,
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
