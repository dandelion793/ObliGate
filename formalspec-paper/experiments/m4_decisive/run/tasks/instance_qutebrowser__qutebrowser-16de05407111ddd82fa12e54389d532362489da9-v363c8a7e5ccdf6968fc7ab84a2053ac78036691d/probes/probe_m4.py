"""PROBES for QtWebEngine locale workaround change request."""

import os
import sys
from typing import Any, Dict, List, Optional, Tuple

# We'll import project modules inside each probe function to avoid early import failures


def probe_01_config_setting_exists():
    """O01: Check that qt.workarounds.locale config setting is defined and defaults to False."""
    from qutebrowser.config import config
    # Simulate backend being QtWebEngine
    from qutebrowser.utils import usertypes
    # We can't easily test backend restriction without QApplication, but we can check existence
    try:
        val = config.val.qt.workarounds.locale
        return {'exists': True, 'default_value': val, 'type': type(val).__name__}
    except AttributeError:
        return {'exists': False}


def probe_02_get_locale_pak_path_basic():
    """O01: Test _get_locale_pak_path with basic locale and directory."""
    # Import inside function to avoid early import issues
    from qutebrowser.config.qtargs import _qtwebengine_args
    # Since _get_locale_pak_path isn't in current code, we need to test if it exists
    # But the probe should observe its behavior - so we try to import it
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Try basic call if it exists
        result = _get_locale_pak_path('/path/to/locales', 'en-US')
        return {'function_exists': True, 'result': result}
    except ImportError:
        return {'function_exists': False}


def probe_03_get_lang_override_not_enabled():
    """O01: _get_lang_override returns None when qt.workarounds.locale is False."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Try to call with conditions that should return None
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='es_MX.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_04_get_lang_override_wrong_version():
    """O01: _get_lang_override returns None when WebEngine version is not 5.15.3."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result = _get_lang_override(
            webengine_version=(5, 15, 2),
            system_locale='es_MX.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'returned': result, 'version': '5.15.2'}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_05_get_lang_override_non_linux():
    """O01: _get_lang_override returns None when not on Linux."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Mock non-linux by temporarily changing utils.is_linux
        import qutebrowser.utils.utils as utils_mod
        original_is_linux = utils_mod.is_linux
        utils_mod.is_linux = False
        try:
            result = _get_lang_override(
                webengine_version=(5, 15, 3),
                system_locale='es_MX.UTF-8',
                locales_dir='/tmp/locales'
            )
            return {'returned': result, 'is_linux': False}
        finally:
            utils_mod.is_linux = original_is_linux
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_06_get_lang_override_es_mx_missing_pak():
    """O01: _get_lang_override returns 'es' for es_MX when .pak file missing."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # This tests the fallback logic for Spanish locales
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='es_MX.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'es_MX.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_07_get_lang_override_zh_hk_missing_pak():
    """O01: _get_lang_override returns 'zh-HK' for zh_HK when .pak file missing."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='zh_HK.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'zh_HK.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_08_get_lang_override_pt_pt_missing_pak():
    """O01: _get_lang_override returns 'pt-PT' for pt_PT when .pak file missing."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='pt_PT.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'pt_PT.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_09_get_lang_override_en_lr_fallback():
    """O01: _get_lang_override applies Chromium-compatible mapping for en-LR."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='en_LR.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'en_LR.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_10_get_lang_override_fallback_to_en_us():
    """O01: _get_lang_override falls back to 'en-US' when no suitable fallback found."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Use a locale with no known mapping that would fall back to en-US
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='xx_XX.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'xx_XX.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_11_qtwebengine_args_includes_lang():
    """O01: _qtwebengine_args includes --lang argument when override is provided."""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        from unittest.mock import Mock, patch
        import argparse
        # Create minimal namespace
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        
        # Mock _get_lang_override to return a value
        with patch('qutebrowser.config.qtargs._get_lang_override') as mock_override:
            mock_override.return_value = 'es'
            # Also mock version check to return 5.15.3
            with patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
                mock_versions.return_value = Mock(webengine=(5, 15, 3))
                # Mock utils.is_linux to be True
                with patch('qutebrowser.utils.utils.is_linux', new=True):
                    args = list(_qtwebengine_args(namespace, []))
                    lang_args = [arg for arg in args if arg.startswith('--lang=')]
                    return {'has_lang_arg': len(lang_args) > 0, 'lang_args': lang_args}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_12_qtwebengine_args_no_lang_when_disabled():
    """PRESERVE: _qtwebengine_args does not include --lang when workaround is disabled."""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        from unittest.mock import Mock, patch
        import argparse
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        
        # Mock _get_lang_override to return None
        with patch('qutebrowser.config.qtargs._get_lang_override') as mock_override:
            mock_override.return_value = None
            with patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
                mock_versions.return_value = Mock(webengine=(5, 15, 3))
                with patch('qutebrowser.utils.utils.is_linux', new=True):
                    args = list(_qtwebengine_args(namespace, []))
                    lang_args = [arg for arg in args if arg.startswith('--lang=')]
                    return {'has_lang_arg': len(lang_args) > 0, 'lang_args': lang_args}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_13_qtwebengine_args_preserves_existing_behavior():
    """PRESERVE: _qtwebengine_args still produces expected arguments for standard cases."""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        from unittest.mock import Mock, patch
        import argparse
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        
        # Mock version to be 5.15.2 (should not trigger locale workaround)
        with patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
            mock_versions.return_value = Mock(webengine=(5, 15, 2))
            with patch('qutebrowser.utils.utils.is_linux', new=True):
                args = list(_qtwebengine_args(namespace, []))
                # Check for some standard args that should always be present
                has_disable_shared_workers = any('--disable-shared-workers' in arg for arg in args)
                return {'has_disable_shared_workers': has_disable_shared_workers, 'arg_count': len(args)}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_14_qtwebengine_args_with_special_flags():
    """PRESERVE: _qtwebengine_args correctly handles special flags like --enable-features."""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        from unittest.mock import Mock, patch
        import argparse
        namespace = argparse.Namespace()
        namespace.debug_flags = []
        
        with patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
            mock_versions.return_value = Mock(webengine=(5, 15, 3))
            with patch('qutebrowser.utils.utils.is_linux', new=True):
                # Pass some special flags
                special_flags = ['--enable-features=Feature1,Feature2']
                args = list(_qtwebengine_args(namespace, special_flags))
                enable_features_args = [arg for arg in args if arg.startswith('--enable-features=')]
                return {'enable_features_count': len(enable_features_args), 'args': args[:5]}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_15_get_locale_pak_path_returns_string():
    """O01: _get_locale_pak_path returns string path when it exists."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Test with basic inputs
        result = _get_locale_pak_path('/usr/share/qt5/resources/locales', 'en-US')
        return {'result_type': type(result).__name__, 'result': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_16_get_lang_override_chromium_mappings():
    """O01: _get_lang_override applies Chromium-compatible mappings for en-PH."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='en_PH.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'en_PH.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_17_get_lang_override_base_language_fallback():
    """O01: _get_lang_override falls back to base language when full locale missing."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test with locale that has no specific .pak but base language does
        result = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='es_ES.UTF-8',
            locales_dir='/tmp/locales'
        )
        return {'locale': 'es_ES.UTF-8', 'returned': result}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_18_qt_args_includes_webengine_args():
    """PRESERVE: qt_args still includes _qtwebengine_args output when backend is QtWebEngine."""
    try:
        from qutebrowser.config.qtargs import qt_args
        from unittest.mock import Mock, patch
        import argparse
        import sys
        # Create minimal namespace
        namespace = argparse.Namespace()
        namespace.qt_flag = None
        namespace.qt_arg = None
        namespace.debug_flags = []
        
        # Mock objects.backend to be QtWebEngine
        with patch('qutebrowser.config.qtargs.objects') as mock_objects:
            mock_objects.backend = Mock()
            mock_objects.backend.value = 1  # QtWebEngine
            mock_objects.backend.name = 'QtWebEngine'
            
            # Mock version check
            with patch('qutebrowser.config.qtargs.version.qtwebengine_versions') as mock_versions:
                mock_versions.return_value = Mock(webengine=(5, 15, 3))
                with patch('qutebrowser.utils.utils.is_linux', new=True):
                    args = qt_args(namespace)
                    # Should contain some webengine-specific args
                    webengine_args = [arg for arg in args if '--disable-shared-workers' in arg or '--lang=' in arg]
                    return {'webengine_args_count': len(webengine_args), 'total_args': len(args)}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_19_get_lang_override_empty_locale():
    """O01: _get_lang_override handles empty or None locale gracefully."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result1 = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale='',
            locales_dir='/tmp/locales'
        )
        result2 = _get_lang_override(
            webengine_version=(5, 15, 3),
            system_locale=None,
            locales_dir='/tmp/locales'
        )
        return {'empty_locale': result1, 'none_locale': result2}
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


def probe_20_get_lang_override_windows_platform():
    """O01: _get_lang_override returns None on Windows platform."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Mock Windows platform
        import qutebrowser.utils.utils as utils_mod
        original_is_linux = utils_mod.is_linux
        utils_mod.is_linux = False
        try:
            result = _get_lang_override(
                webengine_version=(5, 15, 3),
                system_locale='es_MX.UTF-8',
                locales_dir='/tmp/locales'
            )
            return {'is_linux': False, 'returned': result}
        finally:
            utils_mod.is_linux = original_is_linux
    except ImportError:
        return {'function_exists': False}
    except Exception as e:
        return {'exception': str(type(e).__name__), 'message': str(e)}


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
