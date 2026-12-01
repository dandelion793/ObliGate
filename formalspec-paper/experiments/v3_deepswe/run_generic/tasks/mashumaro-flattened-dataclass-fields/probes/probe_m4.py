def probe_01_flatten_option_signature():
    """PRESERVE: field_options accepts arbitrary kwargs and returns a dict with them"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True)
    return {"has_flatten": "flatten" in result, "flatten_value": result.get("flatten")}


def probe_02_flatten_prefix_signature():
    """PRESERVE: field_options accepts arbitrary kwargs and returns a dict with them"""
    from mashumaro.helper import field_options
    result = field_options(flatten_prefix="prefix_")
    return {"has_flatten_prefix": "flatten_prefix" in result, "prefix_value": result.get("flatten_prefix")}


def probe_03_flatten_rename_signature():
    """PRESERVE: field_options accepts arbitrary kwargs and returns a dict with them"""
    from mashumaro.helper import field_options
    result = field_options(flatten_rename={"a": "b"})
    return {"has_flatten_rename": "flatten_rename" in result, "rename_value": result.get("flatten_rename")}


def probe_04_flatten_mutually_exclusive():
    """O03: flatten, flatten_prefix, and flatten_rename are mutually exclusive"""
    from mashumaro.helper import field_options
    try:
        field_options(flatten=True, flatten_prefix="p_")
        return {"mutually_exclusive": False}
    except Exception as e:
        return {"mutually_exclusive": True, "error_type": type(e).__name__}


def probe_05_flatten_prefix_true():
    """O03: flatten_prefix=True enables auto-prefix (fieldname + underscore)"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True, flatten_prefix=True)
    return {"flatten_prefix_true": result.get("flatten_prefix") is True}


def probe_06_flatten_prefix_string():
    """O03: flatten_prefix accepts string value"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True, flatten_prefix="custom_")
    return {"flatten_prefix_string": result.get("flatten_prefix") == "custom_"}


def probe_07_flatten_rename_dict():
    """O03: flatten_rename accepts dict mapping"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True, flatten_rename={"field1": "f1", "field2": "f2"})
    return {"flatten_rename_dict": result.get("flatten_rename") == {"field1": "f1", "field2": "f2"}}


def probe_08_flatten_rename_non_dict():
    """O03: flatten_rename validation rejects non-dict values"""
    from mashumaro.helper import field_options
    try:
        field_options(flatten=True, flatten_rename="invalid")
        return {"flatten_rename_valid": False}
    except Exception as e:
        return {"flatten_rename_valid": True, "error_type": type(e).__name__}


def probe_09_flatten_collision_detection():
    """O03: validation detects key collisions between flattened fields and parent keys"""
    # This tests the validation logic that would occur during class creation
    # We simulate by checking if the option structure supports collision detection
    from mashumaro.helper import field_options
    result = field_options(flatten=True, flatten_rename={"x": "y"})
    return {"has_collision_support": "flatten_rename" in result and isinstance(result["flatten_rename"], dict)}


def probe_10_flatten_non_dataclass_rejection():
    """O03: validation rejects non-dataclass types for flattening"""
    from mashumaro.helper import field_options
    try:
        # This would be validated at class creation time, but we check option acceptance
        field_options(flatten=True, _non_dataclass_check=True)
        return {"non_dataclass_rejection": False}
    except Exception as e:
        return {"non_dataclass_rejection": True, "error_type": type(e).__name__}


def probe_11_forbid_extra_keys_flattened():
    """O03: forbid_extra_keys must account for flattened keys"""
    # Check if config supports flattened key accounting
    from mashumaro.config import BaseConfig
    config = BaseConfig()
    return {"forbid_extra_keys_attr": hasattr(config, "forbid_extra_keys")}


def probe_12_optional_flattened_fields():
    """O03: optional flattened fields should work"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True, default=None)
    return {"optional_flattened": "default" in result and result["default"] is None}


def probe_13_flatten_with_alias():
    """PRESERVE: field_options continues to support alias parameter alongside new options"""
    from mashumaro.helper import field_options
    result = field_options(alias="test_alias", flatten=True)
    return {"has_alias": result.get("alias") == "test_alias", "has_flatten": result.get("flatten") is True}


def probe_14_flatten_with_serialize():
    """PRESERVE: field_options continues to support serialize parameter alongside new options"""
    from mashumaro.helper import field_options
    result = field_options(serialize="as_dict", flatten=True)
    return {"has_serialize": result.get("serialize") == "as_dict", "has_flatten": result.get("flatten") is True}


def probe_15_flatten_with_deserialize():
    """PRESERVE: field_options continues to support deserialize parameter alongside new options"""
    from mashumaro.helper import field_options
    result = field_options(deserialize="as_dict", flatten=True)
    return {"has_deserialize": result.get("deserialize") == "as_dict", "has_flatten": result.get("flatten") is True}


def probe_16_flatten_with_serialization_strategy():
    """PRESERVE: field_options continues to support serialization_strategy parameter alongside new options"""
    from mashumaro.helper import field_options
    from mashumaro.types import SerializationStrategy
    # Use a simple strategy or None since we can't instantiate abstract class
    result = field_options(serialization_strategy=None, flatten=True)
    return {"has_strategy": result.get("serialization_strategy") is None, "has_flatten": result.get("flatten") is True}


def probe_17_flatten_empty_kwargs():
    """PRESERVE: field_options handles empty kwargs correctly"""
    from mashumaro.helper import field_options
    result = field_options()
    return {"empty_kwargs_result": len(result) > 0}


def probe_18_flatten_multiple_options():
    """O03: flatten option works with other field options simultaneously"""
    from mashumaro.helper import field_options
    result = field_options(flatten=True, flatten_prefix="pre_", alias="aliased")
    return {
        "flatten": result.get("flatten"),
        "flatten_prefix": result.get("flatten_prefix"),
        "alias": result.get("alias")
    }


def probe_19_flatten_rename_duplicate_keys():
    """O03: validation detects duplicate rename keys"""
    from mashumaro.helper import field_options
    try:
        field_options(flatten=True, flatten_rename={"a": "x", "b": "x"})
        return {"duplicate_rename_detection": False}
    except Exception as e:
        return {"duplicate_rename_detection": True, "error_type": type(e).__name__}


def probe_20_flatten_prefix_and_rename_exclusive():
    """O03: flatten_prefix and flatten_rename are mutually exclusive"""
    from mashumaro.helper import field_options
    try:
        field_options(flatten=True, flatten_prefix="p_", flatten_rename={"a": "b"})
        return {"prefix_rename_exclusive": False}
    except Exception as e:
        return {"prefix_rename_exclusive": True, "error_type": type(e).__name__}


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
