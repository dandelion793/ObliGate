def probe_01_js_log_to_ui_exists():
    """O03: _js_log_to_ui function exists and has correct signature."""
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    sig = inspect.signature(_js_log_to_ui)
    params = list(sig.parameters.keys())
    return {
        'exists': True,
        'params': params,
        'return_annotation': sig.return_annotation.__name__ if hasattr(sig.return_annotation, '__name__') else str(sig.return_annotation)
    }


def probe_02_javascript_log_message_calls_js_log_to_ui():
    """O06: javascript_log_message calls _js_log_to_ui."""
    from qutebrowser.browser.shared import javascript_log_message
    import inspect
    source = inspect.getsource(javascript_log_message)
    return 'return _js_log_to_ui(' in source or '_js_log_to_ui(' in source


def probe_03_js_log_to_ui_returns_bool():
    """O03: _js_log_to_ui returns bool for basic case."""
    from qutebrowser.browser.shared import _js_log_to_ui
    # We can't call it without config setup, but we can check signature
    import inspect
    sig = inspect.signature(_js_log_to_ui)
    return sig.return_annotation == bool


def probe_04_config_settings_exist():
    """PRESERVE: Original config settings still exist and work."""
    from qutebrowser.config import config
    # Check if original setting is still accessible
    try:
        val = config.cache.get('content.javascript.log_message')
        return {'has_original_setting': val is not None}
    except Exception as e:
        return {'has_original_setting': False, 'error': str(e)}


def probe_05_js_log_to_ui_signature():
    """O03: _js_log_to_ui has correct parameter names."""
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    sig = inspect.signature(_js_log_to_ui)
    params = list(sig.parameters.keys())
    return params == ['level', 'source', 'line', 'msg']


def probe_06_levels_setting_in_config_cache():
    """O01/O02: content.javascript.log_message.levels exists in config cache."""
    from qutebrowser.config import config
    try:
        levels = config.cache.get('content.javascript.log_message.levels')
        return {'levels_exists': levels is not None, 'type': type(levels).__name__}
    except Exception as e:
        return {'levels_exists': False, 'error': str(e)}


def probe_07_excludes_setting_in_config_cache():
    """O01: content.javascript.log_message.excludes exists in config cache."""
    from qutebrowser.config import config
    try:
        excludes = config.cache.get('content.javascript.log_message.excludes')
        return {'excludes_exists': excludes is not None, 'type': type(excludes).__name__}
    except Exception as e:
        return {'excludes_exists': False, 'error': str(e)}


def probe_08_js_log_to_ui_behavior_with_empty_config():
    """O04 [A vs F vs O]: Behavior when levels config is empty vs None vs missing."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import usertypes
    
    # Mock config cache temporarily
    original_cache = config.cache.copy()
    
    try:
        # Test with empty dict
        config.cache['content.javascript.log_message.levels'] = {}
        config.cache['content.javascript.log_message.excludes'] = {}
        
        # This should not crash and should return False for any input
        result = _js_log_to_ui(usertypes.JsLogLevel.error, "test", 1, "test msg")
        return {'empty_levels': result}
    except Exception as e:
        return {'empty_levels_error': str(e)}
    finally:
        config.cache.clear()
        config.cache.update(original_cache)


def probe_09_js_log_to_ui_exclusion_matching():
    """O04 [C vs F vs S]: How exclusions are matched - source pattern vs message pattern order."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import usertypes
    import fnmatch
    
    # We can't execute without proper config, but we can check the logic structure
    # by examining the source code
    import inspect
    source = inspect.getsource(_js_log_to_ui)
    
    # Look for patterns in the source that indicate the matching order
    has_source_then_msg = 'fnmatch.fnmatchcase(source,' in source and 'fnmatch.fnmatchcase(msg,' in source
    has_nested_loops = 'for pattern, levels in' in source and 'for exclude_pattern, exclude_messages in' in source
    
    return {
        'has_source_then_msg': has_source_then_msg,
        'has_nested_loops': has_nested_loops,
        'source_in_excludes_loop': 'fnmatch.fnmatchcase(source, exclude_pattern)' in source,
        'msg_in_excludes_loop': 'fnmatch.fnmatchcase(msg, exclude_msg)' in source or 'fnmatch.fnmatchcase(msg, exclusion)' in source
    }


def probe_10_js_log_to_ui_return_paths():
    """O04 [A vs C vs F vs N]: Different return paths for enabled vs excluded cases."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    import usertypes
    
    source = inspect.getsource(_js_log_to_ui)
    
    # Count return statements and their conditions
    lines = source.split('\n')
    returns = [line.strip() for line in lines if 'return ' in line and not line.strip().startswith('#')]
    
    # Look for specific patterns
    has_enabled_return = 'return True' in source and 'source matches' in source.lower()
    has_excluded_return = 'return False' in source and ('exclusion' in source.lower() or 'exclude' in source.lower())
    
    return {
        'total_returns': len(returns),
        'has_enabled_return': has_enabled_return,
        'has_excluded_return': has_excluded_return,
        'return_statements': returns[:3]  # first few to avoid too much data
    }


def probe_11_javascript_log_message_logic_change():
    """O06 [A vs K vs P]: How javascript_log_message handles the _js_log_to_ui return value."""
    from qutebrowser.browser.shared import javascript_log_message
    import inspect
    
    source = inspect.getsource(javascript_log_message)
    
    # Check if it calls _js_log_to_ui and what it does with the result
    calls_js_log_to_ui = '_js_log_to_ui(' in source
    has_if_check = 'if _js_log_to_ui(' in source
    has_else_logging = 'logger = ' in source and 'logger(' in source
    
    return {
        'calls_js_log_to_ui': calls_js_log_to_ui,
        'has_if_check': has_if_check,
        'has_else_logging': has_else_logging,
        'source_contains_js_log_to_ui': '_js_log_to_ui' in source
    }


def probe_12_js_log_to_ui_none_handling():
    """O04 [S vs U]: How None values in config are handled."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    import usertypes
    
    source = inspect.getsource(_js_log_to_ui)
    
    # Look for None checks
    has_none_check = 'is None' in source or 'if levels_config is None' in source or 'if excludes_config is None' in source
    has_get_with_default = 'config.cache.get(' in source and ', {})' in source
    
    return {
        'has_none_check': has_none_check,
        'has_get_with_default': has_get_with_default,
        'none_check_patterns': [
            'if levels_config is None' in source,
            'if excludes_config is None' in source,
            'config.cache.get(' in source and ', {})' in source
        ]
    }


def probe_13_js_log_to_ui_levels_config_access():
    """O02 [A vs C vs F vs P]: How levels config is accessed - direct vs get."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    
    source = inspect.getsource(_js_log_to_ui)
    
    # Look for different access patterns
    direct_access = "config.cache['content.javascript.log_message.levels']" in source
    get_access = "config.cache.get('content.javascript.log_message.levels'" in source
    
    return {
        'direct_access': direct_access,
        'get_access': get_access,
        'access_pattern': 'direct' if direct_access else 'get' if get_access else 'other'
    }


def probe_14_js_log_to_ui_excludes_config_access():
    """O01 [A vs C vs F vs P]: How excludes config is accessed."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    
    source = inspect.getsource(_js_log_to_ui)
    
    direct_access = "config.cache['content.javascript.log_message.excludes']" in source
    get_access = "config.cache.get('content.javascript.log_message.excludes'" in source
    
    return {
        'direct_access': direct_access,
        'get_access': get_access,
        'access_pattern': 'direct' if direct_access else 'get' if get_access else 'other'
    }


def probe_15_js_log_to_ui_format_string():
    """O05: Format string used for UI messages."""
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    
    source = inspect.getsource(_js_log_to_ui)
    
    # Look for the format string pattern
    has_js_prefix = 'f"JS: ' in source or '"JS: ' in source
    has_bracket_format = '[{source}:{line}]' in source or 'f"[{source}:{line}]"' in source
    
    return {
        'has_js_prefix': has_js_prefix,
        'has_bracket_format': has_bracket_format,
        'format_string_found': has_js_prefix and has_bracket_format
    }


def probe_16_config_data_yml_structure():
    """O01/O02: Check if configdata.yml contains the new settings (via import)."""
    try:
        from qutebrowser.config.configdata import data
        levels_exists = 'content.javascript.log_message.levels' in data
        excludes_exists = 'content.javascript.log_message.excludes' in data
        return {
            'levels_in_configdata': levels_exists,
            'excludes_in_configdata': excludes_exists,
            'total_new_settings': sum([levels_exists, excludes_exists])
        }
    except ImportError:
        return {'configdata_import_failed': True}
    except Exception as e:
        return {'configdata_error': str(e)}


def probe_17_js_log_to_ui_edge_case_empty_excludes():
    """O04 [F vs S vs O]: Behavior with empty excludes list vs None excludes."""
    from qutebrowser.config import config
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    import usertypes
    
    source = inspect.getsource(_js_log_to_ui)
    
    # Look for how empty excludes are handled
    has_empty_check = 'if excludes_config:' in source or 'if excludes_config is not None:' in source
    has_for_loop_over_excludes = 'for pattern, exclusion_patterns in excludes_config.items():' in source
    
    return {
        'has_empty_check': has_empty_check,
        'has_excludes_loop': has_for_loop_over_excludes,
        'excludes_handling': 'explicit_check' if has_empty_check else 'implicit'
    }


def probe_18_javascript_log_message_original_logic_removed():
    """PRESERVE: Original javascript_log_message logic is removed."""
    from qutebrowser.browser.shared import javascript_log_message
    import inspect
    
    source = inspect.getsource(javascript_log_message)
    
    # Original logic had a for loop over config.cache['content.javascript.log_message']
    original_loop_present = "for pattern, levels in config.cache['content.javascript.log_message'].items():" in source
    
    return {
        'original_loop_present': original_loop_present,
        'loop_count': source.count('for pattern, levels in')
    }


def probe_19_js_log_to_ui_docstring_content():
    """O03: Docstring describes the filtering logic correctly."""
    from qutebrowser.browser.shared import _js_log_to_ui
    doc = _js_log_to_ui.__doc__
    
    return {
        'has_levels_mention': 'levels' in doc.lower(),
        'has_excludes_mention': 'excludes' in doc.lower() or 'exclude' in doc.lower(),
        'has_glob_mention': 'glob' in doc.lower(),
        'doc_length': len(doc) if doc else 0
    }


def probe_20_js_log_to_ui_return_type_annotation():
    """O03: Return type annotation is bool."""
    from qutebrowser.browser.shared import _js_log_to_ui
    import inspect
    
    sig = inspect.signature(_js_log_to_ui)
    return_annotation = sig.return_annotation
    
    return {
        'return_annotation': str(return_annotation),
        'is_bool_annotation': return_annotation == bool or str(return_annotation) == 'bool'
    }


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
