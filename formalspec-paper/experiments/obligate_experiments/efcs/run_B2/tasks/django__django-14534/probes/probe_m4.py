import sys as _efcs_sys
_EFCS_UNITS = ['\n\ndef probe_efcs_s0_r1_id_for_label_with_complex_name():\n    """O01/O02: Edge case with special characters in name and missing id in attrs"""\n    from django.forms.boundfield import BoundWidget\n    from django.forms.widgets import CheckboxSelectMultiple\n    \n    widget = CheckboxSelectMultiple()\n    mock_data = {\n        \'name\': \'test-field-with-dashes\',\n        \'index\': 42,\n        \'attrs\': {},  # Empty attrs dict - no \'id\' key present\n        \'label\': \'Option 42\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\'\n    }\n    \n    bound_widget = BoundWidget(widget, mock_data, None)\n    return bound_widget.id_for_label', '\n\ndef probe_efcs_s1_r1_id_from_attrs_empty_string():\n    """O01 [B vs others]: Behavior when attrs[\'id\'] is empty string"""\n    from django.forms.boundfield import BoundWidget\n    from django.forms.widgets import CheckboxSelectMultiple\n    \n    widget = CheckboxSelectMultiple()\n    mock_data = {\n        \'name\': \'test_field\',\n        \'index\': 0,\n        \'attrs\': {\'id\': \'\'},\n        \'label\': \'Option 1\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\'\n    }\n    \n    bound_widget = BoundWidget(widget, mock_data, None)\n    return bound_widget.id_for_label', '\n\ndef probe_efcs_s1_r2_id_from_attrs_empty_string():\n    """O01 [B vs others]: Behavior when attrs[\'id\'] is empty string vs None vs absent"""\n    from django.forms.boundfield import BoundWidget\n    from django.forms.widgets import CheckboxSelectMultiple\n    \n    widget = CheckboxSelectMultiple()\n    \n    # Test case 1: attrs has \'id\': \'\' (empty string)\n    mock_data_empty = {\n        \'name\': \'test_field\',\n        \'index\': 0,\n        \'attrs\': {\'id\': \'\'},\n        \'label\': \'Option 1\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\'\n    }\n    \n    bound_widget_empty = BoundWidget(widget, mock_data_empty, None)\n    result_empty = bound_widget_empty.id_for_label\n    \n    # Test case 2: attrs has \'id\': None\n    mock_data_none = {\n        \'name\': \'test_field\',\n        \'index\': 0,\n        \'attrs\': {\'id\': None},\n        \'label\': \'Option 1\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\'\n    }\n    \n    bound_widget_none = BoundWidget(widget, mock_data_none, None)\n    result_none = bound_widget_none.id_for_label\n    \n    # Test case 3: attrs has no \'id\' key at all\n    mock_data_absent = {\n        \'name\': \'test_field\',\n        \'index\': 0,\n        \'attrs\': {},\n        \'label\': \'Option 1\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\'\n    }\n    \n    bound_widget_absent = BoundWidget(widget, mock_data_absent, None)\n    result_absent = bound_widget_absent.id_for_label\n    \n    return (result_empty, result_none, result_absent)', '\n\ndef probe_efcs_s2_r1_id_fallback_with_missing_attrs_key():\n    """O02 [B vs others]: Behavior when \'attrs\' key is missing entirely from data"""\n    from django.forms.boundfield import BoundWidget\n    from django.forms.widgets import CheckboxSelectMultiple\n    \n    widget = CheckboxSelectMultiple()\n    mock_data = {\n        \'name\': \'test_field\',\n        \'index\': 0,\n        \'label\': \'Option 1\',\n        \'template_name\': \'django/forms/widgets/checkbox_option.html\',\n        \'attrs\': {}  # Explicitly include attrs key but with empty dict\n    }\n    \n    bound_widget = BoundWidget(widget, mock_data, None)\n    return bound_widget.id_for_label']
for _efcs_i, _efcs_u in enumerate(_EFCS_UNITS):
    try:
        exec(compile(_efcs_u, '<unit%d>' % _efcs_i, 'exec'), globals())
    except BaseException as _efcs_e:
        _efcs_sys.stderr.write('unit %d failed: %s\n' % (_efcs_i, type(_efcs_e).__name__))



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
