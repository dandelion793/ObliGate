import os
import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        DEBUG=True,
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
        INSTALLED_APPS=[
            'django.contrib.contenttypes',
            'django.contrib.auth',
        ],
        SECRET_KEY='probe-secret-key',
    )
    django.setup()

from django.db import models
from django.forms import ModelForm
from django.forms.models import construct_instance


# --- Models ---

class SimpleModel(models.Model):
    name = models.CharField(max_length=100)
    field_with_default = models.CharField(max_length=100, default='default_value', blank=True)
    field_without_default = models.CharField(max_length=100, blank=True)
    field_callable_default = models.CharField(max_length=100, default=lambda: 'callable_default', blank=True)

    class Meta:
        app_label = 'probe_app'


class FileModel(models.Model):
    name = models.CharField(max_length=100)
    other_char = models.CharField(max_length=100, default='char_default', blank=True)
    file_with_default = models.FileField(default='default.txt', blank=True)
    file_without_default = models.FileField(blank=True)

    class Meta:
        app_label = 'probe_app'


class OrderRecordingModel(models.Model):
    """Model with custom fields that record save_form_data call order."""
    char_field = models.CharField(max_length=100, default='char_default', blank=True)
    file_field = models.FileField(default='file_default.txt', blank=True)

    class Meta:
        app_label = 'probe_app'

    _save_order = []

    @classmethod
    def reset_save_order(cls):
        cls._save_order = []


class M2MModel(models.Model):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = 'probe_app'


class M2MHostModel(models.Model):
    name = models.CharField(max_length=100)
    related = models.ManyToManyField(M2MModel, blank=True)

    class Meta:
        app_label = 'probe_app'


# --- Forms ---

class SimpleFormWithCleanOverride(ModelForm):
    """Form whose clean() sets field_with_default to a derived value."""
    class Meta:
        model = SimpleModel
        fields = ['name', 'field_with_default']

    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['field_with_default'] = 'derived_value'
        return cleaned_data


class SimpleFormNoCleanOverride(ModelForm):
    """Form that does NOT override clean(); field_with_default stays as empty string."""
    class Meta:
        model = SimpleModel
        fields = ['name', 'field_with_default']


class SimpleFormExcludesDefault(ModelForm):
    """Form that excludes field_with_default entirely."""
    class Meta:
        model = SimpleModel
        fields = ['name']


class SimpleFormWithoutDefault(ModelForm):
    class Meta:
        model = SimpleModel
        fields = ['name', 'field_without_default']


class SimpleFormCallableDefaultWithClean(ModelForm):
    class Meta:
        model = SimpleModel
        fields = ['name', 'field_callable_default']

    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['field_callable_default'] = 'overridden_callable'
        return cleaned_data


class SimpleFormCallableDefaultNoClean(ModelForm):
    class Meta:
        model = SimpleModel
        fields = ['name', 'field_callable_default']


class FileFormWithDefaultAndClean(ModelForm):
    class Meta:
        model = FileModel
        fields = ['name', 'file_with_default']

    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['file_with_default'] = 'overridden_file.txt'
        return cleaned_data


class FileFormWithDefaultNoClean(ModelForm):
    class Meta:
        model = FileModel
        fields = ['name', 'file_with_default']


class FileFormBothFields(ModelForm):
    class Meta:
        model = FileModel
        fields = ['name', 'other_char', 'file_with_default']

    def clean(self):
        cleaned_data = super().clean()
        cleaned_data['other_char'] = 'overridden_char'
        cleaned_data['file_with_default'] = 'overridden_file.txt'
        return cleaned_data


class M2MForm(ModelForm):
    class Meta:
        model = M2MHostModel
        fields = ['name', 'related']


# --- Probes ---

def probe_01_default_omitted_in_cleaned_data():
    """O01: Field with default, omitted from raw data, but present in cleaned_data should be applied."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_02_default_omitted_not_in_cleaned_data():
    """O02: Field with default, omitted from raw data, NOT in cleaned_data should be skipped."""
    instance = SimpleModel()
    form = SimpleFormExcludesDefault(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_03_no_default_in_cleaned_data():
    """O03: Field without default, present in cleaned_data, should be applied."""
    instance = SimpleModel()
    form = SimpleFormWithoutDefault(data={'name': 'test_name', 'field_without_default': 'custom_value'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_without_default
    return {'errors': str(form.errors)}


def probe_04_file_field_with_default_deferred():
    """O04: File field with default in cleaned_data should be deferred (saved after non-file fields)."""
    instance = FileModel()
    form = FileFormBothFields(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return {
            'other_char': result.other_char,
            'file_with_default': str(result.file_with_default),
        }
    return {'errors': str(form.errors)}


def probe_05_file_field_no_default_deferred():
    """O04: File field without default in cleaned_data should still be deferred."""
    instance = FileModel()
    form = FileFormWithDefaultNoClean(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return str(result.file_with_default)
    return {'errors': str(form.errors)}


def probe_06_callable_default_in_cleaned_data():
    """O01: Field with callable default, omitted from raw data, but in cleaned_data should be applied."""
    instance = SimpleModel()
    form = SimpleFormCallableDefaultWithClean(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_callable_default
    return {'errors': str(form.errors)}


def probe_07_callable_default_omitted_not_overridden():
    """O02: Field with callable default, omitted from raw data, not overridden in cleaned_data should be skipped."""
    instance = SimpleModel()
    form = SimpleFormCallableDefaultNoClean(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_callable_default
    return {'errors': str(form.errors)}


def probe_08_default_field_submitted_in_raw_data():
    """PRESERVE: Field with default that IS in raw data should always be applied."""
    instance = SimpleModel()
    form = SimpleFormNoCleanOverride(data={'name': 'test_name', 'field_with_default': 'submitted_value'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_09_no_default_field_omitted():
    """PRESERVE: Field without default, omitted from raw data, should not crash."""
    instance = SimpleModel()
    form = SimpleFormWithoutDefault(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_without_default
    return {'errors': str(form.errors)}


def probe_10_file_field_with_default_omitted_no_clean():
    """PRESERVE: File field with default, omitted from raw data, not in cleaned_data should be skipped."""
    instance = FileModel()
    form = FileFormWithDefaultNoClean(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return str(result.file_with_default)
    return {'errors': str(form.errors)}


def probe_11_file_field_with_default_in_cleaned_data():
    """O01/O04: File field with default, omitted from raw data, but in cleaned_data should be applied (deferred)."""
    instance = FileModel()
    form = FileFormWithDefaultAndClean(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return str(result.file_with_default)
    return {'errors': str(form.errors)}


def probe_12_multiple_defaults_one_overridden():
    """O01/O02: Multiple fields with defaults; only the one in cleaned_data should be applied."""
    instance = SimpleModel()
    # Form includes both default fields but only overrides one in clean()
    class MultiForm(ModelForm):
        class Meta:
            model = SimpleModel
            fields = ['name', 'field_with_default', 'field_callable_default']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['field_with_default'] = 'overridden_default'
            # field_callable_default is NOT overridden
            return cleaned_data

    form = MultiForm(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return {
            'field_with_default': result.field_with_default,
            'field_callable_default': result.field_callable_default,
        }
    return {'errors': str(form.errors)}


def probe_13_empty_string_in_cleaned_data():
    """O01: Field with default, omitted from raw data, empty string in cleaned_data should be applied."""
    instance = SimpleModel()
    class EmptyStringForm(ModelForm):
        class Meta:
            model = SimpleModel
            fields = ['name', 'field_with_default']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['field_with_default'] = ''
            return cleaned_data

    form = EmptyStringForm(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_14_construct_instance_returns_instance():
    """PRESERVE: construct_instance always returns the instance passed in."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result is instance
    return {'errors': str(form.errors)}


def probe_15_auto_field_always_skipped():
    """PRESERVE: AutoField is always skipped regardless of cleaned_data."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'name': 'test_name'})
    if form.is_valid():
        original_id = instance.id
        result = construct_instance(form, instance)
        return result.id == original_id
    return {'errors': str(form.errors)}


def probe_16_exclude_parameter_respected():
    """PRESERVE: Fields in the exclude parameter are skipped."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance, exclude=['field_with_default'])
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_17_fields_parameter_respected():
    """PRESERVE: Only fields in the fields parameter are applied."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance, fields=['name'])
        return result.field_with_default
    return {'errors': str(form.errors)}


def probe_18_non_editable_field_skipped():
    """PRESERVE: Non-editable fields are always skipped."""
    from django.db import models as m

    class NonEditableModel(models.Model):
        name = m.CharField(max_length=100)
        readonly_field = m.CharField(max_length=100, default='readonly_default', editable=False, blank=True)

        class Meta:
            app_label = 'probe_app'

    class NonEditableForm(ModelForm):
        class Meta:
            model = NonEditableModel
            fields = ['name', 'readonly_field']

        def clean(self):
            cleaned_data = super().clean()
            cleaned_data['readonly_field'] = 'attempted_override'
            return cleaned_data

    instance = NonEditableModel()
    form = NonEditableForm(data={'name': 'test_name'})
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.readonly_field
    return {'errors': str(form.errors)}


def probe_19_m2m_save_method_exists():
    """O05: _save_m2m method exists on BaseModelForm and accepts cleaned_data for m2m fields."""
    from django.forms.models import BaseModelForm
    return hasattr(BaseModelForm, '_save_m2m')


def probe_20_default_field_in_cleaned_data_with_prefix():
    """O01: Field with default, omitted from raw data with form prefix, but in cleaned_data should be applied."""
    instance = SimpleModel()
    form = SimpleFormWithCleanOverride(data={'form-name': 'test_name'}, prefix='form')
    if form.is_valid():
        result = construct_instance(form, instance)
        return result.field_with_default
    return {'errors': str(form.errors)}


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
