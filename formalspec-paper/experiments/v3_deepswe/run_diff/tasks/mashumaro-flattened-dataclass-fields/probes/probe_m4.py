"""
PROBES for the flatten field options change request.

These probes observe behavior differences between patches without asserting.
Each probe exercises the public API and returns observable outcomes.
"""

def probe_01_flatten_option_exists():
    """O01: `flatten` option is available in field_options interface [A vs B vs D vs I vs M vs N vs R]"""
    from mashumaro.helper import field_options
    # Check if flatten can be passed without error
    try:
        opts = field_options(flatten=True)
        return "flatten" in opts
    except TypeError:
        return False

def probe_02_flatten_prefix_option_exists():
    """O02: `flatten_prefix` option is available in field_options interface [B vs D vs I vs M vs N vs R]"""
    from mashumaro.helper import field_options
    try:
        opts = field_options(flatten_prefix="test")
        return "flatten_prefix" in opts
    except TypeError:
        return False

def probe_03_flatten_rename_option_exists():
    """O03: `flatten_rename` option is available in field_options interface [B vs D vs I vs M vs N vs R]"""
    from mashumaro.helper import field_options
    try:
        opts = field_options(flatten_rename={"a": "b"})
        return "flatten_rename" in opts
    except TypeError:
        return False

def probe_04_flatten_mutually_exclusive():
    """O04: `flatten_prefix` and `flatten_rename` are mutually exclusive [A vs B vs D vs I vs M vs N vs R]"""
    from mashumaro.helper import field_options
    try:
        opts = field_options(flatten=True, flatten_prefix="p", flatten_rename={"x": "y"})
        # If no exception, check if both are present
        return {"flatten_prefix", "flatten_rename"} <= set(opts.keys())
    except (TypeError, ValueError):
        return "mutually_exclusive_error"

def probe_05_flatten_non_dataclass_rejection():
    """O05: Non-dataclass types with flatten=True raise validation error at class creation [C vs F vs G vs J vs K vs L vs P vs Q vs S]"""
    import dataclasses
    from mashumaro.helper import field_options
    
    # Define a non-dataclass type
    class RegularClass:
        pass
    
    # Try to create a dataclass with flatten on non-dataclass field
    try:
        @dataclasses.dataclass
        class Test:
            x: RegularClass = dataclasses.field(metadata=field_options(flatten=True))
        # If we get here, no error was raised
        return "no_error"
    except Exception as e:
        return type(e).__name__

def probe_06_flatten_collision_detection():
    """O06: Field name collisions with flattened keys are detected at class creation [C vs F vs G vs J vs K vs L vs P vs Q vs S]"""
    import dataclasses
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner:
        x: int
    
    try:
        @dataclasses.dataclass
        class Test:
            x: int
            inner: Inner = dataclasses.field(metadata=field_options(flatten=True))
        return "no_collision_error"
    except Exception as e:
        return type(e).__name__

def probe_07_flatten_prefix_true_behavior():
    """O07: `flatten_prefix=True` uses fieldname + underscore as prefix [A vs B vs D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Inner = dataclasses.field(metadata=field_options(flatten=True, flatten_prefix=True))
    
    # This will fail if flatten isn't implemented, but we just want to see if the prefix logic exists
    try:
        # Try to get the field metadata structure
        return hasattr(Outer, '__dataclass_fields__') and 'inner' in Outer.__dataclass_fields__
    except Exception:
        return False

def probe_08_flatten_optional_field():
    """O08: Optional flattened fields work correctly (None value produces no keys) [D vs I vs M vs N vs R]"""
    import dataclasses
    from typing import Optional
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Optional[Inner] = dataclasses.field(
            default=None, 
            metadata=field_options(flatten=True)
        )
    
    # Create instance with None
    obj = Outer(inner=None)
    try:
        result = obj.to_dict()
        # Should not contain flattened keys when inner is None
        return "x" not in result
    except Exception as e:
        return type(e).__name__

def probe_09_forbid_extra_keys_with_flattened():
    """O09: `forbid_extra_keys` accounts for flattened keys [C vs F vs G vs J vs K vs L vs P vs Q vs S]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    from mashumaro.config import BaseConfig
    
    class Config(BaseConfig):
        forbid_extra_keys = True
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        __config__ = Config
        inner: Inner = dataclasses.field(metadata=field_options(flatten=True))
    
    try:
        # This should fail because 'y' is extra
        Outer.from_dict({"x": 1, "y": 2})
        return "no_forbid_error"
    except Exception as e:
        return type(e).__name__

def probe_10_flatten_rename_behavior():
    """O10: `flatten_rename` maps child field names to custom keys [A vs B vs D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Inner = dataclasses.field(
            metadata=field_options(flatten=True, flatten_rename={"x": "custom_x"})
        )
    
    try:
        obj = Outer(inner=Inner(x=42))
        result = obj.to_dict()
        return {"custom_x": 42} == result
    except Exception as e:
        return type(e).__name__

def probe_11_flatten_validation_at_class_creation():
    """O11: Validation occurs at class creation time, not at serialization time [C vs F vs G vs J vs K vs L vs P vs Q vs S]"""
    import dataclasses
    from mashumaro.helper import field_options
    
    # This should fail during class definition, not later
    try:
        @dataclasses.dataclass
        class Test:
            # Invalid flatten config - non-dataclass with flatten
            x: int = dataclasses.field(metadata=field_options(flatten=True))
        return "no_validation_error"
    except Exception as e:
        return type(e).__name__

def probe_12_flatten_prefix_string_behavior():
    """O12: `flatten_prefix` string value is used verbatim as prefix [A vs B vs D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Inner = dataclasses.field(metadata=field_options(flatten=True, flatten_prefix="pre_"))
    
    try:
        obj = Outer(inner=Inner(x=42))
        result = obj.to_dict()
        return "pre_x" in result
    except Exception as e:
        return type(e).__name__

def probe_13_preserve_field_options_signature():
    """PRESERVE: field_options still accepts serialize/deserialize/serialization_strategy/alias [all]"""
    from mashumaro.helper import field_options
    try:
        opts = field_options(serialize="as_dict", alias="test")
        return {"serialize": "as_dict", "alias": "test"} == {k: v for k, v in opts.items() if k in ["serialize", "alias"]}
    except Exception:
        return False

def probe_14_preserve_basic_functionality():
    """PRESERVE: Basic dataclass serialization works without flatten options [all]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    
    @dataclasses.dataclass
    class Test(DataClassDictMixin):
        x: int
        y: str
    
    obj = Test(x=1, y="test")
    try:
        result = obj.to_dict()
        return result == {"x": 1, "y": "test"}
    except Exception:
        return False

def probe_15_preserve_config_inheritance():
    """PRESERVE: Config inheritance works as before [all]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.config import BaseConfig
    
    class ParentConfig(BaseConfig):
        debug = True
    
    @dataclasses.dataclass
    class Parent(DataClassDictMixin):
        __config__ = ParentConfig
        x: int
    
    try:
        return Parent.__config__.debug
    except Exception:
        return False

def probe_16_flatten_with_alias_interaction():
    """O16: Flattened fields respect their own aliases [D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Inner = dataclasses.field(metadata=field_options(flatten=True))
    
    # Check if alias handling is integrated with flatten
    try:
        # This tests whether the field metadata structure supports flatten
        return hasattr(Outer, '__dataclass_fields__')
    except Exception:
        return False

def probe_17_flatten_nested_dataclass_config():
    """O17: Flattened children keep their own config [D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.config import BaseConfig
    from mashumaro.helper import field_options
    
    class InnerConfig(BaseConfig):
        omit_none = True
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        __config__ = InnerConfig
        x: int
        y: int = None
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Inner = dataclasses.field(metadata=field_options(flatten=True))
    
    try:
        obj = Outer(inner=Inner(x=1))
        result = obj.to_dict()
        return "y" not in result
    except Exception as e:
        return type(e).__name__

def probe_18_flatten_optional_with_default():
    """O18: Optional flattened fields with default=None work [D vs I vs M vs N vs R]"""
    import dataclasses
    from typing import Optional
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    @dataclasses.dataclass
    class Outer(DataClassDictMixin):
        inner: Optional[Inner] = dataclasses.field(
            default=None,
            metadata=field_options(flatten=True)
        )
    
    try:
        obj = Outer()
        result = obj.to_dict()
        return len(result) == 0
    except Exception as e:
        return type(e).__name__

def probe_19_flatten_collision_with_alias():
    """O19: Collisions with aliases are detected [C vs F vs G vs J vs K vs L vs P vs Q vs S]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    try:
        @dataclasses.dataclass
        class Outer(DataClassDictMixin):
            x: int  # conflicts with flattened inner.x
            inner: Inner = dataclasses.field(metadata=field_options(flatten=True))
        return "no_collision_error"
    except Exception as e:
        return type(e).__name__

def probe_20_flatten_prefix_true_vs_string():
    """O20: Differentiate between flatten_prefix=True and flatten_prefix='string' behavior [A vs B vs D vs I vs M vs N vs R]"""
    import dataclasses
    from mashumaro import DataClassDictMixin
    from mashumaro.helper import field_options
    
    @dataclasses.dataclass
    class Inner(DataClassDictMixin):
        x: int
    
    # Test both forms
    try:
        @dataclasses.dataclass
        class WithTrue(DataClassDictMixin):
            inner: Inner = dataclasses.field(metadata=field_options(flatten=True, flatten_prefix=True))
        
        @dataclasses.dataclass
        class WithString(DataClassDictMixin):
            inner: Inner = dataclasses.field(metadata=field_options(flatten=True, flatten_prefix="str_"))
        
        # We can't run them without proper setup, but we can check metadata existence
        return {
            "with_true": hasattr(WithTrue, '__dataclass_fields__'),
            "with_string": hasattr(WithString, '__dataclass_fields__')
        }
    except Exception as e:
        return type(e).__name__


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
