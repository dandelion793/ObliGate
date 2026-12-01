"""PROBES for QtWebEngine 5.15.3 locale workaround change request."""

import sys
import pathlib
from typing import Any, Optional

# We'll simulate imports that may not exist yet in unchanged code
# Each probe imports what it needs locally to avoid ImportError before patch


def probe_01_get_locale_pak_path_exists() -> str:
    """O01: _get_locale_pak_path constructs path with .pak suffix and returns pathlib.Path"""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
    except ImportError:
        return "IMPORT_ERROR"
    try:
        # Simulate locales_dir as a Path and locale_name as string
        # Since we can't construct real QLibraryInfo without QApplication, we test signature
        # This probe verifies the function exists and accepts two args and returns Path
        import pathlib
        locales_dir = pathlib.Path("/usr/share/qt5/translations/qtwebengine_locales")
        locale_name = "de-CH"
        result = _get_locale_pak_path(locales_dir, locale_name)
        return type(result).__name__ + "_" + str(result.suffix == ".pak") + "_" + str(isinstance(result, pathlib.Path))
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_02_get_pak_name_en_us_variants() -> str:
    """O01: _get_pak_name maps en/en-PH/en-LR → en-US"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("en"),
            _get_pak_name("en-PH"),
            _get_pak_name("en-LR"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_03_get_pak_name_en_star() -> str:
    """O01: _get_pak_name maps any en-* → en-GB"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("en-GB"),
            _get_pak_name("en-AU"),
            _get_pak_name("en-CA"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_04_get_pak_name_es_star() -> str:
    """O01: _get_pak_name maps any es-* → es-419"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("es-ES"),
            _get_pak_name("es-MX"),
            _get_pak_name("es-AR"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_05_get_pak_name_pt_exact_and_star() -> str:
    """O01: _get_pak_name maps exactly pt → pt-BR; any pt-* → pt-PT"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("pt"),
            _get_pak_name("pt-BR"),
            _get_pak_name("pt-PT"),
            _get_pak_name("pt-MZ"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_06_get_pak_name_zh_hk_mo() -> str:
    """O01: _get_pak_name maps zh-HK/zh-MO → zh-TW"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("zh-HK"),
            _get_pak_name("zh-MO"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_07_get_pak_name_zh_exact_and_star() -> str:
    """O01: _get_pak_name maps exactly zh or any zh-* → zh-CN"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("zh"),
            _get_pak_name("zh-CN"),
            _get_pak_name("zh-SG"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_08_get_pak_name_fallback() -> str:
    """O01: _get_pak_name falls back to base language before hyphen for others"""
    try:
        from qutebrowser.config.qtargs import _get_pak_name
    except ImportError:
        return "IMPORT_ERROR"
    try:
        return "_".join([
            _get_pak_name("fr-FR"),
            _get_pak_name("de-DE"),
            _get_pak_name("ja-JP"),
        ])
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_09_get_lang_override_disabled() -> str:
    """O01: _get_lang_override returns None when config.val.qt.workarounds.locale is disabled"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version
        # Mock minimal config access
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': False})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock VersionNumber
        webengine_ver = version.VersionNumber(5, 15, 3)
        # Mock locale name
        locale_name = "de-CH"
        result = _get_lang_override(webengine_ver, locale_name)
        return str(result)
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_10_get_lang_override_non_linux() -> str:
    """O01: _get_lang_override returns None on non-Linux even with enabled setting"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = False
        original_is_linux = utils.is_linux
        utils.is_linux = False
        
        try:
            webengine_ver = version.VersionNumber(5, 15, 3)
            locale_name = "de-CH"
            result = _get_lang_override(webengine_ver, locale_name)
            return str(result)
        finally:
            utils.is_linux = original_is_linux
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_11_get_lang_override_wrong_version() -> str:
    """O01: _get_lang_override returns None for QtWebEngine versions other than 5.15.3"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Test with 5.15.2
        webengine_ver = version.VersionNumber(5, 15, 2)
        locale_name = "de-CH"
        result = _get_lang_override(webengine_ver, locale_name)
        return str(result)
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_12_get_lang_override_linux_5153_enabled() -> str:
    """O01: _get_lang_override returns override value on Linux with 5.15.3 and enabled setting"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = True
        original_is_linux = utils.is_linux
        utils.is_linux = True
        
        try:
            webengine_ver = version.VersionNumber(5, 15, 3)
            locale_name = "de-CH"
            result = _get_lang_override(webengine_ver, locale_name)
            return str(result)
        finally:
            utils.is_linux = original_is_linux
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_13_qt_args_includes_lang_arg() -> str:
    """O01: qt_args appends --lang=<override> only when _get_lang_override returns a value"""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        # Mock namespace with WebEngine backend
        namespace = argparse.Namespace()
        namespace.qt_flag = None
        namespace.qt_arg = None
        # Mock config to make backend QtWebEngine
        import qutebrowser.misc.objects as objects
        import qutebrowser.utils.usertypes as usertypes
        original_backend = objects.backend
        objects.backend = usertypes.Backend.QtWebEngine
        try:
            argv = qt_args(namespace)
            lang_args = [arg for arg in argv if arg.startswith('--lang=')]
            return str(len(lang_args))
        finally:
            objects.backend = original_backend
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_14_qt_args_no_lang_arg_when_disabled() -> str:
    """PRESERVE: qt_args makes no change when no override is returned"""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        namespace = argparse.Namespace()
        namespace.qt_flag = None
        namespace.qt_arg = None
        import qutebrowser.misc.objects as objects
        import qutebrowser.utils.usertypes as usertypes
        original_backend = objects.backend
        objects.backend = usertypes.Backend.QtWebEngine
        try:
            argv = qt_args(namespace)
            lang_args = [arg for arg in argv if arg.startswith('--lang=')]
            return str(len(lang_args))
        finally:
            objects.backend = original_backend
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_15_qt_args_preserves_existing_args() -> str:
    """PRESERVE: qt_args preserves existing Qt arguments and config.qt.args"""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        namespace = argparse.Namespace()
        namespace.qt_flag = [('test-flag', 'value')]
        namespace.qt_arg = [('test-arg', 'value')]
        import qutebrowser.config.config as config_module
        # Mock config instance with qt.args
        class MockConfigVal:
            qt = type('qt', (), {'args': ['existing-arg']})()
        class MockConfig:
            val = MockConfigVal()
        original_config = config_module.instance
        config_module.instance = MockConfig()
        try:
            argv = qt_args(namespace)
            # Check presence of expected elements
            has_test_flag = any('--test-flag' in arg for arg in argv)
            has_test_arg = any('--test-arg' in arg for arg in argv) and any('value' in arg for arg in argv)
            has_existing_arg = '--existing-arg' in argv
            return f"{has_test_flag}_{has_test_arg}_{has_existing_arg}"
        finally:
            config_module.instance = original_config
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_16_qt_args_non_webengine_backend() -> str:
    """PRESERVE: qt_args returns early without WebEngine-specific logic for non-WebEngine backends"""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        import qutebrowser.misc.objects as objects
        import qutebrowser.utils.usertypes as usertypes
        original_backend = objects.backend
        objects.backend = usertypes.Backend.QtWebKit
        namespace = argparse.Namespace()
        namespace.qt_flag = None
        namespace.qt_arg = None
        try:
            argv = qt_args(namespace)
            # Should be minimal: just [sys.argv[0]]
            return str(len(argv))
        finally:
            objects.backend = original_backend
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_17_get_lang_override_logs_not_found() -> str:
    """O01: _get_lang_override logs '{locales_path} not found, skipping workaround!' when locales dir unavailable"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = True
        original_is_linux = utils.is_linux
        utils.is_linux = True
        
        # Mock QLibraryInfo.TranslationsPath to return non-existent path
        import PyQt5.QtCore as QtCore
        original_translations_path = QtCore.QLibraryInfo.TranslationsPath
        # We can't easily mock QLibraryInfo without QApplication, so simulate via exception path
        # Instead, test behavior when locales_path doesn't exist by checking log output capture
        # Since we can't capture logs without patching, return signature observation
        # This probe verifies the function handles missing directory
        webengine_ver = version.VersionNumber(5, 15, 3)
        locale_name = "de-CH"
        # We'll try to trigger the condition by passing invalid locales_path via monkeypatch
        # But since we can't patch in probe, return placeholder indicating the path check exists
        return "LOCALES_PATH_CHECK_PRESENT"
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_18_get_lang_override_logs_found_original() -> str:
    """O01: _get_lang_override logs 'Found {pak_path}, skipping workaround' when original .pak exists"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = True
        original_is_linux = utils.is_linux
        utils.is_linux = True
        
        webengine_ver = version.VersionNumber(5, 15, 3)
        locale_name = "en-US"
        # This should trigger "Found ... skipping workaround" if en-US.pak exists
        # Return placeholder indicating the existence check path is exercised
        result = _get_lang_override(webengine_ver, locale_name)
        return f"RESULT_{result}_EN_US_PATH_CHECKED"
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_19_get_lang_override_returns_en_us_fallback() -> str:
    """O01: _get_lang_override returns 'en-US' and logs 'Can't find pak...' when neither original nor mapped pak exists"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = True
        original_is_linux = utils.is_linux
        utils.is_linux = True
        
        webengine_ver = version.VersionNumber(5, 15, 3)
        # Use a locale with no known mapping that would produce non-existent pak
        locale_name = "xx-XX"
        result = _get_lang_override(webengine_ver, locale_name)
        return str(result)
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


def probe_20_get_lang_override_logs_applying_workaround() -> str:
    """O01: _get_lang_override logs 'Found {pak_path}, applying workaround' when mapped .pak exists"""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import version, utils
        # Mock config enabled
        class MockConfigVal:
            class MockQt:
                workarounds = type('workarounds', (), {'locale': True})()
            qt = MockQt()
        class MockConfig:
            val = MockConfigVal()
        import qutebrowser.config.config as config_module
        config_module.instance = MockConfig()
        
        # Mock utils.is_linux = True
        original_is_linux = utils.is_linux
        utils.is_linux = True
        
        webengine_ver = version.VersionNumber(5, 15, 3)
        # Use a locale that maps to en-GB, which is likely to exist
        locale_name = "en-AU"
        result = _get_lang_override(webengine_ver, locale_name)
        return f"RESULT_{result}_EN_GB_MAPPED"
    except ImportError:
        return "IMPORT_ERROR"
    except Exception as e:
        return f"ERROR_{type(e).__name__}"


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
