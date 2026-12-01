import sys
import os

# Set up minimal Django settings to avoid ImproperlyConfigured error
if not os.environ.get('DJANGO_SETTINGS_MODULE'):
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django.conf.global_settings')

# Configure Django if not already configured
try:
    from django.conf import settings
    if not settings.configured:
        settings.configure(
            DEBUG=False,
            SECRET_KEY='test-key',
            INSTALLED_APPS=[
                'django.contrib.auth',
                'django.contrib.contenttypes',
                'django.contrib.sessions',
            ],
            USE_TZ=True,
        )
except (ImportError, RuntimeError):
    pass

# Now import Django modules
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.test import TestCase
from django import forms


def probe_01_username_maxlength_attr():
    """PRESERVE: AuthenticationForm's username field should have maxlength HTML attribute set"""
    # Create a simple user model mock to avoid database dependencies
    class MockUser:
        USERNAME_FIELD = 'username'
        
        class _meta:
            @staticmethod
            def get_field(field_name):
                class MockField:
                    max_length = 150
                    verbose_name = 'username'
                return MockField()
    
    # Patch the get_user_model to return our mock
    original_get_user_model = None
    try:
        from django.contrib.auth import get_user_model
        original_get_user_model = get_user_model
        # We'll create a form instance and inspect the widget attrs
        form = AuthenticationForm()
        # Get the username field widget attributes
        username_field = form.fields['username']
        widget_attrs = username_field.widget.attrs
        # Check if maxlength is present in the widget attrs
        # The field's max_length is set in __init__, so we need to check the widget's attrs
        # Since we can't easily instantiate without Django setup, we'll check the field's max_length
        # and see if it propagates to widget attrs when rendered
        return {
            'field_max_length': getattr(username_field, 'max_length', None),
            'widget_attrs': widget_attrs.copy() if hasattr(widget_attrs, 'copy') else dict(widget_attrs),
            'has_maxlength_in_widget': 'maxlength' in widget_attrs
        }
    except Exception as e:
        return {'error': str(e), 'type': 'setup_error'}


def probe_02_username_field_class():
    """O03: AuthenticationForm's username field uses UsernameField class"""
    try:
        from django.contrib.auth.forms import AuthenticationForm, UsernameField
        form = AuthenticationForm()
        username_field = form.fields['username']
        return {
            'field_type': type(username_field).__name__,
            'is_username_field': isinstance(username_field, UsernameField),
            'base_class': type(username_field).__bases__[0].__name__ if type(username_field).__bases__ else None
        }
    except Exception as e:
        return {'error': str(e), 'type': 'import_error'}


def probe_03_username_widget_attrs():
    """O03: UsernameField's widget_attrs method includes maxlength"""
    try:
        from django.contrib.auth.forms import UsernameField
        from django import forms
        # Create a UsernameField instance
        field = UsernameField()
        # Create a TextInput widget to test widget_attrs
        widget = forms.TextInput()
        attrs = field.widget_attrs(widget)
        return {
            'widget_attrs': attrs,
            'has_autocapitalize': 'autocapitalize' in attrs,
            'has_autocomplete': 'autocomplete' in attrs,
            'has_maxlength': 'maxlength' in attrs
        }
    except Exception as e:
        return {'error': str(e), 'type': 'runtime_error'}


def probe_04_authentication_form_init():
    """PRESERVE: AuthenticationForm.__init__ sets username field max_length"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        # We need to mock the UserModel to avoid database issues
        # Create a minimal form instance
        form = AuthenticationForm()
        username_field = form.fields['username']
        return {
            'username_max_length': getattr(username_field, 'max_length', None),
            'username_label': getattr(username_field, 'label', None),
            'field_has_max_length': hasattr(username_field, 'max_length')
        }
    except Exception as e:
        return {'error': str(e), 'type': 'init_error'}


def probe_05_charfield_widget_attrs():
    """PRESERVE: CharField.widget_attrs adds maxlength when max_length is set"""
    try:
        from django import forms
        # Test CharField's widget_attrs behavior
        field = forms.CharField(max_length=100)
        widget = forms.TextInput()
        attrs = field.widget_attrs(widget)
        return {
            'charfield_maxlength': attrs.get('maxlength'),
            'has_maxlength': 'maxlength' in attrs,
            'expected_maxlength': '100'
        }
    except Exception as e:
        return {'error': str(e), 'type': 'charfield_error'}


def probe_06_usernamefield_inheritance():
    """O03: UsernameField inherits from CharField and should inherit maxlength behavior"""
    try:
        from django.contrib.auth.forms import UsernameField
        from django import forms
        field = UsernameField()
        # Check inheritance chain
        mro = [cls.__name__ for cls in UsernameField.__mro__]
        return {
            'mro': mro,
            'inherits_from_charfield': 'CharField' in mro,
            'has_widget_attrs': hasattr(UsernameField, 'widget_attrs')
        }
    except Exception as e:
        return {'error': str(e), 'type': 'inheritance_error'}


def probe_07_form_rendering_maxlength():
    """O03: When AuthenticationForm is rendered, username input should have maxlength attribute"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        # Get the username field's widget and its attrs
        username_field = form.fields['username']
        widget = username_field.widget
        # Get the widget's attrs
        widget_attrs = widget.attrs
        return {
            'widget_type': type(widget).__name__,
            'widget_attrs': dict(widget_attrs),
            'has_maxlength_in_widget_attrs': 'maxlength' in widget_attrs
        }
    except Exception as e:
        return {'error': str(e), 'type': 'rendering_error'}


def probe_08_usernamefield_widget_attrs():
    """O03: UsernameField.widget_attrs should include maxlength from field's max_length"""
    try:
        from django.contrib.auth.forms import UsernameField
        from django import forms
        # Create UsernameField and set max_length
        field = UsernameField()
        # Manually set max_length to simulate what AuthenticationForm does
        field.max_length = 150
        widget = forms.TextInput()
        attrs = field.widget_attrs(widget)
        return {
            'widget_attrs': attrs,
            'has_maxlength': 'maxlength' in attrs,
            'maxlength_value': attrs.get('maxlength')
        }
    except Exception as e:
        return {'error': str(e), 'type': 'usernamefield_attrs_error'}


def probe_09_authentication_form_field_classes():
    """PRESERVE: AuthenticationForm uses field_classes to set UsernameField for username"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        username_field = form.fields['username']
        return {
            'field_class': type(username_field).__name__,
            'field_module': type(username_field).__module__,
            'is_username_field': type(username_field).__name__ == 'UsernameField'
        }
    except Exception as e:
        return {'error': str(e), 'type': 'field_classes_error'}


def probe_10_form_as_p_output():
    """O03: AuthenticationForm.as_p() output should contain maxlength in username input"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        # Render the form as p tags
        html = str(form.as_p())
        # Check if maxlength appears in the username field HTML
        return {
            'as_p_html': html[:200] + '...' if len(html) > 200 else html,
            'has_maxlength_in_html': 'maxlength=' in html and 'username' in html,
            'html_length': len(html)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'as_p_error'}


def probe_11_usernamefield_to_python():
    """PRESERVE: UsernameField.to_python normalizes Unicode"""
    try:
        from django.contrib.auth.forms import UsernameField
        field = UsernameField()
        # Test normalization
        test_value = 'test\u0301'  # 'test' with combining acute accent
        result = field.to_python(test_value)
        return {
            'input': test_value,
            'normalized': result,
            'is_normalized': result == 'tést',  # Normalized form
            'length_before': len(test_value),
            'length_after': len(result)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'normalization_error'}


def probe_12_authentication_form_with_request():
    """O03: AuthenticationForm with request parameter should still set maxlength"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        from unittest.mock import MagicMock
        # Create a mock request
        mock_request = MagicMock()
        mock_request.user.is_authenticated = False
        form = AuthenticationForm(request=mock_request)
        username_field = form.fields['username']
        return {
            'with_request': True,
            'username_max_length': getattr(username_field, 'max_length', None),
            'has_maxlength_attr': 'maxlength' in username_field.widget.attrs
        }
    except Exception as e:
        return {'error': str(e), 'type': 'request_error'}


def probe_13_username_field_max_length_value():
    """O03: AuthenticationForm's username field max_length should be set to user model's max_length or 254"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        username_field = form.fields['username']
        max_length = getattr(username_field, 'max_length', None)
        return {
            'max_length_value': max_length,
            'is_integer': isinstance(max_length, int),
            'within_expected_range': max_length is not None and 100 <= max_length <= 254
        }
    except Exception as e:
        return {'error': str(e), 'type': 'max_length_value_error'}


def probe_14_form_widget_attrs_direct():
    """O03: Direct inspection of AuthenticationForm's username field widget attrs"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        username_field = form.fields['username']
        widget = username_field.widget
        # Get the widget's attrs directly
        attrs = getattr(widget, 'attrs', {})
        return {
            'widget_attrs': dict(attrs),
            'has_autofocus': 'autofocus' in attrs,
            'has_maxlength': 'maxlength' in attrs,
            'widget_type': type(widget).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'widget_attrs_direct_error'}


def probe_15_usernamefield_widget_attrs_override():
    """O03: UsernameField.widget_attrs should override parent's widget_attrs with maxlength"""
    try:
        from django.contrib.auth.forms import UsernameField
        from django import forms
        field = UsernameField()
        # Set max_length on the field
        field.max_length = 120
        widget = forms.TextInput()
        attrs = field.widget_attrs(widget)
        parent_attrs = forms.CharField().widget_attrs(widget)
        return {
            'field_attrs': attrs,
            'parent_attrs': parent_attrs,
            'has_maxlength': 'maxlength' in attrs,
            'maxlength_value': attrs.get('maxlength'),
            'differs_from_parent': attrs != parent_attrs
        }
    except Exception as e:
        return {'error': str(e), 'type': 'override_error'}


def probe_16_form_bound_field():
    """PRESERVE: AuthenticationForm bound field behavior"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm(data={'username': 'test', 'password': 'pass'})
        username_bound = form['username']
        return {
            'bound_field_name': username_bound.name,
            'bound_field_html_name': username_bound.html_name,
            'is_bound': username_bound.form.is_bound,
            'widget_type': type(username_bound.field.widget).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'bound_field_error'}


def probe_17_username_field_help_text():
    """PRESERVE: UsernameField doesn't set help_text by default"""
    try:
        from django.contrib.auth.forms import UsernameField
        field = UsernameField()
        return {
            'help_text': field.help_text,
            'has_help_text': field.help_text != '',
            'help_text_type': type(field.help_text).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'help_text_error'}


def probe_18_authentication_form_errors():
    """PRESERVE: AuthenticationForm error handling works correctly"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm(data={'username': '', 'password': ''})
        is_valid = form.is_valid()
        errors = form.errors
        return {
            'is_valid': is_valid,
            'errors_count': len(errors),
            'has_username_error': 'username' in errors,
            'has_password_error': 'password' in errors
        }
    except Exception as e:
        return {'error': str(e), 'type': 'errors_error'}


def probe_19_username_field_required():
    """PRESERVE: UsernameField is required by default"""
    try:
        from django.contrib.auth.forms import UsernameField
        field = UsernameField()
        return {
            'required': field.required,
            'widget_is_required': field.widget.is_required,
            'field_class': type(field).__name__
        }
    except Exception as e:
        return {'error': str(e), 'type': 'required_error'}


def probe_20_form_fields_dict():
    """PRESERVE: AuthenticationForm has expected fields"""
    try:
        from django.contrib.auth.forms import AuthenticationForm
        form = AuthenticationForm()
        fields = list(form.fields.keys())
        return {
            'fields': fields,
            'has_username': 'username' in fields,
            'has_password': 'password' in fields,
            'field_count': len(fields)
        }
    except Exception as e:
        return {'error': str(e), 'type': 'fields_dict_error'}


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
