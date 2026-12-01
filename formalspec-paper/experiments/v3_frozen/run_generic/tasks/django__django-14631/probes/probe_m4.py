import datetime
from django import forms
from django.forms import Form, CharField, IntegerField, DateField, FileField
from django.forms.widgets import TextInput, HiddenInput
from django.core.exceptions import ValidationError


def probe_01_clean_fields_non_disabled_access():
    """O01: BaseForm._clean_fields() should access field values via BoundField.value() method instead of calling _field_data_value() directly when the field is not disabled."""
    class TestForm(Form):
        name = CharField(widget=TextInput)

    # Create bound form with data
    form = TestForm({'name': 'test'})
    # Access BoundField and check if value() is used in clean_fields path
    # We observe whether the BoundField.value() method is called by checking behavior consistency
    # Since we can't hook method calls directly, we verify that clean_fields produces expected cleaned_data
    form.full_clean()
    return {'is_bound': form.is_bound, 'cleaned_data': form.cleaned_data}


def probe_02_clean_fields_disabled_access():
    """O02: BaseForm._clean_fields() should access initial values via BoundField.initial property instead of calling get_initial_for_field() directly when the field is disabled."""
    class TestForm(Form):
        name = CharField(disabled=True, initial='initial_value')

    form = TestForm({})
    form.full_clean()
    # For disabled fields, clean_fields should use initial value
    return {'is_bound': form.is_bound, 'cleaned_data': form.cleaned_data, 'errors': form.errors}


def probe_03_changed_data_value_access():
    """O03: BaseForm.changed_data property should access field values via BoundField.value() method instead of calling _field_data_value() directly."""
    class TestForm(Form):
        name = CharField()

    # Bound form with data different from initial
    form = TestForm({'name': 'changed'}, initial={'name': 'original'})
    return {'changed_data': form.changed_data, 'is_bound': form.is_bound}


def probe_04_changed_data_initial_access():
    """O04: BaseForm.changed_data property should access initial values via BoundField.initial property instead of calling get_initial_for_field() directly."""
    class TestForm(Form):
        name = CharField()

    form = TestForm({'name': 'data'}, initial={'name': 'initial'})
    return {'changed_data': form.changed_data, 'initial_name': form.initial.get('name')}


def probe_05_preserve_disabled_field_behavior():
    """PRESERVE: Behavior of BaseForm._clean_fields() must be preserved for disabled fields."""
    class TestForm(Form):
        name = CharField(disabled=True, initial='disabled_initial')

    form = TestForm({'name': 'submitted_data'})  # Data should be ignored for disabled fields
    form.full_clean()
    return {'cleaned_data_name': form.cleaned_data.get('name'), 'errors': bool(form.errors)}


def probe_06_preserve_hidden_initial_behavior():
    """PRESERVE: Behavior of BaseForm._clean_fields() must be preserved for hidden initial fields."""
    class TestForm(Form):
        name = CharField(show_hidden_initial=True)

    form = TestForm({'name': 'data', 'initial-name': 'initial'})
    form.full_clean()
    return {'cleaned_data': form.cleaned_data, 'changed_data': form.changed_data}


def probe_07_preserve_validation_error_handling():
    """PRESERVE: BaseForm._clean_fields() should continue to handle ValidationError exceptions as before."""
    class ValidationErrorField(CharField):
        def clean(self, value):
            if value == 'invalid':
                raise ValidationError('Invalid value')
            return super().clean(value)

    class TestForm(Form):
        name = ValidationErrorField()

    form = TestForm({'name': 'invalid'})
    try:
        form.full_clean()
        return {'has_errors': bool(form.errors), 'validation_error_occurred': False}
    except Exception:
        return {'has_errors': True, 'validation_error_occurred': True}


def probe_08_did_change_method_exists():
    """O06: BoundField class should gain a new method did_change() that returns whether the field's data has changed from its initial value."""
    class TestForm(Form):
        name = CharField()

    form = TestForm({'name': 'data'}, initial={'name': 'initial'})
    bf = form['name']
    # Check if did_change method exists and is callable
    has_did_change = hasattr(bf, 'did_change') and callable(getattr(bf, 'did_change'))
    return {'has_did_change': has_did_change}


def probe_09_did_change_returns_bool():
    """O06: BoundField.did_change() should return a boolean indicating change status."""
    class TestForm(Form):
        name = CharField()

    form = TestForm({'name': 'data'}, initial={'name': 'initial'})
    bf = form['name']
    if hasattr(bf, 'did_change'):
        try:
            result = bf.did_change()
            return {'did_change_result': result, 'type': type(result).__name__}
        except Exception as e:
            return {'did_change_error': str(e)}
    return {'did_change_missing': True}


def probe_10_did_change_true_case():
    """O06: BoundField.did_change() should return True when field data differs from initial."""
    class TestForm(Form):
        name = CharField()

    form = TestForm({'name': 'different'}, initial={'name': 'initial'})
    bf = form['name']
    if hasattr(bf, 'did_change'):
        return {'did_change': bf.did_change()}
    return {'did_change_not_implemented': True}


def probe_11_did_change_false_case():
    """O06: BoundField.did_change() should return False when field data matches initial."""
    class TestForm(Form):
        name = CharField()

    form = TestForm({'name': 'same'}, initial={'name': 'same'})
    bf = form['name']
    if hasattr(bf, 'did_change'):
        return {'did_change': bf.did_change()}
    return {'did_change_not_implemented': True}


def probe_12_clean_fields_filefield_handling():
    """O07: BaseForm._clean_fields() should continue to call field.clean() with appropriate value for FileField and handle ValidationError."""
    class TestForm(Form):
        file = FileField()

    form = TestForm({}, {})  # Unbound, no files
    form.full_clean()
    return {'cleaned_data': form.cleaned_data, 'errors': bool(form.errors)}


def probe_13_changed_data_disabled_field():
    """O08: BaseForm.changed_data should use field.has_changed() but obtain values through BoundField methods."""
    class TestForm(Form):
        name = CharField(disabled=True, initial='initial')

    form = TestForm({'name': 'ignored'}, initial={'name': 'initial'})
    return {'changed_data': form.changed_data, 'is_bound': form.is_bound}


def probe_14_changed_data_empty_form():
    """PRESERVE: BaseForm.changed_data behavior for empty/unbound forms."""
    class TestForm(Form):
        name = CharField()

    form = TestForm()
    return {'changed_data': form.changed_data, 'is_bound': form.is_bound}


def probe_15_clean_fields_datetime_microsecond_handling():
    """O02: BoundField.initial should handle microseconds correctly (as in current implementation)."""
    class TestForm(Form):
        date = DateField()

    # Django's BoundField.initial strips microseconds for datetime fields
    # We test with a datetime that has microseconds to see if it's preserved/normalized
    form = TestForm({'date': '2020-01-01'})
    bf = form['date']
    if hasattr(bf, 'initial'):
        initial = bf.initial
        # Check if it's a date/datetime object and if microseconds are handled
        has_microseconds = hasattr(initial, 'microsecond') and initial.microsecond != 0 if hasattr(initial, 'microsecond') else False
        return {'initial_type': type(initial).__name__, 'has_microseconds': has_microseconds}
    return {'initial_not_available': True}


def probe_16_changed_data_hidden_initial():
    """O03/O04: changed_data behavior with show_hidden_initial=True."""
    class TestForm(Form):
        name = CharField(show_hidden_initial=True)

    form = TestForm({'name': 'data', 'initial-name': 'initial'})
    return {'changed_data': form.changed_data, 'cleaned_data': form.cleaned_data}


def probe_17_clean_fields_non_bound_form():
    """PRESERVE: _clean_fields() behavior for non-bound forms."""
    class TestForm(Form):
        name = CharField()

    form = TestForm()
    form.full_clean()  # Should not process data since not bound
    return {'cleaned_data': form.cleaned_data, 'is_bound': form.is_bound, 'errors': bool(form.errors)}


def probe_18_did_change_with_callable_initial():
    """O06: BoundField.did_change() should work correctly with callable initial values."""
    def callable_initial():
        return 'callable_value'

    class TestForm(Form):
        name = CharField(initial=callable_initial)

    form = TestForm({'name': 'callable_value'})
    bf = form['name']
    if hasattr(bf, 'did_change'):
        return {'did_change': bf.did_change()}
    return {'did_change_not_implemented': True}


def probe_19_changed_data_multiple_fields():
    """O03/O04: changed_data with multiple fields, some changed, some not."""
    class TestForm(Form):
        name = CharField()
        age = IntegerField()

    form = TestForm({'name': 'changed', 'age': '25'}, initial={'name': 'original', 'age': '25'})
    return {'changed_data': form.changed_data, 'length': len(form.changed_data)}


def probe_20_clean_fields_disabled_with_callable_initial():
    """O02: _clean_fields() with disabled field and callable initial."""
    def callable_initial():
        return 'disabled_callable'

    class TestForm(Form):
        name = CharField(disabled=True, initial=callable_initial)

    form = TestForm({'name': 'ignored'})
    form.full_clean()
    return {'cleaned_data_name': form.cleaned_data.get('name'), 'errors': bool(form.errors)}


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
