"""PROBES for QtWebEngine 6.6 dark-mode image classifier policy exposure."""

import os
import sys
from typing import Any, Dict, List, Tuple, Optional

# We'll import inside each probe to handle missing symbols gracefully


def probe_01_accepts_smart_simple_value() -> bool:
    """O01: The colors.webpage.darkmode.policy.images setting should accept a new value 'smart-simple'."""
    try:
        from qutebrowser.config import config
        # Try to get the option's valid values or validate the value
        # Since we can't mutate config in probe, check if 'smart-simple' is in the allowed values
        # by inspecting the config option definition (if accessible)
        # Fallback: try to set it in a test context - but probes don't assert, so just observe
        # Instead, check if the image policies mapping contains 'smart-simple'
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return 'smart-simple' in _IMAGE_POLICIES
    except (ImportError, AttributeError):
        return False


def probe_02_smart_emits_image_policy_2_and_classifier_0_on_qt66() -> Optional[Dict[str, Any]]:
    """O02: On QtWebEngine 6.6+, 'smart' should emit ImagePolicy=2 and ImageClassifierPolicy=0."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant, _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        # Simulate Qt 6.6 version
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 6, 0),
            chromium_major=115,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        variant = _variant(versions)
        # Check if definition for this variant exists and has ImageClassifierPolicy setting
        # We need to see if the definition includes ImageClassifierPolicy for smart policy
        # Since current code doesn't have it, we check if it would be added
        # Look for presence of ImageClassifierPolicy in definitions or ability to add it
        # Return what we observe about the variant and definitions
        return {
            'variant': variant.name if hasattr(variant, 'name') else str(variant),
            'has_qt_66_variant': hasattr(Variant, 'qt_66'),
            'definitions_keys': list(_DEFINITIONS.keys()) if hasattr(_DEFINITIONS, 'keys') else []
        }
    except Exception as e:
        return {'error': str(e)}


def probe_03_smart_simple_emits_image_policy_2_and_classifier_1_on_qt66() -> Optional[Dict[str, Any]]:
    """O03: On QtWebEngine 6.6+, 'smart-simple' should emit ImagePolicy=2 and ImageClassifierPolicy=1."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant, _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        # Simulate Qt 6.6 version
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 6, 0),
            chromium_major=115,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        variant = _variant(versions)
        return {
            'variant': variant.name if hasattr(variant, 'name') else str(variant),
            'qt_66_supported': versions.webengine >= utils.VersionNumber(6, 6, 0)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_04_smart_and_smart_simple_identical_on_qt65() -> Optional[Dict[str, Any]]:
    """O03: On QtWebEngine 6.5 and older, both 'smart' and 'smart-simple' should behave identically."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant, _DEFINITIONS, Variant
        from qutebrowser.utils import version, utils
        # Simulate Qt 6.5 version
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5, 0),
            chromium_major=114,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        variant = _variant(versions)
        return {
            'variant': variant.name if hasattr(variant, 'name') else str(variant),
            'qt_65_version': versions.webengine == utils.VersionNumber(6, 5, 0),
            'qt_65_or_older': versions.webengine <= utils.VersionNumber(6, 5, 0)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_05_qt_version_variant_detection_includes_qt66() -> bool:
    """O04: The Qt version variant detection should include support for QtWebEngine 6.6."""
    try:
        from qutebrowser.browser.webengine.darkmode import Variant
        # Check if Variant enum has qt_66 member
        return hasattr(Variant, 'qt_66')
    except Exception:
        return False


def probe_06_existing_policies_work_unchanged() -> List[str]:
    """O05: Existing image policy values (always, never, smart) should continue to work unchanged."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return sorted(list(_IMAGE_POLICIES.keys()))
    except Exception:
        return []


def probe_07_darkmode_settings_generation_for_smart_policy() -> Optional[Dict[str, Any]]:
    """O02/O03: Observe settings generation for 'smart' policy across Qt versions."""
    try:
        from qutebrowser.browser.webengine.darkmode import settings, _variant
        from qutebrowser.utils import version, utils
        # Test with Qt 6.6
        versions_66 = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 6, 0),
            chromium_major=115,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        # Test with Qt 6.5
        versions_65 = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 5, 0),
            chromium_major=114,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        # We can't actually call settings without config setup, so observe structure
        return {
            'qt66_variant': _variant(versions_66).name,
            'qt65_variant': _variant(versions_65).name,
            'qt66_ge_66': versions_66.webengine >= utils.VersionNumber(6, 6, 0),
            'qt65_le_65': versions_65.webengine <= utils.VersionNumber(6, 5, 0)
        }
    except Exception as e:
        return {'error': str(e)}


def probe_08_image_classifier_policy_setting_presence() -> bool:
    """O02/O03: Check if ImageClassifierPolicy setting is present in definitions."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
        # Check if any definition contains ImageClassifierPolicy in its settings
        for variant in _DEFINITIONS:
            definition = _DEFINITIONS[variant]
            # Check if any setting has 'ImageClassifierPolicy' in chromium_key
            for setting in definition._settings:  # pylint: disable=protected-access
                if 'ImageClassifierPolicy' in setting.chromium_key:
                    return True
        return False
    except Exception:
        return False


def probe_09_darkmode_variant_detection_logic() -> str:
    """O04: Observe the logic in _variant function for Qt 6.6 detection."""
    try:
        from qutebrowser.browser.webengine.darkmode import _variant
        from qutebrowser.utils import version, utils
        # Get the source of _variant to see if it handles 6.6
        import inspect
        source = inspect.getsource(_variant)
        return '6, 6' in source or 'Qt 6.6' in source or 'webengine >= utils.VersionNumber(6, 6' in source
    except Exception:
        return 'no_source'


def probe_10_config_option_definition_for_images_policy() -> Optional[List[str]]:
    """O01: Check how the config option for images policy is defined."""
    try:
        # Try to access the config option definition
        from qutebrowser.config import config
        # This is fragile but we look for the option's possible values
        # In qutebrowser, config options are defined in config/configdata.py
        # But since we can't import that here reliably, check darkmode module
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return sorted(list(_IMAGE_POLICIES.keys()))
    except Exception:
        return None


def probe_11_documentation_mentions_smart_simple() -> bool:
    """O06: Documentation should clearly indicate that smart-simple is only effective on QtWebEngine 6.6+."""
    try:
        # Check if docstrings mention smart-simple
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        # Look for smart-simple in module docstring
        import qutebrowser.browser.webengine.darkmode as darkmode
        doc = darkmode.__doc__ or ""
        return 'smart-simple' in doc or 'simplified' in doc or 'classifier' in doc
    except Exception:
        return False


def probe_12_qt66_feature_gating_capability() -> bool:
    """O04: Check if feature gating for Qt 6.6 is possible in current code."""
    try:
        from qutebrowser.utils import utils, version
        # Try to create a VersionNumber for 6.6 and compare
        v66 = utils.VersionNumber(6, 6, 0)
        # Check if comparison works
        v65 = utils.VersionNumber(6, 5, 0)
        return v66 > v65
    except Exception:
        return False


def probe_13_preserve_always_never_smart_values() -> bool:
    """PRESERVE: Existing image policy values (always, never, smart) should continue to work unchanged."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return all(k in _IMAGE_POLICIES for k in ['always', 'never', 'smart'])
    except Exception:
        return False


def probe_14_preserve_backward_compatibility() -> bool:
    """PRESERVE: Backward compatibility across all Qt versions must be maintained."""
    try:
        from qutebrowser.browser.webengine.darkmode import Variant
        # Check that existing variants are still present
        return hasattr(Variant, 'qt_515_2') and hasattr(Variant, 'qt_515_3') and hasattr(Variant, 'qt_64')
    except Exception:
        return False


def probe_15_preserve_mandatory_settings() -> bool:
    """PRESERVE: Mandatory settings behavior should remain unchanged."""
    try:
        from qutebrowser.browser.webengine.darkmode import _DEFINITIONS
        # Check that mandatory attribute exists and contains expected keys
        for defn in _DEFINITIONS.values():
            if not hasattr(defn, 'mandatory'):
                return False
            if 'enabled' not in defn.mandatory or 'policy.images' not in defn.mandatory:
                return False
        return True
    except Exception:
        return False


def probe_16_preserve_algorithm_mappings() -> bool:
    """PRESERVE: Algorithm mappings should remain unchanged."""
    try:
        from qutebrowser.browser.webengine.darkmode import _ALGORITHMS, _ALGORITHMS_NEW
        # Check that original mappings are intact
        return ('brightness-rgb' in _ALGORITHMS and 'brightness-rgb' in _ALGORITHMS_NEW)
    except Exception:
        return False


def probe_17_preserve_bool_mappings() -> bool:
    """PRESERVE: Boolean mappings should remain unchanged."""
    try:
        from qutebrowser.browser.webengine.darkmode import _BOOLS, _INT_BOOLS
        return (True in _BOOLS and False in _BOOLS and True in _INT_BOOLS and False in _INT_BOOLS)
    except Exception:
        return False


def probe_18_qt66_variant_in_definitions() -> bool:
    """O04: Check if Variant enum includes qt_66 and if it's used in DEFINITIONS."""
    try:
        from qutebrowser.browser.webengine.darkmode import Variant, _DEFINITIONS
        has_qt66 = hasattr(Variant, 'qt_66')
        if not has_qt66:
            return False
        qt66_variant = Variant.qt_66
        return qt66_variant in _DEFINITIONS
    except Exception:
        return False


def probe_19_image_policy_mapping_extended() -> bool:
    """O01: Check if _IMAGE_POLICIES mapping has been extended with 'smart-simple'."""
    try:
        from qutebrowser.browser.webengine.darkmode import _IMAGE_POLICIES
        return 'smart-simple' in _IMAGE_POLICIES
    except Exception:
        return False


def probe_20_qt66_version_comparison_works() -> bool:
    """O04: Verify that Qt version comparison logic correctly identifies 6.6+."""
    try:
        from qutebrowser.utils import utils, version
        # Create versions for 6.5, 6.6, 6.7
        v65 = utils.VersionNumber(6, 5, 0)
        v66 = utils.VersionNumber(6, 6, 0)
        v67 = utils.VersionNumber(6, 7, 0)
        return v66 >= utils.VersionNumber(6, 6, 0) and v67 >= utils.VersionNumber(6, 6, 0) and not (v65 >= utils.VersionNumber(6, 6, 0))
    except Exception:
        return False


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
