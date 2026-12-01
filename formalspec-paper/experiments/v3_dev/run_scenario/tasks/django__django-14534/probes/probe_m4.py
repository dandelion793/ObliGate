import tempfile
import os
import sys
from unittest import mock

def probe_01_checkbox_select_multiple_with_id_attr():
    """
    O01: BoundWidget.id_for_label should return self.data['attrs']['id'] when self.data['attrs'] contains an 'id' key
    Scenario: CheckboxSelectMultiple widget with id set in attrs, then accessing subwidgets and their id_for_label
    """
    # Import inside function to avoid dependency issues
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    from django.test import TestCase
    
    # Create a simple form with CheckboxSelectMultiple that has id in attrs
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'custom_id'})
        )
    
    form = TestForm()
    bound_field = form['choices']
    
    # Get subwidgets (which creates BoundWidget instances)
    subwidgets = list(bound_field.subwidgets)
    
    # The first subwidget should have id_for_label returning the custom_id with index suffix
    # But per O01, it should return just the attrs['id'] value (the base id, not modified)
    # However, note: the change request says BoundWidget.id_for_label should return self.data['attrs']['id']
    # So for the first subwidget, we expect 'custom_id' (not 'custom_id_0')
    if subwidgets:
        # The BoundWidget's data contains attrs with 'id'
        # We need to check what id_for_label returns
        return subwidgets[0].id_for_label()


def probe_02_checkbox_select_multiple_without_id_attr():
    """
    O02: BoundWidget.id_for_label should preserve existing behavior returning 'id_%s_%s' % (name, index) when no 'id' in attrs
    Scenario: CheckboxSelectMultiple without id in attrs, then accessing subwidgets and their id_for_label
    """
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    form = TestForm()
    bound_field = form['choices']
    subwidgets = list(bound_field.subwidgets)
    
    if subwidgets:
        # Should return 'id_choices_0' format
        return subwidgets[0].id_for_label()


def probe_03_boundfield_id_for_label_unchanged():
    """
    O03: The change should not affect BoundField.id_for_label behavior
    Scenario: Calling BoundField.id_for_label directly on a regular field
    """
    from django import forms
    from django.forms.widgets import TextInput
    
    class TestForm(forms.Form):
        name = forms.CharField(widget=TextInput(attrs={'id': 'test_id'}))
    
    form = TestForm()
    bound_field = form['name']
    # This calls BoundField.id_for_label, not BoundWidget.id_for_label
    return bound_field.id_for_label()


def probe_04_textinput_widget_no_subwidgets():
    """
    O04: The change should not affect widgets that don't use subwidgets (like TextInput)
    Scenario: TextInput widget (no subwidgets) - ensure BoundWidget isn't involved
    """
    from django import forms
    from django.forms.widgets import TextInput
    
    class TestForm(forms.Form):
        name = forms.CharField(widget=TextInput(attrs={'id': 'test_id'}))
    
    form = TestForm()
    bound_field = form['name']
    
    # TextInput doesn't use subwidgets, so bound_field.subwidgets won't create BoundWidget instances
    # But we can check that accessing subwidgets doesn't break and returns empty or single item
    # The key is that BoundWidget.id_for_label change shouldn't affect this path
    try:
        subwidgets = list(bound_field.subwidgets)
        # For TextInput, subwidgets should be a list with one item
        if subwidgets:
            # This would be a BoundWidget instance, but TextInput doesn't use subwidgets in the same way
            # Actually, TextInput.subwidgets returns a single widget dict, so BoundWidget is created
            # But the id_for_label behavior for this case should be unchanged for the non-id case
            return subwidgets[0].id_for_label()
        return None
    except Exception as e:
        return str(e)


def probe_05_checkbox_select_multiple_with_auto_id():
    """
    O05: The change should maintain backward compatibility for cases where 'id' is not set in self.data['attrs']
    Scenario: CheckboxSelectMultiple with auto_id enabled but no explicit id in attrs
    """
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple()
        )
    
    # Set auto_id to generate IDs
    form = TestForm(auto_id='id_%s')
    bound_field = form['choices']
    subwidgets = list(bound_field.subwidgets)
    
    if subwidgets:
        # Should fall back to 'id_choices_0' format since no 'id' in attrs
        return subwidgets[0].id_for_label()


def probe_06_checkbox_select_multiple_with_widget_id_attr():
    """
    PRESERVE: BoundWidget.id_for_label behavior when widget has id in attrs but subwidgets don't inherit it properly
    Scenario: CheckboxSelectMultiple with widget-level id attr, verifying subwidgets get it in data['attrs']['id']
    """
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'widget_id'})
        )
    
    form = TestForm()
    bound_field = form['choices']
    subwidgets = list(bound_field.subwidgets)
    
    if subwidgets:
        # Check that the subwidget's data contains the id from widget.attrs
        # The probe observes whether the id is present in data['attrs']
        attrs = subwidgets[0].data.get('attrs', {})
        return attrs.get('id')


def probe_07_boundfield_label_tag_usage():
    """
    PRESERVE: BoundField.label_tag should work correctly with the changed BoundWidget.id_for_label
    Scenario: Using label_tag which internally uses BoundWidget.id_for_label for subwidgets
    """
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=CheckboxSelectMultiple(attrs={'id': 'custom_id'})
        )
    
    form = TestForm()
    bound_field = form['choices']
    
    # label_tag will iterate over subwidgets and call id_for_label on each
    # This exercises the BoundWidget.id_for_label method
    try:
        # We can't easily capture the full HTML, but we can check the first subwidget's id_for_label
        subwidgets = list(bound_field.subwidgets)
        if subwidgets:
            return subwidgets[0].id_for_label()
        return None
    except Exception as e:
        return str(e)


def probe_08_checkbox_select_multiple_multiple_subwidgets():
    """
    PRESERVE: Multiple subwidgets should all use the same id from attrs when available
    Scenario: CheckboxSelectMultiple with multiple choices, checking all subwidgets have same base id
    """
    from django import forms
    from django.forms.widgets import CheckboxSelectMultiple
    
    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B'), ('c', 'C')],
            widget=CheckboxSelectMultiple(attrs={'id': 'multi_id'})
        )
    
    form = TestForm()
    bound_field = form['choices']
    subwidgets = list(bound_field.subwidgets)
    
    if len(subwidgets) >= 2:
        # Both subwidgets should return the same base id (not indexed)
        # Per O01, they should both return 'multi_id', not 'multi_id_0' and 'multi_id_1'
        return [sw.id_for_label() for sw in subwidgets[:2]]
    elif subwidgets:
        return [subwidgets[0].id_for_label()]
    return []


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
