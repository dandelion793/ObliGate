def probe_01_exceptioninfo_getrepr_chain_default():
    """O01: ExceptionInfo.getrepr should include chained exceptions when chain=True (default)"""
    import sys
    from _pytest._code.code import ExceptionInfo, FormattedExcinfo
    
    # Create a chained exception: ValueError(11) -> ValueError(12) from e1 -> ValueError(13) from e2
    try:
        try:
            raise ValueError(11)
        except Exception as e1:
            raise ValueError(12) from e1
    except Exception as e2:
        try:
            raise ValueError(13) from e2
        except Exception:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            # Call getrepr with default chain=True
            repr_obj = exc_info_obj.getrepr()
            # Return whether the repr contains chained exception markers
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'has_cause_message': 'direct cause' in tb_str.lower() or 'the above exception was the direct cause' in tb_str.lower(),
                    'has_context_message': 'during handling' in tb_str.lower(),
                    'has_multiple_exceptions': tb_str.count('ValueError') >= 3
                }
            return {'error': 'no reprtraceback attribute'}
    return {'error': 'no exception occurred'}

def probe_02_exceptioninfo_getrepr_chain_false():
    """O03: ExceptionInfo.getrepr should preserve existing behavior when chain=False"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        raise ValueError(42)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        # Call getrepr with chain=False
        repr_obj = exc_info_obj.getrepr(chain=False)
        if hasattr(repr_obj, 'reprtraceback'):
            tb_str = str(repr_obj.reprtraceback)
            # Should only show the final exception, not chained ones
            return {
                'contains_only_final': 'ValueError: 42' in tb_str and 'direct cause' not in tb_str.lower() and 'during handling' not in tb_str.lower(),
                'exception_count': tb_str.count('ValueError')
            }
        return {'error': 'no reprtraceback attribute'}
    return {'error': 'no exception occurred'}

def probe_03_formattedexcinfo_repr_excinfo_chain_true():
    """O02: FormattedExcinfo.repr_excinfo should format chained exceptions with appropriate messages when chain=True"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    try:
        try:
            raise ValueError(11)
        except Exception as e1:
            raise ValueError(12) from e1
    except Exception as e2:
        try:
            raise ValueError(13) from e2
        except Exception:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            formatter = FormattedExcinfo()
            repr_obj = formatter.repr_excinfo(exc_info_obj, chain=True)
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'has_cause_phrase': any(phrase in tb_str for phrase in [
                        'The above exception was the direct cause',
                        'direct cause of the following exception'
                    ]),
                    'has_context_phrase': False,  # This chain uses only __cause__
                    'line_count': len(tb_str.split('\n'))
                }
            return {'error': 'no reprtraceback attribute'}
    return {'error': 'no exception occurred'}

def probe_04_formattedexcinfo_repr_excinfo_chain_true_context():
    """O06: FormattedExcinfo should distinguish between __cause__ and __context__"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    try:
        try:
            raise ValueError(21)
        except Exception:
            raise ValueError(22)  # This creates __context__, not __cause__
    except Exception:
        try:
            raise ValueError(23)
        except Exception:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            formatter = FormattedExcinfo()
            repr_obj = formatter.repr_excinfo(exc_info_obj, chain=True)
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'has_context_phrase': any(phrase in tb_str for phrase in [
                        'During handling of the above exception',
                        'another exception occurred'
                    ]),
                    'has_cause_phrase': False,  # No __cause__ in this chain
                    'line_count': len(tb_str.split('\n'))
                }
            return {'error': 'no reprtraceback attribute'}
    return {'error': 'no exception occurred'}

def probe_05_exceptioninfo_getrepr_chain_parameter_preserved():
    """O05: Exception serialization should preserve the chain parameter value"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        raise ValueError(99)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        # Check if getrepr accepts chain parameter and preserves it
        try:
            repr_true = exc_info_obj.getrepr(chain=True)
            repr_false = exc_info_obj.getrepr(chain=False)
            # Both should be callable without error
            return {
                'chain_true_callable': hasattr(repr_true, 'reprtraceback'),
                'chain_false_callable': hasattr(repr_false, 'reprtraceback'),
                'both_exist': repr_true is not None and repr_false is not None
            }
        except TypeError as e:
            return {'error': f'type error: {str(e)}', 'has_chain_param': 'chain' in str(e)}
    return {'error': 'no exception occurred'}

def probe_06_xdist_serialization_includes_chained():
    """O04: xdist plugin should serialize exception information including chained exceptions"""
    # Since we can't run xdist directly in probe, check if the serialization mechanism
    # would include chained info by examining ExceptionInfo's serialization attributes
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        try:
            raise ValueError(11)
        except Exception as e1:
            raise ValueError(12) from e1
    except Exception as e2:
        try:
            raise ValueError(13) from e2
        except Exception:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            # Check if ExceptionInfo has attributes that would support chained serialization
            return {
                'has_excinfo_attr': hasattr(exc_info_obj, '_excinfo'),
                'has_chain_support': hasattr(exc_info_obj, 'getrepr') and 
                                   'chain' in str(ExceptionInfo.getrepr.__code__.co_varnames),
                'exc_type': exc_info_obj.type.__name__,
                'exc_value': str(exc_info_obj.value)
            }
    return {'error': 'no exception occurred'}

def probe_07_formattedexcinfo_handles_python3_chaining():
    """O06: FormattedExcinfo should handle Python 3 exception chaining semantics correctly"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    # Test mixed chain: __cause__ and __context__ in same hierarchy
    try:
        try:
            raise ValueError(1)
        except Exception as e1:
            # This creates __context__
            try:
                raise TypeError(2)
            except Exception as e2:
                # This creates __cause__
                raise ValueError(3) from e2
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        formatter = FormattedExcinfo()
        try:
            repr_obj = formatter.repr_excinfo(exc_info_obj, chain=True)
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'has_both_markers': ('direct cause' in tb_str.lower() and 
                                       'during handling' in tb_str.lower()),
                    'marker_count': tb_str.lower().count('direct cause') + 
                                  tb_str.lower().count('during handling')
                }
            return {'error': 'no reprtraceback'}
        except Exception as e:
            return {'error': f'formatter failed: {str(e)}'}
    return {'error': 'no exception occurred'}

def probe_08_exceptioninfo_getrepr_chain_none_handling():
    """PRESERVE: ExceptionInfo.getrepr should handle None chain parameter gracefully"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        raise ValueError(42)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        # Test with chain=None - should not crash, should behave like default
        try:
            repr_obj = exc_info_obj.getrepr(chain=None)
            return {
                'accepts_none': True,
                'has_reprtraceback': hasattr(repr_obj, 'reprtraceback')
            }
        except TypeError:
            return {'accepts_none': False}
    return {'error': 'no exception occurred'}

def probe_09_formattedexcinfo_repr_excinfo_no_chain_param():
    """PRESERVE: FormattedExcinfo.repr_excinfo should work without explicit chain parameter"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    try:
        raise ValueError(42)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        formatter = FormattedExcinfo()
        try:
            # Call without chain parameter - should use default
            repr_obj = formatter.repr_excinfo(exc_info_obj)
            return {
                'no_chain_param_works': hasattr(repr_obj, 'reprtraceback'),
                'default_behavior': True
            }
        except TypeError as e:
            return {'error': f'no chain param: {str(e)}'}
    return {'error': 'no exception occurred'}

def probe_10_exceptioninfo_getrepr_preserves_other_params():
    """PRESERVE: ExceptionInfo.getrepr should preserve other parameters (showlocals, style, etc.)"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        raise ValueError(42)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        try:
            # Test with other parameters alongside chain
            repr_obj = exc_info_obj.getrepr(chain=True, showlocals=True, style="short")
            return {
                'other_params_accepted': hasattr(repr_obj, 'reprtraceback'),
                'showlocals_effective': hasattr(repr_obj, 'showlocals') or 'showlocals' in str(repr_obj)
            }
        except TypeError as e:
            return {'error': f'other params failed: {str(e)}'}
    return {'error': 'no exception occurred'}

def probe_11_formattedexcinfo_repr_excinfo_chain_false():
    """O02: FormattedExcinfo.repr_excinfo should omit chained exceptions when chain=False"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    try:
        try:
            raise ValueError(11)
        except Exception as e1:
            raise ValueError(12) from e1
    except Exception as e2:
        try:
            raise ValueError(13) from e2
        except Exception:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            formatter = FormattedExcinfo()
            repr_obj = formatter.repr_excinfo(exc_info_obj, chain=False)
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'no_cause_phrases': 'direct cause' not in tb_str.lower(),
                    'no_context_phrases': 'during handling' not in tb_str.lower(),
                    'only_final_exception': tb_str.count('ValueError') == 1
                }
            return {'error': 'no reprtraceback attribute'}
    return {'error': 'no exception occurred'}

def probe_12_exceptioninfo_chain_parameter_signature():
    """O01: ExceptionInfo.getrepr should have chain parameter in its signature"""
    from _pytest._code.code import ExceptionInfo
    import inspect
    
    sig = inspect.signature(ExceptionInfo.getrepr)
    params = list(sig.parameters.keys())
    return {
        'has_chain_param': 'chain' in params,
        'chain_default': sig.parameters.get('chain', {}).default is True,
        'param_position': params.index('chain') if 'chain' in params else -1
    }

def probe_13_formattedexcinfo_chain_parameter_signature():
    """O02: FormattedExcinfo.repr_excinfo should have chain parameter in its signature"""
    from _pytest._code.code import FormattedExcinfo
    import inspect
    
    sig = inspect.signature(FormattedExcinfo.repr_excinfo)
    params = list(sig.parameters.keys())
    return {
        'has_chain_param': 'chain' in params,
        'chain_default': sig.parameters.get('chain', {}).default is True,
        'param_position': params.index('chain') if 'chain' in params else -1
    }

def probe_14_exceptioninfo_getrepr_with_empty_chain():
    """O03: ExceptionInfo.getrepr with chain=False should work with simple exceptions"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        raise RuntimeError("simple")
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        repr_obj = exc_info_obj.getrepr(chain=False)
        if hasattr(repr_obj, 'reprtraceback'):
            tb_str = str(repr_obj.reprtraceback)
            return {
                'simple_exception_works': 'RuntimeError' in tb_str and 'simple' in tb_str,
                'no_chain_markers': 'direct cause' not in tb_str.lower() and 'during handling' not in tb_str.lower()
            }
        return {'error': 'no reprtraceback'}
    return {'error': 'no exception occurred'}

def probe_15_formattedexcinfo_repr_excinfo_with_context_only():
    """O06: FormattedExcinfo should correctly handle __context__ without __cause__"""
    import sys
    from _pytest._code.code import FormattedExcinfo, ExceptionInfo
    
    try:
        raise ValueError(100)
    except ValueError:
        # This creates __context__ for the next exception
        try:
            raise TypeError(200)
        except TypeError:
            exc_info = sys.exc_info()
            exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
            formatter = FormattedExcinfo()
            repr_obj = formatter.repr_excinfo(exc_info_obj, chain=True)
            if hasattr(repr_obj, 'reprtraceback'):
                tb_str = str(repr_obj.reprtraceback)
                return {
                    'context_only_has_phrase': 'during handling' in tb_str.lower(),
                    'context_only_no_cause': 'direct cause' not in tb_str.lower()
                }
            return {'error': 'no reprtraceback'}
    return {'error': 'no exception occurred'}

def probe_16_exceptioninfo_getrepr_chain_true_vs_false_diff():
    """O01/O03: getrepr with chain=True vs chain=False should produce different output"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        try:
            raise ValueError(1)
        except Exception:
            raise ValueError(2)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        repr_true = exc_info_obj.getrepr(chain=True)
        repr_false = exc_info_obj.getrepr(chain=False)
        
        if hasattr(repr_true, 'reprtraceback') and hasattr(repr_false, 'reprtraceback'):
            tb_true = str(repr_true.reprtraceback)
            tb_false = str(repr_false.reprtraceback)
            return {
                'different_length': len(tb_true) != len(tb_false),
                'true_has_more_lines': len(tb_true.split('\n')) > len(tb_false.split('\n')),
                'false_has_only_final': tb_false.count('ValueError') == 1
            }
        return {'error': 'missing reprtraceback'}
    return {'error': 'no exception occurred'}

def probe_17_formattedexcinfo_repr_excinfo_edge_case_none():
    """PRESERVE: FormattedExcinfo.repr_excinfo should handle edge cases gracefully"""
    from _pytest._code.code import FormattedExcinfo
    
    formatter = FormattedExcinfo()
    # Test with minimal inputs - should not crash
    try:
        # Pass None values where possible
        result = formatter.repr_excinfo(None, chain=True)
        return {'handles_none': False, 'result': str(result)}
    except (TypeError, ValueError):
        return {'handles_none': True, 'exception_type': 'TypeError/ValueError'}
    except Exception as e:
        return {'handles_none': False, 'other_exception': type(e).__name__}

def probe_18_exceptioninfo_getrepr_preserves_showlocals():
    """PRESERVE: ExceptionInfo.getrepr should preserve showlocals behavior regardless of chain"""
    import sys
    from _pytest._code.code import ExceptionInfo
    
    try:
        x = 42
        raise ValueError(x)
    except Exception:
        exc_info = sys.exc_info()
        exc_info_obj = ExceptionInfo.from_exc_info(exc_info)
        try:
            repr_obj = exc_info_obj.getrepr(chain=True, showlocals=True)
            return {
                'showlocals_works_with_chain': hasattr(repr_obj, 'showlocals') or 
                                            'x = 42' in str(repr_obj) or 
                                            '42' in str(repr_obj)
            }
        except Exception:
            return {'showlocals_works_with_chain': False}
    return {'error': 'no exception occurred'}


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
