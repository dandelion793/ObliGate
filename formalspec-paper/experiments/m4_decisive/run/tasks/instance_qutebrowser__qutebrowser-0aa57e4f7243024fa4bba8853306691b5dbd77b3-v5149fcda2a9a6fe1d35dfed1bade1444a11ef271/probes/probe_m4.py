"""PROBES for QtWebEngine ≥ 6.4 dark mode threshold change request."""

import copy
import sys
from typing import Any, Dict, List, Optional, Tuple, Union

# We'll import project modules inside each probe function to avoid early failures
# when names don't exist yet in unchanged code


def probe_01_foreground_option_exists():
    """O01: Check if colors.webpage.darkmode.threshold.foreground option is defined and has default=256."""
    try:
        from qutebrowser.config import config
        # Try to get the option's definition (not value) to check existence
        # We can't use config.instance.get() directly because it may fail if option doesn't exist
        # Instead, check if the option is in the config's known options
        if hasattr(config, 'instance') and hasattr(config.instance, '_options'):
            # This is fragile but necessary - we need to observe whether the option exists
            # In real code, we'd use config.val.colors.webpage.darkmode.threshold.foreground
            # But that will raise AttributeError if not defined, which is an observation
            val = config.val.colors.webpage.darkmode.threshold.foreground
            return {'exists': True, 'type': type(val).__name__, 'default': val}
        else:
            return {'exists': False}
    except AttributeError as e:
        if "threshold" in str(e) or "foreground" in str(e):
            return {'exists': False, 'error_attr': str(e)}
        raise
    except Exception as e:
        return {'exists': False, 'error': str(e)}


def probe_02_text_option_maps_to_foreground():
    """O02: Check if setting colors.webpage.darkmode.threshold.text maps to foreground internally."""
    try:
        from qutebrowser.config import config
        # Set text threshold and see if foreground reflects it
        # We need to simulate config setting - but without actually changing global state
        # Instead, observe the mapping logic by checking if both options resolve to same value
        # Since we can't modify config in probe, check if both attributes exist and have same default
        text_val = config.val.colors.webpage.darkmode.threshold.text
        try:
            fg_val = config.val.colors.webpage.darkmode.threshold.foreground
            return {'text_exists': True, 'foreground_exists': True, 'same_default': text_val == fg_val}
        except AttributeError:
            return {'text_exists': True, 'foreground_exists': False}
    except AttributeError as e:
        if "threshold" in str(e) or "text" in str(e):
            return {'text_exists': False, 'error_attr': str(e)}
        raise
    except Exception as e:
        return {'text_exists': False, 'error': str(e)}


def probe_03_qt5152_uses_text_brightness_threshold():
    """O03: In QtWebEngine < 6.4 (e.g., Qt 5.15.2), verify TextBrightnessThreshold is used."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        # Get the qt_515_2 definition and check if it contains TextBrightnessThreshold
        defn = _DEFINITIONS[Variant.qt_515_2]
        text_setting = None
        for setting in defn._settings:
            if setting.option == 'threshold.text':
                text_setting = setting
                break
        if text_setting is None:
            return {'has_text_threshold': False}
        return {
            'has_text_threshold': True,
            'chromium_key': text_setting.chromium_key,
            'option': text_setting.option
        }
    except Exception as e:
        return {'error': str(e)}


def probe_04_qt63_uses_foreground_brightness_threshold():
    """O04: In QtWebEngine ≥ 6.4 (e.g., Qt 6.3), verify ForegroundBrightnessThreshold is used."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        # Get the qt_63 definition and check if it contains ForegroundBrightnessThreshold
        # Note: current code only has threshold.text, so we expect it NOT to be present
        # and instead look for evidence of the new key being used
        defn = _DEFINITIONS[Variant.qt_63]
        found = False
        for setting in defn._settings:
            if setting.option == 'threshold.text':
                if setting.chromium_key == 'ForegroundBrightnessThreshold':
                    found = True
                    break
        return {'uses_foreground_key': found}
    except Exception as e:
        return {'error': str(e)}


def probe_05_version_detection_logic():
    """O05: Verify _variant() function selects correct variant based on WebEngine version."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        from qutebrowser.utils import version, utils
        # Test with versions that should trigger different variants
        # We'll create mock versions objects
        class MockVersions:
            def __init__(self, webengine, chromium_major=None):
                self.webengine = webengine
                self.chromium_major = chromium_major or 90
        
        # Test Qt 5.15.2 (should be qt_515_2)
        v5152 = MockVersions(utils.VersionNumber(5, 15, 2))
        try:
            result5152 = _variant(v5152)
            v5152_ok = result5152 == _variant.__globals__['Variant'].qt_515_2
        except:
            v5152_ok = False
            
        # Test Qt 6.4 (should be qt_63 since no qt_64 variant exists yet)
        v64 = MockVersions(utils.VersionNumber(6, 4))
        try:
            result64 = _variant(v64)
            v64_ok = result64 == _variant.__globals__['Variant'].qt_63
        except:
            v64_ok = False
            
        return {
            'qt5152_variant': str(result5152) if 'result5152' in locals() else 'error',
            'qt64_variant': str(result64) if 'result64' in locals() else 'error',
            'v5152_correct': v5152_ok,
            'v64_correct': v64_ok
        }
    except Exception as e:
        return {'error': str(e)}


def probe_06_settings_generation_with_foreground():
    """O01,O03,O04: Check settings() function includes foreground threshold in output."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        # Create minimal mock versions
        class MockVersions:
            def __init__(self, webengine):
                self.webengine = webengine
                self.chromium_major = 90
        
        # Mock config to have darkmode enabled and foreground set
        # We'll temporarily patch config to test behavior
        original_val = None
        try:
            original_val = config.val.colors.webpage.darkmode.enabled
            config.val.colors.webpage.darkmode.enabled = True
            # Try to set foreground threshold if possible
            try:
                config.val.colors.webpage.darkmode.threshold.foreground = 100
                has_fg = True
            except AttributeError:
                has_fg = False
                
            # Generate settings for Qt 5.15.2
            v5152 = MockVersions(utils.VersionNumber(5, 15, 2))
            result5152 = settings(versions=v5152, special_flags=[])
            
            # Generate settings for Qt 6.4
            v64 = MockVersions(utils.VersionNumber(6, 4))
            result64 = settings(versions=v64, special_flags=[])
            
            return {
                'qt5152_has_text_threshold': any('TextBrightnessThreshold' in kv[0] for kv in result5152.get('dark-mode-settings', [])),
                'qt64_has_foreground_threshold': any('ForegroundBrightnessThreshold' in kv[0] for kv in result64.get('dark-mode-settings', [])),
                'foreground_option_exists': has_fg
            }
        finally:
            if original_val is not None:
                config.val.colors.webpage.darkmode.enabled = original_val
    except Exception as e:
        return {'error': str(e)}


def probe_07_config_option_type_and_default():
    """O01: Verify colors.webpage.darkmode.threshold.foreground is Int with default=256."""
    try:
        from qutebrowser.config import config
        # Check if the option is defined in config schema
        # We'll look for the option in config's internal structures
        if hasattr(config, 'instance') and hasattr(config.instance, '_options'):
            # This is implementation-specific but necessary for observation
            options = config.instance._options
            # Look for the option path
            fg_path = 'colors.webpage.darkmode.threshold.foreground'
            # In real code, this would be in the config definition
            # Since it may not exist, we observe the absence
            found = False
            for opt_name in options.keys():
                if opt_name == fg_path:
                    found = True
                    opt = options[opt_name]
                    return {
                        'found': True,
                        'type': str(type(opt)),
                        'default': getattr(opt, 'default', 'unknown')
                    }
            return {'found': False, 'path': fg_path}
        else:
            return {'config_structure_unknown': True}
    except Exception as e:
        return {'error': str(e)}


def probe_08_text_option_backward_compatibility():
    """O02: Verify colors.webpage.darkmode.threshold.text still works and maps correctly."""
    try:
        from qutebrowser.config import config
        # Check if text option exists and what its default is
        try:
            text_val = config.val.colors.webpage.darkmode.threshold.text
            # If foreground exists, check if they're equal by default
            try:
                fg_val = config.val.colors.webpage.darkmode.threshold.foreground
                same_default = text_val == fg_val
            except AttributeError:
                same_default = None
            return {
                'text_exists': True,
                'text_default': text_val,
                'same_default_as_foreground': same_default
            }
        except AttributeError:
            return {'text_exists': False}
    except Exception as e:
        return {'error': str(e)}


def probe_09_darkmode_settings_contains_threshold():
    """O03,O04: Check actual dark mode settings generation includes threshold key."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings, _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        # Mock versions for testing
        class MockVersions:
            def __init__(self, webengine):
                self.webengine = webengine
                self.chromium_major = 90
        
        # Temporarily enable dark mode and set a threshold
        original_enabled = config.val.colors.webpage.darkmode.enabled
        original_text = None
        try:
            config.val.colors.webpage.darkmode.enabled = True
            # Try to set text threshold
            try:
                original_text = config.val.colors.webpage.darkmode.threshold.text
                config.val.colors.webpage.darkmode.threshold.text = 150
            except AttributeError:
                pass  # text option doesn't exist
            
            # Test Qt 5.15.2
            v5152 = MockVersions(utils.VersionNumber(5, 15, 2))
            result5152 = settings(versions=v5152, special_flags=[])
            
            # Test Qt 6.4
            v64 = MockVersions(utils.VersionNumber(6, 4))
            result64 = settings(versions=v64, special_flags=[])
            
            # Look for threshold keys in results
            def find_threshold_keys(result_dict):
                keys = []
                for switch_name, pairs in result_dict.items():
                    for key, val in pairs:
                        if 'BrightnessThreshold' in key:
                            keys.append((switch_name, key, val))
                return keys
            
            return {
                'qt5152_thresholds': find_threshold_keys(result5152),
                'qt64_thresholds': find_threshold_keys(result64),
                'text_option_set': original_text is not None
            }
        finally:
            config.val.colors.webpage.darkmode.enabled = original_enabled
            if original_text is not None:
                try:
                    config.val.colors.webpage.darkmode.threshold.text = original_text
                except:
                    pass
    except Exception as e:
        return {'error': str(e)}


def probe_10_definition_contains_both_threshold_options():
    """PRESERVE: Verify existing threshold.text setting is still present in definitions."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        # Check that all variants still contain threshold.text setting
        results = {}
        for variant in Variant:
            if variant in _DEFINITIONS:
                defn = _DEFINITIONS[variant]
                has_text = any(setting.option == 'threshold.text' for setting in defn._settings)
                results[str(variant)] = has_text
        return {'all_variants_have_text_threshold': results}
    except Exception as e:
        return {'error': str(e)}


def probe_11_chromium_key_mapping_for_threshold():
    """PRESERVE: Verify TextBrightnessThreshold is still used in older variants."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        # Check qt_515_2 definition specifically
        if Variant.qt_515_2 in _DEFINITIONS:
            defn = _DEFINITIONS[Variant.qt_515_2]
            text_setting = None
            for setting in defn._settings:
                if setting.option == 'threshold.text':
                    text_setting = setting
                    break
            if text_setting:
                return {
                    'qt5152_text_key': text_setting.chromium_key,
                    'is_text_brightness': text_setting.chromium_key == 'TextBrightnessThreshold'
                }
        return {'qt5152_definition_missing': True}
    except Exception as e:
        return {'error': str(e)}


def probe_12_settings_function_signature():
    """PRESERVE: Verify settings() function signature hasn't changed."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings
        import inspect
        sig = inspect.signature(settings)
        params = list(sig.parameters.keys())
        return {
            'has_versions_param': 'versions' in params,
            'has_special_flags_param': 'special_flags' in params,
            'param_count': len(params)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_13_variant_function_exists():
    """PRESERVE: Verify _variant() function exists and is callable."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        # Check it's a function and can be called with basic args
        return {
            'is_callable': callable(_variant),
            'function_name': _variant.__name__
        }
    except Exception as e:
        return {'error': str(e)}


def probe_14_definition_structure_intact():
    """PRESERVE: Verify _Definition class structure hasn't changed."""
    try:
        from qutebrowser.browser.webengine.darkmode import _Definition
        # Check basic attributes exist
        attrs = ['_settings', 'mandatory', 'prefix', '_switch_names']
        present = {attr: hasattr(_Definition, attr) for attr in attrs}
        return {'definition_attrs': present}
    except Exception as e:
        return {'error': str(e)}


def probe_15_settings_generation_returns_dict():
    """PRESERVE: Verify settings() returns dict mapping strings to sequences."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        class MockVersions:
            def __init__(self, webengine):
                self.webengine = webengine
                self.chromium_major = 90
        
        # Minimal call
        try:
            result = settings(versions=MockVersions(utils.VersionNumber(5, 15, 2)), special_flags=[])
            return {
                'return_type': type(result).__name__,
                'is_dict': isinstance(result, dict),
                'keys': list(result.keys()) if isinstance(result, dict) else None,
                'dict_values_types': [type(v).__name__ for v in result.values()] if isinstance(result, dict) else None
            }
        except Exception as inner_e:
            return {'settings_call_failed': str(inner_e)}
    except Exception as e:
        return {'error': str(e)}


def probe_16_config_instance_access():
    """PRESERVE: Verify config.instance.get() pattern still works."""
    try:
        from qutebrowser.config import config
        # Try basic access pattern used in settings()
        try:
            # This should work for existing options
            val = config.instance.get('colors.webpage.bg', fallback='white')
            return {'config_get_works': True, 'fallback_value': val}
        except Exception as inner_e:
            return {'config_get_fails': str(inner_e)}
    except Exception as e:
        return {'error': str(e)}


def probe_17_darkmode_enabled_check():
    """PRESERVE: Verify config.val.colors.webpage.darkmode.enabled access pattern."""
    try:
        from qutebrowser.config import config
        # Check if the enabled attribute path exists
        try:
            val = config.val.colors.webpage.darkmode.enabled
            return {'enabled_path_exists': True, 'value': val}
        except AttributeError:
            return {'enabled_path_missing': True}
    except Exception as e:
        return {'error': str(e)}


def probe_18_webengine_versions_util():
    """PRESERVE: Verify version.WebEngineVersions and utils.VersionNumber exist."""
    try:
        from qutebrowser.utils import version, utils
        # Check classes exist
        versions_exist = hasattr(version, 'WebEngineVersions')
        version_number_exist = hasattr(utils, 'VersionNumber')
        return {
            'WebEngineVersions_class': versions_exist,
            'VersionNumber_class': version_number_exist
        }
    except Exception as e:
        return {'error': str(e)}


def probe_19_settings_generation_with_no_darkmode():
    """PRESERVE: Verify settings() returns empty dict when darkmode is disabled."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        class MockVersions:
            def __init__(self, webengine):
                self.webengine = webengine
                self.chromium_major = 90
        
        # Temporarily disable dark mode
        original_enabled = config.val.colors.webpage.darkmode.enabled
        try:
            config.val.colors.webpage.darkmode.enabled = False
            result = settings(versions=MockVersions(utils.VersionNumber(5, 15, 2)), special_flags=[])
            return {
                'returns_dict': isinstance(result, dict),
                'is_empty': len(result) == 0 if isinstance(result, dict) else 'not_dict',
                'result': result
            }
        finally:
            config.val.colors.webpage.darkmode.enabled = original_enabled
    except Exception as e:
        return {'error': str(e)}


def probe_20_chromium_settings_constant():
    """PRESERVE: Verify _BLINK_SETTINGS constant is defined."""
    try:
        from qutebrowser.browser.webengine.darkmode import _BLINK_SETTINGS
        return {'blink_settings_constant': _BLINK_SETTINGS, 'type': type(_BLINK_SETTINGS).__name__}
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
