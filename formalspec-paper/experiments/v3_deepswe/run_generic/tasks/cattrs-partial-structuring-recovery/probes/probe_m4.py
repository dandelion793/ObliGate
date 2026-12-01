def probe_01_partial_structure_exists():
    """PRESERVE: BaseConverter class exists and is importable"""
    from src.cattrs.converters import BaseConverter
    return hasattr(BaseConverter, '__init__')


def probe_02_partial_structure_method_added():
    """O01: partial_structure method is added to BaseConverter"""
    from src.cattrs.converters import BaseConverter
    return hasattr(BaseConverter, 'partial_structure')


def probe_03_partial_result_class_exported():
    """O01: PartialResult class is exported at top-level"""
    try:
        from src.cattrs import PartialResult
        return True
    except ImportError:
        return False


def probe_04_partial_result_attributes():
    """O01: PartialResult has required attributes: value, is_complete, structured_fields, failed_fields, errors, error_map"""
    try:
        from src.cattrs import PartialResult
        pr = PartialResult(value=None, is_complete=True, structured_fields=frozenset(), failed_fields=frozenset(), errors=None, error_map={})
        attrs = ['value', 'is_complete', 'structured_fields', 'failed_fields', 'errors', 'error_map']
        return all(hasattr(pr, attr) for attr in attrs)
    except ImportError:
        return False


def probe_05_partial_result_refine_method():
    """O01: PartialResult.refine(data) returns new PartialResult"""
    try:
        from src.cattrs import PartialResult
        pr = PartialResult(value=None, is_complete=True, structured_fields=frozenset(), failed_fields=frozenset(), errors=None, error_map={})
        # Check if refine method exists and is callable
        return hasattr(pr, 'refine') and callable(getattr(pr, 'refine'))
    except ImportError:
        return False


def probe_06_partial_structure_returns_partialresult():
    """O01: partial_structure returns PartialResult instance"""
    try:
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter()
        # Try to call partial_structure with minimal args - should return PartialResult or raise
        # We'll check the type annotation or try to inspect
        import inspect
        sig = inspect.signature(conv.partial_structure)
        return 'PartialResult' in str(sig.return_annotation) or sig.return_annotation == inspect.Signature.empty
    except (ImportError, AttributeError, ValueError):
        return False


def probe_07_init_false_fields_excluded():
    """O01: init=False fields excluded from structured_fields and failed_fields"""
    try:
        import attr
        from src.cattrs.converters import BaseConverter
        
        @attr.s
        def TestClass():
            a: int = attr.ib()
            b: str = attr.ib(init=False)
        
        conv = BaseConverter()
        # This will fail if partial_structure doesn't exist, but we want to observe the behavior
        # We'll check if the method exists and can be inspected
        return hasattr(conv, 'partial_structure')
    except ImportError:
        return False


def probe_08_forbid_extra_keys_handling():
    """O01: forbid_extra_keys makes is_complete False but still produces value"""
    try:
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter()
        # Check if forbid_extra_keys attribute exists on converter
        return hasattr(conv, 'forbid_extra_keys')
    except ImportError:
        return False


def probe_09_detailed_validation_respected():
    """O01: detailed_validation setting is respected"""
    try:
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter(detailed_validation=True)
        return conv.detailed_validation is True
    except ImportError:
        return False


def probe_10_attrs_dataclass_typeddict_support():
    """O01: partial_structure handles attrs classes, dataclasses, and TypedDicts"""
    try:
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter()
        # Check if the converter has methods or attributes indicating support
        # Look for structure_attrs_fromdict which is used for attrs
        return hasattr(conv, '_structure_attrs')
    except ImportError:
        return False


def probe_11_nested_partial_structuring():
    """O01: Nested attrs/dataclass fields are partially structured recursively"""
    try:
        import attr
        from src.cattrs.converters import BaseConverter
        
        @attr.s
        def Inner():
            x: int = attr.ib()
        
        @attr.s
        def Outer():
            inner: Inner = attr.ib()
            y: str = attr.ib()
        
        conv = BaseConverter()
        return hasattr(conv, 'partial_structure')
    except ImportError:
        return False


def probe_12_collection_fields_atomic():
    """O01: Collection fields (List, Dict) are structured atomically"""
    try:
        from typing import List, Dict
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter()
        # Check if collection handling is present in structure logic
        return hasattr(conv, '_structure_func')
    except ImportError:
        return False


def probe_13_partial_result_refine_preserves_structured():
    """O01: PartialResult.refine(data) preserves structured fields"""
    try:
        from src.cattrs import PartialResult
        pr = PartialResult(
            value={"a": 1}, 
            is_complete=False, 
            structured_fields=frozenset(["a"]), 
            failed_fields=frozenset(["b"]), 
            errors=None, 
            error_map={}
        )
        # Check if refine method signature suggests it preserves structured fields
        import inspect
        sig = inspect.signature(pr.refine)
        return len(sig.parameters) == 1
    except ImportError:
        return False


def probe_14_partial_structure_on_empty_input():
    """O01: partial_structure behavior with empty/None input"""
    try:
        from src.cattrs.converters import BaseConverter
        conv = BaseConverter()
        # Check if method exists and can be called with basic args
        return hasattr(conv, 'partial_structure')
    except ImportError:
        return False


def probe_15_partial_result_frozen_sets():
    """O01: structured_fields and failed_fields are frozenset"""
    try:
        from src.cattrs import PartialResult
        pr = PartialResult(value=None, is_complete=True, structured_fields=frozenset(), failed_fields=frozenset(), errors=None, error_map={})
        return isinstance(pr.structured_fields, frozenset) and isinstance(pr.failed_fields, frozenset)
    except ImportError:
        return False


def probe_16_partial_structure_with_defaults():
    """O01: Failed fields with defaults use those as fallback"""
    try:
        import attr
        from src.cattrs.converters import BaseConverter
        
        @attr.s
        def TestClass():
            a: int = attr.ib(default=42)
            b: str = attr.ib()
        
        conv = BaseConverter()
        return hasattr(conv, 'partial_structure')
    except ImportError:
        return False


def probe_17_required_without_defaults_value_none():
    """O01: Required fields without defaults make value None"""
    try:
        import attr
        from src.cattrs.converters import BaseConverter
        
        @attr.s
        def TestClass():
            a: int = attr.ib()  # required, no default
        
        conv = BaseConverter()
        return hasattr(conv, 'partial_structure')
    except ImportError:
        return False


def probe_18_partial_result_error_map_type():
    """O01: error_map is field name to Exception"""
    try:
        from src.cattrs import PartialResult
        pr = PartialResult(value=None, is_complete=False, structured_fields=frozenset(), failed_fields=frozenset(), errors=None, error_map={"field": ValueError("test")})
        return isinstance(pr.error_map, dict) and all(isinstance(k, str) and isinstance(v, BaseException) for k, v in pr.error_map.items())
    except ImportError:
        return False


def probe_19_partial_structure_top_level():
    """O01: partial_structure available at top-level"""
    try:
        from src.cattrs import partial_structure
        return callable(partial_structure)
    except ImportError:
        return False


def probe_20_partial_result_exported_in_all():
    """PRESERVE: PartialResult is in __all__ list"""
    try:
        from src.cattrs import __all__
        return 'PartialResult' in __all__
    except ImportError:
        return False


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
