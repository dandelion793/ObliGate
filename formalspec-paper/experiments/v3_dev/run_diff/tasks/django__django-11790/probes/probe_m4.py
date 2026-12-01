def probe_01_username_field_widget_attrs():
    """O01: UsernameField.widget_attrs() should include maxlength when max_length is set [A vs B vs C vs D]: 
    Check that UsernameField's widget_attrs method returns maxlength when max_length is provided."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Create a UsernameField with max_length
    field = UsernameField(max_length=30)
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    # Return the maxlength value if present, else None
    return attrs.get('maxlength')

def probe_02_authentication_form_init_maxlength():
    """O02: AuthenticationForm.__init__() should set maxlength in widget.attrs [A vs B vs C vs D]:
    Check that after AuthenticationForm initialization, username field widget has maxlength."""
    from django.contrib.auth.forms import AuthenticationForm
    from django.test import TestCase
    
    # We need to create a minimal test setup without Django settings
    # Since we can't configure Django settings, we'll use a mock approach
    # by directly testing the field behavior
    
    # Instead, let's test the field creation logic directly
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Create a form instance manually without full Django setup
    # We'll simulate what AuthenticationForm does to the username field
    username_field = UsernameField(widget=forms.TextInput(attrs={'autofocus': True}))
    
    # Set max_length as AuthenticationForm does
    username_field.max_length = 150
    
    # Get widget attrs
    attrs = username_field.widget_attrs(username_field.widget)
    
    return attrs.get('maxlength')

def probe_03_username_field_preserves_autocapitalize():
    """PRESERVE: UsernameField should preserve autocapitalize='none' [A vs B vs C vs D]:
    Check that UsernameField.widget_attrs() always includes autocapitalize='none'."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    return attrs.get('autocapitalize')

def probe_04_username_field_preserves_autocomplete():
    """PRESERVE: UsernameField should preserve autocomplete='username' [A vs B vs C vs D]:
    Check that UsernameField.widget_attrs() always includes autocomplete='username'."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    return attrs.get('autocomplete')

def probe_05_authentication_form_username_maxlength_rendering():
    """O04: AuthenticationForm username field should render maxlength in HTML [A vs B vs C vs D]:
    Check the HTML output for maxlength attribute in username field."""
    from django.contrib.auth.forms import AuthenticationForm
    from django import forms
    
    # Create form and get the username field
    form = AuthenticationForm()
    
    # Get the username field's widget attributes
    username_field = form.fields['username']
    widget = username_field.widget
    
    # Get widget attrs
    attrs = username_field.widget_attrs(widget)
    
    return attrs.get('maxlength')

def probe_06_authentication_form_init_sets_maxlength():
    """O05: AuthenticationForm should continue to set self.fields['username'].max_length [A vs B vs C vs D]:
    Check that AuthenticationForm.__init__() sets the max_length on the username field."""
    from django.contrib.auth.forms import AuthenticationForm
    
    # We need to avoid Django settings issues, so we'll use a minimal approach
    # Create form and check the field's max_length attribute
    try:
        form = AuthenticationForm()
        return getattr(form.fields['username'], 'max_length', None)
    except Exception:
        # If Django settings aren't configured, return None
        return None

def probe_07_username_field_widget_attrs_with_maxlength():
    """O01: UsernameField.widget_attrs() should include maxlength when max_length is set [A vs B vs C vs D]:
    Test with explicit max_length to ensure it appears in widget_attrs."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField(max_length=50)
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    return {
        'maxlength': attrs.get('maxlength'),
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_08_authentication_form_username_field_attrs():
    """O02: AuthenticationForm should render username field with maxlength equal to UserModel's username field max_length [A vs B vs C vs D]:
    Check the actual maxlength value set in AuthenticationForm's username field."""
    from django.contrib.auth.forms import AuthenticationForm
    
    try:
        form = AuthenticationForm()
        username_field = form.fields['username']
        # Check both the field's max_length and widget's attrs
        field_max_length = getattr(username_field, 'max_length', None)
        widget_maxlength = username_field.widget.attrs.get('maxlength') if hasattr(username_field.widget, 'attrs') else None
        
        return {
            'field_max_length': field_max_length,
            'widget_maxlength': widget_maxlength
        }
    except Exception:
        return {'field_max_length': None, 'widget_maxlength': None}

def probe_09_username_field_widget_attrs_empty_maxlength():
    """O01: UsernameField.widget_attrs() should handle case where max_length is None [A vs B vs C vs D]:
    Check that UsernameField.widget_attrs() doesn't include maxlength when max_length is not set."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()  # no max_length specified
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    return attrs.get('maxlength')

def probe_10_authentication_form_init_maxlength_edge_case():
    """O02: AuthenticationForm should handle edge case where username field max_length is 0 [A vs B vs C vs D]:
    Check behavior when UserModel's username field has max_length=0."""
    from django.contrib.auth.forms import UsernameField, AuthenticationForm
    from django import forms
    
    # Test UsernameField behavior with max_length=0
    field = UsernameField(max_length=0)
    widget = forms.TextInput()
    attrs = field.widget_attrs(widget)
    
    # Also test AuthenticationForm's behavior by simulating the logic
    # Since we can't configure Django models, we'll test the field logic directly
    return {
        'username_field_maxlength_0': attrs.get('maxlength'),
        'username_field_autocapitalize': attrs.get('autocapitalize'),
        'username_field_autocomplete': attrs.get('autocomplete')
    }

def probe_11_authentication_form_username_widget_attrs():
    """O03: UsernameField should preserve existing autocapitalize and autocomplete [A vs B vs C vs D]:
    Check that UsernameField's widget_attrs preserves both attributes regardless of max_length."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Test with and without max_length
    field_with_max = UsernameField(max_length=100)
    field_without_max = UsernameField()
    
    widget = forms.TextInput()
    
    attrs_with_max = field_with_max.widget_attrs(widget)
    attrs_without_max = field_without_max.widget_attrs(widget)
    
    return {
        'with_max': {
            'maxlength': attrs_with_max.get('maxlength'),
            'autocapitalize': attrs_with_max.get('autocapitalize'),
            'autocomplete': attrs_with_max.get('autocomplete')
        },
        'without_max': {
            'maxlength': attrs_without_max.get('maxlength'),
            'autocapitalize': attrs_without_max.get('autocapitalize'),
            'autocomplete': attrs_without_max.get('autocomplete')
        }
    }

def probe_12_authentication_form_init_preserves_existing_attrs():
    """PRESERVE: AuthenticationForm should preserve existing widget attrs [A vs B vs C vs D]:
    Check that AuthenticationForm doesn't overwrite existing widget attributes."""
    from django.contrib.auth.forms import AuthenticationForm
    from django import forms
    
    # Create a form with custom widget attrs
    try:
        form = AuthenticationForm()
        username_field = form.fields['username']
        
        # Check if the widget has autofocus (set in the field definition)
        widget_attrs = getattr(username_field.widget, 'attrs', {})
        
        return {
            'autofocus': widget_attrs.get('autofocus'),
            'maxlength': widget_attrs.get('maxlength')
        }
    except Exception:
        return {'autofocus': None, 'maxlength': None}

def probe_13_username_field_widget_attrs_super_call():
    """O01: UsernameField should call super().widget_attrs(widget) and preserve maxlength handling [A vs B vs C vs D]:
    Check that UsernameField's widget_attrs includes maxlength from super() when appropriate."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    from django.forms.fields import CharField
    
    # Compare UsernameField behavior with CharField base class
    char_field = CharField(max_length=20)
    username_field = UsernameField(max_length=20)
    
    widget = forms.TextInput()
    
    char_attrs = char_field.widget_attrs(widget)
    username_attrs = username_field.widget_attrs(widget)
    
    return {
        'char_field_maxlength': char_attrs.get('maxlength'),
        'username_field_maxlength': username_attrs.get('maxlength'),
        'username_field_autocapitalize': username_attrs.get('autocapitalize'),
        'username_field_autocomplete': username_attrs.get('autocomplete')
    }

def probe_14_authentication_form_username_field_maxlength_default():
    """O02: AuthenticationForm should use 254 as default when username field max_length is None [A vs B vs C vs D]:
    Check the default maxlength value used in AuthenticationForm."""
    from django.contrib.auth.forms import AuthenticationForm
    
    try:
        form = AuthenticationForm()
        username_field = form.fields['username']
        
        # Get the max_length from the field
        field_max_length = getattr(username_field, 'max_length', None)
        
        # Also check widget attrs
        widget_maxlength = None
        if hasattr(username_field.widget, 'attrs'):
            widget_maxlength = username_field.widget.attrs.get('maxlength')
        
        return {
            'field_max_length': field_max_length,
            'widget_maxlength': widget_maxlength
        }
    except Exception:
        return {'field_max_length': None, 'widget_maxlength': None}

def probe_15_username_field_widget_attrs_multiple_calls():
    """O01: UsernameField.widget_attrs() should be consistent across multiple calls [A vs B vs C vs D]:
    Check that widget_attrs returns the same result on repeated calls."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField(max_length=42)
    widget = forms.TextInput()
    
    attrs1 = field.widget_attrs(widget)
    attrs2 = field.widget_attrs(widget)
    
    return {
        'first_call_maxlength': attrs1.get('maxlength'),
        'second_call_maxlength': attrs2.get('maxlength'),
        'first_call_autocapitalize': attrs1.get('autocapitalize'),
        'second_call_autocapitalize': attrs2.get('autocapitalize')
    }

def probe_16_authentication_form_init_widget_attrs_update():
    """O02: AuthenticationForm should update widget attrs after setting max_length [D]:
    Check if patch D's approach of calling widget_attrs() and updating works correctly."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    # Simulate what patch D does: set max_length then call widget_attrs
    field = UsernameField(widget=forms.TextInput(attrs={'autofocus': True}))
    field.max_length = 123
    
    # Call widget_attrs and check result
    attrs = field.widget_attrs(field.widget)
    
    return {
        'maxlength': attrs.get('maxlength'),
        'autofocus': attrs.get('autofocus'),
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_17_username_field_no_maxlength_inheritance():
    """O01: UsernameField should not inherit maxlength from parent if not set [A vs B vs C vs D]:
    Check that UsernameField doesn't have maxlength when max_length is not explicitly set."""
    from django.contrib.auth.forms import UsernameField
    from django import forms
    
    field = UsernameField()
    widget = forms.TextInput()
    
    attrs = field.widget_attrs(widget)
    
    # Should have autocapitalize and autocomplete but not maxlength
    return {
        'maxlength': attrs.get('maxlength'),
        'autocapitalize': attrs.get('autocapitalize'),
        'autocomplete': attrs.get('autocomplete')
    }

def probe_18_authentication_form_username_field_widget_type():
    """PRESERVE: AuthenticationForm username field should continue to use TextInput widget [A vs B vs C vs D]:
    Check that the username field uses TextInput widget."""
    from django.contrib.auth.forms import AuthenticationForm
    
    try:
        form = AuthenticationForm()
        username_field = form.fields['username']
        
        return {
            'widget_type': type(username_field.widget).__name__,
            'widget_attrs': getattr(username_field.widget, 'attrs', {})
        }
    except Exception:
        return {'widget_type': None, 'widget_attrs': {}}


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
