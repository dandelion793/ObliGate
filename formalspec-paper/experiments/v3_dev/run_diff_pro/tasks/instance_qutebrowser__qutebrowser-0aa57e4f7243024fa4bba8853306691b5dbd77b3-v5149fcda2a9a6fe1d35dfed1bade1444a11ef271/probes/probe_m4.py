import sys
import os
from typing import Any, Dict, List, Tuple, Optional

# We'll import qutebrowser modules inside each probe function to avoid early failures
# when modules don't exist in unchanged code or some patches


def probe_01_foreground_option_exists():
    """O01: Check if colors.webpage.darkmode.threshold.foreground option is defined in config.
    
    Returns the option's default value if it exists, else None.
    """
    try:
        from qutebrowser.config import configdata
        # Look for the option in configdata.OPTIONS
        options = getattr(configdata, 'OPTIONS', {})
        opt = options.get('colors.webpage.darkmode.threshold.foreground')
        if opt is not None:
            return opt.get('default')
        return None
    except (ImportError, AttributeError):
        return None


def probe_02_text_option_still_exists():
    """PRESERVE: Check if colors.webpage.darkmode.threshold.text option still exists.
    
    Returns the option's default value if it exists, else None.
    """
    try:
        from qutebrowser.config import configdata
        options = getattr(configdata, 'OPTIONS', {})
        opt = options.get('colors.webpage.darkmode.threshold.text')
        if opt is not None:
            return opt.get('default')
        return None
    except (ImportError, AttributeError):
        return None


def probe_03_foreground_default_value():
    """O01: Check the default value of colors.webpage.darkmode.threshold.foreground.
    
    Returns the default value, expected to be 256.
    """
    try:
        from qutebrowser.config import config
        # Get the default value without changing config state
        val = config.val.colors.webpage.darkmode.threshold.foreground
        return val
    except (AttributeError, ImportError):
        return None


def probe_04_text_to_foreground_mapping():
    """O02: Check if setting colors.webpage.darkmode.threshold.text also sets foreground.
    
    Returns the foreground value after setting text threshold to 100.
    """
    try:
        from qutebrowser.config import config
        # Save original value
        orig_fg = config.val.colors.webpage.darkmode.threshold.foreground
        orig_text = config.val.colors.webpage.darkmode.threshold.text
        
        # Set text threshold
        config.set_obj('colors.webpage.darkmode.threshold.text', 100)
        
        # Read foreground value
        fg_val = config.val.colors.webpage.darkmode.threshold.foreground
        
        # Restore
        config.set_obj('colors.webpage.darkmode.threshold.foreground', orig_fg)
        config.set_obj('colors.webpage.darkmode.threshold.text', orig_text)
        
        return fg_val
    except (AttributeError, ImportError):
        return None


def probe_05_foreground_setting_persists():
    """O01: Check if setting foreground threshold persists and doesn't affect text.
    
    Returns both values after setting foreground to 150.
    """
    try:
        from qutebrowser.config import config
        # Save originals
        orig_fg = config.val.colors.webpage.darkmode.threshold.foreground
        orig_text = config.val.colors.webpage.darkmode.threshold.text
        
        # Set foreground
        config.set_obj('colors.webpage.darkmode.threshold.foreground', 150)
        
        # Read both
        fg_val = config.val.colors.webpage.darkmode.threshold.foreground
        text_val = config.val.colors.webpage.darkmode.threshold.text
        
        # Restore
        config.set_obj('colors.webpage.darkmode.threshold.foreground', orig_fg)
        config.set_obj('colors.webpage.darkmode.threshold.text', orig_text)
        
        return {'foreground': fg_val, 'text': text_val}
    except (AttributeError, ImportError):
        return None


def probe_06_darkmode_settings_for_qt63():
    """O03: Check dark mode settings for QtWebEngine < 6.4 (simulate Qt 6.3).
    
    Returns the chromium key used for foreground threshold when version is 6.3.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        # Simulate QtWebEngine 6.3
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 3),
            chromium_major=94,
            chromium_full='94.0.4606.81'
        )
        
        # Get settings dict
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Look for TextBrightnessThreshold in any switch
        for switch_name, pairs in settings_dict.items():
            for key, value in pairs:
                if key == 'TextBrightnessThreshold':
                    return 'TextBrightnessThreshold'
                if key == 'ForegroundBrightnessThreshold':
                    return 'ForegroundBrightnessThreshold'
        
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_07_darkmode_settings_for_qt64():
    """O04: Check dark mode settings for QtWebEngine >= 6.4 (simulate Qt 6.4).
    
    Returns the chromium key used for foreground threshold when version is 6.4.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        # Simulate QtWebEngine 6.4
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        # Get settings dict
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Look for ForegroundBrightnessThreshold in any switch
        for switch_name, pairs in settings_dict.items():
            for key, value in pairs:
                if key == 'ForegroundBrightnessThreshold':
                    return 'ForegroundBrightnessThreshold'
                if key == 'TextBrightnessThreshold':
                    return 'TextBrightnessThreshold'
        
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_08_variant_detection_qt63():
    """O05: Check variant detection for QtWebEngine 6.3.
    
    Returns the detected variant name.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 3),
            chromium_major=94,
            chromium_full='94.0.4606.81'
        )
        
        variant = darkmode._variant(versions)
        return variant.name
    except (ImportError, AttributeError, Exception):
        return None


def probe_09_variant_detection_qt64():
    """O05: Check variant detection for QtWebEngine 6.4.
    
    Returns the detected variant name.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        variant = darkmode._variant(versions)
        return variant.name
    except (ImportError, AttributeError, Exception):
        return None


def probe_10_threshold_text_in_definition():
    """PRESERVE: Check if threshold.text setting is still present in definitions.
    
    Returns True if qt_515_3 definition contains threshold.text.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        definitions = darkmode._DEFINITIONS
        qt_515_3_def = definitions.get(darkmode.Variant.qt_515_3)
        if qt_515_3_def is None:
            return False
        
        # Check if any setting has option 'threshold.text'
        for switch_name, setting in qt_515_3_def.prefixed_settings():
            if setting.option == 'threshold.text':
                return True
        return False
    except (ImportError, AttributeError, Exception):
        return None


def probe_11_threshold_foreground_in_definition():
    """O01: Check if threshold.foreground setting is present in definitions.
    
    Returns True if qt_64 definition contains threshold.foreground.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        definitions = darkmode._DEFINITIONS
        qt_64_def = definitions.get(darkmode.Variant.qt_64)
        if qt_64_def is None:
            return False
        
        # Check if any setting has option 'threshold.foreground'
        for switch_name, setting in qt_64_def.prefixed_settings():
            if setting.option == 'threshold.foreground':
                return True
        return False
    except (ImportError, AttributeError, Exception):
        return None


def probe_12_settings_with_both_thresholds():
    """O02: Check behavior when both text and foreground thresholds are set.
    
    Returns which value is used in settings output when both are set to different values.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        # Save originals
        orig_fg = config.val.colors.webpage.darkmode.threshold.foreground
        orig_text = config.val.colors.webpage.darkmode.threshold.text
        
        # Set both to different values
        config.set_obj('colors.webpage.darkmode.threshold.foreground', 200)
        config.set_obj('colors.webpage.darkmode.threshold.text', 100)
        
        # Simulate Qt 6.4
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        # Get settings
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Look for ForegroundBrightnessThreshold value
        found_value = None
        for switch_name, pairs in settings_dict.items():
            for key, value in pairs:
                if key == 'ForegroundBrightnessThreshold':
                    found_value = int(value)
                    break
            if found_value is not None:
                break
        
        # Restore
        config.set_obj('colors.webpage.darkmode.threshold.foreground', orig_fg)
        config.set_obj('colors.webpage.darkmode.threshold.text', orig_text)
        
        return found_value
    except (ImportError, AttributeError, Exception):
        return None


def probe_13_settings_with_only_text_set():
    """O02: Check behavior when only text threshold is set (no foreground).
    
    Returns the value used for ForegroundBrightnessThreshold when only text is set.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        # Save originals
        orig_fg = config.val.colors.webpage.darkmode.threshold.foreground
        orig_text = config.val.colors.webpage.darkmode.threshold.text
        
        # Set only text
        config.set_obj('colors.webpage.darkmode.threshold.text', 128)
        # Ensure foreground is unset (if possible)
        try:
            config.set_obj('colors.webpage.darkmode.threshold.foreground', orig_fg)
        except Exception:
            pass
        
        # Simulate Qt 6.4
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        # Get settings
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Look for ForegroundBrightnessThreshold value
        found_value = None
        for switch_name, pairs in settings_dict.items():
            for key, value in pairs:
                if key == 'ForegroundBrightnessThreshold':
                    found_value = int(value)
                    break
            if found_value is not None:
                break
        
        # Restore
        config.set_obj('colors.webpage.darkmode.threshold.foreground', orig_fg)
        config.set_obj('colors.webpage.darkmode.threshold.text', orig_text)
        
        return found_value
    except (ImportError, AttributeError, Exception):
        return None


def probe_14_config_option_type():
    """O01: Check the type specification of the foreground option.
    
    Returns the type info if available, else None.
    """
    try:
        from qutebrowser.config import configdata
        options = getattr(configdata, 'OPTIONS', {})
        opt = options.get('colors.webpage.darkmode.threshold.foreground')
        if opt is not None:
            return opt.get('type', {})
        return None
    except (ImportError, AttributeError):
        return None


def probe_15_preferred_color_scheme_qt64():
    """PRESERVE: Check if preferred color scheme definitions include qt_64.
    
    Returns True if qt_64 is in _PREFERRED_COLOR_SCHEME_DEFINITIONS.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        defs = darkmode._PREFERRED_COLOR_SCHEME_DEFINITIONS
        return darkmode.Variant.qt_64 in defs
    except (ImportError, AttributeError, Exception):
        return None


def probe_16_darkmode_enabled_false():
    """PRESERVE: Check that dark mode settings are empty when disabled.
    
    Returns number of settings entries when darkmode.enabled is False.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        from qutebrowser.config import config
        
        # Save original
        orig_enabled = config.val.colors.webpage.darkmode.enabled
        
        # Disable dark mode
        config.set_obj('colors.webpage.darkmode.enabled', False)
        
        # Simulate Qt 6.4
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        # Get settings
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Count total settings
        total = sum(len(pairs) for pairs in settings_dict.values())
        
        # Restore
        config.set_obj('colors.webpage.darkmode.enabled', orig_enabled)
        
        return total
    except (ImportError, AttributeError, Exception):
        return None


def probe_17_threshold_background_still_works():
    """PRESERVE: Check that background threshold still works as before.
    
    Returns the chromium key used for background threshold in Qt 6.4.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        # Simulate QtWebEngine 6.4
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(6, 4),
            chromium_major=95,
            chromium_full='95.0.4638.69'
        )
        
        # Get settings dict
        settings_dict = darkmode.settings(versions=versions, special_flags=[])
        
        # Look for BackgroundBrightnessThreshold
        for switch_name, pairs in settings_dict.items():
            for key, value in pairs:
                if key == 'BackgroundBrightnessThreshold':
                    return 'BackgroundBrightnessThreshold'
        
        return None
    except (ImportError, AttributeError, Exception):
        return None


def probe_18_increase_text_contrast_still_works():
    """PRESERVE: Check that increase_text_contrast setting is still present.
    
    Returns True if qt_64 definition contains increase_text_contrast.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        definitions = darkmode._DEFINITIONS
        qt_64_def = definitions.get(darkmode.Variant.qt_64)
        if qt_64_def is None:
            return False
        
        # Check if any setting has option 'increase_text_contrast'
        for switch_name, setting in qt_64_def.prefixed_settings():
            if setting.option == 'increase_text_contrast':
                return True
        return False
    except (ImportError, AttributeError, Exception):
        return None


def probe_19_settings_with_unsupported_version():
    """O05: Check variant detection for unsupported Qt version (e.g., 5.15.1).
    
    Returns the variant name for Qt 5.15.1.
    """
    try:
        from qutebrowser.browser.webengine import darkmode
        from qutebrowser.utils import version, utils
        
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 1),
            chromium_major=87,
            chromium_full='87.0.4280.141'
        )
        
        variant = darkmode._variant(versions)
        return variant.name
    except (ImportError, AttributeError, Exception):
        return None


def probe_20_foreground_threshold_range():
    """O01: Check if foreground threshold has min/max validation.
    
    Returns the min and max values from type spec if available.
    """
    try:
        from qutebrowser.config import configdata
        options = getattr(configdata, 'OPTIONS', {})
        opt = options.get('colors.webpage.darkmode.threshold.foreground')
        if opt is not None:
            t = opt.get('type', {})
            return {'minval': t.get('minval'), 'maxval': t.get('maxval')}
        return None
    except (ImportError, AttributeError):
        return None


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
