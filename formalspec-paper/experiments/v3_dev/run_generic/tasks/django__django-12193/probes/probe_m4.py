def probe_01_checkbox_input_modifies_attrs():
    """O01: CheckboxInput.get_context() modifies the attrs dict passed to it"""
    from django.forms.widgets import CheckboxInput
    attrs = {'class': 'test'}
    widget = CheckboxInput()
    # Get context with initial value True to trigger checked setting
    context = widget.get_context('test', True, attrs)
    # Check if attrs was modified in-place
    return 'checked' in attrs and attrs['checked'] is True

def probe_02_splitarraywidget_reuses_attrs():
    """O02: SplitArrayWidget reuses the same final_attrs dict for all subwidgets"""
    # Since we can't import SplitArrayWidget due to psycopg2 dependency,
    # we'll test the underlying behavior pattern that causes the bug
    # by simulating the problematic pattern with a mock
    from django.forms.widgets import CheckboxInput
    # Simulate the problematic behavior: same attrs dict reused
    attrs = {'class': 'test'}
    widget = CheckboxInput()
    
    # First call - should set checked=True
    context1 = widget.get_context('test1', True, attrs)
    
    # Second call with different value - but attrs is already modified
    context2 = widget.get_context('test2', False, attrs)
    
    # If attrs was reused and modified, the second call would see checked=True
    # even though value is False
    return {'first_checked': context1['widget']['attrs'].get('checked'),
            'second_checked': context2['widget']['attrs'].get('checked'),
            'attrs_modified': 'checked' in attrs}

def probe_03_non_checkbox_widgets_unchanged():
    """O03: Non-CheckboxInput widgets are unaffected by the attrs modification"""
    from django.forms.widgets import TextInput, NumberInput
    attrs = {'class': 'test'}
    
    # Test TextInput - should not modify attrs
    text_widget = TextInput()
    text_context = text_widget.get_context('text', 'value', attrs)
    text_attrs_after = attrs.copy()
    
    # Test NumberInput - should not modify attrs
    number_widget = NumberInput()
    number_context = number_widget.get_context('number', 42, attrs)
    number_attrs_after = attrs.copy()
    
    # Check if attrs was modified by either widget
    return {'text_widget_modified': 'checked' in text_attrs_after,
            'number_widget_modified': 'checked' in number_attrs_after,
            'text_value': text_context['widget']['value'],
            'number_value': number_context['widget']['value']}

def probe_04_checkboxinput_still_sets_checked():
    """O04: CheckboxInput continues to set 'checked': True in its attrs"""
    from django.forms.widgets import CheckboxInput
    attrs = {}
    widget = CheckboxInput()
    context = widget.get_context('test', True, attrs)
    return {'checked_in_context': context['widget']['attrs'].get('checked'),
            'checked_in_passed_attrs': attrs.get('checked')}

def probe_05_checkboxinput_false_value():
    """PRESERVE: CheckboxInput with False value does not set checked"""
    from django.forms.widgets import CheckboxInput
    attrs = {}
    widget = CheckboxInput()
    context = widget.get_context('test', False, attrs)
    return {'checked_for_false': context['widget']['attrs'].get('checked'),
            'attrs_after_false': attrs.copy()}

def probe_06_checkboxinput_none_value():
    """PRESERVE: CheckboxInput with None value does not set checked"""
    from django.forms.widgets import CheckboxInput
    attrs = {}
    widget = CheckboxInput()
    context = widget.get_context('test', None, attrs)
    return {'checked_for_none': context['widget']['attrs'].get('checked'),
            'attrs_after_none': attrs.copy()}

def probe_07_splitarraywidget_empty_initial():
    """PRESERVE: SplitArrayWidget with empty initial data behaves correctly"""
    # Simulate SplitArrayWidget behavior with empty array
    from django.forms.widgets import CheckboxInput
    attrs = {'class': 'test'}
    
    # Simulate rendering multiple checkboxes with empty initial data
    # Each should get its own fresh attrs copy
    results = []
    for i, value in enumerate([]):
        widget = CheckboxInput()
        context = widget.get_context(f'test{i}', value, attrs.copy())
        results.append(context['widget']['attrs'].get('checked'))
    
    return {'empty_initial_results': results}

def probe_08_splitarraywidget_all_false_initial():
    """PRESERVE: SplitArrayWidget with all False initial data behaves correctly"""
    from django.forms.widgets import CheckboxInput
    attrs = {'class': 'test'}
    
    # Simulate rendering multiple checkboxes with all False values
    results = []
    for i, value in enumerate([False, False, False]):
        widget = CheckboxInput()
        context = widget.get_context(f'test{i}', value, attrs.copy())
        results.append(context['widget']['attrs'].get('checked'))
    
    return {'all_false_results': results}

def probe_09_splitarraywidget_mixed_initial():
    """O01/O02: SplitArrayWidget with mixed True/False initial data shows bug pattern"""
    from django.forms.widgets import CheckboxInput
    # Simulate the buggy behavior: same attrs reused across widgets
    shared_attrs = {'class': 'test'}
    
    # First widget with True
    widget1 = CheckboxInput()
    context1 = widget1.get_context('test1', True, shared_attrs)
    
    # Second widget with False - but shared_attrs now has 'checked': True
    widget2 = CheckboxInput()
    context2 = widget2.get_context('test2', False, shared_attrs)
    
    # Third widget with False - same issue
    widget3 = CheckboxInput()
    context3 = widget3.get_context('test3', False, shared_attrs)
    
    return {'first_checked': context1['widget']['attrs'].get('checked'),
            'second_checked': context2['widget']['attrs'].get('checked'),
            'third_checked': context3['widget']['attrs'].get('checked'),
            'shared_attrs_final': shared_attrs.copy()}

def probe_10_splitarraywidget_true_first_then_false():
    """O01/O02: SplitArrayWidget with True then False shows the specific bug"""
    from django.forms.widgets import CheckboxInput
    # This is the core scenario described in the bug report
    # First True sets checked=True in shared attrs, then False widgets inherit it
    attrs = {}
    
    # Widget 1: True value
    widget1 = CheckboxInput()
    context1 = widget1.get_context('test1', True, attrs)
    
    # Widget 2: False value - should NOT be checked, but will be if attrs is shared
    widget2 = CheckboxInput()
    context2 = widget2.get_context('test2', False, attrs)
    
    return {'widget1_checked': context1['widget']['attrs'].get('checked'),
            'widget2_checked': context2['widget']['attrs'].get('checked'),
            'widget1_attrs_id': id(context1['widget']['attrs']),
            'widget2_attrs_id': id(context2['widget']['attrs'])}

def probe_11_splitarraywidget_separate_copies():
    """O02: SplitArrayWidget creates fresh copy of final_attrs for each subwidget"""
    from django.forms.widgets import CheckboxInput
    # Test that separate copies prevent the bug
    base_attrs = {'class': 'test'}
    
    # First widget
    widget1 = CheckboxInput()
    context1 = widget1.get_context('test1', True, base_attrs.copy())
    
    # Second widget with fresh copy
    widget2 = CheckboxInput()
    context2 = widget2.get_context('test2', False, base_attrs.copy())
    
    return {'widget1_checked': context1['widget']['attrs'].get('checked'),
            'widget2_checked': context2['widget']['attrs'].get('checked'),
            'widget1_attrs_id': id(context1['widget']['attrs']),
            'widget2_attrs_id': id(context2['widget']['attrs']),
            'attrs_are_different_objects': id(context1['widget']['attrs']) != id(context2['widget']['attrs'])}

def probe_12_checkboxinput_get_context_signature():
    """PRESERVE: CheckboxInput.get_context signature remains unchanged"""
    from django.forms.widgets import CheckboxInput
    import inspect
    sig = inspect.signature(CheckboxInput.get_context)
    params = list(sig.parameters.keys())
    return {'has_name_param': 'name' in params,
            'has_value_param': 'value' in params,
            'has_attrs_param': 'attrs' in params,
            'param_count': len(params)}

def probe_13_widget_build_attrs_behavior():
    """PRESERVE: Widget.build_attrs behavior remains unchanged"""
    from django.forms.widgets import Widget
    widget = Widget()
    base = {'class': 'test'}
    extra = {'id': 'myid'}
    result = widget.build_attrs(base, extra)
    return {'result_contains_class': 'class' in result,
            'result_contains_id': 'id' in result,
            'result_is_dict': isinstance(result, dict),
            'result_length': len(result)}

def probe_14_checkboxinput_template_name():
    """PRESERVE: CheckboxInput template_name remains unchanged"""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    return {'template_name': widget.template_name}

def probe_15_widget_attrs_copy_on_init():
    """PRESERVE: Widget.__init__ copies attrs properly"""
    from django.forms.widgets import Widget
    original_attrs = {'class': 'test', 'id': 'testid'}
    widget = Widget(original_attrs)
    # Check if widget.attrs is a copy, not the same object
    return {'attrs_is_copy': widget.attrs is not original_attrs,
            'attrs_contains_class': 'class' in widget.attrs,
            'attrs_contains_id': 'id' in widget.attrs}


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
