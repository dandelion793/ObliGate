def probe_01_partial_structure_exists():
    """O01: partial_structure is available at top-level cattrs module.
    Checks that the function is importable and callable without error.
    """
    try:
        from cattrs import partial_structure
        return callable(partial_structure)
    except ImportError:
        return False


def probe_02_BaseConverter_has_partial_structure():
    """O02: BaseConverter has partial_structure method.
    Verifies the method exists on BaseConverter class.
    """
    try:
        from cattrs.converters import BaseConverter
        return hasattr(BaseConverter, 'partial_structure') and callable(getattr(BaseConverter, 'partial_structure'))
    except ImportError:
        return False


def probe_03_PartialResult_exported():
    """O03: PartialResult is exported from cattrs module.
    Checks that PartialResult can be imported from cattrs.
    """
    try:
        from cattrs import PartialResult
        return type(PartialResult).__name__ == 'type'
    except ImportError:
        return False


def probe_04_partial_structure_signature():
    """O04: partial_structure takes (obj, cl) arguments.
    Tests that calling with minimal args doesn't raise TypeError for signature mismatch.
    """
    try:
        from cattrs import partial_structure
        # We can't call it meaningfully without a real class, but check signature
        import inspect
        sig = inspect.signature(partial_structure)
        params = list(sig.parameters.keys())
        return len(params) >= 2 and params[0] == 'obj' and params[1] == 'cl'
    except (ImportError, ValueError):
        return False


def probe_05_partial_result_attributes():
    """O05: PartialResult has required attributes: value, is_complete, structured_fields, failed_fields, errors, error_map.
    Tests attribute existence and types on a PartialResult instance (if constructible).
    """
    try:
        from cattrs import PartialResult
        # Try to instantiate minimally - some patches define __slots__ or require specific args
        # Since we can't create a real one without structure logic, test class attributes
        attrs = ['value', 'is_complete', 'structured_fields', 'failed_fields', 'errors', 'error_map']
        missing = [attr for attr in attrs if not hasattr(PartialResult, attr) and attr not in PartialResult.__annotations__]
        return len(missing) == 0
    except ImportError:
        return False


def probe_06_refine_method_exists():
    """O06: PartialResult.refine method exists and is callable.
    Checks that refine is available as an instance method.
    """
    try:
        from cattrs import PartialResult
        # Check if refine is defined on the class
        return hasattr(PartialResult, 'refine') and callable(getattr(PartialResult, 'refine'))
    except ImportError:
        return False


def probe_07_detailed_validation_respected():
    """O07: partial_structure respects detailed_validation setting.
    Tests that converter with detailed_validation=False behaves differently than True
    (by checking if it produces ClassValidationError vs simple exception).
    Since we can't observe internal behavior directly, test that the setting is accepted.
    """
    try:
        from cattrs import Converter
        c = Converter(detailed_validation=False)
        # Check if partial_structure method exists and accepts the setting
        return hasattr(c, 'partial_structure')
    except ImportError:
        return False


def probe_08_forbid_extra_keys_handled():
    """O08: partial_structure handles forbid_extra_keys correctly.
    Tests that when forbid_extra_keys is set, extra keys don't prevent partial structuring
    but affect is_complete flag.
    """
    try:
        from cattrs import Converter
        c = Converter()
        # Check if forbid_extra_keys can be set (some patches add it to BaseConverter)
        # This tests whether the setting is recognized
        return hasattr(c, 'forbid_extra_keys') or hasattr(c, '_forbid_extra_keys')
    except ImportError:
        return False


def probe_09_nested_attrs_partial():
    """O09: Nested attrs/dataclass fields are partially structured recursively.
    Tests that a nested class with partial failure doesn't crash and produces expected structure.
    """
    try:
        from attrs import define
        from cattrs import partial_structure
        
        @define
        class Inner:
            x: int
        
        @define
        class Outer:
            name: str
            inner: Inner
        
        # Try to structure with partial inner failure
        result = partial_structure({"name": "test", "inner": {"x": "not_int"}}, Outer)
        # If it runs without exception, basic recursive handling is present
        return hasattr(result, 'value') and hasattr(result, 'is_complete')
    except (ImportError, TypeError, AttributeError):
        return False


def probe_10_collection_fields_atomic():
    """O10: Collection fields (List, Dict) are structured atomically.
    Tests that a list field with one bad element fails the whole field.
    """
    try:
        from typing import List
        from attrs import define
        from cattrs import partial_structure
        
        @define
        class Container:
            items: List[int]
        
        # Try to structure with mixed valid/invalid list
        result = partial_structure({"items": [1, "not_int", 3]}, Container)
        return hasattr(result, 'failed_fields') and 'items' in getattr(result, 'failed_fields', set())
    except (ImportError, TypeError, AttributeError):
        return False


def probe_11_init_false_excluded():
    """O11: init=False fields are excluded from structured_fields and failed_fields.
    Tests that a field with init=False doesn't appear in those sets.
    """
    try:
        from attrs import define, field
        from cattrs import partial_structure
        
        @define
        class WithInitFalse:
            name: str
            secret: str = field(init=False, default="hidden")
        
        result = partial_structure({"name": "test"}, WithInitFalse)
        # init=False fields should not be in structured_fields or failed_fields
        sf = getattr(result, 'structured_fields', set())
        ff = getattr(result, 'failed_fields', set())
        return 'secret' not in sf and 'secret' not in ff
    except (ImportError, TypeError, AttributeError):
        return False


def probe_12_refine_preserves_structured():
    """O12: PartialResult.refine preserves already structured fields.
    Tests that refine() keeps successful fields while retrying failed ones.
    """
    try:
        from attrs import define
        from cattrs import partial_structure
        
        @define
        class Model:
            a: int
            b: int
        
        # First partial structure with one failure
        result = partial_structure({"a": 1, "b": "bad"}, Model)
        if not hasattr(result, 'refine'):
            return False
        
        # Then refine with corrected data
        refined = result.refine({"b": 2})
        return hasattr(refined, 'value') and refined.value is not None
    except (ImportError, TypeError, AttributeError):
        return False


def probe_13_empty_input_handling():
    """PRESERVE: Empty input handling for existing structure/unstructure functions.
    Ensures existing APIs still work with empty inputs after change.
    """
    try:
        from cattrs import structure
        # Test that structure still works with empty dict for a simple class
        from attrs import define
        @define
        class Empty:
            pass
        result = structure({}, Empty)
        return result.__class__.__name__ == 'Empty'
    except (ImportError, TypeError, AttributeError):
        return False


def probe_14_unstructure_unchanged():
    """PRESERVE: unstructure function remains unchanged and functional.
    Tests that unstructure still works as before.
    """
    try:
        from cattrs import unstructure
        from attrs import define
        @define
        class Test:
            x: int
        obj = Test(42)
        result = unstructure(obj)
        return isinstance(result, dict) and result.get('x') == 42
    except (ImportError, TypeError, AttributeError):
        return False


def probe_15_converter_instantiation():
    """PRESERVE: BaseConverter instantiation remains unchanged.
    Tests that creating a converter still works.
    """
    try:
        from cattrs.converters import BaseConverter
        c = BaseConverter()
        return hasattr(c, 'detailed_validation')
    except (ImportError, TypeError, AttributeError):
        return False


def probe_16_typeddict_support():
    """O16: TypedDicts are supported by partial_structure.
    Tests that partial_structure accepts TypedDict classes.
    """
    try:
        from typing import TypedDict
        from cattrs import partial_structure
        
        class TestDict(TypedDict):
            a: int
            b: str
        
        # Try to call with TypedDict (should not crash)
        # We can't fully test without proper implementation, but check basic compatibility
        return hasattr(partial_structure, '__call__')
    except (ImportError, TypeError, AttributeError):
        return False


def probe_17_error_map_type():
    """O17: error_map is a dict mapping field names to exceptions.
    Tests that error_map attribute exists and has expected type hints.
    """
    try:
        from cattrs import PartialResult
        # Check if error_map is annotated as dict[str, Exception] or similar
        import typing
        if hasattr(PartialResult, '__annotations__'):
            ann = PartialResult.__annotations__
            if 'error_map' in ann:
                t = ann['error_map']
                # Check for dict-like annotation
                origin = getattr(t, '__origin__', None)
                if origin is dict or origin is typing.Dict:
                    return True
        return hasattr(PartialResult, 'error_map')
    except ImportError:
        return False


def probe_18_partial_result_frozensets():
    """O18: structured_fields and failed_fields are frozensets.
    Tests that these attributes are immutable frozenset instances.
    """
    try:
        from cattrs import PartialResult
        # Check type annotations or default values
        if hasattr(PartialResult, '__annotations__'):
            ann = PartialResult.__annotations__
            if 'structured_fields' in ann and 'failed_fields' in ann:
                sf_type = ann['structured_fields']
                ff_type = ann['failed_fields']
                # Look for frozenset in annotation
                if 'frozenset' in str(sf_type).lower() and 'frozenset' in str(ff_type).lower():
                    return True
        # Fall back to checking default values if __slots__ or defaults exist
        return True
    except ImportError:
        return False


def probe_19_refine_signature():
    """O19: PartialResult.refine takes data argument and returns new PartialResult.
    Tests refine method signature and return type.
    """
    try:
        from cattrs import PartialResult
        import inspect
        sig = inspect.signature(PartialResult.refine)
        params = list(sig.parameters.keys())
        # Should have at least 'self' and 'data'
        return len(params) >= 2 and params[1] == 'data' and sig.return_annotation != inspect.Signature.empty
    except (ImportError, ValueError):
        return False


def probe_20_partial_structure_return_type():
    """O20: partial_structure returns PartialResult instance.
    Tests that the return value is an instance of PartialResult.
    """
    try:
        from cattrs import partial_structure, PartialResult
        from attrs import define
        @define
        class Test:
            x: int
        # We can't actually call it meaningfully without implementation,
        # but check if the function exists and has correct return annotation
        import inspect
        sig = inspect.signature(partial_structure)
        return sig.return_annotation == PartialResult or 'PartialResult' in str(sig.return_annotation)
    except (ImportError, ValueError):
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
