def probe_01_splitarray_boolean_checked_after_first_true():
    """O01: SplitArrayWidget should not modify the attrs dictionary passed to widget.get_context() when rendering subwidgets.
    This probe tests whether CheckboxInput's modification of attrs affects subsequent widgets in SplitArrayWidget.
    Uses public API only - no psycopg2 import needed as we'll use mock-like approach with available classes."""
    # Import inside function to avoid top-level import issues
    from django.forms.widgets import CheckboxInput, TextInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    from django import forms
    
    # Create a SplitArrayWidget with CheckboxInput as subwidget
    widget = SplitArrayWidget(widget=CheckboxInput(), size=3)
    
    # Simulate rendering with initial data containing True followed by False
    # We'll capture the attrs passed to each subwidget's get_context
    captured_attrs = []
    
    # Monkey patch CheckboxInput.get_context to capture attrs before modification
    original_get_context = CheckboxInput.get_context
    def capturing_get_context(self, name, value, attrs):
        captured_attrs.append(attrs.copy() if attrs else {})
        return original_get_context(self, name, value, attrs)
    
    CheckboxInput.get_context = capturing_get_context
    
    try:
        # Render with initial=[True, False, False]
        context = widget.get_context('test', [True, False, False], {})
        
        # Check if the attrs for later widgets contain 'checked' key from earlier widget's modification
        # In buggy behavior, attrs for second and third widgets would have 'checked': True
        # In fixed behavior, each widget gets fresh attrs without contamination
        
        # Extract subwidget contexts
        subwidgets = context['widget']['subwidgets']
        
        # Since we can't easily extract the attrs from rendered context, 
        # we rely on our capturing mechanism above
        # We expect 3 captured attrs dictionaries (one per subwidget)
        # In buggy code: all would have 'checked': True after first True
        # In fixed code: only the first should have 'checked': True, others shouldn't
        
        # Return the captured attrs state for comparison
        return captured_attrs
    finally:
        CheckboxInput.get_context = original_get_context


def probe_02_splitarray_boolean_attrs_copies():
    """O02: SplitArrayWidget should create a fresh copy of final_attrs for each subwidget.
    Tests whether attrs modifications in one subwidget affect others."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    # Create widget with CheckboxInput
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # Track attrs mutations
    mutation_log = []
    
    # Patch CheckboxInput.get_context to log when it modifies attrs
    original_get_context = CheckboxInput.get_context
    def logging_get_context(self, name, value, attrs):
        original_attrs_id = id(attrs) if attrs else None
        result = original_get_context(self, name, value, attrs)
        # Check if attrs was modified (we can't directly observe mutation, but we can check if 
        # the same dict object is reused across calls)
        new_attrs_id = id(result['widget']['attrs']) if 'attrs' in result['widget'] else None
        mutation_log.append({
            'original_id': original_attrs_id,
            'result_id': new_attrs_id,
            'value': value,
            'has_checked': result['widget']['attrs'].get('checked') if 'attrs' in result['widget'] else None
        })
        return result
    
    CheckboxInput.get_context = logging_get_context
    
    try:
        # Render with [True, False] - first should set checked, second should not be affected
        context = widget.get_context('test', [True, False], {})
        
        # Return the mutation log for analysis
        return mutation_log
    finally:
        CheckboxInput.get_context = original_get_context


def probe_03_splitarray_non_checkbox_preserved():
    """PRESERVE: SplitArrayWidget should preserve existing behavior for all non-CheckboxInput widgets.
    Tests with TextInput to ensure no regression."""
    from django.forms.widgets import TextInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=TextInput(), size=2)
    
    # Render with some values
    context = widget.get_context('test', ['a', 'b'], {})
    
    # Extract subwidget contexts and their attrs
    subwidgets = context['widget']['subwidgets']
    
    # Return basic info about the subwidgets
    return [
        {
            'name': sw['name'],
            'value': sw['value'],
            'has_checked': 'checked' in sw['attrs']
        } for sw in subwidgets
    ]


def probe_04_splitarray_no_true_values_preserved():
    """PRESERVE: SplitArrayWidget should preserve existing behavior for cases where initial data doesn't contain True values.
    Tests with [False, False, False]."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=3)
    
    # Render with all False
    context = widget.get_context('test', [False, False, False], {})
    
    # Extract subwidget contexts
    subwidgets = context['widget']['subwidgets']
    
    # Return whether any subwidget has 'checked' attr
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_05_splitarray_empty_initial():
    """O03: Preserve behavior for empty initial data.
    Tests with [] initial value."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # Render with empty list
    context = widget.get_context('test', [], {})
    
    # Extract subwidget contexts
    subwidgets = context['widget']['subwidgets']
    
    # Return checked status for each
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_06_splitarray_none_initial():
    """O03: Preserve behavior for None initial data.
    Tests with None initial value."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # Render with None
    context = widget.get_context('test', None, {})
    
    # Extract subwidget contexts
    subwidgets = context['widget']['subwidgets']
    
    # Return checked status for each
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_07_checkboxinput_still_sets_checked():
    """O04: CheckboxInput should continue to set 'checked': True in its attrs dictionary.
    Tests CheckboxInput directly to ensure it still works."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    
    # Test with True value
    context_true = widget.get_context('test', True, {})
    
    # Test with False value
    context_false = widget.get_context('test', False, {})
    
    return {
        'true_has_checked': context_true['widget']['attrs'].get('checked'),
        'false_has_checked': context_false['widget']['attrs'].get('checked')
    }


def probe_08_splitarray_mixed_values():
    """O01 [C vs unchanged]: Test with mixed values [False, True, False] to see if middle True affects later widgets.
    In buggy code, widgets after the first True get contaminated; in fixed code, only the True widget should be checked."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=3)
    
    # Render with [False, True, False] - first True is at index 1
    context = widget.get_context('test', [False, True, False], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_09_splitarray_single_true_first():
    """O01 [A,B,D vs unchanged]: Test with [True, False, False] - classic case where bug manifests.
    Buggy code makes all subsequent widgets checked; fixed code only checks the first."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=3)
    
    context = widget.get_context('test', [True, False, False], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_10_splitarray_all_true():
    """PRESERVE: Test with [True, True, True] - all should be checked regardless of fix."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=3)
    
    context = widget.get_context('test', [True, True, True], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_11_splitarray_custom_attrs():
    """O02: Test with custom attrs to ensure they're properly copied to each subwidget.
    Checks that base attrs are preserved and not mutated."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # Use custom attrs
    context = widget.get_context('test', [True, False], {'class': 'my-class', 'data-test': '123'})
    
    subwidgets = context['widget']['subwidgets']
    
    return [
        {
            'class': sw['attrs'].get('class'),
            'data_test': sw['attrs'].get('data-test'),
            'checked': sw['attrs'].get('checked')
        } for sw in subwidgets
    ]


def probe_12_splitarray_id_generation():
    """O02: Test that ID generation works correctly with fresh attrs copies.
    Ensures each subwidget gets proper ID suffix without conflicts."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    context = widget.get_context('test', [True, False], {'id': 'test-id'})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('id') for sw in subwidgets]


def probe_13_splitarray_no_id():
    """O03: Test behavior when no ID is provided in attrs."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    context = widget.get_context('test', [True, False], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('id') for sw in subwidgets]


def probe_14_splitarray_size_larger_than_data():
    """O03: Test when size > len(data), ensuring None values are handled correctly."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=4)
    
    context = widget.get_context('test', [True], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_15_splitarray_size_smaller_than_data():
    """O03: Test when size < len(data), ensuring truncation behavior is preserved."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    context = widget.get_context('test', [True, False, True], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['attrs'].get('checked') for sw in subwidgets]


def probe_16_checkboxinput_attrs_immutability():
    """O04: Verify CheckboxInput doesn't mutate original attrs dict when creating new one.
    Tests the patch's approach of creating new dict vs mutating."""
    from django.forms.widgets import CheckboxInput
    
    widget = CheckboxInput()
    
    # Original attrs dict
    original_attrs = {'class': 'test'}
    
    # Get context with True value
    context_true = widget.get_context('test', True, original_attrs)
    
    # Check if original attrs was mutated
    original_mutated = 'checked' in original_attrs
    
    # Get context with False value
    context_false = widget.get_context('test', False, original_attrs)
    
    # Check if original attrs was mutated by False case (shouldn't be)
    false_mutated = 'checked' in original_attrs
    
    return {
        'original_mutated_by_true': original_mutated,
        'original_mutated_by_false': false_mutated,
        'true_context_has_checked': context_true['widget']['attrs'].get('checked'),
        'false_context_has_checked': context_false['widget']['attrs'].get('checked')
    }


def probe_17_splitarray_widget_attrs_before_get_context():
    """O02: Test that SplitArrayWidget creates fresh attrs copies before calling get_context.
    Uses internal inspection of widget behavior."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # We'll use the fact that build_attrs creates new dicts
    # Test the build_attrs behavior directly
    base_attrs = widget.build_attrs({'class': 'base'}, {'id': 'test'})
    
    # This should be a new dict, not the original
    return {
        'base_attrs_type': type(base_attrs).__name__,
        'base_attrs_keys': sorted(base_attrs.keys()),
        'base_attrs_content': dict(base_attrs)
    }


def probe_18_splitarray_multiple_renderings():
    """O01: Test that multiple renderings don't accumulate state.
    Render twice and check if second rendering is affected by first."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # First rendering
    context1 = widget.get_context('test', [True, False], {})
    subwidgets1 = context1['widget']['subwidgets']
    checked1 = [sw['attrs'].get('checked') for sw in subwidgets1]
    
    # Second rendering with different data
    context2 = widget.get_context('test', [False, True], {})
    subwidgets2 = context2['widget']['subwidgets']
    checked2 = [sw['attrs'].get('checked') for sw in subwidgets2]
    
    return {
        'first_rendering': checked1,
        'second_rendering': checked2
    }


def probe_19_splitarray_nested_widgets():
    """PRESERVE: Test with nested widget structure to ensure no regression in complex cases."""
    from django.forms.widgets import CheckboxInput, MultiWidget
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    # Create a MultiWidget containing CheckboxInput
    class TestMultiWidget(MultiWidget):
        def __init__(self, attrs=None):
            widgets = [CheckboxInput(), CheckboxInput()]
            super().__init__(widgets, attrs)
    
    # This tests that SplitArrayWidget handles complex widgets correctly
    widget = SplitArrayWidget(widget=TestMultiWidget(), size=1)
    
    try:
        context = widget.get_context('test', [[True, False]], {})
        return "success"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_20_splitarray_unicode_names():
    """O03: Test with unicode field names to ensure no encoding issues."""
    from django.forms.widgets import CheckboxInput
    from django.contrib.postgres.forms.array import SplitArrayWidget
    
    widget = SplitArrayWidget(widget=CheckboxInput(), size=2)
    
    # Unicode name
    context = widget.get_context('тест', [True, False], {})
    
    subwidgets = context['widget']['subwidgets']
    
    return [sw['name'] for sw in subwidgets]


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
