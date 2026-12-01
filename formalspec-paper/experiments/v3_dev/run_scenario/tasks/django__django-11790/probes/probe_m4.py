import tempfile
import os
import sys
from unittest.mock import patch

def probe_01_username_field_widget_attrs():
    """
    O01: UsernameField should include maxlength HTML attribute in widget attributes when max_length is set,
    by calling super().widget_attrs(widget) and preserving its maxlength handling.
    """
    # Import inside function to avoid Django setup issues
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Create a UsernameField with max_length
    field = UsernameField(max_length=30)
    
    # Get widget attributes
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    # Should have maxlength, autocapitalize, and autocomplete
    return {
        'maxlength': attrs.get('maxlength'),
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete'),
    }

def probe_02_authentication_form_init_max_length():
    """
    O02: AuthenticationForm should render its username field with maxlength HTML attribute equal to
    UserModel._meta.get_field(UserModel.USERNAME_FIELD).max_length or 254 when the username field's
    max_length is set in __init__.
    PRESERVE: AuthenticationForm should continue to set self.fields['username'].max_length = self.username_field.max_length or 254 in its __init__ method.
    """
    # Import inside function
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock the user model to avoid Django setup
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = 150
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    # Patch get_user_model to return our mock
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        # Check that the username field has max_length set correctly
        return form.fields['username'].max_length

def probe_03_username_field_preserves_attributes():
    """
    O03: UsernameField should preserve existing autocapitalize='none' and autocomplete='username' HTML attributes in widget attributes.
    O06: Existing behavior must be preserved: UsernameField should continue to set autocapitalize='none' and autocomplete='username' in widget attributes.
    """
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    return {
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete'),
    }

def probe_04_authentication_form_rendered_html():
    """
    O04: The maxlength HTML attribute should be rendered in the username field's HTML output when AuthenticationForm is rendered as a form.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = 150
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        # Render the username field
        username_field = form.fields['username']
        widget = username_field.widget
        # Get the HTML attributes that would be used in rendering
        attrs = widget.attrs.copy()
        if hasattr(username_field, 'widget_attrs'):
            # Call widget_attrs to get the full set
            try:
                widget_attrs = username_field.widget_attrs(widget)
                attrs.update(widget_attrs)
            except Exception:
                pass
        
        return {
            'maxlength': attrs.get('maxlength'),
            'autocapitalize': attrs.get('autocapitalize'),
            'autocomplete': attrs.get('autocomplete'),
        }

def probe_05_authentication_form_init_preserves_behavior():
    """
    O05: Existing behavior must be preserved: AuthenticationForm should continue to set
    self.fields['username'].max_length = self.username_field.max_length or 254 in its __init__ method.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model with no max_length (should default to 254)
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = None
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        return form.fields['username'].max_length

def probe_06_username_field_with_max_length():
    """
    O01: UsernameField should include maxlength HTML attribute in widget attributes when max_length is set.
    """
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Create UsernameField with explicit max_length
    field = UsernameField(max_length=50)
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    return attrs.get('maxlength')

def probe_07_authentication_form_username_field_attrs():
    """
    O02: AuthenticationForm should render its username field with maxlength HTML attribute equal to
    UserModel._meta.get_field(UserModel.USERNAME_FIELD).max_length or 254.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model with max_length=30
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = 30
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        # Get the username field's widget attributes
        username_field = form.fields['username']
        widget = username_field.widget
        attrs = username_field.widget_attrs(widget)
        
        return {
            'maxlength': attrs.get('maxlength'),
            'field_max_length': username_field.max_length,
        }

def probe_08_username_field_super_widget_attrs():
    """
    O01: UsernameField should include maxlength HTML attribute by calling super().widget_attrs(widget)
    and preserving its maxlength handling.
    """
    from django.contrib.auth.forms import UsernameField
    from django import forms
    from django.forms.fields import CharField
    
    # Check that UsernameField inherits from CharField which has maxlength handling
    field = UsernameField(max_length=100)
    widget = forms.TextInput()
    
    # Get attrs and check they contain maxlength
    attrs = field.widget_attrs(widget)
    
    return 'maxlength' in attrs

def probe_09_authentication_form_default_maxlength():
    """
    O02: AuthenticationForm should use 254 as default when username field's max_length is not set.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model where get_field returns None for max_length
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = None
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        return form.fields['username'].max_length

def probe_10_username_field_autocapitalize_and_autocomplete():
    """
    O03: UsernameField should preserve autocapitalize='none' and autocomplete='username'.
    O06: Existing behavior must be preserved.
    """
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    return {
        'autocapitalize': attrs.get('autocapitalize') == 'none',
        'autocomplete': attrs.get('autocomplete') == 'username',
    }

def probe_11_authentication_form_rendering_contains_maxlength():
    """
    O04: The maxlength HTML attribute should be rendered in the username field's HTML output.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = 120
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        # Simulate what happens during rendering - get the widget attrs
        username_field = form.fields['username']
        widget = username_field.widget
        attrs = username_field.widget_attrs(widget)
        
        # The maxlength should be present and equal to the field's max_length
        return {
            'has_maxlength': 'maxlength' in attrs,
            'maxlength_value': attrs.get('maxlength'),
            'field_max_length': username_field.max_length,
        }

def probe_12_username_field_without_max_length():
    """
    O01: UsernameField should handle case without max_length (should not crash, and should not set maxlength).
    """
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    return 'maxlength' in attrs

def probe_13_authentication_form_username_field_widget_attrs():
    """
    O02: AuthenticationForm's username field should have maxlength in widget attributes.
    """
    from django.contrib.auth.forms import AuthenticationForm
    from django.contrib.auth import get_user_model
    
    # Mock user model with standard max_length
    class MockUser:
        class _meta:
            class _get_field_result:
                max_length = 150
            
            @staticmethod
            def get_field(field_name):
                return MockUser._meta._get_field_result
        
        USERNAME_FIELD = 'username'
    
    with patch('django.contrib.auth.forms.get_user_model', return_value=MockUser):
        form = AuthenticationForm()
        username_field = form.fields['username']
        widget = username_field.widget
        attrs = username_field.widget_attrs(widget)
        
        return attrs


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
