def probe_01_id_from_attrs_present():
    """O01: BoundWidget.id_for_label returns self.data['attrs']['id'] when present"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    # Create a widget that will produce subwidgets with attrs containing 'id'
    widget = CheckboxSelectMultiple()
    # Simulate what BoundField.subwidgets does to create BoundWidget instances
    # with data containing attrs that has an 'id' key
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_02_id_fallback_when_missing():
    """O02: BoundWidget.id_for_label falls back to 'id_%s_%s' format when 'id' not in attrs"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {},  # no 'id' key
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_03_boundfield_id_for_label_unchanged():
    """O03: BoundField.id_for_label behavior is unchanged"""
    from django import forms
    from django.forms.boundfield import BoundField
    
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    form = TestForm()
    bound_field = BoundField(form, form.fields['test_field'], 'test_field')
    return bound_field.id_for_label


def probe_04_textinput_no_subwidgets_unchanged():
    """O04: TextInput (no subwidgets) behavior is unchanged"""
    from django import forms
    from django.forms.boundfield import BoundField
    from django.forms.widgets import TextInput
    
    class TestForm(forms.Form):
        test_field = forms.CharField(widget=TextInput())
    
    form = TestForm()
    bound_field = BoundField(form, form.fields['test_field'], 'test_field')
    # Check that subwidgets property works and doesn't crash
    try:
        subwidgets = bound_field.subwidgets
        return len(subwidgets)
    except Exception as e:
        return str(type(e).__name__)


def probe_05_backward_compatibility_no_id():
    """O05: Backward compatibility when 'id' not set in attrs"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 5,
        'attrs': {'class': 'my-class'},  # no 'id' key
        'label': 'Option 5',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_06_id_from_attrs_none_value():
    """O01 [B vs others]: Behavior when attrs['id'] is None (get() vs direct access)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': None},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_07_id_from_attrs_empty_string():
    """O01 [B vs others]: Behavior when attrs['id'] is empty string"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': ''},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_08_id_fallback_with_none_attrs():
    """O02 [B vs others]: Behavior when attrs itself is None"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': None,
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_09_id_fallback_with_missing_attrs_key():
    """O02 [B vs others]: Behavior when 'attrs' key is missing entirely from data"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
        # 'attrs' key omitted
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_10_checkboxselectmultiple_subwidgets_flow():
    """PRESERVE: BoundField.subwidgets creates BoundWidget instances correctly"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    form = TestForm()
    bound_field = form['test_field']
    # This should work without error and produce subwidgets
    try:
        subwidgets = bound_field.subwidgets
        return len(subwidgets)
    except Exception as e:
        return str(type(e).__name__)


def probe_11_radioselect_subwidgets_flow():
    """PRESERVE: RadioSelect (another subwidget widget) still works"""
    from django import forms
    from django.forms.widgets import RadioSelect
    
    class TestForm(forms.Form):
        test_field = forms.ChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=RadioSelect()
        )
    
    form = TestForm()
    bound_field = form['test_field']
    try:
        subwidgets = bound_field.subwidgets
        return len(subwidgets)
    except Exception as e:
        return str(type(e).__name__)


def probe_12_boundwidget_choice_label_access():
    """PRESERVE: BoundWidget.choice_label still accessible"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.choice_label


def probe_13_id_for_label_with_custom_auto_id():
    """O01/O02: Interaction with custom auto_id format"""
    from django import forms
    from django.forms.boundfield import BoundField
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    # Set custom auto_id that would be used if attrs['id'] weren't present
    form = TestForm(auto_id='custom_%s')
    bound_field = form['test_field']
    try:
        # Get first subwidget and check its id_for_label
        subwidget = bound_field.subwidgets[0]
        return subwidget.id_for_label
    except Exception as e:
        return str(type(e).__name__)


def probe_14_id_for_label_with_widget_id_attr():
    """O01: When widget.attrs contains 'id', it should flow to subwidgets"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'global_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    try:
        subwidget = bound_field.subwidgets[0]
        return subwidget.id_for_label
    except Exception as e:
        return str(type(e).__name__)


def probe_15_id_for_label_with_no_auto_id():
    """O02: When auto_id is False and no id in attrs, fallback should work"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    form = TestForm(auto_id=False)
    bound_field = form['test_field']
    try:
        subwidget = bound_field.subwidgets[0]
        return subwidget.id_for_label
    except Exception as e:
        return str(type(e).__name__)


def probe_16_boundwidget_str_representation():
    """PRESERVE: BoundWidget.__str__ still works"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        return str(bound_widget)
    except Exception as e:
        return str(type(e).__name__)


def probe_17_id_for_label_with_complex_name():
    """O01/O02: Edge case with special characters in name"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test-field-with-dashes',
        'index': 42,
        'attrs': {'id': 'dashed-id-42'},
        'label': 'Option 42',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_18_id_for_label_index_zero():
    """O02: Fallback behavior with index 0 (boundary value)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {},  # no id
        'label': 'Option 0',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_19_id_for_label_index_negative():
    """O02: Fallback behavior with negative index (edge case)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': -1,
        'attrs': {},  # no id
        'label': 'Option -1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_20_boundfield_label_tag_integration():
    """O03: BoundField.label_tag still works with BoundWidget.id_for_label changes"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'custom_test_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    try:
        # This exercises the label_tag path that uses BoundWidget.id_for_label
        return bound_field.label_tag()
    except Exception as e:
        return str(type(e).__name__)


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
