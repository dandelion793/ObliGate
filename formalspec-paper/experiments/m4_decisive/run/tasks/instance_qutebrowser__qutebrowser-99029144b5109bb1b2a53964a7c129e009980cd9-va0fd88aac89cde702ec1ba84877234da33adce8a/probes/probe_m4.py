"""PROBES for QtWebEngine 6.7+ dark mode runtime configuration change request."""

import enum
import sys
from typing import Any, Dict, List, Optional, Tuple, Union

# We'll import project modules inside each probe function to avoid ImportError when they don't exist yet


def probe_01_variant_enum_has_qt_67():
    """O01: Variant enum contains qt_67 member."""
    from qutebrowser.browser.webengine.darkmode import Variant
    return 'qt_67' in [v.name for v in Variant]


def probe_02_definitions_has_qt_67_entry():
    """O02: _DEFINITIONS mapping contains qt_67 key derived from qt_66 with enabled setting removed."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_67 not in _DEFINITIONS:
        return False
    # Check it's derived from qt_66
    qt66_def = _DEFINITIONS[Variant.qt_66]
    qt67_def = _DEFINITIONS[Variant.qt_67]
    # Should have same settings except 'enabled' is missing
    qt66_settings = [s.option for s in qt66_def._settings]
    qt67_settings = [s.option for s in qt67_def._settings]
    return 'enabled' not in qt67_settings and 'enabled' in qt66_settings


def probe_03_definition_copy_remove_setting_exists():
    """O03: _Definition has copy_remove_setting method that raises ValueError when setting not found."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    # Create a simple definition
    d = _Definition(
        _Definition._Setting('test', 'test'),
        mandatory={'test'},
        prefix=''
    )
    # Try to remove existing setting
    try:
        d2 = d.copy_remove_setting('test')
        has_method = True
        removes_correctly = len(d2._settings) == 0
    except Exception:
        has_method = False
        removes_correctly = False
    # Try to remove non-existent setting
    try:
        d.copy_remove_setting('nonexistent')
        raises_value_error = False
    except ValueError:
        raises_value_error = True
    except Exception:
        raises_value_error = False
    return {
        'has_method': has_method,
        'removes_correctly': removes_correctly,
        'raises_value_error': raises_value_error
    }


def probe_04_variant_function_returns_qt_67_for_67_plus():
    """O04: _variant() returns Variant.qt_67 when QtWebEngine >= 6.7 and ForceDarkMode attribute exists."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version, utils
    
    # Mock versions object that looks like Qt 6.7+
    class MockVersions:
        webengine = utils.VersionNumber(6, 7)
        chromium_major = 115
    
    # We can't test the ForceDarkMode attribute existence here without Qt,
    # so we test the version check part only
    try:
        result = _variant(MockVersions())
        return result.name if hasattr(result, 'name') else str(result)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_05_webenginesettings_registers_force_dark_mode_attribute():
    """O05: WebEngineSettings._ATTRIBUTES contains colors.webpage.darkmode.enabled mapped to ForceDarkMode when available."""
    from qutebrowser.browser.webengine.webenginesettings import WebEngineSettings
    # Check if the setting is present in _ATTRIBUTES
    attr_dict = WebEngineSettings._ATTRIBUTES
    key = 'colors.webpage.darkmode.enabled'
    return key in attr_dict


def probe_06_webenginesettings_force_dark_mode_try_except_handling():
    """O06: WebEngineSettings registration of ForceDarkMode uses try/except for compatibility."""
    # This is structural - we can't observe exception handling directly,
    # but we can check if the code contains the expected pattern by examining source
    import inspect
    from qutebrowser.browser.webengine.webenginesettings import WebEngineSettings
    
    try:
        source = inspect.getsource(WebEngineSettings)
        # Look for try/except around ForceDarkMode reference
        has_try = 'try:' in source and 'ForceDarkMode' in source
        has_except = 'except' in source and 'AttributeError' in source
        return {'has_try': has_try, 'has_except': has_except}
    except (OSError, IOError):
        return {'has_try': False, 'has_except': False}


def probe_07_definition_copy_with_removed():
    """O07: _Definition.copy_with method is removed from the codebase."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    # Check if copy_with method exists
    return not hasattr(_Definition, 'copy_with')


def probe_08_variant_enum_members_count():
    """PRESERVE: Variant enum has expected number of members (should be 5 after qt_67 addition)."""
    from qutebrowser.browser.webengine.darkmode import Variant
    return len(list(Variant))


def probe_09_definitions_keys():
    """PRESERVE: _DEFINITIONS contains expected variant keys including new qt_67."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    keys = list(_DEFINITIONS.keys())
    return [k.name for k in keys]


def probe_10_darkmode_settings_structure():
    """PRESERVE: _Definition objects maintain expected structure (settings, mandatory, prefix)."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if not _DEFINITIONS:
        return False
    # Check first definition has expected attributes
    first_def = next(iter(_DEFINITIONS.values()))
    attrs = ['_settings', 'mandatory', 'prefix']
    return {attr: hasattr(first_def, attr) for attr in attrs}


def probe_11_variant_function_fallback_behavior():
    """PRESERVE: _variant() returns appropriate variant for older Qt versions (e.g., qt_66 for 6.6)."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version, utils
    
    class MockVersions66:
        webengine = utils.VersionNumber(6, 6)
        chromium_major = 114
    
    try:
        result = _variant(MockVersions66())
        return result.name if hasattr(result, 'name') else str(result)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_12_settings_function_returns_mapping():
    """PRESERVE: settings() function returns expected mapping structure."""
    from qutebrowser.browser.webengine.darkmode import settings
    from qutebrowser.utils import version, utils
    
    class MockVersions:
        webengine = utils.VersionNumber(6, 6)
        chromium_major = 114
    
    try:
        result = settings(versions=MockVersions(), special_flags=[])
        # Should be a mapping with string keys and sequence values
        if isinstance(result, dict):
            keys = list(result.keys())
            values = list(result.values())
            return {
                'keys': keys,
                'value_types': [type(v).__name__ for v in values[:2]] if values else []
            }
        return type(result).__name__
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_13_definition_copy_remove_setting_preserves_mandatory():
    """O03: copy_remove_setting preserves mandatory set correctly when removing setting."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    d = _Definition(
        _Definition._Setting('enabled', 'Enabled'),
        _Definition._Setting('algorithm', 'Algorithm'),
        mandatory={'enabled', 'algorithm'},
        prefix=''
    )
    try:
        d2 = d.copy_remove_setting('enabled')
        return {
            'original_mandatory_count': len(d.mandatory),
            'new_mandatory_count': len(d2.mandatory),
            'enabled_in_new_mandatory': 'enabled' in d2.mandatory,
            'algorithm_in_new_mandatory': 'algorithm' in d2.mandatory
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_14_definition_copy_remove_setting_preserves_prefix():
    """O03: copy_remove_setting preserves prefix and other attributes."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    d = _Definition(
        _Definition._Setting('test', 'test'),
        mandatory={'test'},
        prefix='test_prefix',
        switch_names={None: 'test-switch'}
    )
    try:
        d2 = d.copy_remove_setting('test')
        return {
            'prefix_same': d2.prefix == d.prefix,
            'switch_names_same': d2._switch_names == d._switch_names,
            'mandatory_type': type(d2.mandatory).__name__
        }
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_15_variant_function_env_var_override():
    """O04: _variant() respects QUTE_DARKMODE_VARIANT environment variable."""
    import os
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version, utils
    
    # Temporarily set env var
    original = os.environ.get('QUTE_DARKMODE_VARIANT')
    os.environ['QUTE_DARKMODE_VARIANT'] = 'qt_66'
    
    class MockVersions:
        webengine = utils.VersionNumber(5, 15, 2)
        chromium_major = 87
    
    try:
        result = _variant(MockVersions())
        value = result.name if hasattr(result, 'name') else str(result)
        return value
    finally:
        if original is None:
            os.environ.pop('QUTE_DARKMODE_VARIANT', None)
        else:
            os.environ['QUTE_DARKMODE_VARIANT'] = original


def probe_16_definition_copy_remove_setting_empty_settings():
    """O03: copy_remove_setting works correctly on definition with single setting."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    d = _Definition(
        _Definition._Setting('only', 'only'),
        mandatory={'only'},
        prefix=''
    )
    try:
        d2 = d.copy_remove_setting('only')
        return len(d2._settings)
    except Exception as e:
        return f"exception: {type(e).__name__}"


def probe_17_webenginesettings_attributes_keys():
    """O05: WebEngineSettings._ATTRIBUTES contains expected keys including darkmode setting."""
    from qutebrowser.browser.webengine.webenginesettings import WebEngineSettings
    keys = list(WebEngineSettings._ATTRIBUTES.keys())
    return sorted(keys)


def probe_18_variant_function_unsupported_version():
    """O04: _variant() raises Unreachable for unsupported Qt versions."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version, utils
    
    class MockVersions:
        webengine = utils.VersionNumber(5, 14)
        chromium_major = 86
    
    try:
        _variant(MockVersions())
        return "no_exception"
    except Exception as e:
        return type(e).__name__


def probe_19_definition_copy_remove_setting_nonexistent():
    """O03: copy_remove_setting raises ValueError for non-existent setting."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    d = _Definition(
        _Definition._Setting('test', 'test'),
        mandatory={'test'},
        prefix=''
    )
    try:
        d.copy_remove_setting('nonexistent')
        return "no_error"
    except ValueError:
        return "value_error"
    except Exception as e:
        return f"other_error: {type(e).__name__}"


def probe_20_darkmode_definitions_switch_names():
    """PRESERVE: _DEFINITIONS entries maintain correct switch_names behavior."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_515_3 not in _DEFINITIONS:
        return "missing_qt_515_3"
    d = _DEFINITIONS[Variant.qt_515_3]
    return getattr(d, '_switch_names', {}).get('enabled', 'not_found')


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
