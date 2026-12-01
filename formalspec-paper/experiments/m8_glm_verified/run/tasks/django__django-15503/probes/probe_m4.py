"""Behaviour probes for JSONField has_key/has_keys/has_any_keys numeric key handling."""

import django
from django.conf import settings
if not settings.configured:
    settings.configure(INSTALLED_APPS=[])


def probe_01_numeric_string_key_path():
    """O01: compile_json_path with numeric string key '1111' produces object key path segment, not array index."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["1111"], include_root=False)


def probe_02_numeric_string_key_full_path():
    """O01: compile_json_path with numeric string key '1111' and root produces full object key path."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["1111"], include_root=True)


def probe_03_non_numeric_string_key():
    """O05: compile_json_path with non-numeric string key 'foo' produces object key path segment."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["foo"], include_root=False)


def probe_04_integer_key_path():
    """PRESERVE: compile_json_path with integer key 1 produces array index path segment."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path([1], include_root=False)


def probe_05_mixed_keys_path():
    """O01: compile_json_path with mixed numeric string and non-numeric string keys."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["1111", "foo"], include_root=False)


def probe_06_nested_numeric_string():
    """O01: compile_json_path with nested path including numeric string key."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["outer", "1111", "inner"], include_root=False)


def probe_07_zero_string_path():
    """O01: compile_json_path with '0' as string key (edge case: zero is numeric)."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["0"], include_root=False)


def probe_08_zero_integer_path():
    """PRESERVE: compile_json_path with 0 as integer key produces array index path."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path([0], include_root=False)


def probe_09_empty_path():
    """PRESERVE: compile_json_path with empty key list and no root returns empty string."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path([], include_root=False)


def probe_10_negative_string_path():
    """O01: compile_json_path with '-1' as string key (negative numeric string edge case)."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["-1"], include_root=False)


def probe_11_leading_zeros_string():
    """O01: compile_json_path with '007' as string key (numeric with leading zeros)."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["007"], include_root=False)


def probe_12_float_string_path():
    """O01: compile_json_path with '1.5' as string key (non-integer numeric string)."""
    from django.db.models.fields.json import compile_json_path
    return compile_json_path(["1.5"], include_root=False)


def probe_13_compile_json_path_type_check():
    """O01: compile_json_path internal type-checking mechanism (int() conversion vs isinstance)."""
    import inspect
    from django.db.models.fields.json import compile_json_path
    source = inspect.getsource(compile_json_path)
    return {
        "uses_int_conversion": "int(key_transform)" in source,
        "uses_isinstance": "isinstance" in source,
    }


def probe_14_compile_json_path_signature():
    """O01: compile_json_path function signature to detect new parameters for key treatment."""
    import inspect
    from django.db.models.fields.json import compile_json_path
    sig = inspect.signature(compile_json_path)
    return [(name, str(param)) for name, param in sig.parameters.items()]


def probe_15_haskeys_prep_string_keys():
    """O03: HasKeys.get_prep_lookup with string keys including numeric string '1111'."""
    from django.db.models.fields.json import HasKeys
    lookup = HasKeys.__new__(HasKeys)
    lookup.rhs = ["1111", "foo"]
    return lookup.get_prep_lookup()


def probe_16_haskeys_prep_mixed_types():
    """O03: HasKeys.get_prep_lookup with mixed int and string keys (1111 int, 'foo' string)."""
    from django.db.models.fields.json import HasKeys
    lookup = HasKeys.__new__(HasKeys)
    lookup.rhs = [1111, "foo"]
    return lookup.get_prep_lookup()


def probe_17_haskey_prepare_rhs():
    """PRESERVE: HasKey.prepare_rhs remains False (RHS not preprocessed by lookup framework)."""
    from django.db.models.fields.json import HasKey
    return HasKey.prepare_rhs


def probe_18_lookup_operators():
    """PRESERVE: HasKeys and HasAnyKeys logical operators and postgres operators remain unchanged."""
    from django.db.models.fields.json import HasKeys, HasAnyKeys
    return {
        "has_keys_logical": HasKeys.logical_operator,
        "has_keys_postgres": HasKeys.postgres_operator,
        "has_any_keys_logical": HasAnyKeys.logical_operator,
        "has_any_keys_postgres": HasAnyKeys.postgres_operator,
    }


def probe_19_keytransform_init_patterns():
    """O06/O07: KeyTransform.__init__ key_name handling — whether it converts to str or preserves type."""
    import inspect
    from django.db.models.fields.json import KeyTransform
    source = inspect.getsource(KeyTransform.__init__)
    return {
        "has_str_key_name": "str(key_name)" in source,
        "has_self_key_name_assignment": "self.key_name" in source,
    }


def probe_20_haskeylookup_assql_rhs_patterns():
    """O01: HasKeyLookup.as_sql RHS key processing — how keys are passed to compile_json_path."""
    import inspect
    from django.db.models.fields.json import HasKeyLookup
    source = inspect.getsource(HasKeyLookup.as_sql)
    return {
        "rhs_key_transforms_list_key": "rhs_key_transforms = [key]" in source,
        "rhs_key_transforms_list_str": "rhs_key_transforms = [str(" in source,
        "compile_json_path_rhs": "compile_json_path(rhs_key_transforms" in source,
        "include_root_false": "include_root=False" in source,
    }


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
