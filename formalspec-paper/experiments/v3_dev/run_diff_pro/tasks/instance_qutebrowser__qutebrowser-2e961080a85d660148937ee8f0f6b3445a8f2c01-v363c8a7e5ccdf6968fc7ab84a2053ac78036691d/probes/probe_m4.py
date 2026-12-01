import argparse
import sys
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

# We'll import qutebrowser modules inside each probe function to avoid ImportError
# when running against unchanged code or patches that haven't introduced the modules yet


def probe_01_config_type():
    """PRESERVE: qt.workarounds.disable_accelerated_2d_canvas should be configurable as a string with valid values.
    
    This probe checks whether the config system recognizes the setting as a string type
    with the expected valid values. It observes the config's type information without
    requiring the full configdata.yml parsing logic.
    """
    try:
        from qutebrowser.config import config
        # Try to get the setting's type info if available
        # In unchanged code, this would be Bool; in patched code, it should be String
        # We'll check what the config instance returns for this setting's type
        # Since we can't access configdata directly, we'll try to see if the setting exists
        # and what its default value is
        setting = config.instance.get_opt('qt.workarounds.disable_accelerated_2d_canvas')
        return {
            'exists': True,
            'default': getattr(setting, 'default', None),
            'type_name': getattr(setting, 'type', None).__class__.__name__ if hasattr(setting, 'type') else None
        }
    except Exception as e:
        return {'exists': False, 'error': str(e)}


def probe_02_qtwebengine_args_signature():
    """O06: _qtwebengine_settings_args should accept versions, namespace, and special_flags.
    
    This probe attempts to call _qtwebengine_settings_args with the expected signature
    and observes whether it accepts the parameters without error.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        # Try to inspect the function signature
        import inspect
        sig = inspect.signature(_qtwebengine_settings_args)
        params = list(sig.parameters.keys())
        return {
            'has_versions': 'versions' in params,
            'has_namespace': 'namespace' in params,
            'has_special_flags': 'special_flags' in params,
            'param_count': len(params)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_03_always_value():
    """O03: The value "always" should yield "--disable-accelerated-2d-canvas".
    
    This probe sets the config to "always" and observes what arguments are generated.
    """
    try:
        # Set up minimal mock config and call the args function
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        
        # Create a minimal namespace
        namespace = argparse.Namespace()
        
        # Mock versions object - we need something that has webengine and chromium_major attributes
        class MockVersions:
            def __init__(self):
                self.webengine = None
                self.chromium_major = None
        
        versions = MockVersions()
        special_flags = []
        
        # Temporarily set config value
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'always')
            
            # Call the function and collect results
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_04_never_value():
    """O04: The value "never" should yield nothing (None).
    
    This probe sets the config to "never" and observes what arguments are generated.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        
        namespace = argparse.Namespace()
        
        class MockVersions:
            def __init__(self):
                self.webengine = None
                self.chromium_major = None
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'never')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_05_auto_callable():
    """O05: The value "auto" should be a callable that returns "always" on Qt 6 when Chromium major < 111.
    
    This probe checks whether the "auto" value in _WEBENGINE_SETTINGS is callable.
    """
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        auto_value = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto']
        return {
            'is_callable': callable(auto_value),
            'type': type(auto_value).__name__
        }
    except Exception as e:
        return {'error': str(e)}


def probe_06_qtwebengine_args_delegation():
    """O01: _qtwebengine_args should delegate to _qtwebengine_settings_args with versions, namespace, special_flags.
    
    This probe inspects the _qtwebengine_args function to see if it calls _qtwebengine_settings_args
    with the expected parameters.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import inspect
        # Get source to check the call pattern
        source = inspect.getsource(_qtwebengine_args)
        # Look for the call pattern
        has_versions = 'versions,' in source or 'versions)' in source
        has_namespace = 'namespace,' in source or 'namespace)' in source
        has_special_flags = 'special_flags,' in source or 'special_flags)' in source
        return {
            'has_versions_param': has_versions,
            'has_namespace_param': has_namespace,
            'has_special_flags_param': has_special_flags,
            'source_contains_call': '_qtwebengine_settings_args(' in source
        }
    except Exception as e:
        return {'error': str(e)}


def probe_07_auto_behavior_qt6_chromium110():
    """O05 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    auto should return "always" on Qt 6 with Chromium major < 111.
    
    This probe tests the auto behavior with a mocked Qt 6 and Chromium 110.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        # Mock versions for Qt 6, Chromium 110
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = 110
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_08_auto_behavior_qt6_chromium111():
    """O05 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    auto should return "never" on Qt 6 with Chromium major >= 111.
    
    This probe tests the auto behavior with a mocked Qt 6 and Chromium 111.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        # Mock versions for Qt 6, Chromium 111
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = 111
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_09_auto_behavior_qt5():
    """O05 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    auto should return "never" on Qt 5.
    
    This probe tests the auto behavior with a mocked Qt 5.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        # Mock versions for Qt 5
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(5, 15, 2)
                self.chromium_major = 90
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_10_chromium_major_none():
    """O05 [B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    auto should handle None chromium_major gracefully (return "never").
    
    This probe tests the auto behavior with None chromium_major.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        # Mock versions with None chromium_major
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = None
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_11_webengine_settings_structure():
    """O02: _WEBENGINE_SETTINGS entry should support "always", "never", "auto".
    
    This probe examines the structure of the _WEBENGINE_SETTINGS dictionary.
    """
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        setting = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']
        keys = list(setting.keys())
        return {
            'keys': sorted(keys),
            'always_present': 'always' in keys,
            'never_present': 'never' in keys,
            'auto_present': 'auto' in keys,
            'has_callable_auto': callable(setting.get('auto'))
        }
    except Exception as e:
        return {'error': str(e)}


def probe_12_qtwebengine_args_call():
    """O01 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    _qtwebengine_args should call _qtwebengine_settings_args with correct parameters.
    
    This probe attempts to call _qtwebengine_args and observe if it succeeds with the new signature.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import argparse
        from qutebrowser.utils import version
        
        # Create minimal objects
        namespace = argparse.Namespace()
        
        # Mock versions
        class MockVersions:
            def __init__(self):
                self.webengine = version.utils.VersionNumber(6, 5)
                self.chromium_major = 110
        
        versions = MockVersions()
        special_flags = []
        
        # Try to call with new signature
        args = list(_qtwebengine_args(versions, namespace, special_flags))
        return {'success': True, 'arg_count': len(args)}
    except TypeError as e:
        if 'takes' in str(e) and ('3' in str(e) or '4' in str(e)):
            return {'success': False, 'error_type': 'wrong_arity', 'message': str(e)}
        return {'success': False, 'error_type': 'type_error', 'message': str(e)}
    except Exception as e:
        return {'success': False, 'error_type': 'other', 'message': str(e)}


def probe_13_preset_default():
    """PRESERVE: The default value should be "auto" in patched versions, "true" in unchanged.
    
    This probe checks what the default value is for the setting.
    """
    try:
        from qutebrowser.config import config
        setting = config.instance.get_opt('qt.workarounds.disable_accelerated_2d_canvas')
        default = getattr(setting, 'default', None)
        return {'default': default}
    except Exception as e:
        return {'error': str(e)}


def probe_14_configdata_yml_presence():
    """PRESERVE: configdata.yml should define the setting with string type and valid values.
    
    This probe tries to access the config data structure if available.
    """
    try:
        # Try to import configdata module if it exists
        from qutebrowser.config import configdata
        # This is a bit fragile but we'll try to get the setting definition
        if hasattr(configdata, 'DATA'):
            setting_data = configdata.DATA.get('qt.workarounds.disable_accelerated_2d_canvas', {})
            return {
                'exists': True,
                'type': setting_data.get('type'),
                'default': setting_data.get('default')
            }
        return {'exists': False}
    except ImportError:
        return {'exists': False, 'import_error': True}
    except Exception as e:
        return {'error': str(e)}


def probe_15_unexpected_config_value():
    """O02 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    Should handle unexpected config values gracefully (not crash).
    
    This probe tests behavior with an invalid config value.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = 110
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'invalid_value')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args, 'success': True}
        except KeyError:
            return {'success': False, 'error': 'KeyError'}
        except Exception as e:
            return {'success': False, 'error': type(e).__name__}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_16_qtwebengine_settings_args_return():
    """O08: If resolved value is not callable and not None, should yield it directly.
    
    This probe tests the direct yielding behavior with a non-callable value.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = 110
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'always')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_17_qtwebengine_settings_args_callable_handling():
    """O07: If resolved value is callable, should call it and use returned value as key.
    
    This probe tests the callable handling logic by checking if auto works correctly.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_settings_args
        from qutebrowser.config import config
        import argparse
        from qutebrowser.utils import utils
        
        namespace = argparse.Namespace()
        
        class MockVersions:
            def __init__(self):
                self.webengine = utils.VersionNumber(6, 5)
                self.chromium_major = 110
        
        versions = MockVersions()
        special_flags = []
        
        original_value = None
        try:
            original_value = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
            config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
            
            args = list(_qtwebengine_settings_args(versions, namespace, special_flags))
            return {'args': args}
        finally:
            if original_value is not None:
                config.instance.set_obj('qt.workarounds.disable_accelerated_2d_canvas', original_value)
                
    except Exception as e:
        return {'error': str(e)}


def probe_18_version_number_comparison():
    """O05 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    Different patches use different ways to check Qt version (machinery.IS_QT6 vs versions.webengine >= 6).
    
    This probe tests which version checking method is used by examining the auto callable.
    """
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        auto_func = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto']
        if not callable(auto_func):
            return {'callable': False}
        
        # Try to get source of the callable
        import inspect
        try:
            source = inspect.getsource(auto_func)
            uses_machinery = 'machinery.IS_QT6' in source or 'machinery.IS_QT5' in source
            uses_version_number = 'VersionNumber' in source or '>= utils.VersionNumber' in source or '>= version.utils.VersionNumber' in source
            return {
                'uses_machinery': uses_machinery,
                'uses_version_number': uses_version_number,
                'source_length': len(source)
            }
        except (OSError, TypeError):
            # Can't get source, try other inspection
            return {'callable': True, 'source_unavailable': True}
    except Exception as e:
        return {'error': str(e)}


def probe_19_chromium_major_check():
    """O05 [A vs B vs E vs I vs M vs P vs Q vs R vs S vs T vs U]: 
    Different patches handle chromium_major None differently (some check is not None, some don't).
    
    This probe tests the None handling by examining the auto callable's source.
    """
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        auto_func = _WEBENGINE_SETTINGS['qt.workarounds.disable_accelerated_2d_canvas']['auto']
        if not callable(auto_func):
            return {'callable': False}
        
        import inspect
        try:
            source = inspect.getsource(auto_func)
            has_chromium_check = 'chromium_major is not None' in source or 'chromium_major is None' in source
            has_direct_access = 'chromium_major < 111' in source and 'chromium_major is not None' not in source
            return {
                'has_explicit_none_check': 'chromium_major is not None' in source,
                'has_direct_access': has_direct_access,
                'source_snippet': source[:200] if len(source) > 200 else source
            }
        except (OSError, TypeError):
            return {'callable': True, 'source_unavailable': True}
    except Exception as e:
        return {'error': str(e)}


def probe_20_webengine_settings_dict_type():
    """O02 [D vs G vs O vs U]: Some patches change _WEBENGINE_SETTINGS type annotation to Dict[str, ...].
    
    This probe checks the type annotation of _WEBENGINE_SETTINGS if accessible.
    """
    try:
        from qutebrowser.config.qtargs import _WEBENGINE_SETTINGS
        # Check the actual type of the dict
        return {
            'type': type(_WEBENGINE_SETTINGS).__name__,
            'key_types': [type(k).__name__ for k in list(_WEBENGINE_SETTINGS.keys())[:3]],
            'setting_keys': list(_WEBENGINE_SETTINGS.keys())
        }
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
