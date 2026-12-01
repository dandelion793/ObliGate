import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DEBUG=False,
        INSTALLED_APPS=['django.forms'],
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [],
            'APP_DIRS': True,
        }],
    )
    django.setup()


def probe_01_custom_auto_id_checkbox():
    """O02: BoundWidget.id_for_label respects custom auto_id with CheckboxSelectMultiple"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='custom_%s')
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_02_custom_auto_id_radio():
    """O02: BoundWidget.id_for_label respects custom auto_id with RadioSelect"""
    from django import forms

    class TestForm(forms.Form):
        choice = forms.ChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.RadioSelect,
        )

    form = TestForm(auto_id='myid_%s')
    subwidgets = form['choice'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_03_id_for_label_vs_attrs_id():
    """O01: BoundWidget.id_for_label should return self.data['attrs']['id'] value"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('x', 'X'), ('y', 'Y')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='test_%s')
    subwidgets = form['choices'].subwidgets
    results = []
    for sw in subwidgets:
        attrs_id = sw.data['attrs'].get('id')
        id_for_label = sw.id_for_label
        results.append((attrs_id, id_for_label))
    return results


def probe_04_default_auto_id_checkbox():
    """O03: Default auto_id with CheckboxSelectMultiple preserves existing behavior"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm()
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_05_default_auto_id_radio():
    """O03: Default auto_id with RadioSelect preserves existing behavior"""
    from django import forms

    class TestForm(forms.Form):
        choice = forms.ChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.RadioSelect,
        )

    form = TestForm()
    subwidgets = form['choice'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_06_boundfield_id_for_label_custom():
    """O04: BoundField.id_for_label works independently with custom auto_id"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='custom_%s')
    bf = form['choices']
    return bf.id_for_label


def probe_07_boundfield_id_for_label_default():
    """O04: BoundField.id_for_label works with default auto_id"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm()
    bf = form['choices']
    return bf.id_for_label


def probe_08_tag_rendering():
    """O05: BoundWidget.tag() renders correctly with CheckboxSelectMultiple"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='custom_%s')
    sw = form['choices'].subwidgets[0]
    rendered = sw.tag()
    return 'custom_choices_0' in rendered


def probe_09_str_rendering():
    """O05: BoundWidget.__str__() renders correctly with CheckboxSelectMultiple"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='custom_%s')
    sw = form['choices'].subwidgets[0]
    rendered = str(sw)
    return 'custom_choices_0' in rendered


def probe_10_auto_id_true():
    """PRESERVE: auto_id=True case - BoundWidget.id_for_label behavior"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id=True)
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_11_auto_id_false():
    """PRESERVE: auto_id=False case - BoundWidget.id_for_label behavior (edge case)"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id=False)
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_12_prefix_custom_auto_id():
    """PRESERVE: Form prefix with custom auto_id affects ids correctly"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='custom_%s', prefix='myprefix')
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_13_choice_label():
    """PRESERVE: BoundWidget.choice_label works correctly"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'Choice A'), ('b', 'Choice B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm()
    subwidgets = form['choices'].subwidgets
    return [sw.choice_label for sw in subwidgets]


def probe_14_subwidgets_count():
    """PRESERVE: BoundField subwidgets iteration works correctly"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B'), ('c', 'C')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm()
    bf = form['choices']
    return len(bf.subwidgets)


def probe_15_widget_explicit_id():
    """O02: Widget with explicit id in attrs - BoundWidget.id_for_label respects it"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple(attrs={'id': 'my_custom_id'}),
        )

    form = TestForm()
    subwidgets = form['choices'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_16_boundfield_id_for_label_no_auto_id():
    """PRESERVE: BoundField.id_for_label with auto_id=False returns empty string"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A'), ('b', 'B')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id=False)
    bf = form['choices']
    return bf.id_for_label


def probe_17_custom_auto_id_three_choices():
    """O02: Custom auto_id with three CheckboxSelectMultiple choices"""
    from django import forms

    class TestForm(forms.Form):
        opts = forms.MultipleChoiceField(
            choices=[('1', 'One'), ('2', 'Two'), ('3', 'Three')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm(auto_id='label_%s')
    subwidgets = form['opts'].subwidgets
    return [sw.id_for_label for sw in subwidgets]


def probe_18_tag_default_auto_id():
    """O05: BoundWidget.tag() renders with default auto_id"""
    from django import forms

    class TestForm(forms.Form):
        choices = forms.MultipleChoiceField(
            choices=[('a', 'A')],
            widget=forms.CheckboxSelectMultiple,
        )

    form = TestForm()
    sw = form['choices'].subwidgets[0]
    rendered = sw.tag()
    return 'id_choices_0' in rendered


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
