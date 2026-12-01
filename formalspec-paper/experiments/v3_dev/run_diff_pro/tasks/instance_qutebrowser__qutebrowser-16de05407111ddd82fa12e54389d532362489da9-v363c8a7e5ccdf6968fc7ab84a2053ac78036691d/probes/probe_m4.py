"""PROBES for QtWebEngine locale workaround change request."""

import os
import sys
from typing import Optional

# We'll use the actual qutebrowser modules that exist in unchanged code
# All probes must work with unchanged code + patches, so we only import what's guaranteed


def probe_01_config_default():
    """PRESERVE: qt.workarounds.locale defaults to false in configdata.yml.
    
    This checks that the configuration option exists and has the correct default value
    in the config system, regardless of which patch is applied.
    """
    # Import inside function to avoid issues with missing modules in some contexts
    from qutebrowser.config import config
    # This will work because configdata.yml is loaded at module init time
    # We check the default value by accessing the config instance before any changes
    try:
        # Get the default value from the config data
        from qutebrowser.config.configdata import data
        return data['qt.workarounds.locale']['default']
    except (ImportError, KeyError):
        # Fall back to checking if it's accessible and defaults to False
        # This is the minimal safe check
        return getattr(config.val, 'qt.workarounds.locale', False)


def probe_02_backend_restriction():
    """PRESERVE: qt.workarounds.locale is only available when using QtWebEngine backend.
    
    This verifies the backend restriction is properly enforced in the config system.
    """
    from qutebrowser.config import config
    from qutebrowser.utils import usertypes
    
    # Check that the setting is not available for QtWebKit backend
    # We can't change the backend in this probe, but we can check config metadata
    try:
        from qutebrowser.config.configdata import data
        setting_data = data.get('qt.workarounds.locale', {})
        return setting_data.get('backend') == 'QtWebEngine'
    except ImportError:
        return None


def probe_03_locale_pak_path_basic():
    """O01: _get_locale_pak_path returns correct path for simple locale.
    
    Tests basic functionality of the helper function with a standard locale name.
    Different patches may handle path construction differently (os.path.join vs / operator, etc.).
    """
    # We need to test the function directly, but it's only defined in patches
    # So we'll try to import it and see what happens - the probe will fail differently
    # for patches that don't define it vs those that do
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Try with basic inputs that should work across all patches
        return _get_locale_pak_path('/usr/lib/qt5/libexec/qtwebengine_locales', 'en-US')
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_04_locale_pak_path_underscore():
    """O01 [G vs others]: _get_locale_pak_path handles underscore locales correctly.
    
    Patch G normalizes underscores to hyphens and removes encoding suffixes.
    Other patches may not handle 'es_MX.UTF-8' correctly.
    """
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Test with locale that has underscore and encoding
        result = _get_locale_pak_path('/usr/lib/qt5/libexec/qtwebengine_locales', 'es_MX.UTF-8')
        return str(result)
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_05_lang_override_conditions():
    """O01 [A vs B vs C vs D vs F vs J vs N vs O]: _get_lang_override respects conditions.
    
    Different patches have different signatures and condition checks.
    Some require locales_dir parameter, some don't. Some check OS, version, config flag.
    This tests calling with minimal args to see what's accepted.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Create minimal versions object that should work
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        # Try calling with just versions and locale
        try:
            return _get_lang_override(versions, 'es-MX')
        except TypeError:
            # Try with different signature
            try:
                return _get_lang_override(versions, 'es-MX', '/tmp/locales')
            except TypeError:
                return "signature_error"
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_06_lang_override_version_check():
    """O01 [A vs B vs C vs D vs F vs J vs N vs O]: _get_lang_override checks QtWebEngine version 5.15.3 exactly.
    
    The requirement states it should only return override when version is *exactly* 5.15.3.
    Different patches may use >=, ==, or other comparisons.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Test with version 5.15.3 exactly
        versions_5153 = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        # Test with version 5.15.2
        versions_5152 = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 2),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        try:
            result_5153 = _get_lang_override(versions_5153, 'es-MX')
            result_5152 = _get_lang_override(versions_5152, 'es-MX')
            return {'5153': result_5153, '5152': result_5152}
        except Exception:
            return "call_failed"
    except ImportError:
        return "not_implemented"


def probe_07_lang_override_linux_check():
    """O01 [A vs B vs C vs D vs F vs J vs N vs O]: _get_lang_override checks Linux OS.
    
    The requirement states it should only return override when OS is Linux.
    Different patches may use different methods to check this (utils.is_linux vs sys.platform, etc.).
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        # We can't change the actual OS, but we can see if the function accepts the call
        # and what it returns for a locale
        try:
            return _get_lang_override(versions, 'es-MX')
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_08_chromium_mappings_es():
    """O01 [C vs F vs O]: _get_lang_override applies Chromium-compatible mappings for es-* locales.
    
    Different patches implement different fallback logic for Spanish locales.
    Some map es-MX to es-419, some to es, some to en-US.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        # Try to get mapping for es-MX
        try:
            return _get_lang_override(versions, 'es-MX')
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_09_chromium_mappings_zh():
    """O01 [C vs K vs O]: _get_lang_override applies Chromium-compatible mappings for zh-HK.
    
    Different patches have different mappings for zh-HK: some to en-GB, some to zh-TW, some to en-US.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        try:
            return _get_lang_override(versions, 'zh-HK')
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_10_chromium_mappings_pt():
    """O01 [C vs F vs O]: _get_lang_override applies Chromium-compatible mappings for pt-PT.
    
    Different patches implement different fallback logic for Portuguese locales.
    Some map pt-PT to pt-BR, some to pt, some to en-US.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        try:
            return _get_lang_override(versions, 'pt-PT')
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_11_qtwebengine_args_inclusion():
    """O01: _qtwebengine_args includes --lang when override is provided.
    
    This tests whether the main args function actually includes the --lang flag
    when a language override is available. Different patches may integrate differently.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        from qutebrowser.utils import version, utils
        from unittest.mock import MagicMock
        
        # Mock the versions object
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        
        # Mock namespace and special_flags
        namespace = MagicMock()
        namespace.debug_flags = []
        
        # Try to get args
        args_list = list(_qtwebengine_args(namespace, []))
        
        # Look for --lang in the args
        lang_args = [arg for arg in args_list if arg.startswith('--lang=')]
        return {'has_lang_arg': len(lang_args) > 0, 'lang_args': lang_args}
        
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_12_fallback_to_en_us():
    """O01 [A vs C vs F vs K vs O]: _get_lang_override falls back to en-US when no .pak file exists.
    
    Different patches implement different fallback chains. Some go locale -> base -> en-US,
    others may skip steps or use different defaults.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        try:
            # Test with a locale that likely doesn't exist in most installations
            return _get_lang_override(versions, 'xx-XX')
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_13_configdata_backend_field():
    """PRESERVE: qt.workarounds.locale has correct backend field in configdata.yml.
    
    Verifies the backend restriction is properly declared in the config data.
    """
    try:
        from qutebrowser.config.configdata import data
        setting = data.get('qt.workarounds.locale', {})
        return setting.get('backend')
    except ImportError:
        return None


def probe_14_configdata_restart_field():
    """PRESERVE: qt.workarounds.locale has appropriate restart field.
    
    Some patches include restart: true, others don't. This checks what's declared.
    """
    try:
        from qutebrowser.config.configdata import data
        setting = data.get('qt.workarounds.locale', {})
        return setting.get('restart')
    except ImportError:
        return None


def probe_15_locale_pak_path_empty():
    """O01 [G vs others]: _get_locale_pak_path handles empty locale string.
    
    Patch G normalizes locale strings, others may crash on empty input.
    """
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        return _get_locale_pak_path('/tmp', '')
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_16_locale_pak_path_none():
    """O01 [M vs others]: _get_locale_pak_path handles None locale.
    
    Patch M shows optional parameter handling, others may not handle None gracefully.
    """
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        return _get_locale_pak_path('/tmp', None)
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_17_chromium_mappings_en_variants():
    """O01 [A vs C vs F vs O]: _get_lang_override handles en-LR and en-PH correctly.
    
    All patches should map these to en-US, but implementation details may differ.
    """
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        versions = version.WebEngineVersions(
            webengine=utils.VersionNumber(5, 15, 3),
            chromium=utils.VersionNumber(87, 0, 4280, 144),
            qt=utils.VersionNumber(5, 15, 2),
            pyqt=utils.VersionNumber(5, 15, 3)
        )
        try:
            en_lr = _get_lang_override(versions, 'en-LR')
            en_ph = _get_lang_override(versions, 'en-PH')
            return {'en-LR': en_lr, 'en-PH': en_ph}
        except Exception as e:
            return f"error: {type(e).__name__}"
    except ImportError:
        return "not_implemented"


def probe_18_qtwebengine_args_signature():
    """O01 [B vs D vs J vs N]: _qtwebengine_args signature includes required parameters.
    
    Different patches add different parameters to the function signature.
    This tests what parameters the function accepts.
    """
    try:
        from qutebrowser.config.qtargs import _qtwebengine_args
        import inspect
        sig = inspect.signature(_qtwebengine_args)
        params = list(sig.parameters.keys())
        return params
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_19_locale_pak_path_pathlib():
    """O01 [G vs J]: _get_locale_pak_path uses pathlib.Path vs str.
    
    Patches G and J use pathlib.Path for locales_dir, others use str.
    This tests the return type behavior.
    """
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        result = _get_locale_pak_path('/tmp', 'en-US')
        return type(result).__name__
    except ImportError:
        return "not_implemented"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_20_configdata_description():
    """PRESERVE: qt.workarounds.locale description matches requirements.
    
    Checks that the description field contains key phrases from the requirement.
    """
    try:
        from qutebrowser.config.configdata import data
        setting = data.get('qt.workarounds.locale', {})
        desc = setting.get('desc', '')
        return {
            'has_locale': 'locale' in desc.lower(),
            'has_5153': '5.15.3' in desc,
            'has_linux': 'linux' in desc.lower(),
            'has_crash': 'crash' in desc.lower() or 'crashed' in desc.lower()
        }
    except ImportError:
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
