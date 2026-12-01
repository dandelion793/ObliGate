import os
import tempfile
import sys
from collections.abc import Mapping, Sequence

# We'll import inside each probe function to avoid issues with missing modules in unchanged code
# and to ensure we only use what's available in the public API


def probe_01_tag_preservation():
    """PRESERVE: ensure_type() should preserve tags when converting values that are not temppath/tmp types.
    The unchanged code doesn't handle tags at all, so this probe checks if tags are present after conversion.
    This tests basic tag propagation behavior for string conversion."""
    try:
        from ansible.config.manager import ensure_type
        from ansible.module_utils._internal._datatag import AnsibleTagHelper
    except ImportError:
        # If tag module not available, return None to indicate no tag support
        return None
    
    # Create a tagged value (using AnsibleTagHelper.tag() if available)
    try:
        # Try to create a tagged string
        original = "test_value"
        tagged_value = AnsibleTagHelper.tag(original, "test_tag")
        
        # Convert to string - should preserve tags for non-temp types
        result = ensure_type(tagged_value, 'str')
        
        # Check if result has tags
        tags = AnsibleTagHelper.tags(result)
        return list(tags) if tags else []
    except Exception:
        return None


def probe_02_no_tag_propagation_for_temppath():
    """O01: ensure_type() must NOT preserve tags for temppath/tmp types.
    This tests that tags are NOT propagated when converting to temppath type."""
    try:
        from ansible.config.manager import ensure_type
        from ansible.module_utils._internal._datatag import AnsibleTagHelper
    except ImportError:
        return None
    
    try:
        # Create tagged value
        original = "/tmp"
        tagged_value = AnsibleTagHelper.tag(original, "test_tag")
        
        # Convert to temppath - should NOT preserve tags
        result = ensure_type(tagged_value, 'temppath')
        
        # Check if result has tags
        tags = AnsibleTagHelper.tags(result)
        return list(tags) if tags else []
    except Exception:
        return None


def probe_03_boolean_to_int_conversion():
    """O01: Integer type conversion must correctly handle boolean values True and False by converting them to 1 and 0 respectively.
    Tests the core boolean-to-integer conversion behavior."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        true_result = ensure_type(True, 'int')
        false_result = ensure_type(False, 'int')
        return [true_result, false_result]
    except Exception as e:
        return str(type(e).__name__)


def probe_04_unhashable_boolean_conversion():
    """O01: The boolean function must check if the value is hashable before attempting membership checking.
    Tests conversion of unhashable objects to boolean."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        # Create an unhashable object (list)
        unhashable = [1, 2, 3]
        result = ensure_type(unhashable, 'bool')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_05_sequence_to_list_conversion():
    """O01: List type conversion must convert Sequence objects (except bytes) to list using list(value).
    Tests tuple -> list conversion."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        sequence = ('a', 'b', 'c')
        result = ensure_type(sequence, 'list')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_06_mapping_to_dict_conversion():
    """O01: Dictionary type conversion must convert Mapping objects to dict using dict(value).
    Tests custom mapping conversion."""
    try:
        from ansible.config.manager import ensure_type
        from collections.abc import Mapping
    except ImportError:
        return None
    
    try:
        # Create a simple mapping-like object
        class SimpleMapping(Mapping):
            def __init__(self):
                self._data = {'key1': 'value1', 'key2': 'value2'}
            
            def __getitem__(self, key):
                return self._data[key]
            
            def __iter__(self):
                return iter(self._data)
            
            def __len__(self):
                return len(self._data)
        
        mapping = SimpleMapping()
        result = ensure_type(mapping, 'dict')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_07_byte_string_conversion():
    """O01: Byte values should be handled with clear error reporting during string conversion.
    Tests bytes -> string conversion."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        byte_val = b'test_bytes'
        result = ensure_type(byte_val, 'str')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_08_decimal_integer_conversion():
    """O01: Integer type conversion must use Decimal for float and string conversions, verifying mantissa is zero.
    Tests float with zero fractional part -> int conversion."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        # Float with zero fractional part
        result = ensure_type(42.0, 'int')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_09_decimal_integer_conversion_fractional():
    """O01: Integer type conversion must reject values with non-zero mantissa.
    Tests float with non-zero fractional part -> int conversion."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        result = ensure_type(42.5, 'int')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_10_pathspec_string_elements_validation():
    """O01: The pathspec and pathlist types must verify that all sequence elements are strings.
    Tests pathspec conversion with mixed element types."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        # Sequence with non-string element
        mixed_seq = ['path1', 123, 'path2']
        result = ensure_type(mixed_seq, 'pathspec')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_11_template_default_error_handling():
    """O01: template_default function must capture exceptions during template rendering and add to _errors list.
    This tests template rendering with invalid template syntax."""
    try:
        from ansible.config.manager import ConfigManager
        from ansible.module_utils.common.yaml import yaml_load
    except ImportError:
        return None
    
    try:
        # Create a minimal config manager
        cm = ConfigManager()
        
        # Try to template an invalid template
        invalid_template = "{{ invalid_syntax"
        result = cm.template_default(invalid_template, {})
        
        # Check if error was captured (we can't access _errors directly, but we can check result)
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_12_reject_exts_is_list():
    """O01: REJECT_EXTS constant must be a list instead of a tuple.
    This tests whether REJECT_EXTS supports concatenation (list behavior)."""
    try:
        from ansible.constants import REJECT_EXTS
    except ImportError:
        try:
            # Try alternative import path
            from ansible.config.manager import REJECT_EXTS
        except ImportError:
            return None
    
    try:
        # Test if it's a list by trying concatenation
        if hasattr(REJECT_EXTS, 'append'):
            # It's a list
            return "list"
        elif hasattr(REJECT_EXTS, 'count'):
            # It's a tuple
            return "tuple"
        else:
            return type(REJECT_EXTS).__name__
    except Exception:
        return None


def probe_13_yaml_list_defaults():
    """PRESERVE: DEFAULT_HOST_LIST, DEFAULT_SELINUX_SPECIAL_FS, DISPLAY_TRACEBACK, INVENTORY_IGNORE_EXTS, 
    and MODULE_IGNORE_EXTS must be expressed as YAML lists in base.yml.
    This tests whether DEFAULT_HOST_LIST is parsed as a list rather than a string."""
    try:
        from ansible.config.base import DEFAULT_HOST_LIST
    except ImportError:
        try:
            # Try loading from base.yml via yaml
            import yaml
            from ansible.module_utils.common.yaml import yaml_load
            # This is tricky without knowing the exact path, so we'll skip
            return None
        except ImportError:
            return None
    
    try:
        # Check if DEFAULT_HOST_LIST is a list
        if isinstance(DEFAULT_HOST_LIST, list):
            return len(DEFAULT_HOST_LIST)
        else:
            return type(DEFAULT_HOST_LIST).__name__
    except Exception:
        return None


def probe_14_plugin_loading_extension_check():
    """O01: Plugin loading function must check ignored extensions using any() comprehension instead of endswith with tuple.
    This tests extension checking behavior indirectly through config parsing."""
    try:
        from ansible.config.manager import get_config_type
    except ImportError:
        return None
    
    try:
        # Test with various file extensions
        extensions = ['.yaml', '.yml', '.ini', '.cfg', '.py']
        results = {}
        for ext in extensions:
            # Create a fake path with this extension
            fake_path = f"test{ext}"
            result = get_config_type(fake_path)
            results[ext] = result
        return results
    except Exception as e:
        return str(type(e).__name__)


def probe_15_internal_ensure_type_exists():
    """O01: ensure_type function must create and use an internal _ensure_type function.
    This tests whether _ensure_type is callable (indicating it exists)."""
    try:
        from ansible.config.manager import ensure_type, _ensure_type
        # If we can import _ensure_type, it exists
        return True
    except ImportError:
        return False
    except Exception:
        return False


def probe_16_match_case_usage():
    """O01: _ensure_type function must use match-case to handle different value types.
    We can't directly observe match-case usage, but we can test if the function handles multiple types correctly,
    which would be more likely with match-case structure."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        # Test multiple type conversions in one call pattern
        results = {}
        results['bool'] = ensure_type('yes', 'bool')
        results['int'] = ensure_type('42', 'int')
        results['list'] = ensure_type('a,b,c', 'list')
        results['str'] = ensure_type(123, 'str')
        return results
    except Exception as e:
        return str(type(e).__name__)


def probe_17_tmppath_tag_behavior():
    """O01: Tags must not be preserved for tmppath type conversion.
    Tests tmppath specifically (different from temppath)."""
    try:
        from ansible.config.manager import ensure_type
        from ansible.module_utils._internal._datatag import AnsibleTagHelper
    except ImportError:
        return None
    
    try:
        # Create tagged value
        original = "/tmp"
        tagged_value = AnsibleTagHelper.tag(original, "tmppath_tag")
        
        # Convert to tmppath
        result = ensure_type(tagged_value, 'tmppath')
        
        # Check tags
        tags = AnsibleTagHelper.tags(result)
        return list(tags) if tags else []
    except Exception:
        return None


def probe_18_tmp_tag_behavior():
    """O01: Tags must not be preserved for tmp type conversion.
    Tests tmp specifically."""
    try:
        from ansible.config.manager import ensure_type
        from ansible.module_utils._internal._datatag import AnsibleTagHelper
    except ImportError:
        return None
    
    try:
        # Create tagged value
        original = "/tmp"
        tagged_value = AnsibleTagHelper.tag(original, "tmp_tag")
        
        # Convert to tmp
        result = ensure_type(tagged_value, 'tmp')
        
        # Check tags
        tags = AnsibleTagHelper.tags(result)
        return list(tags) if tags else []
    except Exception:
        return None


def probe_19_pathlist_string_elements_validation():
    """O01: The pathspec and pathlist types must verify that all sequence elements are strings.
    Tests pathlist conversion with mixed element types."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        # Sequence with non-string element
        mixed_seq = ['path1', 123, 'path2']
        result = ensure_type(mixed_seq, 'pathlist')
        return result
    except Exception as e:
        return str(type(e).__name__)


def probe_20_boolean_strict_handling():
    """O01: boolean conversion should handle edge cases like empty strings, None, etc.
    Tests various boolean conversion inputs."""
    try:
        from ansible.config.manager import ensure_type
    except ImportError:
        return None
    
    try:
        test_cases = [
            '', 'yes', 'no', '1', '0', None, [], {}, 1, 0
        ]
        results = {}
        for case in test_cases:
            try:
                results[str(case)] = ensure_type(case, 'bool')
            except Exception as e:
                results[str(case)] = str(type(e).__name__)
        return results
    except Exception as e:
        return str(type(e).__name__)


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
