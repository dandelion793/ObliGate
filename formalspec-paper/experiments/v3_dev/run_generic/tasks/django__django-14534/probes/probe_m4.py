import re
from django import forms
from django.forms import widgets
from django.forms.boundfield import BoundField, BoundWidget
from django.utils.safestring import mark_safe


def probe_01_id_for_label_with_attrs_id():
    """O01: BoundWidget.id_for_label returns self.data['attrs']['id'] when self.data['attrs'] contains an 'id' key"""
    # Create a BoundWidget with data containing attrs that has 'id'
    widget_data = {
        'name': 'test_field',
        'index': 0,
        'label': 'Test Label',
        'attrs': {'id': 'custom_id_123'}
    }
    # Mock parent_widget and renderer
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_02_id_for_label_without_attrs_id():
    """O02: BoundWidget.id_for_label preserves existing behavior returning 'id_%s_%s' % (self.data['name'], self.data['index']) when self.data['attrs'] does not contain an 'id' key"""
    widget_data = {
        'name': 'test_field',
        'index': 0,
        'label': 'Test Label',
        'attrs': {'class': 'test-class'}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_03_boundfield_id_for_label_unchanged():
    """O03: The change should not affect BoundField.id_for_label behavior"""
    # Create a simple form and field to test BoundField.id_for_label
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    form = TestForm()
    bound_field = form['test_field']
    # Call id_for_label and capture result
    return bound_field.id_for_label()


def probe_04_textinput_no_subwidgets_unchanged():
    """O04: The change should not affect the behavior of widgets that don't use subwidgets (like regular TextInput)"""
    # Create a TextInput widget and check its subwidgets behavior
    widget = widgets.TextInput()
    # TextInput doesn't use subwidgets in the same way, but we can check BoundField.subwidgets for a simple widget
    class TestForm(forms.Form):
        test_field = forms.CharField(widget=widgets.TextInput())
    
    form = TestForm()
    bound_field = form['test_field']
    # Get subwidgets - should be a list with one BoundWidget
    subwidgets = bound_field.subwidgets
    if subwidgets:
        # Check the first subwidget's id_for_label
        return subwidgets[0].id_for_label()
    return None


def probe_05_backward_compatibility_no_id_in_attrs():
    """O05: The change should maintain backward compatibility for cases where the 'id' is not set in self.data['attrs']"""
    # Same as probe_02 but explicitly testing backward compatibility expectation
    widget_data = {
        'name': 'field_name',
        'index': 5,
        'label': 'Label',
        'attrs': {}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_06_checkboxselectmultiple_subwidget_with_id():
    """O01: BoundWidget.id_for_label returns custom id for CheckboxSelectMultiple subwidget when id is present in attrs"""
    # Simulate CheckboxSelectMultiple subwidget data with id in attrs
    widget_data = {
        'name': 'choices',
        'index': 2,
        'label': 'Option 2',
        'attrs': {'id': 'id_choices_2_custom'}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_07_checkboxselectmultiple_subwidget_without_id():
    """O02: BoundWidget.id_for_label returns default format for CheckboxSelectMultiple subwidget when no id in attrs"""
    widget_data = {
        'name': 'choices',
        'index': 0,
        'label': 'Option 1',
        'attrs': {'class': 'choice-option'}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_08_empty_name_in_data():
    """O02: BoundWidget.id_for_label with empty name in data (edge case)"""
    widget_data = {
        'name': '',
        'index': 0,
        'label': 'Label',
        'attrs': {}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_09_zero_index_in_data():
    """O02: BoundWidget.id_for_label with zero index (boundary value)"""
    widget_data = {
        'name': 'test',
        'index': 0,
        'label': 'Label',
        'attrs': {}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_10_negative_index_in_data():
    """O02: BoundWidget.id_for_label with negative index (edge case)"""
    widget_data = {
        'name': 'test',
        'index': -1,
        'label': 'Label',
        'attrs': {}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_11_id_for_label_with_none_attrs():
    """O01/O02: BoundWidget.id_for_label with None attrs (edge case)"""
    widget_data = {
        'name': 'test',
        'index': 0,
        'label': 'Label',
        'attrs': None
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_12_preserve_boundfield_label_tag_behavior():
    """PRESERVE: BoundField.label_tag behavior remains unchanged"""
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    form = TestForm()
    bound_field = form['test_field']
    # Call label_tag and capture the result string
    result = bound_field.label_tag()
    # Return a simplified observation: whether it contains 'label' tag and 'for' attribute
    if isinstance(result, mark_safe):
        result_str = str(result)
    else:
        result_str = str(result)
    has_label = '<label' in result_str.lower()
    has_for = 'for="' in result_str
    return {'has_label': has_label, 'has_for': has_for}


def probe_13_preserve_boundfield_as_widget_behavior():
    """PRESERVE: BoundField.as_widget behavior remains unchanged"""
    class TestForm(forms.Form):
        test_field = forms.CharField()
    
    form = TestForm()
    bound_field = form['test_field']
    # Call as_widget and capture type and basic structure
    result = bound_field.as_widget()
    if isinstance(result, mark_safe):
        result_str = str(result)
    else:
        result_str = str(result)
    return {'length': len(result_str), 'starts_with_input': result_str.strip().startswith('<input')}


def probe_14_preserve_widget_id_for_label_method():
    """PRESERVE: Widget.id_for_label method behavior remains unchanged"""
    widget = widgets.TextInput()
    # Call the base widget method directly
    result = widget.id_for_label('test_id')
    return result


def probe_15_preserve_multiplehiddeninput_subwidgets():
    """PRESERVE: MultipleHiddenInput subwidgets behavior remains unchanged"""
    widget = widgets.MultipleHiddenInput()
    # Test subwidgets method directly
    try:
        # This may require more setup, but we'll try to get context
        context = widget.get_context('test', ['val1', 'val2'], {})
        # Check if subwidgets are present in context
        if 'widget' in context and 'subwidgets' in context['widget']:
            return len(context['widget']['subwidgets'])
        return 'no_subwidgets_key'
    except Exception as e:
        return f'exception: {type(e).__name__}'


def probe_16_id_for_label_with_special_chars_in_name():
    """O01/O02: BoundWidget.id_for_label with special characters in name (edge case)"""
    widget_data = {
        'name': 'test-field[name]',
        'index': 0,
        'label': 'Label',
        'attrs': {'id': 'special_id'}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_17_id_for_label_with_unicode_name():
    """O01/O02: BoundWidget.id_for_label with unicode name (edge case)"""
    widget_data = {
        'name': 'тестовое_поле',
        'index': 0,
        'label': 'Label',
        'attrs': {'id': 'unicode_id'}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_18_id_for_label_with_empty_id_string():
    """O01: BoundWidget.id_for_label with empty string id in attrs"""
    widget_data = {
        'name': 'test',
        'index': 0,
        'label': 'Label',
        'attrs': {'id': ''}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_19_id_for_label_with_whitespace_id():
    """O01: BoundWidget.id_for_label with whitespace-only id in attrs"""
    widget_data = {
        'name': 'test',
        'index': 0,
        'label': 'Label',
        'attrs': {'id': '   '}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


def probe_20_id_for_label_with_numeric_name_and_index():
    """O02: BoundWidget.id_for_label with numeric name and index (boundary)"""
    widget_data = {
        'name': '123',
        'index': 456,
        'label': 'Label',
        'attrs': {}
    }
    class MockWidget:
        pass
    mock_widget = MockWidget()
    mock_renderer = None
    
    bound_widget = BoundWidget(mock_widget, widget_data, mock_renderer)
    return bound_widget.id_for_label()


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
