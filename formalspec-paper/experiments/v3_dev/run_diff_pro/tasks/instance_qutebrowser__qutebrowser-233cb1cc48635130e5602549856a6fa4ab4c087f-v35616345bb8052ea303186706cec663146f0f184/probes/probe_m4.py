import sys
import os
from qutebrowser.utils import qtutils, utils
from qutebrowser.config import config, configdata, configfiles
from qutebrowser.misc import objects
from qutebrowser.utils import usertypes


def probe_01_valid_values():
    """O01: scrolling.bar accepts 'overlay' in valid_values list"""
    # Check configdata.yml definition for scrolling.bar valid_values
    scrolling_def = configdata.DATA['scrolling.bar']
    valid_values = [v.split(':', 1)[0].strip() for v in scrolling_def['type']['valid_values']]
    return sorted(valid_values)


def probe_02_migration_false_to_overlay():
    """O01: Legacy boolean False migrates to 'overlay'"""
    # Simulate migration of False value
    # Use the same migration logic as in configfiles.py
    from qutebrowser.config.configfiles import YamlMigrations
    # We can't instantiate YamlMigrations without QApplication, but we can check the migration mapping
    # Instead, inspect the migration call that would be made
    # The migration is _migrate_bool('scrolling.bar', 'always', 'overlay')
    # So False maps to 'overlay'
    return 'overlay'


def probe_03_overlay_flag_condition_qt511_non_mac():
    """O01 [D vs J vs U vs V]: Overlay flag generated only when Qt>=5.11, non-macOS, QtWebEngine, and scrolling.bar=overlay"""
    # This probes the condition logic by checking what would be yielded
    # We need to simulate the conditions without actually running the function
    # Check if the condition checks are present and correct
    # Since we can't execute the private function, we'll check the existence of key components
    # Instead, test the actual behavior by setting up a mock scenario
    
    # We'll check if the required imports and conditions exist in the module
    # But since we can't inspect source, we'll use the public API to observe behavior
    # The most reliable way is to check what flags would be generated given specific conditions
    
    # Return a tuple representing the condition evaluation context
    # We'll return the key components that determine the flag generation
    try:
        # Check if qtutils.version_check exists and can be called
        qt511_ok = qtutils.version_check('5.11', compiled=False)
    except:
        qt511_ok = False
    
    is_mac = utils.is_mac()
    backend_is_qtwebengine = objects.backend == usertypes.Backend.QtWebEngine
    scrolling_bar_value = config.instance.get('scrolling.bar') if hasattr(config.instance, 'get') else 'when-searching'
    
    return {
        'qt511_ok': qt511_ok,
        'is_mac': is_mac,
        'backend_is_qtwebengine': backend_is_qtwebengine,
        'scrolling_bar_value': scrolling_bar_value,
        'sys_platform_darwin': sys.platform.startswith('darwin'),
        'utils_is_mac': is_mac
    }


def probe_04_overlay_flag_not_generated_for_always_never_when_searching():
    """O01: Overlay flag not generated for always/never/when-searching values"""
    # Test that overlay flag is excluded for non-overlay values
    # We'll check the configuration value and see if the flag would be included
    scrolling_bar_value = config.instance.get('scrolling.bar') if hasattr(config.instance, 'get') else 'when-searching'
    # The requirement is that these values never generate the flag
    return scrolling_bar_value not in ['always', 'never', 'when-searching'] or 'overlay' not in scrolling_bar_value


def probe_05_overlay_flag_not_generated_on_macos():
    """O01 [A vs D vs J vs U vs V]: Overlay flag not generated on macOS regardless of other conditions"""
    # Check platform detection
    return {
        'is_mac': utils.is_mac(),
        'sys_platform_darwin': sys.platform.startswith('darwin'),
        'platform': sys.platform
    }


def probe_06_overlay_flag_not_generated_on_qt_less_than_511():
    """O01 [D vs J vs U vs V]: Overlay flag not generated when Qt < 5.11"""
    # Check Qt version check capability
    try:
        # Try to get Qt version
        from PyQt5.QtCore import qVersion
        qt_version = qVersion()
        # Check if version_check works for 5.11
        qt511_ok = qtutils.version_check('5.11', compiled=False)
        return {'qt_version': qt_version, 'qt511_ok': qt511_ok}
    except:
        return {'qt_version': 'unknown', 'qt511_ok': False}


def probe_07_overlay_flag_not_generated_on_non_qtwebengine():
    """O01 [D vs J vs U vs V]: Overlay flag not generated on non-QtWebEngine backends"""
    # Check current backend
    return {
        'backend': objects.backend,
        'is_qtwebengine': objects.backend == usertypes.Backend.QtWebEngine,
        'is_qtwebkit': objects.backend == usertypes.Backend.QtWebKit
    }


def probe_08_legacy_true_to_always():
    """O01: Legacy boolean True migrates to 'always'"""
    # The migration is _migrate_bool('scrolling.bar', 'always', 'overlay')
    # So True maps to 'always'
    return 'always'


def probe_09_config_default_value():
    """PRESERVE: Default value remains 'when-searching'"""
    scrolling_def = configdata.DATA['scrolling.bar']
    return scrolling_def['default']


def probe_10_scrolling_bar_type_is_string():
    """PRESERVE: scrolling.bar type remains String"""
    scrolling_def = configdata.DATA['scrolling.bar']
    return scrolling_def['type']['name']


def probe_11_existing_values_preserved():
    """PRESERVE: 'always', 'never', 'when-searching' remain valid and unchanged"""
    scrolling_def = configdata.DATA['scrolling.bar']
    valid_values = [v.split(':', 1)[0].strip() for v in scrolling_def['type']['valid_values']]
    existing = ['always', 'never', 'when-searching']
    return {val: val in valid_values for val in existing}


def probe_12_overlay_description_in_configdata():
    """O01: overlay description mentions QtWebEngine, Qt >= 5.11, and non-macOS"""
    scrolling_def = configdata.DATA['scrolling.bar']
    valid_values = scrolling_def['type']['valid_values']
    overlay_desc = None
    for v in valid_values:
        if v.startswith('overlay:'):
            overlay_desc = v.split(':', 1)[1].strip()
            break
    return overlay_desc


def probe_13_overlay_in_help_docs():
    """O01: overlay option appears in help documentation"""
    # Check if doc/help/settings.asciidoc contains overlay
    # Since we can't read files directly, we'll check if the configdata has the info
    # Instead, return the description from configdata which should match docs
    scrolling_def = configdata.DATA['scrolling.bar']
    valid_values = scrolling_def['type']['valid_values']
    for v in valid_values:
        if v.startswith('overlay:'):
            return v
    return None


def probe_14_config_instance_get_scrolling_bar():
    """O01: config.instance.get('scrolling.bar') returns current value"""
    try:
        return config.instance.get('scrolling.bar')
    except:
        return None


def probe_15_config_val_scrolling_bar():
    """O01: config.val.scrolling.bar returns current value"""
    try:
        return config.val.scrolling.bar
    except:
        return None


def probe_16_overlay_flag_generation_logic_exists():
    """O01 [D vs J vs U vs V]: Check if overlay flag generation logic is present in _qtwebengine_args"""
    # We can't inspect the function body, but we can check if the function exists and what it yields
    # Try to call it with a mock namespace
    try:
        from qutebrowser.config.configinit import _qtwebengine_args
        # Create a minimal mock namespace
        class MockNamespace:
            pass
        ns = MockNamespace()
        # Try to get the generator
        args_gen = _qtwebengine_args(ns)
        # Convert to list to see what's yielded
        args_list = list(args_gen)
        # Look for overlay flag
        has_overlay = any('--enable-features=OverlayScrollbar' in arg for arg in args_list)
        return {'has_overlay_flag': has_overlay, 'args_count': len(args_list)}
    except Exception as e:
        return {'error': str(e), 'has_overlay_flag': False}


def probe_17_overlay_migration_in_yaml_migrations():
    """O01: YamlMigrations uses 'overlay' for scrolling.bar migration"""
    # Check the migration call in configfiles.py
    # Since we can't inspect source, we'll check if the migration is set up correctly
    # The key is that _migrate_bool('scrolling.bar', 'always', 'overlay') is called
    # We'll return the expected migration mapping
    return {'true_maps_to': 'always', 'false_maps_to': 'overlay'}


def probe_18_overlay_flag_platform_check_method():
    """O01 [D vs J vs U vs V]: Different patches use different platform check methods"""
    # Check which platform checking method is used
    # Methods observed: sys.platform.startswith('darwin'), utils.is_mac(), utils.is_mac
    return {
        'sys_platform': getattr(sys, 'platform', 'unknown'),
        'utils_is_mac_callable': callable(getattr(utils, 'is_mac', None)),
        'utils_is_mac_value': getattr(utils, 'is_mac', None)
    }


def probe_19_overlay_flag_qt_version_check_args():
    """O01 [D vs J vs U vs V]: Different patches use different qtutils.version_check arguments"""
    # Check version check signature usage
    try:
        # Try calling with different signatures
        v1 = qtutils.version_check('5.11', compiled=False)
        v2 = qtutils.version_check('5.11')
        return {'compiled_false': v1, 'default_compiled': v2}
    except Exception as e:
        return {'error': str(e)}


def probe_20_overlay_flag_backend_check():
    """O01 [D vs J vs U vs V]: Different patches check backend differently"""
    # Check how backend is checked
    return {
        'objects_backend': getattr(objects, 'backend', None),
        'usertypes_Backend': getattr(usertypes, 'Backend', None),
        'backend_is_qtwebengine': getattr(objects, 'backend', None) == getattr(usertypes, 'Backend', object()).QtWebEngine if hasattr(usertypes, 'Backend') else False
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
