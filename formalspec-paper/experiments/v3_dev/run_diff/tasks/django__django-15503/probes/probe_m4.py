import json
from django.db import models
from django.db.models import Q
from django.test import TestCase


def probe_01_has_key_numeric_string_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with numeric string key on SQLite backend generates correct SQL path"""
    # Simulate what would happen in SQLite backend's as_sqlite method for HasKey
    # We'll reconstruct the path compilation logic that affects SQL generation
    from django.db.models.fields.json import compile_json_path, HasKeyLookup
    
    # Test case: key '1111' should become '.$1111' not '[1111]' for object key lookup
    # This is the core issue: numeric strings must be quoted as object keys, not treated as array indices
    key_transforms = ['1111']
    path = compile_json_path(key_transforms, include_root=False)
    # In unchanged code, this would be '[1111]' but should be '.$1111' for object key
    # We'll observe what the HasKeyLookup.as_sql would produce for a simple case
    # Since we can't instantiate without DB connection, we test the path compilation behavior
    # that feeds into the SQL generation
    return path


def probe_02_has_key_string_key_sqlite():
    """PRESERVE: has_key lookup with non-numeric string key on SQLite backend preserves existing behavior"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['foo']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_03_has_keys_multiple_numeric_sqlite():
    """O02 [A vs B vs C vs D]: has_keys lookup with multiple numeric string keys on SQLite"""
    from django.db.models.fields.json import compile_json_path
    # Test how multiple numeric keys are handled in path compilation
    # For has_keys(['111', '222']), each should be treated as object key
    paths = []
    for key in ['111', '222']:
        path = compile_json_path([key], include_root=False)
        paths.append(path)
    return paths


def probe_04_has_any_keys_mixed_sqlite():
    """O03 [A vs B vs C vs D]: has_any_keys lookup with mixed numeric and string keys"""
    from django.db.models.fields.json import compile_json_path
    # Test mixed case: ['111', 'foo'] - both should be object keys
    paths = []
    for key in ['111', 'foo']:
        path = compile_json_path([key], include_root=False)
        paths.append(path)
    return paths


def probe_05_has_key_nested_numeric_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with nested numeric key (e.g., 'data__111')"""
    from django.db.models.fields.json import compile_json_path
    # For nested access like data__111, the final key '111' should be quoted
    key_transforms = ['data', '111']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_06_has_key_empty_string_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with empty string key"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_07_has_key_none_key_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with None key (should be converted to string)"""
    from django.db.models.fields.json import compile_json_path
    # None should become 'null' or similar, but let's see what str(None) produces
    key_transforms = [None]
    try:
        # This will fail in unchanged code but patches may handle it differently
        path = compile_json_path(key_transforms, include_root=False)
        return path
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_08_has_key_zero_key_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with '0' key (edge case between array index and object key)"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['0']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_09_has_key_negative_numeric_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with negative numeric string like '-1'"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['-1']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_10_has_key_float_string_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with float string like '1.5'"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['1.5']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_11_has_key_unicode_sqlite():
    """PRESERVE: has_key lookup with unicode string key preserves existing behavior"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['café']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_12_has_key_special_chars_sqlite():
    """PRESERVE: has_key lookup with special characters in key preserves existing behavior"""
    from django.db.models.fields.json import compile_json_path
    key_transforms = ['key.with.dots']
    path = compile_json_path(key_transforms, include_root=False)
    return path


def probe_13_has_key_list_rhs_sqlite():
    """O02 [A vs B vs C vs D]: has_keys lookup with list RHS containing numeric strings"""
    from django.db.models.fields.json import HasKeys
    # We can't instantiate without compiler, but we can check how the class handles list RHS
    # The key behavior is in get_prep_lookup which converts items to strings
    try:
        # This tests the preparation logic that would be called
        lookup = HasKeys(None, ['111', '222'])
        prep = lookup.get_prep_lookup()
        return prep
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_14_has_key_dict_rhs_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with dict RHS (should be stringified)"""
    from django.db.models.fields.json import HasKey
    try:
        # Dict should be converted to string representation
        lookup = HasKey(None, {'key': 'value'})
        # Check if get_prep_lookup exists and works
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_15_has_key_boolean_rhs_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with boolean RHS (True/False)"""
    from django.db.models.fields.json import HasKey
    try:
        lookup = HasKey(None, True)
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_16_has_key_int_rhs_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with integer RHS (111, not '111')"""
    from django.db.models.fields.json import HasKey
    try:
        lookup = HasKey(None, 111)
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_17_has_key_none_rhs_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with None RHS"""
    from django.db.models.fields.json import HasKey
    try:
        lookup = HasKey(None, None)
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_18_has_key_empty_list_rhs_sqlite():
    """O02 [A vs B vs C vs D]: has_keys lookup with empty list RHS"""
    from django.db.models.fields.json import HasKeys
    try:
        lookup = HasKeys(None, [])
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_19_has_key_single_item_list_rhs_sqlite():
    """O01 [A vs B vs C vs D]: has_key lookup with single-item list RHS ['111']"""
    from django.db.models.fields.json import HasKey
    try:
        lookup = HasKey(None, ['111'])
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


def probe_20_has_key_mixed_types_rhs_sqlite():
    """O03 [A vs B vs C vs D]: has_any_keys lookup with mixed types RHS [111, '222', None]"""
    from django.db.models.fields.json import HasAnyKeys
    try:
        lookup = HasAnyKeys(None, [111, '222', None])
        if hasattr(lookup, 'get_prep_lookup'):
            prep = lookup.get_prep_lookup()
            return prep
        return "NO_GET_PREP_LOOKUP"
    except Exception as e:
        return f"ERROR: {type(e).__name__}"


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
