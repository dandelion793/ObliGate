def probe_b1g0_01_id_from_attrs_present():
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


def probe_b1g0_02_id_fallback_when_missing():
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


def probe_b1g0_03_boundfield_id_for_label_unchanged():
    """O03: BoundField.id_for_label behavior is unchanged"""
    from django import forms
    from django.forms.boundfield import BoundField
    
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    form = TestForm()
    bound_field = BoundField(form, form.fields['test_field'], 'test_field')
    return bound_field.id_for_label


def probe_b1g0_04_textinput_no_subwidgets_unchanged():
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
        has_subwidgets = len(subwidgets) > 0
    except Exception:
        has_subwidgets = False
    
    return {'has_subwidgets': has_subwidgets, 'subwidgets_count': len(bound_field.subwidgets) if has_subwidgets else 0}


def probe_b1g0_05_backward_compatibility_no_id():
    """O05: Backward compatibility when 'id' not set in attrs"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    # Simulate legacy case where attrs has no 'id' key
    mock_data = {
        'name': 'legacy_field',
        'index': 1,
        'attrs': {'class': 'my-class'},  # no 'id'
        'label': 'Option 2',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_b1g0_06_checkboxselectmultiple_with_custom_id():
    """O01 [B vs others]: When attrs contains 'id', all patches except B return it; B returns fallback only when missing"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'custom_main_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    
    # Get first subwidget's id_for_label
    try:
        first_subwidget = bound_field.subwidgets[0]
        return first_subwidget.id_for_label
    except (IndexError, AttributeError):
        return None


def probe_b1g0_07_checkboxselectmultiple_without_custom_id():
    """O02 [B vs others]: When no custom id in attrs, all patches should behave same as original"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    form = TestForm()
    bound_field = form['test_field']
    
    try:
        first_subwidget = bound_field.subwidgets[0]
        return first_subwidget.id_for_label
    except (IndexError, AttributeError):
        return None


def probe_b1g0_08_boundwidget_with_empty_attrs_dict():
    """O02 [B vs others]: Empty attrs dict should trigger fallback in B, but A/C/D would return None"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'empty_attrs',
        'index': 0,
        'attrs': {},  # empty dict, no 'id' key
        'label': 'Empty',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


def probe_b1g0_09_boundwidget_with_none_attrs():
    """PRESERVE: BoundWidget handles None attrs gracefully (original behavior)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    # Simulate attrs being None (though unlikely in practice, test robustness)
    mock_data = {
        'name': 'none_attrs',
        'index': 0,
        'attrs': None,
        'label': 'None attrs',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        return bound_widget.id_for_label
    except (TypeError, KeyError):
        return 'error'


def probe_b1g0_10_boundwidget_with_attrs_none_id():
    """PRESERVE: attrs with 'id': None should be handled consistently"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'none_id',
        'index': 0,
        'attrs': {'id': None},
        'label': 'None id',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        return bound_widget.id_for_label
    except Exception as e:
        return f'error: {type(e).__name__}'


def probe_b1g0_11_boundfield_label_tag_integration():
    """O03 [A vs B vs C vs D]: BoundField.label_tag should use BoundWidget.id_for_label correctly"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A')],
            widget=CheckboxSelectMultiple(attrs={'id': 'custom_sub_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    
    # This exercises the path where BoundField.label_tag calls widget.id_for_label
    # which for CheckboxSelectMultiple goes through BoundWidget.id_for_label
    try:
        # Trigger label_tag which internally uses subwidgets and their id_for_label
        return bound_field.label_tag()
    except Exception as e:
        return f'error: {type(e).__name__}'


def probe_b1g0_12_radioselect_multiple_choices():
    """O04: RadioSelect (uses subwidgets) should behave like CheckboxSelectMultiple"""
    from django import forms
    from django.forms.widgets import RadioSelect
    
    class TestForm(forms.Form):
        test_field = forms.ChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=RadioSelect(attrs={'id': 'radio_custom_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    
    try:
        first_subwidget = bound_field.subwidgets[0]
        return first_subwidget.id_for_label
    except (IndexError, AttributeError, Exception):
        return None


def probe_b1g0_13_boundwidget_id_for_label_direct_call():
    """O01/O02: Direct call to BoundWidget.id_for_label with various attrs states"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    
    # Case 1: attrs with id
    data_with_id = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 'explicit_id'},
        'label': 'Label',
        'template_name': 'template.html'
    }
    
    # Case 2: attrs without id
    data_without_id = {
        'name': 'test',
        'index': 0,
        'attrs': {'class': 'test-class'},
        'label': 'Label',
        'template_name': 'template.html'
    }
    
    # Case 3: attrs is None
    data_none_attrs = {
        'name': 'test',
        'index': 0,
        'attrs': None,
        'label': 'Label',
        'template_name': 'template.html'
    }
    
    bw_with_id = BoundWidget(widget, data_with_id, None)
    bw_without_id = BoundWidget(widget, data_without_id, None)
    bw_none_attrs = BoundWidget(widget, data_none_attrs, None)
    
    try:
        result_with_id = bw_with_id.id_for_label
    except Exception:
        result_with_id = 'error'
    
    try:
        result_without_id = bw_without_id.id_for_label
    except Exception:
        result_without_id = 'error'
    
    try:
        result_none_attrs = bw_none_attrs.id_for_label
    except Exception:
        result_none_attrs = 'error'
    
    return {
        'with_id': result_with_id,
        'without_id': result_without_id,
        'none_attrs': result_none_attrs
    }


def probe_b1g0_14_form_auto_id_interaction():
    """PRESERVE: auto_id behavior in BoundField remains unchanged"""
    from django import forms
    
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    # Test with different auto_id settings
    form1 = TestForm(auto_id=True)
    form2 = TestForm(auto_id='id_%s')
    form3 = TestForm(auto_id=False)
    
    bound1 = form1['test_field']
    bound2 = form2['test_field']
    bound3 = form3['test_field']
    
    return {
        'auto_id_true': bound1.auto_id != '',
        'auto_id_format': 'id_' in bound2.auto_id if bound2.auto_id else False,
        'auto_id_false': bound3.auto_id == ''
    }


def probe_b1g0_15_checkboxselectmultiple_subwidget_attrs_propagation():
    """O01: Verify that subwidget attrs contain the expected 'id' from BoundField.subwidgets logic"""
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        test_field = forms.MultipleChoiceField(
            choices=[('a', 'A')],
            widget=CheckboxSelectMultiple(attrs={'id': 'propagated_id'})
        )
    
    form = TestForm()
    bound_field = form['test_field']
    
    try:
        # Check that the subwidget's data['attrs'] actually contains the propagated id
        first_subwidget = bound_field.subwidgets[0]
        attrs_id = first_subwidget.data.get('attrs', {}).get('id')
        return attrs_id
    except Exception:
        return None


def probe_b1g0_16_boundwidget_choice_label_still_works():
    """PRESERVE: BoundWidget.choice_label remains functional"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 'test_id'},
        'label': 'Choice Label',
        'template_name': 'template.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.choice_label


def probe_b1g0_17_boundwidget_template_name_access():
    """PRESERVE: BoundWidget.template_name access remains functional"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 'test_id'},
        'label': 'Choice Label',
        'template_name': 'custom_template.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.template_name


def probe_b1g0_18_boundwidget_str_representation():
    """PRESERVE: BoundWidget.__str__ still works"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 'test_id'},
        'label': 'Choice Label',
        'template_name': 'template.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        s = str(bound_widget)
        return isinstance(s, str)
    except Exception:
        return False


def probe_b1g0_19_boundwidget_tag_method():
    """PRESERVE: BoundWidget.tag method still works"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 'test_id'},
        'label': 'Choice Label',
        'template_name': 'template.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        result = bound_widget.tag()
        return isinstance(result, str)
    except Exception:
        return False


def probe_b1g0_20_boundwidget_id_for_label_with_non_string_id():
    """O01: Behavior when attrs['id'] is non-string (edge case)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test',
        'index': 0,
        'attrs': {'id': 123},  # integer id
        'label': 'Choice Label',
        'template_name': 'template.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    try:
        return bound_widget.id_for_label
    except Exception as e:
        return f'error: {type(e).__name__}'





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
