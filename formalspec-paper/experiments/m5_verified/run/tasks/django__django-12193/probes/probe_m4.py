"""
PROBES for SplitArrayField with BooleanField checkbox state bug.
Each probe observes behavior without asserting. Probes are run on unchanged code and all patches.
"""

def probe_01_splitarray_boolean_initial_false_false():
    """PRESERVE: SplitArrayField with BooleanField and initial=[False, False] should render two unchecked checkboxes."""
    from django.forms import SplitArrayField, BooleanField
    from django.forms.widgets import CheckboxInput
    
    # Create field with two BooleanFields
    field = SplitArrayField(BooleanField(), size=2)
    
    # Render bound field with initial=[False, False]
    bound_field = field.get_bound_field(None, 'test')
    # Simulate rendering context generation for each subwidget
    # We'll inspect the attrs passed to each CheckboxInput.get_context()
    
    # Instead, we construct the widget chain manually to observe attrs mutation
    # Since SplitArrayField is not in provided source, we focus on the core issue: CheckboxInput mutates attrs
    
    # This probe focuses on the root cause: CheckboxInput.get_context() mutates attrs dict
    # We'll test CheckboxInput directly with shared attrs dict to observe mutation
    
    # Create shared attrs dict
    shared_attrs = {}
    widget = CheckboxInput()
    
    # First call with value=False
    context1 = widget.get_context('test1', False, shared_attrs)
    checked1 = context1['widget']['attrs'].get('checked', False)
    
    # Second call with value=False using same shared_attrs dict
    context2 = widget.get_context('test2', False, shared_attrs)
    checked2 = context2['widget']['attrs'].get('checked', False)
    
    # Return observed checked states for both calls
    return [checked1, checked2]


def probe_02_checkboxinput_attrs_mutation():
    """O03: CheckboxInput.get_context() must NOT mutate the attrs dict passed to it."""
    from django.forms.widgets import CheckboxInput
    
    # Create attrs dict that will be passed in
    attrs = {'class': 'my-checkbox'}
    
    # Store original id and contents
    original_id = id(attrs)
    original_contents = attrs.copy()
    
    widget = CheckboxInput()
    
    # Call get_context with value=False
    context = widget.get_context('test', False, attrs)
    
    # Check if attrs was mutated
    mutated = attrs != original_contents or id(attrs) != original_id
    
    # Also check if 'checked' key was added when value is False
    checked_added = 'checked' in attrs and attrs['checked'] is True
    
    return {
        'mutated': mutated,
        'checked_added': checked_added,
        'final_attrs': attrs.copy()
    }


def probe_03_checkboxinput_true_value():
    """PRESERVE: CheckboxInput.get_context() with value=True should set checked=True in returned context."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', True, {})
    return context['widget']['attrs'].get('checked', False)


def probe_04_checkboxinput_false_value():
    """PRESERVE: CheckboxInput.get_context() with value=False should NOT set checked=True in returned context."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', False, {})
    return context['widget']['attrs'].get('checked', None)


def probe_05_checkboxinput_none_value():
    """PRESERVE: CheckboxInput.get_context() with value=None should NOT set checked=True in returned context."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', None, {})
    return context['widget']['attrs'].get('checked', None)


def probe_06_checkboxinput_empty_string_value():
    """PRESERVE: CheckboxInput.get_context() with value='' should NOT set checked=True in returned context."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', '', {})
    return context['widget']['attrs'].get('checked', None)


def probe_07_checkboxinput_shared_attrs_first_false_then_true():
    """O03: When CheckboxInput.get_context() is called twice with shared attrs dict, first with False then True, the second should have checked=True but first should remain unaffected."""
    from django.forms.widgets import CheckboxInput
    
    # Shared attrs dict
    attrs = {}
    
    widget = CheckboxInput()
    
    # First call with False
    context1 = widget.get_context('test1', False, attrs)
    checked1 = context1['widget']['attrs'].get('checked', None)
    
    # Second call with True using same attrs dict
    context2 = widget.get_context('test2', True, attrs)
    checked2 = context2['widget']['attrs'].get('checked', None)
    
    # Also check what's in the shared attrs after both calls
    final_checked = attrs.get('checked', None)
    
    return {
        'first_checked': checked1,
        'second_checked': checked2,
        'shared_attrs_checked': final_checked
    }


def probe_08_checkboxinput_shared_attrs_first_true_then_false():
    """O03: When CheckboxInput.get_context() is called twice with shared attrs dict, first with True then False, the second should have checked=None (not True) in its context."""
    from django.forms.widgets import CheckboxInput
    
    # Shared attrs dict
    attrs = {}
    
    widget = CheckboxInput()
    
    # First call with True
    context1 = widget.get_context('test1', True, attrs)
    checked1 = context1['widget']['attrs'].get('checked', None)
    
    # Second call with False using same attrs dict
    context2 = widget.get_context('test2', False, attrs)
    checked2 = context2['widget']['attrs'].get('checked', None)
    
    # Also check what's in the shared attrs after both calls
    final_checked = attrs.get('checked', None)
    
    return {
        'first_checked': checked1,
        'second_checked': checked2,
        'shared_attrs_checked': final_checked
    }


def probe_09_splitarray_boolean_two_items_first_true_second_false():
    """O03: SplitArrayField with BooleanField and initial=[True, False] should render first checkbox checked and second unchecked."""
    # Since SplitArrayField is not in provided source, we simulate the problematic pattern
    # The bug description says: "final_attrs dict is updated to include 'checked': True after the for loop has reached the first True value"
    # So we simulate a loop that reuses the same attrs dict for multiple CheckboxInput calls
    
    from django.forms.widgets import CheckboxInput
    
    # Simulate the buggy SplitArrayField rendering loop
    # It creates one attrs dict and reuses it for each subwidget
    initial_values = [True, False]
    shared_attrs = {}
    results = []
    
    widget = CheckboxInput()
    
    for i, value in enumerate(initial_values):
        context = widget.get_context(f'test{i}', value, shared_attrs)
        # Capture whether this specific context has checked=True
        checked = context['widget']['attrs'].get('checked', False)
        results.append(checked)
    
    return results


def probe_10_splitarray_boolean_two_items_first_false_second_true():
    """O03: SplitArrayField with BooleanField and initial=[False, True] should render first checkbox unchecked and second checked."""
    from django.forms.widgets import CheckboxInput
    
    # Simulate the buggy SplitArrayField rendering loop
    initial_values = [False, True]
    shared_attrs = {}
    results = []
    
    widget = CheckboxInput()
    
    for i, value in enumerate(initial_values):
        context = widget.get_context(f'test{i}', value, shared_attrs)
        checked = context['widget']['attrs'].get('checked', False)
        results.append(checked)
    
    return results


def probe_11_splitarray_boolean_three_items_false_true_false():
    """O03: SplitArrayField with BooleanField and initial=[False, True, False] should render [unchecked, checked, unchecked]."""
    from django.forms.widgets import CheckboxInput
    
    # Simulate the buggy SplitArrayField rendering loop
    initial_values = [False, True, False]
    shared_attrs = {}
    results = []
    
    widget = CheckboxInput()
    
    for i, value in enumerate(initial_values):
        context = widget.get_context(f'test{i}', value, shared_attrs)
        checked = context['widget']['attrs'].get('checked', False)
        results.append(checked)
    
    return results


def probe_12_splitarray_boolean_three_items_true_false_false():
    """O03: SplitArrayField with BooleanField and initial=[True, False, False] should render [checked, unchecked, unchecked]."""
    from django.forms.widgets import CheckboxInput
    
    # Simulate the buggy SplitArrayField rendering loop
    initial_values = [True, False, False]
    shared_attrs = {}
    results = []
    
    widget = CheckboxInput()
    
    for i, value in enumerate(initial_values):
        context = widget.get_context(f'test{i}', value, shared_attrs)
        checked = context['widget']['attrs'].get('checked', False)
        results.append(checked)
    
    return results


def probe_13_checkboxinput_attrs_copy_behavior():
    """PRESERVE: CheckboxInput.get_context() should work correctly when attrs is a fresh dict each time."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    results = []
    
    # Call with fresh attrs each time
    for value in [False, True, False]:
        attrs = {}
        context = widget.get_context('test', value, attrs)
        checked = context['widget']['attrs'].get('checked', None)
        results.append(checked)
    
    return results


def probe_14_checkboxinput_attrs_none():
    """PRESERVE: CheckboxInput.get_context() with attrs=None should not crash and should handle checked correctly."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', True, None)
    return context['widget']['attrs'].get('checked', False)


def probe_15_checkboxinput_attrs_empty_dict():
    """PRESERVE: CheckboxInput.get_context() with attrs={} should not crash and should handle checked correctly."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    context = widget.get_context('test', False, {})
    return context['widget']['attrs'].get('checked', None)


def probe_16_checkboxinput_subclass_no_mutation():
    """PRESERVE: Subclassing CheckboxInput should preserve the same behavior unless explicitly overridden."""
    from django.forms.widgets import CheckboxInput
    
    class TestCheckbox(CheckboxInput):
        pass
    
    widget = TestCheckbox()
    attrs = {}
    context = widget.get_context('test', True, attrs)
    return {
        'context_checked': context['widget']['attrs'].get('checked', False),
        'attrs_mutated': 'checked' in attrs
    }


def probe_17_checkboxinput_multiple_calls_same_widget():
    """O03: Same CheckboxInput instance called multiple times with shared attrs should not accumulate mutations across calls."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    shared_attrs = {}
    
    # Call with False
    context1 = widget.get_context('test1', False, shared_attrs)
    checked1 = context1['widget']['attrs'].get('checked', None)
    
    # Call with True
    context2 = widget.get_context('test2', True, shared_attrs)
    checked2 = context2['widget']['attrs'].get('checked', None)
    
    # Call with False again
    context3 = widget.get_context('test3', False, shared_attrs)
    checked3 = context3['widget']['attrs'].get('checked', None)
    
    return [checked1, checked2, checked3]


def probe_18_checkboxinput_django_version_check():
    """PRESERVE: CheckboxInput behavior should be consistent with Django's documented behavior."""
    from django.forms.widgets import CheckboxInput
    
    # Check basic properties
    widget = CheckboxInput()
    return {
        'is_hidden': widget.is_hidden,
        'input_type': getattr(widget, 'input_type', None),
        'template_name': getattr(widget, 'template_name', None)
    }


def probe_19_checkboxinput_get_context_signature():
    """PRESERVE: CheckboxInput.get_context() should accept name, value, attrs parameters."""
    from django.forms.widgets import CheckboxInput
    import inspect
    
    sig = inspect.signature(CheckboxInput.get_context)
    params = list(sig.parameters.keys())
    return params[:3]  # Should be self, name, value, attrs


def probe_20_checkboxinput_attrs_immutability_test():
    """O03: The attrs dict passed to CheckboxInput.get_context() must remain unmodified after the call."""
    from django.forms.widgets import CheckboxInput
    
    # Create attrs with some initial values
    attrs = {'class': 'test', 'id': 'test-id'}
    original_id = id(attrs)
    original_copy = attrs.copy()
    
    widget = CheckboxInput()
    widget.get_context('test', True, attrs)
    
    # Check if attrs is the same object and same content
    same_object = id(attrs) == original_id
    same_content = attrs == original_copy
    
    return {
        'same_object': same_object,
        'same_content': same_content,
        'final_attrs': attrs.copy()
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
