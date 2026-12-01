import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[],
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
    )
    django.setup()


def probe_01_attrs_mutation_true():
    """O01: CheckboxInput.get_context must not mutate the attrs dict when value is True."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    attrs = {'class': 'test-class'}
    widget.get_context('name', True, attrs)
    return 'checked' in attrs


def probe_02_attrs_mutation_false():
    """O01: CheckboxInput.get_context must not mutate the attrs dict when value is False."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    attrs = {'class': 'test-class'}
    widget.get_context('name', False, attrs)
    return 'checked' in attrs


def probe_03_attrs_mutation_reuse():
    """O01: Reusing same attrs dict for CheckboxInput.get_context with True then False shows mutation persists."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    attrs = {'class': 'test-class'}
    widget.get_context('name', True, attrs)
    widget.get_context('name', False, attrs)
    return 'checked' in attrs


def probe_04_attrs_keys_after_true():
    """O01: Exact keys of attrs dict after CheckboxInput.get_context with True value."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    attrs = {'class': 'test-class'}
    widget.get_context('name', True, attrs)
    return sorted(attrs.keys())


def probe_05_attrs_preexisting_checked():
    """O01: CheckboxInput.get_context with attrs already containing 'checked': False should not mutate original."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    attrs = {'checked': False, 'class': 'test'}
    widget.get_context('name', True, attrs)
    return attrs.get('checked')


def probe_06_split_array_bool_true_false_false():
    """O02: SplitArrayField with BooleanField, [True, False, False] - only True positions should be checked."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3)
    context = field.widget.get_context('test', [True, False, False], {})
    subwidgets = context['widget']['subwidgets']
    return [sw['attrs'].get('checked', False) for sw in subwidgets]


def probe_07_split_array_bool_false_true_false():
    """O02: SplitArrayField with BooleanField, [False, True, False] - only True position should be checked."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3)
    context = field.widget.get_context('test', [False, True, False], {})
    subwidgets = context['widget']['subwidgets']
    return [sw['attrs'].get('checked', False) for sw in subwidgets]


def probe_08_split_array_bool_all_true():
    """O02: SplitArrayField with BooleanField, [True, True, True] - all should be checked."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3)
    context = field.widget.get_context('test', [True, True, True], {})
    subwidgets = context['widget']['subwidgets']
    return [sw['attrs'].get('checked', False) for sw in subwidgets]


def probe_09_split_array_bool_all_false():
    """O02: SplitArrayField with BooleanField, [False, False, False] - none should be checked."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3)
    context = field.widget.get_context('test', [False, False, False], {})
    subwidgets = context['widget']['subwidgets']
    return [sw['attrs'].get('checked', False) for sw in subwidgets]


def probe_10_split_array_bool_with_id():
    """O02: SplitArrayField with BooleanField and id attr, [True, False, False] - only True positions checked."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3)
    context = field.widget.get_context('test', [True, False, False], {'id': 'id_test'})
    subwidgets = context['widget']['subwidgets']
    return [sw['attrs'].get('checked', False) for sw in subwidgets]


def probe_11_checkbox_true_has_checked():
    """O03: CheckboxInput.get_context with True value must include 'checked' in returned widget attrs."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    context = widget.get_context('name', True, {})
    return 'checked' in context['widget']['attrs']


def probe_12_checkbox_false_no_checked():
    """O03: CheckboxInput.get_context with False value must not include 'checked' in returned widget attrs."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    context = widget.get_context('name', False, {})
    return 'checked' in context['widget']['attrs']


def probe_13_checkbox_none_no_checked():
    """O03: CheckboxInput.get_context with None value must not include 'checked' in returned widget attrs."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    context = widget.get_context('name', None, {})
    return 'checked' in context['widget']['attrs']


def probe_14_checkbox_checked_value_is_true():
    """O03: CheckboxInput.get_context with True value - checked attribute value must be True."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    context = widget.get_context('name', True, {})
    return context['widget']['attrs'].get('checked')


def probe_15_textinput_attrs_not_mutated():
    """O04: TextInput.get_context does not mutate the attrs dict passed as an argument."""
    from django.forms.widgets import TextInput
    widget = TextInput()
    attrs = {'class': 'test-class'}
    original_keys = sorted(attrs.keys())
    widget.get_context('name', 'value', attrs)
    return sorted(attrs.keys()) == original_keys


def probe_16_split_array_char_subwidgets():
    """O04: SplitArrayWidget with TextInput renders subwidgets without attrs mutation across iterations."""
    from django.contrib.postgres.forms.array import SplitArrayWidget
    from django.forms.widgets import TextInput
    widget = SplitArrayWidget(TextInput(), size=3)
    context = widget.get_context('test', ['a', 'b', 'c'], {'class': 'myclass'})
    subwidgets = context['widget']['subwidgets']
    return [sorted(sw['attrs'].keys()) for sw in subwidgets]


def probe_17_preserve_checkbox_value_from_datadict():
    """PRESERVE: CheckboxInput.value_from_datadict returns True for 'on' and False for missing key."""
    from django.forms.widgets import CheckboxInput
    widget = CheckboxInput()
    result_on = widget.value_from_datadict({'test': 'on'}, {}, 'test')
    result_missing = widget.value_from_datadict({}, {}, 'test')
    return (result_on, result_missing)


def probe_18_preserve_split_array_field_clean():
    """PRESERVE: SplitArrayField.clean with BooleanField and valid data returns cleaned list."""
    from django.contrib.postgres.forms.array import SplitArrayField
    from django.forms import BooleanField
    field = SplitArrayField(BooleanField(), size=3, required=False)
    return field.clean([True, False, True])


def probe_19_preserve_split_array_widget_value_from_datadict():
    """PRESERVE: SplitArrayWidget.value_from_datadict returns list of per-index values."""
    from django.contrib.postgres.forms.array import SplitArrayWidget
    from django.forms.widgets import TextInput
    widget = SplitArrayWidget(TextInput(), size=3)
    data = {'test_0': 'a', 'test_1': 'b', 'test_2': 'c'}
    return widget.value_from_datadict(data, {}, 'test')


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
