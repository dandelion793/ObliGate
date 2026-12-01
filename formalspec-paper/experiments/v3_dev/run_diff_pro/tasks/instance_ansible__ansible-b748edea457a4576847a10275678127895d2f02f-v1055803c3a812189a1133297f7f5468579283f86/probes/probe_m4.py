# PROBES for multipart form data change request
# Each probe observes behavior without asserting anything

def probe_01_prepare_multipart_exists():
    """O01: Check if prepare_multipart function exists in urls module"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        return {'exists': True, 'callable': callable(prepare_multipart)}
    except ImportError:
        return {'exists': False, 'callable': False}
    except Exception as e:
        return {'exists': True, 'callable': False, 'error_type': type(e).__name__}

def probe_02_publish_collection_uses_prepare_multipart():
    """O01: Check if publish_collection method imports/uses prepare_multipart"""
    try:
        # Try to import the method and check its source or behavior indirectly
        from ansible.galaxy.api import GalaxyAPI
        # We can't inspect source directly, but we can check if the method exists
        # and try to see if it would fail without prepare_multipart being available
        return {'method_exists': hasattr(GalaxyAPI, 'publish_collection')}
    except Exception as e:
        return {'method_exists': False, 'error_type': type(e).__name__}

def probe_03_prepare_multipart_signature():
    """O01: Check prepare_multipart signature matches requirements (Mapping input, Tuple[str, bytes] output)"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        import inspect
        sig = inspect.signature(prepare_multipart)
        params = list(sig.parameters.keys())
        return_value = sig.return_annotation
        return {
            'params': params,
            'return_annotation': str(return_value),
            'has_fields_param': 'fields' in params
        }
    except ImportError:
        return {'error': 'prepare_multipart_not_found'}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_04_prepare_multipart_type_check_mapping():
    """O01: prepare_multipart raises TypeError when fields is not a Mapping [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Try with non-Mapping input
        result = prepare_multipart(['not', 'a', 'mapping'])
        return {'raised_exception': False, 'result_type': type(result).__name__}
    except TypeError as e:
        return {'raised_exception': True, 'exception_type': 'TypeError', 'message_contains_mapping': 'Mapping' in str(e)}
    except Exception as e:
        return {'raised_exception': True, 'exception_type': type(e).__name__}

def probe_05_prepare_multipart_type_check_field_values():
    """O01: prepare_multipart raises TypeError when field values are not str/bytes/Mapping [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Try with invalid field value (int)
        result = prepare_multipart({'test': 123})
        return {'raised_exception': False, 'result_type': type(result).__name__}
    except TypeError as e:
        return {'raised_exception': True, 'exception_type': 'TypeError'}
    except Exception as e:
        return {'raised_exception': True, 'exception_type': type(e).__name__}

def probe_06_prepare_multipart_mapping_field_validation():
    """O01: prepare_multipart raises ValueError when Mapping field has neither filename nor content [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Try with Mapping missing both filename and content
        result = prepare_multipart({'test': {}})
        return {'raised_exception': False, 'result_type': type(result).__name__}
    except ValueError as e:
        return {'raised_exception': True, 'exception_type': 'ValueError'}
    except Exception as e:
        return {'raised_exception': True, 'exception_type': type(e).__name__}

def probe_07_prepare_multipart_mime_type_fallback():
    """O01: prepare_multipart uses application/octet-stream when MIME type cannot be determined [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Try with a file-like mapping that would have unknown MIME type
        # Since we can't create real files, use a mapping with no extension
        result = prepare_multipart({
            'file': {
                'filename': 'unknown_extension',
                'content': b'test'
            }
        })
        content_type, body = result
        return {
            'content_type': content_type,
            'has_octet_stream': 'application/octet-stream' in content_type
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_08_uri_module_body_format_choices():
    """O01: uri module's body_format parameter includes 'form-multipart' choice"""
    try:
        from ansible.modules.uri import DOCUMENTATION
        import json
        # Parse the YAML-like documentation to find choices
        # Since we can't parse YAML safely here, look for the string in docstring
        if "'form-multipart'" in DOCUMENTATION or "form-multipart" in DOCUMENTATION:
            return {'has_form_multipart_choice': True}
        else:
            return {'has_form_multipart_choice': False}
    except ImportError:
        return {'has_form_multipart_choice': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_09_uri_action_plugin_mapping_check():
    """O01: uri action plugin checks that body is a Mapping when body_format is form-multipart"""
    try:
        from ansible.plugins.action.uri import ActionModule
        # Check if the class exists and has expected structure
        return {'action_module_exists': True, 'class_name': ActionModule.__name__}
    except ImportError:
        return {'action_module_exists': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_10_prepare_multipart_python23_compatibility():
    """O01: prepare_multipart works with both Python 2 and Python 3 [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Test basic functionality that should work on both
        result = prepare_multipart({'test': 'value'})
        content_type, body = result
        return {
            'content_type_type': type(content_type).__name__,
            'body_type': type(body).__name__,
            'body_is_bytes': isinstance(body, bytes)
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_11_prepare_multipart_boundary_generation():
    """O01: prepare_multipart generates proper boundary in Content-Type header [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({'test': 'value'})
        content_type, body = result
        return {
            'content_type_has_boundary': 'boundary=' in content_type,
            'content_type_starts_with_multipart': content_type.startswith('multipart/form-data')
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_12_prepare_multipart_file_content_handling():
    """O01: prepare_multipart handles file content correctly when filename and content both provided [A vs B vs C vs D vs E vs F vs G vs I vs K vs L vs M vs O]"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({
            'file': {
                'filename': 'test.txt',
                'content': b'file content',
                'mime_type': 'text/plain'
            }
        })
        content_type, body = result
        return {
            'content_type': content_type,
            'body_length': len(body),
            'body_contains_filename': b'test.txt' in body or b'filename="test.txt"' in body
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_13_preserve_open_url_exists():
    """PRESERVE: open_url function still exists and is importable"""
    try:
        from ansible.module_utils.urls import open_url
        return {'exists': True, 'callable': callable(open_url)}
    except ImportError:
        return {'exists': False}

def probe_14_preserve_uri_module_exists():
    """PRESERVE: uri module still exists and is importable"""
    try:
        from ansible.modules.uri import AnsibleModule
        return {'exists': True, 'module_class': AnsibleModule.__name__}
    except ImportError:
        return {'exists': False}

def probe_15_preserve_galaxy_api_exists():
    """PRESERVE: GalaxyAPI class still exists and is importable"""
    try:
        from ansible.galaxy.api import GalaxyAPI
        return {'exists': True, 'class_name': GalaxyAPI.__name__}
    except ImportError:
        return {'exists': False}

def probe_16_prepare_multipart_empty_fields():
    """O01: prepare_multipart handles empty Mapping input"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({})
        content_type, body = result
        return {
            'content_type': content_type,
            'body_length': len(body),
            'is_empty_body': len(body) > 0  # Should not be zero length
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_17_prepare_multipart_text_fields_only():
    """O01: prepare_multipart handles only text fields (no file mappings)"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        result = prepare_multipart({'field1': 'value1', 'field2': 'value2'})
        content_type, body = result
        return {
            'content_type': content_type,
            'body_contains_field1': b'field1' in body,
            'body_contains_value1': b'value1' in body
        }
    except Exception as e:
        return {'error': type(e).__name__}

def probe_18_prepare_multipart_filename_only():
    """O01: prepare_multipart handles filename-only field (should attempt file reading)"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # This will likely fail since file doesn't exist, but we want to observe the error type
        result = prepare_multipart({'file': {'filename': '/nonexistent/file'}})
        return {'success': True}
    except (IOError, OSError, FileNotFoundError) as e:
        return {'error_type': type(e).__name__, 'filename_only_handled': True}
    except Exception as e:
        return {'error_type': type(e).__name__, 'filename_only_handled': False}

def probe_19_uri_module_imports_prepare_multipart():
    """O01: uri module imports prepare_multipart when patched"""
    try:
        # Try to import uri module and see if prepare_multipart is available in its namespace
        import ansible.modules.uri as uri_module
        # Check if prepare_multipart is accessible
        if hasattr(uri_module, 'prepare_multipart') or 'prepare_multipart' in dir(uri_module):
            return {'imports_prepare_multipart': True}
        else:
            return {'imports_prepare_multipart': False}
    except ImportError:
        return {'imports_prepare_multipart': False}
    except Exception as e:
        return {'error': type(e).__name__}

def probe_20_prepare_multipart_mime_type_detection():
    """O01: prepare_multipart attempts MIME type detection for files"""
    try:
        from ansible.module_utils.urls import prepare_multipart
        # Test with common file extension
        result = prepare_multipart({
            'file': {
                'filename': 'test.json',
                'content': b'{}'
            }
        })
        content_type, body = result
        return {
            'content_type': content_type,
            'json_mime_detected': 'application/json' in content_type or 'json' in content_type.lower()
        }
    except Exception as e:
        return {'error': type(e).__name__}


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
