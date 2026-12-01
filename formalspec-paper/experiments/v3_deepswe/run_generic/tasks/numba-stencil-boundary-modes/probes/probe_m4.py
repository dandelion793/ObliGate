def probe_01_mode_parameter_signature():
    """PRESERVE: @stencil decorator accepts mode parameter with string or tuple values"""
    try:
        from numba import stencil
        # Check that the decorator can be imported and has expected signature structure
        # We can't call it without a function, but we can inspect its expected parameters
        import inspect
        sig = inspect.signature(stencil)
        params = list(sig.parameters.keys())
        return {'has_mode_param': 'mode' in params, 'params': params}
    except ImportError:
        return {'error': 'stencil_not_importable'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_02_default_mode_constant():
    """O01: Default mode is 'constant' when no mode parameter is provided"""
    try:
        from numba import stencil
        import inspect
        sig = inspect.signature(stencil)
        mode_param = sig.parameters.get('mode')
        if mode_param is None:
            return {'default_mode': None}
        return {'default_mode': getattr(mode_param.default, 'value', mode_param.default)}
    except ImportError:
        return {'error': 'stencil_not_importable'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_03_mode_wrap_string():
    """O02: @stencil('wrap') accepts single string mode"""
    try:
        from numba import stencil
        # Try to create a stencil with wrap mode - this should not raise for signature validation
        # We don't execute, just check if decorator construction works
        def dummy_kernel(a):
            return a[0]
        
        # This should work without error
        wrapped = stencil('wrap')(dummy_kernel)
        return {'success': True, 'type': type(wrapped).__name__}
    except Exception as e:
        return {'error': type(e).__name__, 'args': str(e)}


def probe_04_mode_tuple_per_dimension():
    """O03: mode=('wrap', 'nearest') accepts tuple for per-dimension control"""
    try:
        from numba import stencil
        def dummy_kernel(a):
            return a[0]
        
        # This should work without error
        per_dim = stencil(mode=('wrap', 'nearest'))(dummy_kernel)
        return {'success': True, 'type': type(per_dim).__name__}
    except Exception as e:
        return {'error': type(e).__name__, 'args': str(e)}


def probe_05_mode_invalid_string():
    """O04: Invalid mode string raises NumbaValueError"""
    try:
        from numba import stencil
        from numba.core.errors import NumbaValueError
        def dummy_kernel(a):
            return a[0]
        
        try:
            stencil(mode='invalid_mode')(dummy_kernel)
            return {'raised_error': False}
        except NumbaValueError:
            return {'raised_error': True, 'error_type': 'NumbaValueError'}
        except Exception as e:
            return {'raised_error': True, 'error_type': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_06_mode_tuple_length_mismatch():
    """O05: Mode tuple length must match array dimensions (test with 1D array expectation)"""
    try:
        from numba import stencil
        from numba.core.errors import NumbaValueError
        def dummy_kernel(a):
            return a[0]
        
        # For a 1D kernel, mode=(wrap, nearest) should fail (too long)
        try:
            stencil(mode=('wrap', 'nearest'))(dummy_kernel)
            return {'length_mismatch_caught': False}
        except NumbaValueError as e:
            if 'mode' in str(e).lower() and ('length' in str(e).lower() or 'dimension' in str(e).lower()):
                return {'length_mismatch_caught': True, 'error_contains_keywords': True}
            else:
                return {'length_mismatch_caught': True, 'error_contains_keywords': False}
        except Exception as e:
            return {'length_mismatch_caught': True, 'error_type': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_07_mode_reflect_behavior():
    """O06: reflect mode handles out-of-bounds by mirroring without repeating edge"""
    try:
        from numba import stencil
        # Check if reflect is recognized as valid mode
        def dummy_kernel(a):
            return a[0]
        
        try:
            stencil(mode='reflect')(dummy_kernel)
            return {'reflect_supported': True}
        except Exception as e:
            return {'reflect_supported': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_08_mode_symmetric_behavior():
    """O07: symmetric mode handles out-of-bounds by mirroring with repeating edge"""
    try:
        from numba import stencil
        # Check if symmetric is recognized as valid mode
        def dummy_kernel(a):
            return a[0]
        
        try:
            stencil(mode='symmetric')(dummy_kernel)
            return {'symmetric_supported': True}
        except Exception as e:
            return {'symmetric_supported': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_09_mode_constant_default_cval():
    """O08: constant mode uses cval=0 by default"""
    try:
        from numba import stencil
        import inspect
        # Check if cval parameter exists and has default 0
        sig = inspect.signature(stencil)
        cval_param = sig.parameters.get('cval')
        if cval_param is None:
            return {'cval_param_exists': False}
        return {
            'cval_param_exists': True,
            'cval_default': getattr(cval_param.default, 'value', cval_param.default),
            'cval_kind': cval_param.kind.name
        }
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_10_mode_cval_interaction():
    """PRESERVE: cval parameter works alongside mode parameter"""
    try:
        from numba import stencil
        def dummy_kernel(a):
            return a[0]
        
        # Try to use both mode and cval
        try:
            stencil(mode='constant', cval=42)(dummy_kernel)
            return {'cval_and_mode_work_together': True}
        except Exception as e:
            return {'cval_and_mode_work_together': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_11_mode_neighborhood_interaction():
    """PRESERVE: neighborhood parameter works alongside mode parameter"""
    try:
        from numba import stencil
        def dummy_kernel(a):
            return a[0]
        
        # Try to use both mode and neighborhood
        try:
            stencil(mode='wrap', neighborhood=((-1, 1),))(dummy_kernel)
            return {'neighborhood_and_mode_work_together': True}
        except Exception as e:
            return {'neighborhood_and_mode_work_together': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_12_mode_standard_indexing_interaction():
    """PRESERVE: standard_indexing parameter works alongside mode parameter"""
    try:
        from numba import stencil
        def dummy_kernel(a):
            return a[0]
        
        # Try to use both mode and standard_indexing
        try:
            stencil(mode='wrap', standard_indexing=True)(dummy_kernel)
            return {'standard_indexing_and_mode_work_together': True}
        except Exception as e:
            return {'standard_indexing_and_mode_work_together': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_13_mode_reflect_fallback_to_cval():
    """O09: For reflect mode, if reflected index still out of bounds, use cval"""
    try:
        from numba import stencil
        # Check if reflect mode accepts cval parameter
        def dummy_kernel(a):
            return a[0]
        
        try:
            # This should be valid - reflect mode with custom cval
            stencil(mode='reflect', cval=-1)(dummy_kernel)
            return {'reflect_accepts_cval': True}
        except Exception as e:
            return {'reflect_accepts_cval': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_14_mode_symmetric_fallback_to_cval():
    """O10: For symmetric mode, if reflected index still out of bounds, use cval"""
    try:
        from numba import stencil
        # Check if symmetric mode accepts cval parameter
        def dummy_kernel(a):
            return a[0]
        
        try:
            # This should be valid - symmetric mode with custom cval
            stencil(mode='symmetric', cval=-1)(dummy_kernel)
            return {'symmetric_accepts_cval': True}
        except Exception as e:
            return {'symmetric_accepts_cval': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_15_mode_wrap_string_position():
    """O02: @stencil('wrap') places mode in first positional argument position"""
    try:
        from numba import stencil
        import inspect
        sig = inspect.signature(stencil)
        params = list(sig.parameters.values())
        if len(params) >= 1:
            first_param = params[0]
            # Check if first parameter name is 'mode' or if it's a positional-only mode
            return {
                'first_param_name': first_param.name,
                'first_param_kind': first_param.kind.name,
                'first_param_default': getattr(first_param.default, 'value', first_param.default)
            }
        return {'param_count': len(params)}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_16_mode_enum_values():
    """O01: Valid mode values are 'wrap', 'nearest', 'reflect', 'symmetric', 'constant'"""
    try:
        from numba import stencil
        valid_modes = ['wrap', 'nearest', 'reflect', 'symmetric', 'constant']
        results = {}
        for mode in valid_modes:
            try:
                def dummy_kernel(a):
                    return a[0]
                stencil(mode=mode)(dummy_kernel)
                results[mode] = 'accepted'
            except Exception as e:
                results[mode] = f'rejected_{type(e).__name__}'
        return {'valid_modes_test': results}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_17_mode_case_sensitivity():
    """O04: Mode strings are case-sensitive"""
    try:
        from numba import stencil
        from numba.core.errors import NumbaValueError
        def dummy_kernel(a):
            return a[0]
        
        # Test uppercase mode
        try:
            stencil(mode='WRAP')(dummy_kernel)
            return {'uppercase_wrapped': True}
        except NumbaValueError:
            return {'uppercase_wrapped': False, 'case_sensitive': True}
        except Exception as e:
            return {'uppercase_wrapped': False, 'case_sensitive': False, 'error': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_18_mode_none_value():
    """O04: None as mode value raises appropriate error"""
    try:
        from numba import stencil
        from numba.core.errors import NumbaValueError
        def dummy_kernel(a):
            return a[0]
        
        try:
            stencil(mode=None)(dummy_kernel)
            return {'none_mode_accepted': True}
        except NumbaValueError:
            return {'none_mode_accepted': False, 'error_type': 'NumbaValueError'}
        except Exception as e:
            return {'none_mode_accepted': False, 'error_type': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_19_mode_empty_tuple():
    """O05: Empty tuple mode raises appropriate error for dimension mismatch"""
    try:
        from numba import stencil
        from numba.core.errors import NumbaValueError
        def dummy_kernel(a):
            return a[0]
        
        try:
            stencil(mode=())(dummy_kernel)
            return {'empty_tuple_accepted': True}
        except NumbaValueError:
            return {'empty_tuple_accepted': False, 'error_type': 'NumbaValueError'}
        except Exception as e:
            return {'empty_tuple_accepted': False, 'error_type': type(e).__name__}
    except ImportError:
        return {'error': 'import_failed'}
    except Exception as e:
        return {'error': type(e).__name__}


def probe_20_mode_cval_type_validation():
    """PRESERVE: cval parameter type validation remains unchanged"""
    try:
        from numba import stencil
        def dummy_kernel(a):
            return a[0]
        
        # Test with various cval types that should be accepted
        test_vals = [0, 1.0, -5, 3.14]
        results = {}
        for val in test_vals:
            try:
                stencil(cval=val)(dummy_kernel)
                results[str(val)] = 'accepted'
            except Exception as e:
                results[str(val)] = f'rejected_{type(e).__name__}'
        return {'cval_type_tests': results}
    except ImportError:
        return {'error': 'import_failed'}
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
