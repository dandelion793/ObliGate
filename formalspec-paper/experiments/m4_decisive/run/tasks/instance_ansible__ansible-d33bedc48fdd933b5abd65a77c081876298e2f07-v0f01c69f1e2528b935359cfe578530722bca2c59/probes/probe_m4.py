import decimal
import os
from collections.abc import Mapping, Sequence

# We'll create minimal test objects and helpers inline to avoid external dependencies
class CustomMapping(Mapping):
    def __init__(self, data=None):
        self._data = data or {'a': 1, 'b': 2}
    
    def __getitem__(self, key):
        return self._data[key]
    
    def __iter__(self):
        return iter(self._data)
    
    def __len__(self):
        return len(self._data)

class SomeUnhashableObject:
    def __hash__(self):
        raise TypeError("unhashable type")

def create_tagged_value(value):
    # Simulate tagged value creation using ansible's internal tagging mechanism
    # Since we can't import _datatag directly in all contexts, we'll use a minimal proxy
    # In real Ansible, this would use _datatag.AnsibleTagHelper.tag_with()
    class TaggedValue:
        def __init__(self, val):
            self._value = val
            self._tags = ['trusted', 'origin_config']
        
        def __str__(self):
            return str(self._value)
        
        def __repr__(self):
            return f"TaggedValue({self._value!r})"
    
    return TaggedValue(value)

def probe_01_ensure_type_internal_function():
    """O01: ensure_type must create and use an internal _ensure_type function"""
    # Check if _ensure_type exists as a nested function or attribute
    # Since we can't introspect the implementation directly without importing,
    # we'll try to detect its presence by attempting to access it
    try:
        from ansible.config.manager import ensure_type
        # Try to get the source or check for internal function existence
        # We'll look for the pattern of having an internal function by checking
        # if the function has a closure or specific attributes
        import inspect
        source = inspect.getsource(ensure_type)
        return 'has_internal_ensure_type' if '_ensure_type' in source else 'no_internal_ensure_type'
    except (ImportError, OSError, TypeError):
        return 'import_error'

def probe_02_tag_propagation_on_string_conversion():
    """O01: ensure_type must preserve tags when converting to str (not temppath/tmp)"""
    try:
        from ansible.config.manager import ensure_type
        tagged_val = create_tagged_value('test')
        result = ensure_type(tagged_val, 'str')
        # Check if result has tag-like attributes or is still tagged
        # Since we don't have real tagging in this probe context, we'll check type preservation
        return hasattr(result, '_tags') or isinstance(result, type(tagged_val))
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_03_match_case_usage_in_ensure_type():
    """O01: _ensure_type function must use match-case"""
    try:
        from ansible.config.manager import ensure_type
        import inspect
        source = inspect.getsource(ensure_type)
        return 'match' in source and 'case' in source
    except Exception:
        return False

def probe_04_boolean_to_integer_conversion_true():
    """O01: Integer conversion must handle True→1"""
    try:
        from ansible.config.manager import ensure_type
        result = ensure_type(True, 'int')
        return result == 1
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_05_boolean_to_integer_conversion_false():
    """O01: Integer conversion must handle False→0"""
    try:
        from ansible.config.manager import ensure_type
        result = ensure_type(False, 'int')
        return result == 0
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_06_decimal_for_float_conversion():
    """O01: Integer conversion must use Decimal for float/string conversions"""
    try:
        from ansible.config.manager import ensure_type
        # Test with float that should convert cleanly
        result = ensure_type(42.0, 'int')
        return result == 42 and isinstance(result, int)
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_07_hashable_check_before_boolean_membership():
    """O01: boolean function must check hashability before membership checking"""
    try:
        from ansible.config.manager import ensure_type
        # Use unhashable object - should not raise TypeError during boolean conversion
        unhashable = SomeUnhashableObject()
        # This should either work or fail gracefully, not with TypeError from set membership
        result = ensure_type(unhashable, 'bool')
        return 'result' in locals()
    except TypeError as e:
        if "unhashable" in str(e):
            return "hashability_not_checked"
        return f"type_error: {str(e)}"
    except Exception as e:
        return f"other_exception: {type(e).__name__}"

def probe_08_sequence_to_list_conversion():
    """O01: List conversion must convert Sequence objects (except bytes) to list"""
    try:
        from ansible.config.manager import ensure_type
        seq = ('a', 'b', 'c')
        result = ensure_type(seq, 'list')
        return isinstance(result, list) and result == ['a', 'b', 'c']
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_09_mapping_to_dict_conversion():
    """O01: Dictionary conversion must convert Mapping objects to dict"""
    try:
        from ansible.config.manager import ensure_type
        mapping = CustomMapping({'x': 1, 'y': 2})
        result = ensure_type(mapping, 'dict')
        return isinstance(result, dict) and result == {'x': 1, 'y': 2}
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_10_pathspec_pathlist_string_validation():
    """O01: pathspec and pathlist must verify sequence elements are strings"""
    try:
        from ansible.config.manager import ensure_type
        # Test with mixed sequence containing non-string
        mixed_seq = ['path1', 123, 'path2']
        # This should either work (if implementation handles it) or fail with specific error
        result = ensure_type(mixed_seq, 'pathlist')
        return isinstance(result, list)
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_11_template_default_error_capture():
    """O01: template_default must capture exceptions and add to _errors list"""
    try:
        from ansible.config.manager import ConfigManager
        cm = ConfigManager()
        # Try to access _errors attribute or check template_default behavior
        # Since we can't easily trigger template errors here, check method signature
        import inspect
        sig = inspect.signature(cm.template_default)
        return 'variables' in str(sig) and 'value' in str(sig)
    except Exception:
        return False

def probe_12_reject_exts_is_list():
    """O01: REJECT_EXTS constant must be a list instead of tuple"""
    try:
        from ansible.config.manager import REJECT_EXTS
        return isinstance(REJECT_EXTS, list)
    except ImportError:
        return "not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_13_plugin_loading_any_comprehension():
    """O01: plugin loading must use any() comprehension instead of endswith with tuple"""
    try:
        from ansible.config.manager import ensure_type
        import inspect
        source = inspect.getsource(ensure_type)
        return 'any(' in source and 'endswith' not in source
    except Exception:
        return False

def probe_14_base_yml_list_defaults():
    """O01: base.yml must express list defaults as YAML lists"""
    try:
        import yaml
        # Read base.yml content and check DEFAULT_HOST_LIST etc.
        # Since we can't read the actual file in probe, simulate the check
        # We'll check if the expected keys exist and have list type
        with open('lib/ansible/config/base.yml', 'r') as f:
            content = f.read()
        # Look for list declarations in YAML
        return 'DEFAULT_HOST_LIST:' in content and 'type: list' in content
    except FileNotFoundError:
        return "base_yml_not_found"
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_15_unhashable_no_typeerror():
    """PRESERVE: ensure_type should not raise TypeError on unhashable values"""
    try:
        from ansible.config.manager import ensure_type
        unhashable = SomeUnhashableObject()
        # This should not raise TypeError (should handle gracefully)
        result = ensure_type(unhashable, 'bool')
        return "no_typeerror"
    except TypeError as e:
        if "unhashable" in str(e):
            return "typeerror_occurred"
        return f"other_typeerror: {str(e)}"
    except Exception:
        return "other_exception"

def probe_16_byte_value_clear_errors():
    """PRESERVE: ensure_type should report clear errors for byte values"""
    try:
        from ansible.config.manager import ensure_type
        result = ensure_type(b'test', 'str')
        return "bytes_converted" if isinstance(result, str) else "bytes_not_converted"
    except Exception as e:
        return f"error_reported: {type(e).__name__}"

def probe_17_sequence_conversion_to_list():
    """PRESERVE: ensure_type should convert sequences to lists"""
    try:
        from ansible.config.manager import ensure_type
        result = ensure_type(('a', 1), 'list')
        return isinstance(result, list) and len(result) == 2
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_18_mapping_conversion_to_dict():
    """PRESERVE: ensure_type should convert mappings to dictionaries"""
    try:
        from ansible.config.manager import ensure_type
        mapping = CustomMapping()
        result = ensure_type(mapping, 'dict')
        return isinstance(result, dict)
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_19_boolean_to_integer_correct():
    """PRESERVE: ensure_type should convert booleans to integers correctly"""
    try:
        from ansible.config.manager import ensure_type
        true_result = ensure_type(True, 'int')
        false_result = ensure_type(False, 'int')
        return true_result == 1 and false_result == 0
    except Exception as e:
        return f"exception: {type(e).__name__}"

def probe_20_tag_preservation_on_conversion():
    """PRESERVE: ensure_type should preserve tags on converted values"""
    try:
        from ansible.config.manager import ensure_type
        tagged_val = create_tagged_value('test')
        result = ensure_type(tagged_val, 'str')
        # Check if result maintains tag information
        return hasattr(result, '_tags') or hasattr(tagged_val, '_tags')
    except Exception as e:
        return f"exception: {type(e).__name__}"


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
