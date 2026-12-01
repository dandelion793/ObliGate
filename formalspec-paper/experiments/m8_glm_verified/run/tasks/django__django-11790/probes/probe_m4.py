import django
from django.conf import settings

if not settings.configured:
    settings.configure(
        INSTALLED_APPS=[
            'django.contrib.auth',
            'django.contrib.contenttypes',
        ],
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': ':memory:',
            }
        },
    )
    django.setup()


def probe_01_username_field_widget_attrs_has_maxlength():
    """O01: UsernameField.widget_attrs includes maxlength when max_length is set at init"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField(max_length=150)
    attrs = field.widget_attrs(TextInput())
    return 'maxlength' in attrs


def probe_02_username_field_widget_attrs_no_maxlength_when_none():
    """O01: UsernameField.widget_attrs does not include maxlength when max_length is None"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField()
    attrs = field.widget_attrs(TextInput())
    return 'maxlength' in attrs


def probe_03_username_field_widget_attrs_maxlength_value():
    """O01: UsernameField.widget_attrs maxlength value equals str(max_length)"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField(max_length=150)
    attrs = field.widget_attrs(TextInput())
    return attrs.get('maxlength')


def probe_04_username_field_widget_attrs_maxlength_after_set():
    """O01: UsernameField.widget_attrs includes maxlength when max_length set after init"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField()
    field.max_length = 150
    attrs = field.widget_attrs(TextInput())
    return {'has_maxlength': 'maxlength' in attrs, 'value': attrs.get('maxlength')}


def probe_05_auth_form_username_widget_maxlength():
    """O02: AuthenticationForm username field widget has maxlength after init"""
    from django.contrib.auth.forms import AuthenticationForm
    form = AuthenticationForm()
    return form.fields['username'].widget.attrs.get('maxlength')


def probe_06_auth_form_username_max_length_attr():
    """O02: AuthenticationForm username field max_length attribute value"""
    from django.contrib.auth.forms import AuthenticationForm
    form = AuthenticationForm()
    return form.fields['username'].max_length


def probe_07_auth_form_rendered_html_has_maxlength():
    """O02: AuthenticationForm rendered username input includes maxlength attribute"""
    from django.contrib.auth.forms import AuthenticationForm
    form = AuthenticationForm()
    html = str(form['username'])
    return 'maxlength' in html


def probe_08_auth_form_maxlength_value_rendered():
    """O02: AuthenticationForm rendered maxlength value matches user model max_length or 254"""
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    import re
    form = AuthenticationForm()
    html = str(form['username'])
    match = re.search(r'maxlength=["\'](\d+)["\']', html)
    rendered_value = match.group(1) if match else None
    UserModel = get_user_model()
    model_field = UserModel._meta.get_field(UserModel.USERNAME_FIELD)
    expected = model_field.max_length or 254
    return {'expected': str(expected), 'rendered': rendered_value}


def probe_09_username_field_autocapitalize():
    """O03: UsernameField.widget_attrs includes autocapitalize attribute"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField(max_length=150)
    attrs = field.widget_attrs(TextInput())
    return attrs.get('autocapitalize')


def probe_10_username_field_autocomplete():
    """O03: UsernameField.widget_attrs includes autocomplete attribute"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField(max_length=150)
    attrs = field.widget_attrs(TextInput())
    return attrs.get('autocomplete')


def probe_11_username_field_all_widget_attr_keys():
    """O03: UsernameField.widget_attrs returns all expected keys with max_length set"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField(max_length=150)
    attrs = field.widget_attrs(TextInput())
    return sorted(attrs.keys())


def probe_12_charfield_widget_attrs_maxlength_minlength():
    """O04: CharField.widget_attrs includes maxlength and minlength when set"""
    from django.forms import CharField, TextInput
    field = CharField(max_length=100, min_length=5)
    attrs = field.widget_attrs(TextInput())
    return {'maxlength': attrs.get('maxlength'), 'minlength': attrs.get('minlength')}


def probe_13_charfield_widget_attrs_hidden_no_maxlength():
    """O04: CharField.widget_attrs does not include maxlength/minlength for hidden widget"""
    from django.forms import CharField, HiddenInput
    field = CharField(max_length=100, min_length=5)
    attrs = field.widget_attrs(HiddenInput())
    return {'maxlength': attrs.get('maxlength'), 'minlength': attrs.get('minlength')}


def probe_14_user_creation_form_username_widget_maxlength():
    """O05: UserCreationForm username field widget has maxlength"""
    from django.contrib.auth.forms import UserCreationForm
    field = UserCreationForm.base_fields.get('username')
    return field.widget.attrs.get('maxlength') if field else None


def probe_15_user_creation_form_username_max_length():
    """O05: UserCreationForm username field max_length value"""
    from django.contrib.auth.forms import UserCreationForm
    field = UserCreationForm.base_fields.get('username')
    return field.max_length if field else None


def probe_16_user_change_form_username_widget_maxlength():
    """O05: UserChangeForm username field widget has maxlength"""
    from django.contrib.auth.forms import UserChangeForm
    field = UserChangeForm.base_fields.get('username')
    return field.widget.attrs.get('maxlength') if field else None


def probe_17_charfield_widget_attrs_only_maxlength():
    """PRESERVE: CharField.widget_attrs includes maxlength when only max_length set"""
    from django.forms import CharField, TextInput
    field = CharField(max_length=50)
    attrs = field.widget_attrs(TextInput())
    return {'maxlength': attrs.get('maxlength'), 'minlength': attrs.get('minlength')}


def probe_18_charfield_widget_attrs_only_minlength():
    """PRESERVE: CharField.widget_attrs includes minlength when only min_length set"""
    from django.forms import CharField, TextInput
    field = CharField(min_length=3)
    attrs = field.widget_attrs(TextInput())
    return {'maxlength': attrs.get('maxlength'), 'minlength': attrs.get('minlength')}


def probe_19_username_field_widget_attrs_without_max_length():
    """PRESERVE: UsernameField.widget_attrs returns autocapitalize/autocomplete without max_length"""
    from django.contrib.auth.forms import UsernameField
    from django.forms import TextInput
    field = UsernameField()
    attrs = field.widget_attrs(TextInput())
    return dict(attrs)


def probe_20_auth_form_username_widget_autofocus():
    """PRESERVE: AuthenticationForm username widget retains autofocus attr after init"""
    from django.contrib.auth.forms import AuthenticationForm
    form = AuthenticationForm()
    return form.fields['username'].widget.attrs.get('autofocus')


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
