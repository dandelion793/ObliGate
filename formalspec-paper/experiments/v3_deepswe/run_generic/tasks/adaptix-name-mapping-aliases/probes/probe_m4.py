def probe_01_aliases_attr_exists():
    """PRESERVE: DictNameMappingProvider should not have _aliases attribute in unchanged code"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import DictNameMappingProvider
    provider = DictNameMappingProvider({})
    return {"aliases_attr_exists": hasattr(provider, '_aliases')}


def probe_02_const_provider_no_aliases():
    """PRESERVE: ConstNameMappingProvider should not have _aliases attribute in unchanged code"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import ConstNameMappingProvider
    provider = ConstNameMappingProvider("test")
    return {"aliases_attr_exists": hasattr(provider, '_aliases')}


def probe_03_func_provider_no_aliases():
    """PRESERVE: FuncNameMappingProvider should not have _aliases attribute in unchanged code"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import FuncNameMappingProvider
    provider = FuncNameMappingProvider(lambda s, f: "test")
    return {"aliases_attr_exists": hasattr(provider, '_aliases')}


def probe_04_skip_private_no_aliases():
    """PRESERVE: SkipPrivateFieldsNameMappingProvider should not have _aliases attribute in unchanged code"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import SkipPrivateFieldsNameMappingProvider
    provider = SkipPrivateFieldsNameMappingProvider()
    return {"aliases_attr_exists": hasattr(provider, '_aliases')}


def probe_05_dict_provider_init_accepts_only_map():
    """O01: DictNameMappingProvider.__init__ should accept only name_map parameter (no aliases/alias_style)"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import DictNameMappingProvider
    # Try to call with extra args - should fail with TypeError if signature unchanged
    try:
        provider = DictNameMappingProvider({}, aliases={})
        return {"accepts_aliases": True}
    except TypeError as e:
        if "unexpected keyword argument" in str(e) and "aliases" in str(e):
            return {"accepts_aliases": False}
        else:
            return {"accepts_aliases": "other_error", "error": str(e)}
    except Exception as e:
        return {"accepts_aliases": "other_exception", "error": type(e).__name__}


def probe_06_dict_provider_validation_still_works():
    """PRESERVE: DictNameMappingProvider._validate should still reject invalid field IDs"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import DictNameMappingProvider
    try:
        provider = DictNameMappingProvider({"123invalid": "test"})
        return {"validation_works": False}
    except ValueError as e:
        if "valid field_id" in str(e):
            return {"validation_works": True}
        else:
            return {"validation_works": "wrong_message", "error": str(e)}
    except Exception as e:
        return {"validation_works": "other_exception", "error": type(e).__name__}


def probe_07_name_mapping_request_structure():
    """PRESERVE: NameMappingRequest structure should remain unchanged"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import NameMappingRequest
    from src.adaptix._internal.model_tools.definitions import BaseShape, BaseField, InputShape
    # Just check basic structure exists and has expected fields
    request = NameMappingRequest(shape=InputShape(), field=BaseField(id="test"), generated_key="test")
    return {
        "has_shape": hasattr(request, 'shape'),
        "has_field": hasattr(request, 'field'),
        "has_generated_key": hasattr(request, 'generated_key'),
        "field_id_type": type(request.field.id).__name__ if hasattr(request.field, 'id') else None,
    }


def probe_08_resolve_map_result_signature():
    """PRESERVE: resolve_map_result function signature should remain unchanged"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import resolve_map_result
    # Check it accepts exactly two args
    import inspect
    sig = inspect.signature(resolve_map_result)
    params = list(sig.parameters.keys())
    return {
        "param_count": len(params),
        "params": params,
        "returns": str(sig.return_annotation) if sig.return_annotation != inspect.Parameter.empty else "unknown"
    }


def probe_09_extra_fields_load_error_exists():
    """PRESERVE: ExtraFieldsLoadError class should be importable and exist"""
    from src.adaptix._internal.morphing.load_error import ExtraFieldsLoadError
    return {
        "class_exists": True,
        "is_dataclass": hasattr(ExtraFieldsLoadError, '__dataclass_params__') or hasattr(ExtraFieldsLoadError, '__dataclass_fields__')
    }


def probe_10_name_style_enum_exists():
    """PRESERVE: NameStyle enum should be importable and have expected members"""
    from src.adaptix._internal.name_style import NameStyle
    members = list(NameStyle.__members__.keys())
    return {
        "enum_exists": True,
        "member_count": len(members),
        "has_lower_snake": "LOWER_SNAKE" in members,
        "sample_member": members[0] if members else None
    }


def probe_11_name_mapping_location():
    """PRESERVE: name_mapping symbol should be importable from facade/provider.py"""
    try:
        from src.adaptix._internal.morphing.facade.provider import name_mapping
        return {"importable": True, "type": type(name_mapping).__name__}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_12_dict_provider_instantiation_simple():
    """PRESERVE: DictNameMappingProvider should instantiate with simple dict"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import DictNameMappingProvider
    try:
        provider = DictNameMappingProvider({"field1": "key1"})
        return {"instantiates": True, "map_size": len(provider._name_map)}
    except Exception as e:
        return {"instantiates": False, "error": type(e).__name__}


def probe_13_provider_abstract_base():
    """PRESERVE: NameMappingProvider should remain abstract base class"""
    from src.adaptix._internal.morphing.name_layout.name_mapping import NameMappingProvider
    try:
        # Should not be instantiable
        instance = NameMappingProvider()
        return {"abstract": False}
    except TypeError as e:
        if "abstract" in str(e).lower():
            return {"abstract": True}
        else:
            return {"abstract": "wrong_message", "error": str(e)}
    except Exception as e:
        return {"abstract": "other_error", "error": type(e).__name__}


def probe_14_ellipsis_type_import():
    """PRESERVE: EllipsisType should be importable from common module"""
    try:
        from src.adaptix._internal.common import EllipsisType
        return {"importable": True, "type_name": type(EllipsisType).__name__}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_15_is_valid_field_id_import():
    """PRESERVE: is_valid_field_id should be importable from model_tools.definitions"""
    try:
        from src.adaptix._internal.model_tools.definitions import is_valid_field_id
        # Test with valid and invalid
        valid = is_valid_field_id("test_field")
        invalid = is_valid_field_id("123invalid")
        return {"importable": True, "valid_test": valid, "invalid_test": invalid}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_16_cannot_provide_import():
    """PRESERVE: CannotProvide should be importable from provider.essential"""
    try:
        from src.adaptix._internal.provider.essential import CannotProvide
        return {"importable": True, "type_name": type(CannotProvide).__name__}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_17_located_request_import():
    """PRESERVE: LocatedRequest should be importable from provider.located_request"""
    try:
        from src.adaptix._internal.provider.located_request import LocatedRequest
        return {"importable": True, "type_name": type(LocatedRequest).__name__}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_18_base_field_import():
    """PRESERVE: BaseField should be importable from model_tools.definitions"""
    try:
        from src.adaptix._internal.model_tools.definitions import BaseField
        field = BaseField(id="test")
        return {"importable": True, "field_id": field.id}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_19_base_shape_import():
    """PRESERVE: BaseShape should be importable from model_tools.definitions"""
    try:
        from src.adaptix._internal.model_tools.definitions import BaseShape
        shape = BaseShape()
        return {"importable": True, "has_get_field": hasattr(shape, 'get_field')}
    except ImportError as e:
        return {"importable": False, "error": str(e)}
    except Exception as e:
        return {"importable": "other_error", "error": type(e).__name__}


def probe_20_key_path_type():
    """PRESERVE: KeyPath should be defined as VarTuple[CrownPathElem] in crown_definitions"""
    try:
        from src.adaptix._internal.morphing.model.crown_definitions import CrownPath, CrownPathElem
        from src.adaptix._internal.utils import VarTuple
        # Check if CrownPath is a VarTuple
        return {
            "crown_path_defined": True,
            "is_vartuple": hasattr(CrownPath, '__origin__') and CrownPath.__origin__ is VarTuple,
            "elem_type": str(CrownPathElem) if 'CrownPathElem' in str(CrownPathElem) else "unknown"
        }
    except ImportError as e:
        return {"crown_path_defined": False, "error": str(e)}
    except Exception as e:
        return {"crown_path_defined": "other_error", "error": type(e).__name__}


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
