def probe_01_options_reads_callback():
    """
    O01: ModelFormOptions.__init__ should read and store formfield_callback from the options object.
    """
    from django.forms.models import ModelFormOptions

    class Meta:
        formfield_callback = lambda x, **y: None

    opts = ModelFormOptions(Meta)
    return opts.formfield_callback is not None


def probe_02_options_reads_callback_missing():
    """
    O01: ModelFormOptions.__init__ should store None for formfield_callback when it is missing from the options object.
    """
    from django.forms.models import ModelFormOptions

    class Meta:
        pass

    opts = ModelFormOptions(Meta)
    return opts.formfield_callback


def probe_03_meta_callback_used():
    """
    O02: ModelFormMetaclass.__new__ should use the formfield_callback from the current class's Meta when no class attribute is provided.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["required"] = False
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = my_cb

    return MyForm.base_fields["name"].required


def probe_04_class_attr_callback_used():
    """
    O05: When a ModelForm subclass defines formfield_callback as a class attribute (outside of Meta), it should still be used by the metaclass.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["required"] = False
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        formfield_callback = my_cb

        class Meta:
            model = Group
            fields = ["name"]

    return MyForm.base_fields["name"].required


def probe_05_meta_callback_direct():
    """
    O06: When a ModelForm subclass defines formfield_callback in its Meta class, the metaclass should use that callback when generating form fields directly.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "custom help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = my_cb

    return MyForm.base_fields["name"].help_text


def probe_06_meta_callback_factory_no_arg():
    """
    O06: When a ModelForm subclass defines formfield_callback in its Meta class, the metaclass should use that callback when generating form fields via modelform_factory without an explicit callback.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "custom help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = my_cb

    FactoryForm = forms.modelform_factory(Group, form=MyForm)
    return FactoryForm.base_fields["name"].help_text


def probe_07_factory_inherits_meta_callback():
    """
    O07: When modelform_factory is called without an explicit formfield_callback and the base form has a formfield_callback in its Meta, the resulting form class should use that inherited formfield_callback.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "inherited help"
        return field.formfield(**kwargs)

    class BaseForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = my_cb

    FactoryForm = forms.modelform_factory(Group, form=BaseForm)
    return FactoryForm.base_fields["name"].help_text


def probe_08_factory_none_does_not_override_class_attr():
    """
    O03: modelform_factory should not include "formfield_callback" in form_class_attrs when the formfield_callback argument is None, so that the class attribute is not overridden.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "class attr help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        formfield_callback = my_cb

        class Meta:
            model = Group
            fields = ["name"]

    FactoryForm = forms.modelform_factory(Group, form=MyForm)
    return FactoryForm.base_fields["name"].help_text


def probe_09_factory_explicit_callback_overrides():
    """
    O04: When modelform_factory is called with an explicit non-None formfield_callback, it should override the class attribute.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "class attr help"
        return field.formfield(**kwargs)

    def factory_cb(field, **kwargs):
        kwargs["help_text"] = "factory help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        formfield_callback = my_cb

        class Meta:
            model = Group
            fields = ["name"]

    FactoryForm = forms.modelform_factory(Group, form=MyForm, formfield_callback=factory_cb)
    return FactoryForm.base_fields["name"].help_text


def probe_10_factory_explicit_sets_meta():
    """
    O04: When modelform_factory is called with an explicit non-None formfield_callback, it should set Meta.formfield_callback.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def factory_cb(field, **kwargs):
        return field.formfield(**kwargs)

    FactoryForm = forms.modelform_factory(Group, formfield_callback=factory_cb)
    return FactoryForm._meta.formfield_callback is factory_cb


def probe_11_preserve_default_callback():
    """
    PRESERVE: ModelForm without any formfield_callback uses default field.formfield().
    """
    from django import forms
    from django.contrib.auth.models import Group

    class MyForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]

    return MyForm.base_fields["name"].required


def probe_12_preserve_factory_default():
    """
    PRESERVE: modelform_factory without any formfield_callback and no base form callback uses default.
    """
    from django import forms
    from django.contrib.auth.models import Group

    FactoryForm = forms.modelform_factory(Group, fields=["name"])
    return FactoryForm.base_fields["name"].required


def probe_13_explicit_none_in_attrs_fallback():
    """
    O02: ModelFormMetaclass.__new__ should fall back to new_class._meta.formfield_callback if formfield_callback resolved from attrs and base classes is None (even if explicitly set to None in attrs).
    """
    from django import forms
    from django.contrib.auth.models import Group

    def my_cb(field, **kwargs):
        kwargs["help_text"] = "meta fallback"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        formfield_callback = None

        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = my_cb

    return MyForm.base_fields["name"].help_text


def probe_14_class_attr_overrides_meta():
    """
    O05: When a ModelForm subclass defines formfield_callback as a class attribute, it should take precedence over Meta.formfield_callback.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def meta_cb(field, **kwargs):
        kwargs["help_text"] = "meta help"
        return field.formfield(**kwargs)

    def class_cb(field, **kwargs):
        kwargs["help_text"] = "class help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        formfield_callback = class_cb

        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = meta_cb

    return MyForm.base_fields["name"].help_text


def probe_15_factory_none_no_override_meta():
    """
    O03: modelform_factory should not include "formfield_callback" in form_class_attrs when the formfield_callback argument is None, so that Meta.formfield_callback is not overridden.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def meta_cb(field, **kwargs):
        kwargs["help_text"] = "meta help"
        return field.formfield(**kwargs)

    class MyForm(forms.ModelForm):
        class Meta:
            model = Group
            fields = ["name"]
            formfield_callback = meta_cb

    FactoryForm = forms.modelform_factory(Group, form=MyForm, formfield_callback=None)
    return FactoryForm.base_fields["name"].help_text


def probe_16_preserve_callback_not_callable():
    """
    PRESERVE: formfield_callback must be callable, otherwise raises TypeError.
    """
    from django import forms
    from django.contrib.auth.models import Group

    class MyForm(forms.ModelForm):
        formfield_callback = "not a callable"

        class Meta:
            model = Group
            fields = ["name"]

    return MyForm.base_fields["name"].help_text


def probe_17_options_none():
    """
    O01: ModelFormOptions.__init__ should store None for formfield_callback when options is None.
    """
    from django.forms.models import ModelFormOptions

    opts = ModelFormOptions(None)
    return opts.formfield_callback


def probe_18_base_meta_inheritance():
    """
    PRESERVE: ModelForm inherits formfield_callback from base class Meta when not defined in current class.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def base_cb(field, **kwargs):
        kwargs["help_text"] = "base meta help"
        return field.formfield(**kwargs)

    class BaseForm(forms.ModelForm):
        class Meta:
            formfield_callback = base_cb

    class MyForm(BaseForm):
        class Meta:
            model = Group
            fields = ["name"]

    return MyForm.base_fields["name"].help_text


def probe_19_factory_none_no_override_base_class_attr():
    """
    O03: modelform_factory should not include "formfield_callback" in form_class_attrs when the formfield_callback argument is None, so that the base class attribute is not overridden.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def base_cb(field, **kwargs):
        kwargs["help_text"] = "base class attr help"
        return field.formfield(**kwargs)

    class BaseForm(forms.ModelForm):
        formfield_callback = base_cb

        class Meta:
            model = Group
            fields = ["name"]

    FactoryForm = forms.modelform_factory(Group, form=BaseForm)
    return FactoryForm.base_fields["name"].help_text


def probe_20_factory_explicit_sets_meta_attr():
    """
    O04: When modelform_factory is called with an explicit non-None formfield_callback, it should include formfield_callback in form_class_attrs.
    """
    from django import forms
    from django.contrib.auth.models import Group

    def factory_cb(field, **kwargs):
        return field.formfield(**kwargs)

    FactoryForm = forms.modelform_factory(Group, formfield_callback=factory_cb)
    return hasattr(FactoryForm, "formfield_callback") and FactoryForm.formfield_callback is factory_cb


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
