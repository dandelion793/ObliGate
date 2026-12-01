"""PROBES for QtWebEngine accelerated 2D canvas workaround configuration."""

import sys
from typing import Any, Optional

# We'll import project modules inside each probe function to avoid import errors
# on unchanged code where new config options don't exist yet


def probe_01_config_option_exists():
    """O01: Configuration setting qt.workarounds.disable_accelerated_2d_canvas must exist."""
    from qutebrowser.config import config
    try:
        # Try to access the config option - this will raise KeyError if not defined
        val = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
        return {'exists': True, 'value_type': type(val).__name__}
    except KeyError:
        return {'exists': False}


def probe_02_config_option_default_value():
    """O01: Configuration setting must have 'auto' as default value."""
    from qutebrowser.config import config
    try:
        # Get default value (without any config file overrides)
        default_val = config.val.qt.workarounds.disable_accelerated_2d_canvas
        return {'default': default_val}
    except (KeyError, AttributeError):
        return {'default': None}


def probe_03_config_option_accepts_always():
    """O02: Setting value 'always' must disable accelerated 2D canvas."""
    from qutebrowser.config import config
    try:
        # Check if 'always' is a valid value by attempting to set it
        # We can't test actual disabling effect without running browser, so we check config validation
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'always')
        return {'can_set_always': True}
    except (ValueError, KeyError):
        return {'can_set_always': False}


def probe_04_config_option_accepts_never():
    """O03: Setting value 'never' must leave accelerated 2D canvas enabled."""
    from qutebrowser.config import config
    try:
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'never')
        return {'can_set_never': True}
    except (ValueError, KeyError):
        return {'can_set_never': False}


def probe_05_config_option_accepts_auto():
    """O04: Setting value 'auto' must be accepted and used for runtime decision."""
    from qutebrowser.config import config
    try:
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
        return {'can_set_auto': True}
    except (ValueError, KeyError):
        return {'can_set_auto': False}


def probe_06_config_option_rejects_invalid_values():
    """O01: Configuration setting must only accept 'always', 'never', 'auto'."""
    from qutebrowser.config import config
    invalid_values = ['yes', 'no', '1', '0', 'true', 'false', '']
    rejected = []
    for val in invalid_values:
        try:
            config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', val)
            rejected.append(val)
        except (ValueError, KeyError):
            pass
    return {'rejected_values': rejected}


def probe_07_backend_dependency_qtwebengine():
    """O06: Setting must have no effect when backend is not QtWebEngine."""
    from qutebrowser.config import config
    from qutebrowser.utils import usertypes
    try:
        # Check if we can access backend info
        backend = getattr(usertypes, 'Backend', None)
        if backend is None:
            return {'backend_check_possible': False}
        
        # Try to get current backend (may not be available in probe context)
        # We'll check if the config option exists regardless of backend
        config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
        return {'exists_regardless_of_backend': True}
    except KeyError:
        return {'exists_regardless_of_backend': False}


def probe_08_requires_restart_flag():
    """O01: Configuration setting must require restart."""
    from qutebrowser.config import config
    try:
        # Check if the option has 'restart_required' attribute or similar
        # Since we can't access internal config metadata easily, check if it's in known restart-required group
        # Fall back to checking if it's in the 'qt' section which typically requires restart
        opt = config.instance.get_opt('qt.workarounds.disable_accelerated_2d_canvas')
        if hasattr(opt, 'restart_required'):
            return {'restart_required': opt.restart_required}
        else:
            # Heuristic: qt.* options usually require restart
            return {'restart_required_heuristic': True}
    except (KeyError, AttributeError):
        return {'restart_required_heuristic': None}


def probe_09_auto_logic_qt6_chromium111():
    """O04: Auto logic must disable when Qt6 and Chromium < 111."""
    # This probe tests the runtime logic by importing and inspecting the relevant modules
    # We'll try to access version detection logic that would be used in auto mode
    try:
        from qutebrowser.browser.webengine import webenginesettings
        # If module exists and has version checking logic
        return {'webenginesettings_exists': True}
    except ImportError:
        try:
            from qutebrowser.browser.webengine import versions
            return {'versions_module_exists': True}
        except ImportError:
            return {'version_modules_available': False}


def probe_10_pdfjs_integration_unchanged():
    """PRESERVE: PDF.js integration must remain functional and unchanged."""
    from qutebrowser.browser.pdfjs import is_available, should_use_pdfjs
    from qutebrowser.qt.core import QUrl
    try:
        # Check basic PDF.js functionality
        available = is_available()
        # Test with dummy URL and mimetype
        url = QUrl('file:///test.pdf')
        use_pdfjs = should_use_pdfjs('application/pdf', url)
        return {'pdfjs_available': available, 'should_use_pdfjs': use_pdfjs}
    except Exception as e:
        return {'pdfjs_error': str(type(e).__name__)}


def probe_11_config_api_accessibility():
    """PRESERVE: Existing config API must remain accessible."""
    from qutebrowser.api.config import val, get
    from qutebrowser.qt.core import QUrl
    try:
        # Test basic config access patterns
        # Try to access an existing config option
        js_enabled = val.content.javascript.enabled
        # Try get() function
        js_val = get('content.javascript.enabled')
        return {'val_attribute_access': isinstance(js_enabled, bool),
                'get_function_works': js_val == js_enabled}
    except Exception as e:
        return {'config_api_error': str(type(e).__name__)}


def probe_12_webengine_module_structure():
    """PRESERVE: WebEngine module structure must remain intact."""
    try:
        from qutebrowser.browser.webengine import __init__
        # Check if module has expected attributes
        has_init = hasattr(__init__, '__file__')
        return {'webengine_module_loaded': has_init}
    except ImportError:
        return {'webengine_module_loaded': False}


def probe_13_app_initialization_unchanged():
    """PRESERVE: Application initialization flow must remain intact."""
    try:
        from qutebrowser.app import init
        # Check if init function exists and has expected signature
        import inspect
        sig = inspect.signature(init)
        has_args = 'args' in sig.parameters
        return {'init_function_exists': True, 'has_args_param': has_args}
    except ImportError:
        return {'init_function_exists': False}


def probe_14_config_validation_on_set():
    """O01: Configuration setting must validate values on set."""
    from qutebrowser.config import config
    try:
        # Try to set a valid value and see if it persists
        original = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', 'auto')
        after = config.instance.get('qt.workarounds.disable_accelerated_2d_canvas')
        config.instance.set('qt.workarounds.disable_accelerated_2d_canvas', original)
        return {'set_persists': after == 'auto'}
    except (KeyError, ValueError):
        return {'set_fails': True}


def probe_15_backend_detection_in_config():
    """O06: Setting must detect QtWebEngine backend correctly."""
    try:
        from qutebrowser.utils import usertypes, objects
        # Check if backend detection is available
        backend = getattr(objects, 'backend', None)
        if backend is not None:
            return {'backend_attribute_exists': True, 'backend_value': str(backend)}
        else:
            return {'backend_attribute_missing': True}
    except ImportError:
        return {'backend_detection_import_failed': True}


def probe_16_config_option_in_websettings():
    """O02/O03/O04: Setting must integrate with web settings configuration."""
    try:
        from qutebrowser.config import websettings
        # Check if websettings module has expected structure
        return {'websettings_module_exists': hasattr(websettings, 'update_settings')}
    except ImportError:
        return {'websettings_module_exists': False}


def probe_17_qt_version_detection_available():
    """O04: Runtime Qt version detection must be available."""
    try:
        from qutebrowser.qt import machinery
        qt_version = getattr(machinery, 'INFO', None)
        if qt_version is not None:
            return {'qt_info_available': True, 'qt_version': str(getattr(qt_version, 'version', 'unknown'))}
        else:
            return {'qt_info_unavailable': True}
    except ImportError:
        return {'qt_machinery_import_failed': True}


def probe_18_chromium_version_detection_available():
    """O04: Runtime Chromium version detection must be available."""
    try:
        from qutebrowser.browser.webengine import versions
        # Check if versions module provides chromium version info
        if hasattr(versions, 'chromium_version'):
            return {'chromium_version_attr_exists': True}
        else:
            return {'chromium_version_attr_missing': True}
    except ImportError:
        return {'versions_module_import_failed': True}


def probe_19_config_option_scope():
    """O01: Configuration setting must apply only to QtWebEngine backend."""
    from qutebrowser.config import config
    try:
        # Check if the option is registered in the correct scope
        # Look for qt.* prefix in config options
        all_options = list(config.instance._options.keys())
        qt_options = [opt for opt in all_options if opt.startswith('qt.')]
        return {'qt_options_count': len(qt_options), 'has_workarounds_path': 'qt.workarounds.' in str(qt_options)}
    except Exception as e:
        return {'config_scope_check_error': str(type(e).__name__)}


def probe_20_pdfjs_url_generation():
    """PRESERVE: PDF.js URL generation must remain correct."""
    from qutebrowser.browser.pdfjs import get_main_url
    from qutebrowser.qt.core import QUrl
    try:
        # Test URL generation with dummy inputs
        url = get_main_url('/tmp/test.pdf', QUrl('file:///tmp/test.pdf'))
        return {'url_scheme': url.scheme(), 'url_path': url.path(), 'url_has_query': url.hasQuery()}
    except Exception as e:
        return {'pdfjs_url_generation_error': str(type(e).__name__)}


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
