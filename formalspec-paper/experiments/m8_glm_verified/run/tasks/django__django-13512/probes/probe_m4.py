import json
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'probe_settings')

from django.conf import settings
if not settings.configured:
    settings.configure(
        DATABASES={'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': ':memory:'}},
        INSTALLED_APPS=[],
        DEFAULT_AUTO_FIELD='django.db.models.AutoField',
    )


def probe_01_prepare_value_chinese():
    """O01: prepare_value should display Chinese characters as-is, not as \\uXXXX escapes"""
    from django.forms import JSONField
    field = JSONField()
    result = field.prepare_value({'name': '中国'})
    return result


def probe_02_prepare_value_emoji():
    """O01: prepare_value should display emoji as-is, not as \\uXXXX escapes"""
    from django.forms import JSONField
    field = JSONField()
    result = field.prepare_value({'emoji': '🎉🚀'})
    return result


def probe_03_prepare_value_nested_unicode():
    """O01: prepare_value with deeply nested unicode should preserve characters"""
    from django.forms import JSONField
    field = JSONField()
    result = field.prepare_value({'a': {'b': {'c': '日本語'}}})
    return result


def probe_04_prepare_value_unicode_string():
    """O01: prepare_value with a simple unicode string value (not dict)"""
    from django.forms import JSONField
    field = JSONField()
    result = field.prepare_value('中国')
    return result


def probe_05_get_prep_value_chinese():
    """O02: get_prep_value should preserve Chinese characters as-is in DB prep"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value({'name': '中国'})
    return result


def probe_06_get_prep_value_nested_unicode():
    """O02: get_prep_value with nested structure containing unicode"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value({'a': {'b': '日本語'}})
    return result


def probe_07_get_prep_value_list_unicode():
    """O02: get_prep_value should preserve unicode in list values"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value(['中国', '日本', '한국'])
    return result


def probe_08_get_prep_value_none():
    """PRESERVE: get_prep_value should return None for None input"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    result = field.get_prep_value(None)
    return result


def probe_09_validate_unicode_passes():
    """O03: validate should accept values containing non-ASCII unicode characters"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    field.validate({'name': '中国'}, None)
    return 'passed'


def probe_10_validate_non_serializable():
    """PRESERVE: validate should still reject non-serializable values with ValidationError"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    field.validate(object(), None)
    return 'no_error'


def probe_11_validate_valid_dict():
    """PRESERVE: validate should accept valid JSON-serializable dict"""
    from django.db.models.fields.json import JSONField
    field = JSONField()
    field.validate({'key': 'value', 'num': 42, 'bool': True}, None)
    return 'passed'


def probe_12_has_changed_unicode_same():
    """O04: has_changed should return False when unicode dict values are identical"""
    from django.forms import JSONField
    field = JSONField()
    result = field.has_changed({'name': '中国'}, {'name': '中国'})
    return result


def probe_13_has_changed_unicode_different():
    """O04: has_changed should return True when unicode dict values differ"""
    from django.forms import JSONField
    field = JSONField()
    result = field.has_changed({'name': '中国'}, {'name': '日本'})
    return result


def probe_14_has_changed_ascii_same():
    """PRESERVE: has_changed should return False for same ASCII dict values"""
    from django.forms import JSONField
    field = JSONField()
    result = field.has_changed({'key': 'value'}, {'key': 'value'})
    return result


def probe_15_prepare_value_invalid_json_input():
    """PRESERVE: prepare_value should return InvalidJSONInput as-is without serializing"""
    from django.forms import JSONField
    from django.forms.fields import InvalidJSONInput
    field = JSONField()
    bad = InvalidJSONInput('not valid json{{{')
    result = field.prepare_value(bad)
    return (type(result).__name__, str(result))


def probe_16_prepare_value_custom_encoder():
    """O06: prepare_value should respect custom encoder class passed to JSONField"""
    from django.forms import JSONField

    class SetEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, set):
                return sorted(list(obj))
            return super().default(obj)

    field = JSONField(encoder=SetEncoder)
    result = field.prepare_value({'items': {1, 2, 3}})
    return result


def probe_17_get_prep_value_custom_encoder():
    """O06: get_prep_value should respect custom encoder class passed to JSONField"""
    from django.db.models.fields.json import JSONField

    class SetEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, set):
                return sorted(list(obj))
            return super().default(obj)

    field = JSONField(encoder=SetEncoder)
    result = field.get_prep_value({'items': {1, 2, 3}})
    return result


def probe_18_validate_custom_encoder():
    """O06: validate should respect custom encoder class so set values pass validation"""
    from django.db.models.fields.json import JSONField

    class SetEncoder(json.JSONEncoder):
        def default(self, obj):
            if isinstance(obj, set):
                return sorted(list(obj))
            return super().default(obj)

    field = JSONField(encoder=SetEncoder)
    field.validate({'items': {1, 2, 3}}, None)
    return 'passed'


def probe_19_prepare_value_empty_dict():
    """PRESERVE: prepare_value should handle empty dict correctly"""
    from django.forms import JSONField
    field = JSONField()
    result = field.prepare_value({})
    return result


def probe_20_has_changed_serialized_unicode():
    """O04: has_changed comparing dict initial with its prepare_value output containing unicode"""
    from django.forms import JSONField
    field = JSONField()
    initial = {'name': '中国'}
    data = field.prepare_value(initial)
    result = field.has_changed(initial, data)
    return result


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
