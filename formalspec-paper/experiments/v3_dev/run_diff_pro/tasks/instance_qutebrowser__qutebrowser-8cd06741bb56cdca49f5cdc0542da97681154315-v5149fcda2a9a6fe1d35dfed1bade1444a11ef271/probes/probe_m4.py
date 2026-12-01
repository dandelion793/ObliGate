import os
import sys
from typing import Any, Dict, List, Tuple, Optional

# We'll simulate the qutebrowser environment by importing what we can
# and mocking minimal parts needed for probes
try:
    from qutebrowser.config import config
    from qutebrowser.utils import version
    from qutebrowser.browser.webengine import darkmode
except ImportError:
    # Mock minimal required interfaces for probing
    class MockConfig:
        def __init__(self):
            self.val = MockConfigVal()
    
    class MockConfigVal:
        def __init__(self):
            self.colors = MockColors()
    
    class MockColors:
        def __init__(self):
            self.webpage = MockWebpage()
    
    class MockWebpage:
        def __init__(self):
            self.darkmode = MockDarkMode()
    
    class MockDarkMode:
        def __init__(self):
            self.enabled = True
            self.policy = MockPolicy()
    
    class MockPolicy:
        def __init__(self):
            self.images = 'smart'
    
    config = MockConfig()

def probe_01_accepts_smart_simple():
    """O01: The colors.webpage.darkmode.policy.images setting should accept a new value 'smart-simple' that enables simplified image classification on QtWebEngine 6.6 or newer."""
    # Try to set the value - this tests if it's accepted in config validation
    # Since we can't modify real config in probe, we check if the setting exists in known mappings
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return 'smart-simple' in _IMAGE_POLICIES
    except (ImportError, AttributeError):
        return False

def probe_02_smart_emits_policy_2_classifier_0():
    """O02 [A vs D vs G vs K vs O vs V]: On QtWebEngine 6.6+, the 'smart' policy should emit ImagePolicy=2 and ImageClassifierPolicy=0 settings."""
    # Simulate Qt 6.6+ variant and check what settings are generated
    try:
        from qutebrowser.browser.webengine.darkmode import _variant, _DEFINITIONS, _IMAGE_CLASSIFIER_POLICIES, _IMAGE_POLICIES
        from qutebrowser.utils import version
        
        # Mock versions object for Qt 6.6
        class MockVersions:
            webengine = version.VersionNumber(6, 6, 0)
            chromium_major = 115
        
        variant = _variant(MockVersions())
        
        # Check if variant is qt_66
        if hasattr(variant, 'name') and variant.name == 'qt_66':
            # Get definition for qt_66
            definition = _DEFINITIONS.get(variant)
            if definition is not None:
                # Look for ImagePolicy and ImageClassifierPolicy settings
                image_policy_setting = None
                classifier_setting = None
                for switch_name, setting in definition.prefixed_settings():
                    if setting.chromium_key.endswith('ImagePolicy'):
                        image_policy_setting = setting
                    elif setting.chromium_key.endswith('ImageClassifierPolicy'):
                        classifier_setting = setting
                
                # Check if both exist and have correct mappings
                has_image_policy = image_policy_setting is not None and 'smart' in _IMAGE_POLICIES and _IMAGE_POLICIES['smart'] == 2
                has_classifier = (classifier_setting is not None and 
                                'smart' in _IMAGE_CLASSIFIER_POLICIES and 
                                _IMAGE_CLASSIFIER_POLICIES['smart'] == 0)
                
                return {'has_image_policy': has_image_policy, 'has_classifier': has_classifier}
        
        return {'has_image_policy': False, 'has_classifier': False}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_03_smart_simple_emits_policy_2_classifier_1():
    """O02 [D vs G vs K vs O vs V]: On QtWebEngine 6.6+, 'smart-simple' should emit ImagePolicy=2 and ImageClassifierPolicy=1."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_CLASSIFIER_POLICIES, _IMAGE_POLICIES
        return {
            'image_policy_smart_simple': _IMAGE_POLICIES.get('smart-simple'),
            'classifier_policy_smart_simple': _IMAGE_CLASSIFIER_POLICIES.get('smart-simple')
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_04_smart_simple_identical_to_smart_on_old_qt():
    """O03 [A vs I vs Q vs U]: On QtWebEngine 6.5 and older, both 'smart' and 'smart-simple' values should behave identically, emitting only ImagePolicy=2 without any classifier policy setting."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant, _DEFINITIONS, _IMAGE_POLICIES
        from qutebrowser.utils import version
        
        # Mock Qt 6.5 version
        class MockVersions65:
            webengine = version.VersionNumber(6, 5, 0)
            chromium_major = 114
        
        variant = _variant(MockVersions65())
        
        # Check if variant is not qt_66 (should be qt_64 for 6.5)
        if hasattr(variant, 'name') and variant.name != 'qt_66':
            definition = _DEFINITIONS.get(variant)
            if definition is not None:
                # Check if ImageClassifierPolicy setting is present
                has_classifier_setting = False
                for switch_name, setting in definition.prefixed_settings():
                    if 'ImageClassifierPolicy' in setting.chromium_key:
                        has_classifier_setting = True
                        break
                
                return {
                    'variant': variant.name,
                    'has_classifier_setting': has_classifier_setting,
                    'smart_policy_value': _IMAGE_POLICIES.get('smart'),
                    'smart_simple_policy_value': _IMAGE_POLICIES.get('smart-simple')
                }
        
        return {'variant': 'unknown', 'has_classifier_setting': False}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_05_qt_66_variant_detection():
    """O04 [A vs I vs Q vs U]: The Qt version variant detection should include support for QtWebEngine 6.6 to enable proper feature gating."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        from qutebrowser.utils import version
        
        # Test Qt 6.6 detection
        class MockVersions66:
            webengine = version.VersionNumber(6, 6, 0)
            chromium_major = 115
        
        # Test Qt 6.5 detection
        class MockVersions65:
            webengine = version.VersionNumber(6, 5, 0)
            chromium_major = 114
        
        v66 = _variant(MockVersions66())
        v65 = _variant(MockVersions65())
        
        return {
            'qt_66_variant': getattr(v66, 'name', 'unknown'),
            'qt_65_variant': getattr(v65, 'name', 'unknown'),
            'qt_66_is_qt_66': getattr(v66, 'name', '') == 'qt_66',
            'qt_65_is_not_qt_66': getattr(v65, 'name', '') != 'qt_66'
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_06_existing_policies_unchanged():
    """O05: Existing image policy values (always, never, smart) should continue to work unchanged across all Qt versions."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return {
            'always': _IMAGE_POLICIES.get('always'),
            'never': _IMAGE_POLICIES.get('never'),
            'smart': _IMAGE_POLICIES.get('smart')
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_07_documentation_mentions_smart_simple():
    """O06 [A vs G vs H vs M vs P vs T]: Documentation should clearly indicate that smart-simple is only effective on QtWebEngine 6.6+ and behaves like smart on older versions."""
    # Since we can't read the actual asciidoc file in probe, we test if the string appears in docstrings
    try:
        import qutebrowser.browser.webengine.darkmode as dm
        doc = dm.__doc__ or ""
        return {
            'has_smart_simple_in_doc': 'smart-simple' in doc.lower(),
            'has_qt_66_in_doc': 'qt 6.6' in doc.lower() or 'qt66' in doc.lower()
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_08_smart_simple_maps_to_same_image_policy_as_smart():
    """PRESERVE: 'smart-simple' should map to same ImagePolicy value as 'smart' (2) for backward compatibility."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        smart_val = _IMAGE_POLICIES.get('smart')
        smart_simple_val = _IMAGE_POLICIES.get('smart-simple')
        return {
            'smart': smart_val,
            'smart_simple': smart_simple_val,
            'same_value': smart_val == smart_simple_val
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_09_qt_66_in_variant_enum():
    """PRESERVE: Variant enum should contain qt_66 member."""
    try:
        from qutebrowser.browser.webengine.darkmode import Variant
        variants = [v.name for v in Variant]
        return {
            'has_qt_66': 'qt_66' in variants,
            'variants': variants
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_10_qt_66_in_preferred_color_scheme_definitions():
    """PRESERVE: _PREFERRED_COLOR_SCHEME_DEFINITIONS should contain qt_66 key."""
    try:
        from qutebrowser.browser.webengine.darkmode import _PREFERRED_COLOR_SCHEME_DEFINITIONS
        keys = list(_PREFERRED_COLOR_SCHEME_DEFINITIONS.keys())
        qt66_keys = [k for k in keys if hasattr(k, 'name') and k.name == 'qt_66']
        return {
            'has_qt_66_definition': len(qt66_keys) > 0,
            'definition_keys': [k.name if hasattr(k, 'name') else str(k) for k in keys]
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_11_image_classifier_policies_mapping_exists():
    """PRESERVE: _IMAGE_CLASSIFIER_POLICIES mapping should exist for Qt 6.6+ classifier policies."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_CLASSIFIER_POLICIES
        return {
            'exists': True,
            'keys': list(_IMAGE_CLASSIFIER_POLICIES.keys()) if hasattr(_IMAGE_CLASSIFIER_POLICIES, 'keys') else []
        }
    except ImportError:
        return {'exists': False, 'keys': []}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_12_qt_66_definition_exists_in_definitions():
    """PRESERVE: _DEFINITIONS should contain qt_66 key."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        return {
            'has_qt_66_definition': Variant.qt_66 in _DEFINITIONS,
            'definition_keys': [k.name if hasattr(k, 'name') else str(k) for k in _DEFINITIONS.keys()]
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_13_smart_simple_in_darkmode_settings():
    """O01 [D vs G vs K vs O vs V]: Check if 'smart-simple' is included in the _IMAGE_POLICIES mapping."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return 'smart-simple' in _IMAGE_POLICIES
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_14_classifier_policy_values_correct():
    """O02 [D vs G vs K vs O vs V]: Check if classifier policy values are 0 for 'smart' and 1 for 'smart-simple'."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_CLASSIFIER_POLICIES
        return {
            'smart_classifier': _IMAGE_CLASSIFIER_POLICIES.get('smart'),
            'smart_simple_classifier': _IMAGE_CLASSIFIER_POLICIES.get('smart-simple')
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_15_qt_66_variant_returns_correctly():
    """O04 [I vs Q vs U]: Check that _variant returns Variant.qt_66 for Qt 6.6+."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        from qutebrowser.utils import version
        
        class MockVersions66:
            webengine = version.VersionNumber(6, 6, 0)
            chromium_major = 115
        
        result = _variant(MockVersions66())
        return {
            'variant_name': getattr(result, 'name', 'unknown'),
            'is_qt_66': getattr(result, 'name', '') == 'qt_66'
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_16_qt_65_variant_returns_correctly():
    """O03 [I vs Q vs U]: Check that _variant returns non-qt_66 for Qt 6.5."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        from qutebrowser.utils import version
        
        class MockVersions65:
            webengine = version.VersionNumber(6, 5, 0)
            chromium_major = 114
        
        result = _variant(MockVersions65())
        return {
            'variant_name': getattr(result, 'name', 'unknown'),
            'is_not_qt_66': getattr(result, 'name', '') != 'qt_66'
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_17_settings_function_handles_qt_66():
    """O02 [I vs Q vs U]: Check if settings function properly handles Qt 6.6 variant."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings
        from qutebrowser.utils import version
        
        class MockVersions66:
            webengine = version.VersionNumber(6, 6, 0)
            chromium_major = 115
        
        # Try to call settings with Qt 6.6 - this will fail if variant isn't handled
        result = settings(versions=MockVersions66(), special_flags=[])
        return {
            'result_type': type(result).__name__,
            'result_keys': list(result.keys()) if hasattr(result, 'keys') else []
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_18_qt_66_in_definitions_has_classifier_setting():
    """O04 [D vs G vs K vs O vs V]: Check if qt_66 definition includes ImageClassifierPolicy setting."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        from qutebrowser.browser.webengine.darkmode import _Setting
        
        definition = _DEFINITIONS.get(Variant.qt_66)
        if definition is None:
            return {'has_classifier_setting': False}
        
        has_classifier = False
        for switch_name, setting in definition.prefixed_settings():
            if 'ImageClassifierPolicy' in setting.chromium_key:
                has_classifier = True
                break
        
        return {'has_classifier_setting': has_classifier}
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_19_smart_simple_documentation_clarity():
    """O06 [G vs H vs M vs P vs T]: Check if documentation strings mention Qt 6.6 requirement."""
    try:
        import qutebrowser.browser.webengine.darkmode as dm
        doc = dm.__doc__ or ""
        return {
            'mentions_qt_66': '6.6' in doc or 'Qt 6.6' in doc or 'qt66' in doc,
            'mentions_backward_compatibility': 'older' in doc.lower() or 'backward' in doc.lower() or 'fallback' in doc.lower()
        }
    except Exception as e:
        return f"error: {type(e).__name__}"

def probe_20_image_policies_contains_all_required_values():
    """PRESERVE: _IMAGE_POLICIES should contain always, never, smart, and smart-simple."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        required = ['always', 'never', 'smart', 'smart-simple']
        found = {key: key in _IMAGE_POLICIES for key in required}
        return {
            'required_values': required,
            'found': found,
            'all_found': all(found.values())
        }
    except Exception as e:
        return f"error: {type(e).__name__}"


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
