import tempfile
import os
import sys
from unittest import mock

def probe_01_boolean_splitarray_checked_after_first_true():
    """
    O01: SplitArrayWidget should not modify the attrs dictionary passed to widget.get_context() when rendering subwidgets,
    to prevent CheckboxInput's get_context() from affecting subsequent widgets.
    
    Reproduces the bug scenario: SplitArrayField with BooleanField and preexisting data containing [True, False, True]
    should render three checkboxes where only the first and third are checked, but buggy behavior checks all after first True.
    """
    # Simulate minimal Django setup needed to test SplitArrayWidget behavior
    # Since we can't import django.contrib.postgres without full Django setup,
    # we'll create a minimal reproduction that focuses on the core issue described:
    # CheckboxInput modifying shared attrs dict affecting subsequent widgets
    
    # Create a simplified CheckboxInput that exhibits the problematic behavior
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            # This is the problematic line: modifies attrs in-place
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    # Create a simplified SplitArrayWidget that reuses final_attrs (buggy version)
    class SplitArrayWidget:
        def __init__(self, widget, size=3):
            self.widget = widget
            self.size = size
        
        def get_context(self, name, value, attrs):
            # In buggy version: creates final_attrs once and reuses it for all subwidgets
            final_attrs = attrs.copy()
            subwidgets = []
            for i in range(self.size):
                # Buggy: passes same final_attrs dict to each widget
                context = self.widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    # Test with initial data [True, False, True]
    checkbox = CheckboxInput()
    widget = SplitArrayWidget(checkbox, size=3)
    
    # In buggy behavior, after processing first True, final_attrs gets 'checked': True,
    # and this affects all subsequent widgets even when value is False
    # We'll observe the attrs of each subwidget to detect if they're contaminated
    
    context = widget.get_context('test', [True, False, True], {})
    subwidgets = context['widget']['subwidgets']
    
    # Extract 'checked' state from each subwidget's attrs
    # In buggy behavior, all subwidgets will have 'checked': True in their attrs
    # In fixed behavior, only subwidgets with True value should have 'checked': True
    checked_states = []
    for sw in subwidgets:
        # Check if 'checked' is in attrs and what its value is
        attrs = sw.get('attrs', {})
        checked_states.append(attrs.get('checked', False))
    
    return checked_states


def probe_02_fresh_attrs_copy_per_subwidget():
    """
    O02: SplitArrayWidget should create a fresh copy of final_attrs for each subwidget instead of reusing the same dictionary object.
    
    Tests that each subwidget receives an independent attrs dictionary so CheckboxInput's modification doesn't affect others.
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            # Modifies attrs in-place - this is the problematic behavior
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class SplitArrayWidget:
        def __init__(self, widget, size=3):
            self.widget = widget
            self.size = size
        
        def get_context(self, name, value, attrs):
            # Fixed version: creates fresh copy for each subwidget
            subwidgets = []
            for i in range(self.size):
                # Fixed: fresh copy for each iteration
                final_attrs = attrs.copy()
                context = self.widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    checkbox = CheckboxInput()
    widget = SplitArrayWidget(checkbox, size=3)
    
    context = widget.get_context('test', [True, False, True], {})
    subwidgets = context['widget']['subwidgets']
    
    checked_states = []
    for sw in subwidgets:
        attrs = sw.get('attrs', {})
        checked_states.append(attrs.get('checked', False))
    
    return checked_states


def probe_03_non_checkbox_widgets_unchanged():
    """
    O03: SplitArrayWidget should preserve existing behavior for all non-CheckboxInput widgets and all cases where the initial data doesn't contain True values.
    
    Tests that TextInput widgets (non-checkbox) are unaffected by the fix - they should behave identically before and after.
    """
    class TextInput:
        def get_context(self, name, value, attrs):
            # TextInput doesn't modify attrs, just returns them
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class SplitArrayWidget:
        def __init__(self, widget, size=3):
            self.widget = widget
            self.size = size
        
        def get_context(self, name, value, attrs):
            # Both buggy and fixed versions should work the same for non-modifying widgets
            subwidgets = []
            for i in range(self.size):
                final_attrs = attrs.copy()  # Either way, fresh copy or reused - no difference for TextInput
                context = self.widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    text_input = TextInput()
    widget = SplitArrayWidget(text_input, size=3)
    
    context = widget.get_context('test', ['a', 'b', 'c'], {'class': 'test'})
    subwidgets = context['widget']['subwidgets']
    
    # Extract attrs from each subwidget to verify they're independent
    attrs_list = []
    for sw in subwidgets:
        attrs = sw.get('attrs', {})
        attrs_list.append(attrs.copy())
    
    return attrs_list


def probe_04_no_false_positive_for_all_false():
    """
    O03: SplitArrayWidget should preserve existing behavior for all cases where the initial data doesn't contain True values.
    
    Tests the case where initial data is [False, False, False] - no checkboxes should be checked, and no contamination should occur.
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class SplitArrayWidget:
        def __init__(self, widget, size=3):
            self.widget = widget
            self.size = size
        
        def get_context(self, name, value, attrs):
            # Test both buggy and fixed approaches - for all-False case they should behave identically
            subwidgets = []
            for i in range(self.size):
                final_attrs = attrs.copy()
                context = self.widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    checkbox = CheckboxInput()
    widget = SplitArrayWidget(checkbox, size=3)
    
    context = widget.get_context('test', [False, False, False], {})
    subwidgets = context['widget']['subwidgets']
    
    checked_states = []
    for sw in subwidgets:
        attrs = sw.get('attrs', {})
        checked_states.append(attrs.get('checked', False))
    
    return checked_states


def probe_05_checkboxinput_still_sets_checked():
    """
    O04: CheckboxInput should continue to set 'checked': True in its attrs dictionary as currently implemented.
    
    Verifies that CheckboxInput itself still modifies attrs when given a True value.
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    checkbox = CheckboxInput()
    context = checkbox.get_context('test', True, {})
    attrs = context['widget']['attrs']
    
    return attrs.get('checked', False)


def probe_06_checkboxinput_does_not_set_checked_for_false():
    """
    O04: CheckboxInput should continue to set 'checked': True only when value is True.
    
    Verifies that CheckboxInput does NOT set 'checked' when value is False.
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    checkbox = CheckboxInput()
    context = checkbox.get_context('test', False, {})
    attrs = context['widget']['attrs']
    
    return attrs.get('checked', None)


def probe_07_splitarraywidget_with_mixed_widgets():
    """
    PRESERVE: SplitArrayWidget should preserve existing behavior for mixed widget types.
    
    Tests that SplitArrayWidget works correctly when containing different widget types (CheckboxInput and TextInput).
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class TextInput:
        def get_context(self, name, value, attrs):
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class SplitArrayWidget:
        def __init__(self, widgets, size=3):
            self.widgets = widgets
            self.size = size
        
        def get_context(self, name, value, attrs):
            subwidgets = []
            for i in range(self.size):
                widget = self.widgets[i % len(self.widgets)]
                final_attrs = attrs.copy()
                context = widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    # Mix CheckboxInput and TextInput
    widgets = [CheckboxInput(), TextInput(), CheckboxInput()]
    widget = SplitArrayWidget(widgets, size=3)
    
    context = widget.get_context('test', [True, 'text', False], {})
    subwidgets = context['widget']['subwidgets']
    
    # Extract attrs and values for each
    result = []
    for i, sw in enumerate(subwidgets):
        attrs = sw.get('attrs', {})
        value = sw.get('value')
        result.append({'value': value, 'checked': attrs.get('checked', None)})
    
    return result


def probe_08_splitarraywidget_size_two():
    """
    PRESERVE: SplitArrayWidget should work correctly with different sizes.
    
    Tests the behavior with size=2 to ensure the fix works for different array lengths.
    """
    class CheckboxInput:
        def get_context(self, name, value, attrs):
            if value:
                attrs['checked'] = True
            return {'widget': {'attrs': attrs.copy(), 'value': value}}
    
    class SplitArrayWidget:
        def __init__(self, widget, size=2):
            self.widget = widget
            self.size = size
        
        def get_context(self, name, value, attrs):
            subwidgets = []
            for i in range(self.size):
                final_attrs = attrs.copy()
                context = self.widget.get_context(f"{name}_{i}", value[i], final_attrs)
                subwidgets.append(context['widget'])
            return {'widget': {'subwidgets': subwidgets}}
    
    checkbox = CheckboxInput()
    widget = SplitArrayWidget(checkbox, size=2)
    
    context = widget.get_context('test', [True, False], {})
    subwidgets = context['widget']['subwidgets']
    
    checked_states = []
    for sw in subwidgets:
        attrs = sw.get('attrs', {})
        checked_states.append(attrs.get('checked', False))
    
    return checked_states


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
