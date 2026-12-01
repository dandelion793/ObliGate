import copy
import enum
from typing import Any, Dict, List, Tuple, Optional, Set

# Import project modules inside each probe function as needed
def probe_01_variant_enum_contains_qt_67() -> bool:
    """O01: Variant enum contains qt_67 member."""
    from qutebrowser.browser.webengine.darkmode import Variant
    return hasattr(Variant, 'qt_67')

def probe_02_definitions_has_qt_67() -> bool:
    """O02: _DEFINITIONS mapping contains Variant.qt_67 key."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    return Variant.qt_67 in _DEFINITIONS

def probe_03_copy_remove_setting_exists() -> bool:
    """O03: _Definition class has copy_remove_setting method."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    return hasattr(_Definition, 'copy_remove_setting')

def probe_04_copy_remove_setting_raises_on_missing() -> str:
    """O03: copy_remove_setting raises ValueError when setting not found."""
    from qutebrowser.browser.webengine.darkmode import _Definition, _Setting
    # Create a minimal _Definition with one setting
    definition = _Definition(
        _Setting('algorithm', 'InversionAlgorithm'),
        mandatory={'algorithm'},
        prefix='forceDarkMode'
    )
    try:
        definition.copy_remove_setting('nonexistent')
        return 'no_exception'
    except ValueError as e:
        return f'ValueError: {str(e)}'
    except Exception as e:
        return f'other_exception: {type(e).__name__}'

def probe_05_copy_remove_setting_removes_from_mandatory() -> bool:
    """O03: copy_remove_setting removes setting from mandatory set if present."""
    from qutebrowser.browser.webengine.darkmode import _Definition, _Setting
    definition = _Definition(
        _Setting('enabled', 'Enabled'),
        mandatory={'enabled', 'algorithm'},
        prefix='forceDarkMode'
    )
    new_def = definition.copy_remove_setting('enabled')
    return 'enabled' not in new_def.mandatory

def probe_06_variant_returns_qt_67_for_67() -> str:
    """O04: _variant returns Variant.qt_67 for Qt 6.7+ version."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version
    # Simulate Qt 6.7 version
    versions = version.WebEngineVersions(
        webengine=version.VersionNumber(6, 7, 0),
        chromium_major=115,
        chromium_minor=0,
        chromium_build=0,
        chromium_patch=0
    )
    try:
        result = _variant(versions)
        return str(result)
    except Exception as e:
        return f'exception: {type(e).__name__}'

def probe_07_variant_returns_qt_66_for_66() -> str:
    """PRESERVE: _variant returns Variant.qt_66 for Qt 6.6 (unchanged behavior)."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version
    # Simulate Qt 6.6 version
    versions = version.WebEngineVersions(
        webengine=version.VersionNumber(6, 6, 0),
        chromium_major=114,
        chromium_minor=0,
        chromium_build=0,
        chromium_patch=0
    )
    try:
        result = _variant(versions)
        return str(result)
    except Exception as e:
        return f'exception: {type(e).__name__}'

def probe_08_settings_for_qt_67_has_no_enabled() -> bool:
    """O02: qt_67 definition does not contain 'enabled' setting."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_67 not in _DEFINITIONS:
        return False
    definition = _DEFINITIONS[Variant.qt_67]
    return not any(setting.option == 'enabled' for setting in definition._settings)

def probe_09_settings_for_qt_67_switch_names() -> Dict[str, str]:
    """O01: qt_67 definition uses only dark-mode-settings switch."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_67 not in _DEFINITIONS:
        return {}
    definition = _DEFINITIONS[Variant.qt_67]
    # Check switch_names mapping - should map 'enabled' to dark-mode-settings or None to it
    switch_names = getattr(definition, '_switch_names', {})
    return {k: v for k, v in switch_names.items() if k is None or k == 'enabled'}

def probe_10_copy_with_removed() -> bool:
    """O07: _Definition.copy_with method is removed."""
    from qutebrowser.browser.webengine.darkmode import _Definition
    return not hasattr(_Definition, 'copy_with')

def probe_11_darkmode_settings_structure() -> Dict[str, Any]:
    """PRESERVE: Structure of dark mode settings for qt_66 remains unchanged."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_66 not in _DEFINITIONS:
        return {}
    definition = _DEFINITIONS[Variant.qt_66]
    return {
        'num_settings': len(definition._settings),
        'has_enabled': any(s.option == 'enabled' for s in definition._settings),
        'mandatory_count': len(definition.mandatory)
    }

def probe_12_qt_67_definition_derived_from_qt_66() -> bool:
    """O02: qt_67 definition is derived from qt_66 by removing 'enabled'."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_66 not in _DEFINITIONS or Variant.qt_67 not in _DEFINITIONS:
        return False
    qt66_def = _DEFINITIONS[Variant.qt_66]
    qt67_def = _DEFINITIONS[Variant.qt_67]
    # qt67 should have same settings as qt66 minus 'enabled'
    qt66_enabled_count = sum(1 for s in qt66_def._settings if s.option == 'enabled')
    qt67_enabled_count = sum(1 for s in qt67_def._settings if s.option == 'enabled')
    return qt66_enabled_count == 1 and qt67_enabled_count == 0

def probe_13_copy_remove_setting_preserves_prefix() -> str:
    """O03: copy_remove_setting preserves prefix and other attributes."""
    from qutebrowser.browser.webengine.darkmode import _Definition, _Setting
    definition = _Definition(
        _Setting('enabled', 'Enabled'),
        _Setting('algorithm', 'InversionAlgorithm'),
        mandatory={'enabled', 'algorithm'},
        prefix='forceDarkMode',
        switch_names={'enabled': 'blink-settings', None: 'dark-mode-settings'}
    )
    try:
        new_def = definition.copy_remove_setting('enabled')
        return f"prefix:{new_def.prefix},mandatory:{sorted(new_def.mandatory)}"
    except Exception as e:
        return f'exception: {type(e).__name__}'

def probe_14_variant_env_var_override() -> str:
    """PRESERVE: QUTE_DARKMODE_VARIANT environment variable still works."""
    import os
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version
    # Save original env
    orig_env = os.environ.get('QUTE_DARKMODE_VARIANT')
    try:
        os.environ['QUTE_DARKMODE_VARIANT'] = 'qt_515_2'
        versions = version.WebEngineVersions(
            webengine=version.VersionNumber(6, 7, 0),
            chromium_major=115,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        result = _variant(versions)
        return str(result)
    finally:
        if orig_env is None:
            os.environ.pop('QUTE_DARKMODE_VARIANT', None)
        else:
            os.environ['QUTE_DARKMODE_VARIANT'] = orig_env

def probe_15_copy_remove_setting_empty_mandatory() -> bool:
    """O03: copy_remove_setting handles case where mandatory becomes empty."""
    from qutebrowser.browser.webengine.darkmode import _Definition, _Setting
    definition = _Definition(
        _Setting('enabled', 'Enabled'),
        mandatory={'enabled'},
        prefix='forceDarkMode'
    )
    try:
        new_def = definition.copy_remove_setting('enabled')
        return len(new_def.mandatory) == 0
    except Exception:
        return False

def probe_16_darkmode_settings_for_qt_67_switches() -> List[str]:
    """O01: qt_67 definition uses only 'dark-mode-settings' switch."""
    from qutebrowser.browser.webengine.darkmode import _DEFINITIONS, Variant
    if Variant.qt_67 not in _DEFINITIONS:
        return []
    definition = _DEFINITIONS[Variant.qt_67]
    switch_names = getattr(definition, '_switch_names', {})
    switches = list(set(switch_names.values()))
    return sorted(switches)

def probe_17_copy_remove_setting_multiple_calls() -> int:
    """O03: copy_remove_setting can be called multiple times safely."""
    from qutebrowser.browser.webengine.darkmode import _Definition, _Setting
    definition = _Definition(
        _Setting('enabled', 'Enabled'),
        _Setting('algorithm', 'InversionAlgorithm'),
        mandatory={'enabled', 'algorithm'},
        prefix='forceDarkMode'
    )
    try:
        # Remove enabled, then try to remove it again
        new_def = definition.copy_remove_setting('enabled')
        # This should raise ValueError
        new_def.copy_remove_setting('enabled')
        return 0
    except ValueError:
        return 1
    except Exception:
        return -1

def probe_18_variant_fallback_behavior() -> str:
    """PRESERVE: _variant fallback behavior for unsupported versions."""
    from qutebrowser.browser.webengine.darkmode import _variant
    from qutebrowser.utils import version
    # Simulate very old version that should raise Unreachable
    try:
        versions = version.WebEngineVersions(
            webengine=version.VersionNumber(5, 14, 0),
            chromium_major=85,
            chromium_minor=0,
            chromium_build=0,
            chromium_patch=0
        )
        result = _variant(versions)
        return str(result)
    except Exception as e:
        return f'{type(e).__name__}'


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
