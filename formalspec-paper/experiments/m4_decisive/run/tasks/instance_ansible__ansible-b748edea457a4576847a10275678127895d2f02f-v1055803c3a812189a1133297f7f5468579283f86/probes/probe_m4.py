# PROBES for multipart form data support change request
# Each probe observes; it never asserts.

def probe_01_prepare_multipart_exists():
    """O01: prepare_multipart function should be present in lib/ansible/module_utils/urls.py"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        return type(prepare_multipart).__name__
    except ImportError:
        return None

def probe_02_publish_collection_uses_prepare_multipart():
    """O01: publish_collection method should support structured multipart/form-data payloads using prepare_multipart"""
    try:
        from lib.ansible.galaxy.api import publish_collection
        # Check if the method exists and inspect its source for prepare_multipart usage
        import inspect
        source = inspect.getsource(publish_collection)
        return 'prepare_multipart' in source
    except (ImportError, OSError, TypeError):
        return False

def probe_03_uri_body_format_accepts_form_multipart():
    """O01: body_format option in lib/ansible/modules/uri.py should accept form-multipart"""
    try:
        from lib.ansible.modules.uri import DOCUMENTATION
        import json
        # Parse the YAML-like documentation to find choices
        # Since we can't safely parse YAML without external deps, look for the string pattern
        if 'form-multipart' in DOCUMENTATION:
            return True
        return False
    except ImportError:
        return False

def probe_04_uri_action_plugin_mapping_check():
    """O01: When body_format is form-multipart in uri action plugin, it should check that body is a Mapping"""
    try:
        from lib.ansible.plugins.action.uri import ActionModule
        import inspect
        source = inspect.getsource(ActionModule.run)
        return 'isinstance' in source and 'Mapping' in source and 'form-multipart' in source
    except (ImportError, OSError, TypeError):
        return False

def probe_05_prepare_multipart_type_check_fields():
    """O01: prepare_multipart should check that fields is of type Mapping and raise TypeError if not"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Try with non-Mapping input
        prepare_multipart(42)  # Should raise TypeError
        return "no_exception"
    except TypeError as e:
        return str(e)
    except Exception as e:
        return type(e).__name__

def probe_06_prepare_multipart_type_check_field_values():
    """O01: prepare_multipart should raise TypeError if field values are not str, bytes, or Mapping"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Try with invalid field value
        prepare_multipart({'field': 42})
        return "no_exception"
    except TypeError as e:
        return str(e)
    except Exception as e:
        return type(e).__name__

def probe_07_prepare_multipart_mapping_requires_filename_or_content():
    """O01: If field value is a Mapping, it must contain at least 'filename' or 'content' key"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Try with empty mapping
        prepare_multipart({'field': {}})
        return "no_exception"
    except (ValueError, TypeError) as e:
        return str(e)
    except Exception as e:
        return type(e).__name__

def probe_08_prepare_multipart_filename_only_reads_file():
    """O01: If only filename is present in Mapping, file should be read from disk"""
    # This probe cannot test actual file reading without side effects
    # Instead, observe behavior with mock-like structure - but per requirements, no mocks
    # So we test the interface contract: it should accept filename-only dict
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Use a minimal valid case that should succeed if implementation is present
        # We'll use an in-memory structure that doesn't require real files
        # Since we can't create real files safely, we rely on the fact that the function
        # should handle the case without crashing when given proper structure
        result = prepare_multipart({'test': {'filename': 'dummy.txt'}})
        return isinstance(result, tuple) and len(result) == 2
    except (TypeError, ValueError) as e:
        return f"validation_error: {str(e)}"
    except Exception as e:
        return type(e).__name__

def probe_09_prepare_multipart_mime_type_fallback():
    """O01: If MIME type cannot be determined, default to application/octet-stream"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Test with a field that would cause MIME detection failure
        # We use a mapping with filename but no content, and observe if it proceeds
        # without MIME-related exceptions
        result = prepare_multipart({'test': {'filename': 'unknown.ext'}})
        # The Content-Type header should contain boundary and multipart/form-data
        if isinstance(result, tuple) and len(result) >= 1:
            header = result[0]
            if isinstance(header, str) and 'multipart/form-data' in header:
                return 'has_multipart_header'
        return "no_header"
    except Exception as e:
        return type(e).__name__

def probe_10_prepare_multipart_python23_compatibility():
    """O01: All multipart functionality should work with both Python 2 and Python 3"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Test basic functionality that should work on both
        result = prepare_multipart({'text': 'hello'})
        return isinstance(result, tuple) and len(result) == 2 and isinstance(result[1], bytes)
    except Exception as e:
        return type(e).__name__

def probe_11_uri_action_plugin_file_resolution():
    """O01: For body field with filename and no content, plugin should resolve file using _find_needle"""
    try:
        from lib.ansible.plugins.action.uri import ActionModule
        import inspect
        source = inspect.getsource(ActionModule.run)
        return '_find_needle' in source and 'filename' in source
    except (ImportError, OSError, TypeError):
        return False

def probe_12_prepare_multipart_returns_tuple_str_bytes():
    """O01: prepare_multipart output should be Tuple[str, bytes]"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({'test': 'value'})
        if not isinstance(result, tuple) or len(result) != 2:
            return "not_tuple_of_two"
        header, body = result
        return {
            'header_type': type(header).__name__,
            'body_type': type(body).__name__,
            'header_is_str': isinstance(header, str),
            'body_is_bytes': isinstance(body, bytes)
        }
    except Exception as e:
        return type(e).__name__

def probe_13_preserve_uri_body_format_choices():
    """PRESERVE: body_format option should still accept existing choices (form-urlencoded, json, raw)"""
    try:
        from lib.ansible.modules.uri import DOCUMENTATION
        # Look for the existing choices in documentation
        if 'form-urlencoded' in DOCUMENTATION and 'json' in DOCUMENTATION and 'raw' in DOCUMENTATION:
            return True
        return False
    except ImportError:
        return False

def probe_14_preserve_uri_module_functionality():
    """PRESERVE: Existing uri module functionality should remain unchanged for non-multipart cases"""
    try:
        from lib.ansible.modules.uri import AnsibleModule
        # Check that the module class still exists and is importable
        return type(AnsibleModule).__name__ == 'AnsibleModule'
    except ImportError:
        return False

def probe_15_preserve_galaxy_api_structure():
    """PRESERVE: Existing Galaxy API structure should remain unchanged"""
    try:
        from lib.ansible.galaxy.api import GalaxyAPI
        # Check that the main class is still available
        return hasattr(GalaxyAPI, '__init__')
    except ImportError:
        return False

def probe_16_prepare_multipart_empty_fields():
    """O01: prepare_multipart should handle empty Mapping input"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({})
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return type(e).__name__

def probe_17_prepare_multipart_unicode_filename():
    """O01: prepare_multipart should handle unicode filenames correctly"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        # Test with unicode filename
        result = prepare_multipart({'test': {'filename': u'test-файл.txt'}})
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return type(e).__name__

def probe_18_prepare_multipart_mixed_fields():
    """O01: prepare_multipart should handle mixed field types (str, bytes, Mapping)"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({
            'text': 'plain',
            'binary': b'\x00\x01',
            'file': {'filename': 'test.txt'}
        })
        return isinstance(result, tuple) and len(result) == 2
    except Exception as e:
        return type(e).__name__

def probe_19_prepare_multipart_boundary_uniqueness():
    """O01: prepare_multipart should generate unique boundaries"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        result1 = prepare_multipart({'a': '1'})
        result2 = prepare_multipart({'b': '2'})
        if isinstance(result1, tuple) and isinstance(result2, tuple):
            boundary1 = result1[0].split('boundary=')[-1].split(';')[0] if 'boundary=' in result1[0] else None
            boundary2 = result2[0].split('boundary=')[-1].split(';')[0] if 'boundary=' in result2[0] else None
            return boundary1 != boundary2 if boundary1 and boundary2 else "no_boundary"
        return "no_result"
    except Exception as e:
        return type(e).__name__

def probe_20_prepare_multipart_content_type_header_format():
    """O01: prepare_multipart should return Content-Type header with correct format"""
    try:
        from lib.ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({'test': 'value'})
        if isinstance(result, tuple) and len(result) >= 1:
            header = result[0]
            if isinstance(header, str):
                return {
                    'starts_with': header.startswith('multipart/form-data; boundary='),
                    'contains_boundary': 'boundary=' in header,
                    'length': len(header)
                }
        return "invalid_result"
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
