import json
import sys
from io import StringIO

def probe_01_json_dumps_unicode():
    """O03: json.dumps should produce readable unicode when ensure_ascii=False"""
    # This is the baseline behavior that the fix targets
    result = json.dumps('中国', ensure_ascii=False)
    return result

def probe_02_json_dumps_ascii_default():
    """O03: json.dumps default behavior with ASCII encoding"""
    result = json.dumps('中国')
    return result

def probe_03_jsonfield_get_prep_value():
    """O03: JSONField.get_prep_value should use ensure_ascii=False for admin display"""
    # Import inside function to avoid issues with missing classes in unchanged code
    try:
        from django.db.models.fields.json import JSONField
        # Create a simple JSONField instance
        field = JSONField()
        # Call get_prep_value with unicode data
        result = field.get_prep_value({'name': '中国', 'city': '北京'})
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_04_jsonfield_formfield():
    """PRESERVE: JSONField.formfield should return forms.JSONField"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        form_field = field.formfield()
        return type(form_field).__name__
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_05_forms_jsonfield():
    """PRESERVE: forms.JSONField should exist and be importable"""
    try:
        from django.forms import JSONField
        return type(JSONField()).__name__
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_06_jsonfield_from_db_value():
    """PRESERVE: JSONField.from_db_value should parse JSON correctly"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        # Simulate database value - already parsed JSON string
        result = field.from_db_value('{"name": "中国"}', None, None)
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_07_admin_jsonfield_rendering():
    """O03: Admin rendering of JSONField should display unicode characters directly, not as \u escapes"""
    # This simulates what happens in Django admin form rendering
    try:
        from django.forms import JSONField as FormJSONField
        # Create a form field and see what it produces for unicode
        form_field = FormJSONField()
        # Get the widget's render output for unicode data
        widget = form_field.widget
        # We'll simulate the value_to_datadict path by checking widget attrs
        # The key observation is whether the widget's render method would show \u escapes or direct unicode
        # Since we can't actually render without Django context, we check the field's behavior
        # The fix would make sure ensure_ascii=False is passed to json.dumps in the right places
        # So we test what the field's prepare_value does
        if hasattr(form_field, 'prepare_value'):
            prepared = form_field.prepare_value({'name': '中国'})
            return str(prepared)
        else:
            return "NO_PREPARE_VALUE"
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_08_jsonfield_encoder_parameter():
    """PRESERVE: JSONField should accept encoder parameter"""
    try:
        from django.db.models.fields.json import JSONField
        import json
        # Test that encoder parameter works
        field = JSONField(encoder=json.JSONEncoder)
        return type(field.encoder).__name__
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_09_jsonfield_nested_unicode():
    """O03: JSONField should handle nested unicode structures"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        data = {
            'users': [
                {'name': '张三', 'email': 'zhang@example.com'},
                {'name': '李四', 'email': 'li@example.com'}
            ],
            'metadata': {'locale': 'zh-CN', 'region': '亚洲'}
        }
        result = field.get_prep_value(data)
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_10_jsonfield_empty_dict():
    """PRESERVE: JSONField should handle empty dict correctly"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        result = field.get_prep_value({})
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_11_jsonfield_none_value():
    """PRESERVE: JSONField should handle None value correctly"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        result = field.get_prep_value(None)
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_12_jsonfield_special_chars():
    """O03: JSONField should handle various unicode characters beyond Chinese"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        # Test with Japanese, Korean, Arabic, and emoji
        data = {
            'japanese': 'こんにちは',
            'korean': '안녕하세요',
            'arabic': 'مرحبا',
            'emoji': '🚀🌍'
        }
        result = field.get_prep_value(data)
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_13_jsonfield_validation():
    """PRESERVE: JSONField validation should work with unicode"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        # This should not raise ValidationError
        field.validate({'name': '中国'}, None)
        return "VALID"
    except (ImportError, AttributeError, Exception) as e:
        return f"ERROR: {type(e).__name__}"

def probe_14_jsonfield_deconstruct():
    """PRESERVE: JSONField.deconstruct should work"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        name, path, args, kwargs = field.deconstruct()
        return {'name': name, 'path': path, 'args_len': len(args), 'kwargs_keys': list(kwargs.keys())}
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_15_jsonfield_check_method():
    """PRESERVE: JSONField.check should be callable"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        result = field.check()
        return len(result)
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_16_jsonfield_get_internal_type():
    """PRESERVE: JSONField.get_internal_type should return 'JSONField'"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        result = field.get_internal_type()
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_17_jsonfield_value_to_string():
    """PRESERVE: JSONField.value_to_string should work"""
    try:
        from django.db.models.fields.json import JSONField
        field = JSONField()
        # Mock object with value_from_object method
        class MockObj:
            def value_from_object(self, obj):
                return '{"name": "中国"}'
        mock_obj = MockObj()
        result = field.value_to_string(mock_obj)
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_18_jsonfield_compiled_json_path():
    """PRESERVE: compile_json_path should work with unicode keys"""
    try:
        from django.db.models.fields.json import compile_json_path
        # Test with unicode key
        result = compile_json_path(['中国'])
        return result
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_19_jsonfield_has_key_lookup():
    """PRESERVE: HasKey lookup should work"""
    try:
        from django.db.models.fields.json import HasKey
        # Just check if class exists and can be instantiated
        return type(HasKey).__name__
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"

def probe_20_jsonfield_key_transform():
    """PRESERVE: KeyTransform should work"""
    try:
        from django.db.models.fields.json import KeyTransform
        # Just check if class exists
        return type(KeyTransform).__name__
    except (ImportError, AttributeError):
        return "IMPORT_ERROR"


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
