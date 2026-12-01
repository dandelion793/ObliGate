def probe_01_username_field_widget_attrs_maxlength():
    """O01: UsernameField.widget_attrs() should include maxlength when max_length is set"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    # Create UsernameField with max_length
    field = UsernameField(max_length=30)
    widget = TextInput()
    
    # Get widget attributes
    attrs = field.widget_attrs(widget)
    
    # Return the maxlength value if present, else None
    return attrs.get('maxlength')

def probe_02_username_field_widget_attrs_autocapitalize():
    """O03: UsernameField.widget_attrs() should preserve autocapitalize='none'"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    field = UsernameField()
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    return attrs.get('autocapitalize')

def probe_03_username_field_widget_attrs_autocomplete():
    """O03: UsernameField.widget_attrs() should preserve autocomplete='username'"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    field = UsernameField()
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    return attrs.get('autocomplete')

def probe_04_authentication_form_username_max_length():
    """O05: AuthenticationForm.__init__() should set username field max_length to 254 by default"""
    from django.contrib.auth.forms import AuthenticationForm
    from django.test import TestCase
    
    # We need to configure Django settings minimally to avoid ImproperlyConfigured
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    # Create form without request (to avoid auth model dependencies)
    form = AuthenticationForm()
    
    # Return the max_length of the username field
    return form.fields['username'].max_length

def probe_05_authentication_form_username_field_class():
    """PRESERVE: AuthenticationForm.username field should be UsernameField instance"""
    from django.contrib.auth.forms import AuthenticationForm, UsernameField
    
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    return type(form.fields['username']).__name__

def probe_06_authentication_form_username_widget_attrs():
    """O04: AuthenticationForm username field should render with maxlength in HTML output"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    
    # Get the widget attributes for the username field
    username_field = form.fields['username']
    widget = username_field.widget
    attrs = username_field.widget_attrs(widget)
    
    # Return the maxlength attribute specifically
    return attrs.get('maxlength')

def probe_07_username_field_super_widget_attrs_called():
    """O01: UsernameField.widget_attrs() should call super().widget_attrs()"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    from django.forms.fields import CharField
    
    # Check if UsernameField inherits from CharField (which has widget_attrs that handles maxlength)
    # and verify the method exists and is not overridden to skip super()
    field = UsernameField()
    widget = TextInput()
    
    # Get the widget_attrs method and check its source or behavior
    # Since we can't inspect source easily, test that it includes maxlength handling logic
    # by creating a field with max_length and checking if maxlength appears
    field_with_max = UsernameField(max_length=50)
    attrs = field_with_max.widget_attrs(widget)
    
    # If super().widget_attrs() is called, it should include maxlength for CharField
    return 'maxlength' in attrs

def probe_08_authentication_form_username_label():
    """PRESERVE: AuthenticationForm should set username field label correctly"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    return form.fields['username'].label

def probe_09_username_field_to_python_normalization():
    """PRESERVE: UsernameField.to_python() should normalize NFKC"""
    from django.contrib.auth.forms import UsernameField
    import unicodedata
    
    field = UsernameField()
    # Test with a string that needs NFKC normalization
    test_value = "café"  # already normalized
    result = field.to_python(test_value)
    
    # Check if it's normalized by comparing with explicit normalization
    normalized = unicodedata.normalize('NFKC', test_value)
    return result == normalized

def probe_10_authentication_form_username_widget_type():
    """PRESERVE: AuthenticationForm username field should use TextInput widget"""
    from django.contrib.auth.forms import AuthenticationForm
    from django.forms.widgets import TextInput
    
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    widget = form.fields['username'].widget
    return type(widget).__name__

def probe_11_username_field_widget_attrs_combined():
    """O03: UsernameField.widget_attrs() should preserve both autocapitalize and autocomplete"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    field = UsernameField()
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    return {
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_12_authentication_form_username_max_length_with_custom_user():
    """O02: AuthenticationForm should use UserModel.USERNAME_FIELD.max_length or 254"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    # Since we can't easily mock UserModel in this context, test the fallback behavior
    # The form should set max_length to 254 when username field max_length is None
    form = AuthenticationForm()
    return form.fields['username'].max_length

def probe_13_username_field_widget_attrs_empty_max_length():
    """O01: UsernameField.widget_attrs() with max_length=None should not set maxlength"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    field = UsernameField(max_length=None)
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    return attrs.get('maxlength')

def probe_14_authentication_form_username_widget_attrs_after_init():
    """O05: AuthenticationForm.__init__() should set username field max_length"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    # Check that the max_length was set during __init__
    return hasattr(form.fields['username'], 'max_length')

def probe_15_username_field_widget_attrs_with_custom_attrs():
    """O03: UsernameField.widget_attrs() should preserve existing attrs when merging"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    # Create field with custom widget attrs
    field = UsernameField()
    widget = TextInput(attrs={'data-test': 'value'})
    
    attrs = field.widget_attrs(widget)
    return {
        'data-test': attrs.get('data-test'),
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_16_authentication_form_rendered_html_contains_maxlength():
    """O04: AuthenticationForm rendered HTML should contain maxlength attribute"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    # Render the username field HTML and check for maxlength
    # Since full rendering requires templates, check the widget attrs instead
    username_field = form.fields['username']
    widget = username_field.widget
    attrs = username_field.widget_attrs(widget)
    
    # Return whether maxlength is present in attrs
    return 'maxlength' in attrs

def probe_17_username_field_widget_attrs_override_behavior():
    """O01: UsernameField.widget_attrs() should call super() and then add its attrs"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    from django.forms.fields import CharField
    
    # Check the MRO to ensure UsernameField inherits from CharField
    # and that widget_attrs is properly implemented
    field = UsernameField(max_length=100)
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    
    # Should have maxlength from super() and the two custom attrs
    return {
        'has_maxlength': 'maxlength' in attrs,
        'has_autocapitalize': 'autocapitalize' in attrs,
        'has_autocomplete': 'autocomplete' in attrs
    }

def probe_18_authentication_form_username_field_initial_attrs():
    """O06: UsernameField should set autocapitalize='none' and autocomplete='username' in widget attrs"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    form = AuthenticationForm()
    username_field = form.fields['username']
    widget = username_field.widget
    attrs = username_field.widget_attrs(widget)
    
    return {
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_19_username_field_widget_attrs_with_none_max_length():
    """O01: UsernameField with max_length=None should not include maxlength in widget_attrs"""
    from django.contrib.auth.forms import UsernameField
    from django.forms.widgets import TextInput
    
    field = UsernameField(max_length=None)
    widget = TextInput()
    
    attrs = field.widget_attrs(widget)
    return 'maxlength' in attrs

def probe_20_authentication_form_username_max_length_fallback():
    """O02: AuthenticationForm should use 254 as fallback when username field max_length is None"""
    from django.contrib.auth.forms import AuthenticationForm
    import os
    import django
    from django.conf import settings
    
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
            ],
            USE_TZ=True,
        )
        django.setup()
    
    # Force the username field to have no max_length to test fallback
    # Since we can't easily modify UserModel, test the current behavior
    form = AuthenticationForm()
    return form.fields['username'].max_length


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
