def probe_01_checkboxselectmultiple_id_for_label():
    """O03: BoundWidget.id_for_label should return self.data['attrs']['id'] when available"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    # Create a mock data dict that mimics what CheckboxSelectMultiple.subwidgets produces
    # with a custom id in attrs
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    # Create BoundWidget instance
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    # Observe what id_for_label returns
    return bound_widget.id_for_label


def probe_02_checkboxselectmultiple_id_for_label_fallback():
    """O03: BoundWidget.id_for_label should fallback to 'id_%s_%s' format when attrs['id'] missing"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    # Create mock data without 'id' in attrs
    mock_data = {
        'name': 'test_field',
        'index': 1,
        'attrs': {},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_03_boundfield_subwidgets_propagates_id():
    """PRESERVE: BoundField.subwidgets correctly passes id through attrs to subwidgets"""
    from django.forms.boundfield import BoundField
    from django.forms.widgets import CheckboxSelectMultiple
    from unittest.mock import Mock, MagicMock
    
    # Create minimal mock form and field
    mock_form = Mock()
    mock_form.auto_id = 'id_%s'
    mock_form.add_prefix = lambda x: x
    mock_form.renderer = Mock()
    
    mock_field = Mock()
    mock_field.widget = CheckboxSelectMultiple()
    mock_field.widget.attrs = {}
    mock_field.required = False
    mock_field.label_suffix = None
    
    # Create BoundField
    bound_field = BoundField(mock_form, mock_field, 'test_field')
    
    # Mock the subwidgets method to return our expected structure
    # We'll observe what gets passed to BoundWidget constructor
    original_subwidgets = mock_field.widget.subwidgets
    def mock_subwidgets(name, value, attrs=None):
        # Return a list of dicts like CheckboxSelectMultiple does
        return [
            {'name': name, 'index': 0, 'attrs': {'id': 'id_test_field_0'}, 'label': 'Choice 1'},
            {'name': name, 'index': 1, 'attrs': {'id': 'id_test_field_1'}, 'label': 'Choice 2'}
        ]
    mock_field.widget.subwidgets = mock_subwidgets
    
    # Get subwidgets
    subwidgets = bound_field.subwidgets
    
    # Observe the first subwidget's id_for_label
    if subwidgets:
        return subwidgets[0].id_for_label
    return None


def probe_04_boundwidget_id_for_label_with_none_attrs():
    """O03: BoundWidget.id_for_label handles missing 'attrs' key gracefully"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    # Create mock data without 'attrs' key at all
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_05_boundwidget_id_for_label_empty_attrs():
    """O03: BoundWidget.id_for_label handles empty attrs dict"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_06_boundwidget_id_for_label_none_id_in_attrs():
    """O03: BoundWidget.id_for_label handles attrs['id'] being None"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': None},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_07_checkboxselectmultiple_subwidgets_structure():
    """PRESERVE: CheckboxSelectMultiple.subwidgets returns dict with 'attrs' containing 'id'"""
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple(choices=[('a', 'A'), ('b', 'B')])
    # Mock renderer and other dependencies
    name = 'test_field'
    value = ['a']
    attrs = {'id': 'custom_id'}
    
    # Call subwidgets and observe structure
    subwidgets = list(widget.subwidgets(name, value, attrs=attrs))
    
    if subwidgets:
        return {
            'has_attrs': 'attrs' in subwidgets[0],
            'attrs_has_id': 'id' in subwidgets[0].get('attrs', {}),
            'first_id': subwidgets[0].get('attrs', {}).get('id'),
            'count': len(subwidgets)
        }
    return None


def probe_08_boundwidget_choice_label_access():
    """PRESERVE: BoundWidget.choice_label correctly returns data['label']"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Custom Choice Label',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.choice_label


def probe_09_boundwidget_template_name_access():
    """PRESERVE: BoundWidget.template_name correctly returns data['template_name'] or parent's template_name"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    # Without template_name in data
    mock_data1 = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Choice',
        # no template_name key
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget1 = BoundWidget(widget, mock_data1, None)
    
    # With template_name in data
    mock_data2 = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Choice',
        'template_name': 'custom_template.html'
    }
    
    bound_widget2 = BoundWidget(widget, mock_data2, None)
    
    return {
        'without_explicit': bound_widget1.template_name,
        'with_explicit': bound_widget2.template_name
    }


def probe_10_boundwidget_tag_rendering():
    """PRESERVE: BoundWidget.tag() returns string representation"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    from unittest.mock import Mock
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, Mock())
    
    # This will fail with real rendering but we just want to observe the call pattern
    # Since we can't render without full Django setup, we'll check if tag exists and is callable
    return hasattr(bound_widget, 'tag') and callable(bound_widget.tag)


def probe_11_boundwidget_str_representation():
    """PRESERVE: BoundWidget.__str__() calls tag(wrap_label=True)"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    from unittest.mock import Mock
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'custom_id_0'},
        'label': 'Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, Mock())
    
    # Check if __str__ exists and is callable
    return hasattr(bound_widget, '__str__') and callable(bound_widget.__str__)


def probe_12_checkboxselectmultiple_id_for_label_with_custom_auto_id():
    """O03: When auto_id is set, BoundWidget.id_for_label should use the provided id not auto-generated"""
    from django.forms.boundfield import BoundField, BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    from unittest.mock import Mock
    
    # Mock form with custom auto_id
    mock_form = Mock()
    mock_form.auto_id = 'custom_%s'
    mock_form.add_prefix = lambda x: x
    mock_form.renderer = Mock()
    
    mock_field = Mock()
    mock_field.widget = CheckboxSelectMultiple()
    mock_field.widget.attrs = {'id': 'explicit_id'}  # This should be used instead of auto_id
    mock_field.required = False
    mock_field.label_suffix = None
    
    bound_field = BoundField(mock_form, mock_field, 'test_field')
    
    # Mock subwidgets to return data with explicit id
    def mock_subwidgets(name, value, attrs=None):
        return [
            {'name': name, 'index': 0, 'attrs': {'id': 'explicit_id_0'}, 'label': 'Choice 1'}
        ]
    mock_field.widget.subwidgets = mock_subwidgets
    
    subwidgets = bound_field.subwidgets
    if subwidgets:
        # Observe what id_for_label returns for the subwidget
        return subwidgets[0].id_for_label
    return None


def probe_13_boundwidget_id_for_label_unicode_name():
    """O03: BoundWidget.id_for_label handles unicode names correctly"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_ñame',
        'index': 0,
        'attrs': {'id': 'id_test_ñame_0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_14_boundwidget_id_for_label_special_chars():
    """O03: BoundWidget.id_for_label handles special characters in id"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test-field',
        'index': 0,
        'attrs': {'id': 'id-test-field-0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_15_boundwidget_id_for_label_long_name():
    """O03: BoundWidget.id_for_label handles long names"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    long_name = 'a_very_long_field_name_that_exceeds_normal_length_limits'
    mock_data = {
        'name': long_name,
        'index': 0,
        'attrs': {'id': f'id_{long_name}_0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_16_boundwidget_id_for_label_numeric_index():
    """O03: BoundWidget.id_for_label handles large numeric index"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': 9999,
        'attrs': {'id': 'id_test_field_9999'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_17_boundwidget_id_for_label_empty_name():
    """O03: BoundWidget.id_for_label handles empty name"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': '',
        'index': 0,
        'attrs': {'id': 'id__0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_18_boundwidget_id_for_label_none_name():
    """O03: BoundWidget.id_for_label handles None name"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': None,
        'index': 0,
        'attrs': {'id': 'id_None_0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_19_boundwidget_id_for_label_zero_index():
    """O03: BoundWidget.id_for_label handles index 0 correctly"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': 'id_test_field_0'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


def probe_20_boundwidget_id_for_label_negative_index():
    """O03: BoundWidget.id_for_label handles negative index"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    mock_data = {
        'name': 'test_field',
        'index': -1,
        'attrs': {'id': 'id_test_field_-1'},
        'label': 'Test Choice',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    widget = CheckboxSelectMultiple()
    bound_widget = BoundWidget(widget, mock_data, None)
    
    return bound_widget.id_for_label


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
