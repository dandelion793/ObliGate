import re
from django import forms
from django.forms import widgets
from django.forms.boundfield import BoundField, BoundWidget
from django.utils.safestring import mark_safe



def probe_efcs_s0_r1_id_for_label_with_complex_name():
    """O01/O02: Edge case with special characters in name and missing id in attrs"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test-field-with-dashes',
        'index': 42,
        'attrs': {},  # Empty attrs dict - no 'id' key present
        'label': 'Option 42',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label

def probe_efcs_s1_r1_id_from_attrs_empty_string():
    """O01 [B vs others]: Behavior when attrs['id'] is empty string"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': ''},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label

def probe_efcs_s1_r2_id_from_attrs_empty_string():
    """O01 [B vs others]: Behavior when attrs['id'] is empty string vs None vs absent"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    
    # Test case 1: attrs has 'id': '' (empty string)
    mock_data_empty = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': ''},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget_empty = BoundWidget(widget, mock_data_empty, None)
    result_empty = bound_widget_empty.id_for_label
    
    # Test case 2: attrs has 'id': None
    mock_data_none = {
        'name': 'test_field',
        'index': 0,
        'attrs': {'id': None},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget_none = BoundWidget(widget, mock_data_none, None)
    result_none = bound_widget_none.id_for_label
    
    # Test case 3: attrs has no 'id' key at all
    mock_data_absent = {
        'name': 'test_field',
        'index': 0,
        'attrs': {},
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html'
    }
    
    bound_widget_absent = BoundWidget(widget, mock_data_absent, None)
    result_absent = bound_widget_absent.id_for_label
    
    return (result_empty, result_none, result_absent)

def probe_efcs_s2_r1_id_fallback_with_missing_attrs_key():
    """O02 [B vs others]: Behavior when 'attrs' key is missing entirely from data"""
    from django.forms.boundfield import BoundWidget
    from django.forms.widgets import CheckboxSelectMultiple
    
    widget = CheckboxSelectMultiple()
    mock_data = {
        'name': 'test_field',
        'index': 0,
        'label': 'Option 1',
        'template_name': 'django/forms/widgets/checkbox_option.html',
        'attrs': {}  # Explicitly include attrs key but with empty dict
    }
    
    bound_widget = BoundWidget(widget, mock_data, None)
    return bound_widget.id_for_label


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
