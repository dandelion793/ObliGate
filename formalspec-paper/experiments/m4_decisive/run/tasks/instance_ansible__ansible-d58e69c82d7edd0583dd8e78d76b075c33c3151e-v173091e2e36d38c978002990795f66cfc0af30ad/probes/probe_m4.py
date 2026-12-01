# probe_gzip_decompression.py

def probe_01_gzip_decompress_default_true():
    """O01: HTTP responses with Content-Encoding header set to gzip must be automatically decompressed when decompress parameter defaults to or is explicitly set to True."""
    try:
        from ansible.module_utils.urls import fetch_url
        # We cannot make real HTTP requests, but we can inspect the signature and default values
        import inspect
        sig = inspect.signature(fetch_url)
        decompress_param = sig.parameters.get('decompress')
        if decompress_param is None:
            return {'has_decompress_param': False}
        return {
            'has_decompress_param': True,
            'default_value': decompress_param.default,
            'is_true_by_default': decompress_param.default is True
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_02_gzip_decompress_explicit_false():
    """O02: HTTP responses with Content-Encoding header set to gzip must remain compressed when decompress parameter is explicitly set to False."""
    try:
        from ansible.module_utils.urls import fetch_url
        import inspect
        sig = inspect.signature(fetch_url)
        decompress_param = sig.parameters.get('decompress')
        if decompress_param is None:
            return {'has_decompress_param': False}
        return {
            'has_decompress_param': True,
            'accepts_false': decompress_param.default is not False  # we just check it accepts bool
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_03_gzipdecodedreader_class_exists():
    """O03: A class named GzipDecodedReader must be available in ansible.module_utils.urls for handling gzip decompression."""
    try:
        from ansible.module_utils.urls import GzipDecodedReader
        return {
            'class_exists': True,
            'is_class': isinstance(GzipDecodedReader, type),
            'has_close_method': hasattr(GzipDecodedReader, 'close'),
            'has_missing_gzip_error_method': hasattr(GzipDecodedReader, 'missing_gzip_error')
        }
    except ImportError:
        return {'class_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_04_missingmoduleerror_constructor_signature():
    """O04: The MissingModuleError exception constructor must accept a module parameter in addition to existing parameters."""
    try:
        from ansible.module_utils.errors import MissingModuleError
        import inspect
        sig = inspect.signature(MissingModuleError.__init__)
        params = list(sig.parameters.keys())
        return {
            'has_module_param': 'module' in params,
            'param_count': len(params),
            'params': params
        }
    except ImportError:
        return {'class_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_05_request_constructor_unredirected_headers_decompress():
    """O05: The Request class constructor must accept unredirected_headers and decompress parameters with appropriate default values."""
    try:
        from ansible.module_utils.urls import Request
        import inspect
        sig = inspect.signature(Request.__init__)
        params = list(sig.parameters.keys())
        return {
            'has_unredirected_headers': 'unredirected_headers' in params,
            'has_decompress': 'decompress' in params,
            'unredirected_headers_default': sig.parameters.get('unredirected_headers', {}).default,
            'decompress_default': sig.parameters.get('decompress', {}).default
        }
    except ImportError:
        return {'class_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_06_request_open_method_params():
    """O06: The Request.open method must accept unredirected_headers and decompress parameters and apply fallback logic from instance defaults."""
    try:
        from ansible.module_utils.urls import Request
        import inspect
        sig = inspect.signature(Request.open)
        params = list(sig.parameters.keys())
        return {
            'has_unredirected_headers': 'unredirected_headers' in params,
            'has_decompress': 'decompress' in params,
            'param_count': len(params)
        }
    except ImportError:
        return {'class_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_07_fetch_url_decompress_propagation():
    """O08: Functions open_url, fetch_url, and fetch_file must accept and propagate the decompress parameter with default value True."""
    try:
        from ansible.module_utils.urls import fetch_url, open_url, fetch_file
        import inspect
        results = {}
        for func_name, func in [('fetch_url', fetch_url), ('open_url', open_url)]:
            try:
                sig = inspect.signature(func)
                decompress_param = sig.parameters.get('decompress')
                results[func_name] = {
                    'has_decompress': decompress_param is not None,
                    'default_true': decompress_param.default is True if decompress_param else False
                }
            except (ValueError, TypeError):
                results[func_name] = {'error': 'no_signature'}
        # fetch_file may not exist yet
        try:
            sig = inspect.signature(fetch_file)
            decompress_param = sig.parameters.get('decompress')
            results['fetch_file'] = {
                'has_decompress': decompress_param is not None,
                'default_true': decompress_param.default is True if decompress_param else False
            }
        except (ImportError, ValueError, TypeError):
            results['fetch_file'] = {'exists': False}
        return results
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_09_uri_module_decompress_parameter():
    """O09: The uri module must expose a decompress boolean parameter with default True and pass it through the call chain."""
    try:
        # Parse the uri.py docstring to check for decompress parameter
        import re
        with open('lib/ansible/modules/uri.py', 'r') as f:
            content = f.read(10000)  # read first 10k chars
        # Look for decompress in options section
        decompress_match = re.search(r'decompress:\s*description:', content, re.DOTALL | re.IGNORECASE)
        if decompress_match:
            # Check for type: bool and default: true in the same block
            block = content[decompress_match.start():decompress_match.start()+1000]
            has_bool = 'type: bool' in block
            has_default_true = any(x in block for x in ['default: true', 'default: True', 'default: yes'])
            return {
                'found_in_doc': True,
                'has_type_bool': has_bool,
                'has_default_true': has_default_true
            }
        else:
            return {'found_in_doc': False}
    except FileNotFoundError:
        return {'file_not_found': 'uri.py'}
    except Exception as e:
        return {'error': str(e)}


def probe_10_get_url_module_decompress_parameter():
    """O10: The get_url module must expose a decompress boolean parameter with default True and pass it through the call chain."""
    try:
        import re
        with open('lib/ansible/modules/get_url.py', 'r') as f:
            content = f.read(10000)
        decompress_match = re.search(r'decompress:\s*description:', content, re.DOTALL | re.IGNORECASE)
        if decompress_match:
            block = content[decompress_match.start():decompress_match.start()+1000]
            has_bool = 'type: bool' in block
            has_default_true = any(x in block for x in ['default: true', 'default: True', 'default: yes'])
            return {
                'found_in_doc': True,
                'has_type_bool': has_bool,
                'has_default_true': has_default_true
            }
        else:
            return {'found_in_doc': False}
    except FileNotFoundError:
        return {'file_not_found': 'get_url.py'}
    except Exception as e:
        return {'error': str(e)}


def probe_11_fetch_url_gzip_unavailable_warning():
    """O11: When gzip module is unavailable and decompress is True, fetch_url must automatically disable decompression and issue a deprecation warning using module.deprecate with version='2.16'."""
    try:
        from ansible.module_utils.urls import fetch_url
        import inspect
        # Check if the function has logic that handles missing gzip
        source = inspect.getsource(fetch_url)
        has_gzip_check = 'gzip' in source.lower() and ('missing' in source.lower() or 'except' in source.lower())
        has_deprecate_call = 'deprecate' in source and '2.16' in source
        return {
            'has_gzip_handling': has_gzip_check,
            'has_deprecate_216': has_deprecate_call
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_12_missing_gzip_error_returns_lib_call():
    """O12: The missing_gzip_error method must return the result of calling missing_required_lib function with appropriate parameters."""
    try:
        from ansible.module_utils.urls import GzipDecodedReader
        # We can't call it without context, but we can check signature and body
        import inspect
        method = getattr(GzipDecodedReader, 'missing_gzip_error', None)
        if method is None:
            return {'method_missing': True}
        source = inspect.getsource(method)
        has_missing_required_lib = 'missing_required_lib' in source
        has_gzip_arg = 'gzip' in source.lower()
        return {
            'has_missing_required_lib_call': has_missing_required_lib,
            'mentions_gzip': has_gzip_arg
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_13_fetch_url_headers_lowercase():
    """O13: Response header keys in fetch_url return info must remain lowercase regardless of decompression status."""
    try:
        from ansible.module_utils.urls import fetch_url
        import inspect
        # Check if fetch_url returns info dict with lowercase keys
        sig = inspect.signature(fetch_url)
        # We can't run it, but we can check for known patterns in docstring or source
        source = inspect.getsource(fetch_url)
        has_lower_case_logic = 'lower()' in source or '.lower()' in source or 'keys' in source and 'lower' in source
        return {
            'has_lowercase_logic': has_lower_case_logic,
            'signature': str(sig)
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_14_accept_encoding_auto_added():
    """O14: Accept-Encoding header must be automatically added to requests when no explicit Accept-Encoding header is provided."""
    try:
        from ansible.module_utils.urls import fetch_url
        import inspect
        source = inspect.getsource(fetch_url)
        has_accept_encoding_logic = 'Accept-Encoding' in source or 'accept-encoding' in source.lower()
        return {
            'has_accept_encoding_logic': has_accept_encoding_logic
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_15_gzipdecodedreader_py2_py3_compatibility():
    """O15: The GzipDecodedReader class must handle Python 2 and Python 3 file object differences."""
    try:
        from ansible.module_utils.urls import GzipDecodedReader
        import inspect
        source = inspect.getsource(GzipDecodedReader)
        has_py2_py3_logic = ('PY2' in source and 'PY3' in source) or ('six' in source and 'PY' in source)
        return {
            'has_py2_py3_logic': has_py2_py3_logic,
            'inherits_from_gzip': 'gzip.GzipFile' in source
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_16_gzip_encoded_response_decoded():
    """O16: Gzip-encoded responses with decompression enabled must yield fully decoded bytes from the returned readable stream."""
    try:
        from ansible.module_utils.urls import GzipDecodedReader
        import inspect
        # Check if the class has read methods and handles decompression
        has_read = hasattr(GzipDecodedReader, 'read')
        has_readline = hasattr(GzipDecodedReader, 'readline')
        has_readlines = hasattr(GzipDecodedReader, 'readlines')
        return {
            'has_read_method': has_read,
            'has_readline_method': has_readline,
            'has_readlines_method': has_readlines
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_17_non_gzip_responses_unchanged():
    """O17: Non-gzip responses must yield original bytes from the returned readable stream regardless of the decompression setting."""
    try:
        from ansible.module_utils.urls import fetch_url
        import inspect
        source = inspect.getsource(fetch_url)
        # Look for conditional decompression logic
        has_conditional_decompress = 'Content-Encoding' in source and 'gzip' in source.lower() and 'if' in source
        return {
            'has_conditional_logic': has_conditional_decompress
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_18_gzip_unavailable_actionable_error():
    """O18: When decompression support is unavailable and decompression is requested, an actionable error must be surfaced to the caller indicating the missing dependency."""
    try:
        from ansible.module_utils.urls import GzipDecodedReader
        import inspect
        method = getattr(GzipDecodedReader, 'missing_gzip_error', None)
        if method is None:
            return {'method_missing': True}
        source = inspect.getsource(method)
        has_error_message = 'gzip' in source.lower() and 'required' in source.lower()
        return {
            'has_actionable_message': has_error_message
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_19_request_api_defaults_honored():
    """O19: Request APIs must honor documented defaults by resolving all request attributes from instance settings without prescribing internal call counts or ordering."""
    try:
        from ansible.module_utils.urls import Request
        import inspect
        init_source = inspect.getsource(Request.__init__)
        open_source = inspect.getsource(Request.open)
        # Look for attribute assignment from parameters in __init__ and usage in open
        uses_instance_attrs = ('self.' in open_source and 'decompress' in open_source) or ('self.' in init_source and 'decompress' in init_source)
        return {
            'uses_instance_attributes': uses_instance_attrs,
            'init_has_self_assign': 'self.' in init_source
        }
    except ImportError:
        return {'import_error': 'urls'}
    except Exception as e:
        return {'error': str(e)}


def probe_preserve_uri_headers_lowercase():
    """PRESERVE: The module returns all the HTTP headers in lower-case."""
    try:
        # Check uri.py documentation note
        with open('lib/ansible/modules/uri.py', 'r') as f:
            content = f.read(5000)
        has_note = 'The module returns all the HTTP headers in lower-case.' in content
        return {'has_lowercase_note': has_note}
    except FileNotFoundError:
        return {'file_not_found': 'uri.py'}
    except Exception as e:
        return {'error': str(e)}


def probe_preserve_get_url_timeout_default():
    """PRESERVE: get_url module timeout default remains 10 seconds."""
    try:
        import re
        with open('lib/ansible/modules/get_url.py', 'r') as f:
            content = f.read(5000)
        timeout_match = re.search(r'timeout:\s*description:.*?default:\s*(\d+)', content, re.DOTALL | re.IGNORECASE)
        if timeout_match:
            default = int(timeout_match.group(1))
            return {'timeout_default': default, 'is_ten': default == 10}
        else:
            return {'timeout_default': 'not_found'}
    except FileNotFoundError:
        return {'file_not_found': 'get_url.py'}
    except Exception as e:
        return {'error': str(e)}


def probe_preserve_uri_return_content_default():
    """PRESERVE: uri module return_content default remains false/no."""
    try:
        import re
        with open('lib/ansible/modules/uri.py', 'r') as f:
            content = f.read(5000)
        rc_match = re.search(r'return_content:\s*description:.*?default:\s*(no|false|None)', content, re.DOTALL | re.IGNORECASE)
        if rc_match:
            default = rc_match.group(1).lower()
            return {'return_content_default': default, 'is_false': default in ['no', 'false']}
        else:
            return {'return_content_default': 'not_found'}
    except FileNotFoundError:
        return {'file_not_found': 'uri.py'}
    except Exception as e:
        return {'error': str(e)}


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
