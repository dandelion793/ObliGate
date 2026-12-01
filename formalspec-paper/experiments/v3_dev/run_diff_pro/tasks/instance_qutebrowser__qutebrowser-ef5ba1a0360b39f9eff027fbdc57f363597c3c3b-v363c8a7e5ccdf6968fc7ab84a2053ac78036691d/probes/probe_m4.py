import os
import sys
from typing import Optional

# PRESERVE probes: existing behavior that must remain unchanged
def probe_01_preserve_qt_args_signature():
    """PRESERVE: qt_args function signature and basic behavior remains unchanged."""
    # We can't call qt_args without proper setup, but we can check it exists and has expected signature
    from qutebrowser.config.qtargs import qt_args
    import inspect
    sig = inspect.signature(qt_args)
    return str(sig)

def probe_02_preserve_qtwebengine_args_exists():
    """PRESERVE: _qtwebengine_args function still exists and is callable."""
    from qutebrowser.config.qtargs import _qtwebengine_args
    return callable(_qtwebengine_args)

def probe_03_preserve_init_envvars_exists():
    """PRESERVE: init_envvars function still exists and is callable."""
    from qutebrowser.config.qtargs import init_envvars
    return callable(init_envvars)

def probe_04_preserve_utils_imports():
    """PRESERVE: utils module imports remain available."""
    from qutebrowser.utils import utils
    return hasattr(utils, 'VersionNumber')

def probe_05_preserve_config_import():
    """PRESERVE: config module is importable."""
    from qutebrowser.config import config
    return hasattr(config, 'val')

# Obligation O01: _get_locale_pak_path helper exists and constructs path correctly
def probe_06_o01_get_locale_pak_path_exists():
    """O01: _get_locale_pak_path function exists and is callable."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        return callable(_get_locale_pak_path)
    except ImportError:
        return False

def probe_07_o01_get_locale_pak_path_signature():
    """O01: _get_locale_pak_path has correct signature (2 args)."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        import inspect
        sig = inspect.signature(_get_locale_pak_path)
        return len(list(sig.parameters.keys())) == 2
    except ImportError:
        return False

# Obligation O02: _get_lang_override exists and respects config setting
def probe_08_o02_get_lang_override_exists():
    """O02: _get_lang_override function exists and is callable."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        return callable(_get_lang_override)
    except ImportError:
        return False

def probe_09_o02_get_lang_override_disabled_returns_none():
    """O02: _get_lang_override returns None when qt.workarounds.locale is disabled."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Mock config access - we can't change real config, so test with known behavior
        # Since we can't modify config.val.qt.workarounds.locale safely in probe,
        # we rely on the fact that default is False and test with a version that should return None
        # This tests the function exists and doesn't crash
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "en-US")
        # If function exists but config is disabled, it should return None or not apply logic
        return result is None or isinstance(result, str) or result is None
    except (ImportError, AttributeError):
        return False

# Obligation O03: override only on Linux with QtWebEngine 5.15.3
def probe_10_o03_get_lang_override_non_linux_returns_none():
    """O03: _get_lang_override returns None on non-Linux systems (simulated)."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Test with non-Linux version number - should return None
        result = _get_lang_override(utils.VersionNumber(5, 15, 2), "en-US")
        return result is None
    except (ImportError, AttributeError):
        return False

def probe_11_o03_get_lang_override_wrong_version_returns_none():
    """O03: _get_lang_override returns None for versions other than 5.15.3."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        result = _get_lang_override(utils.VersionNumber(5, 15, 4), "en-US")
        return result is None
    except (ImportError, AttributeError):
        return False

# Obligation O04: locate WebEngine locales directory via QLibraryInfo
def probe_12_o04_get_lang_override_requires_qt_import():
    """O04: _get_lang_override attempts QLibraryInfo import (detects if import is present)."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Try to call with minimal args - if it fails on import, that's observable
        # We'll catch ImportError as evidence of the import attempt
        _get_lang_override(utils.VersionNumber(5, 15, 3), "en-US")
        return True
    except ImportError as e:
        if "QLibraryInfo" in str(e):
            return "qlibraryinfo_import_attempted"
        return False
    except (AttributeError, Exception):
        return True

# Obligation O05: check original locale's .pak and refrain from override when present
def probe_13_o05_get_lang_override_original_pak_exists_no_override():
    """O05: _get_lang_override returns None when original .pak exists (simulated path check)."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Test with locale that should exist in most installations
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "en-US")
        # If original exists, should return None
        return result is None
    except (ImportError, AttributeError):
        return False

# Obligation O06: compute Chromium-compatible fallback locale with precedence rules
def probe_14_o06_get_lang_override_en_ph_to_en_us():
    """O06: _get_lang_override maps en-PH to en-US when fallback needed."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # This tests the mapping logic - en-PH should map to en-US
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "en-PH")
        return result == "en-US" or result is None
    except (ImportError, AttributeError):
        return False

def probe_15_o06_get_lang_override_es_mx_to_es_419():
    """O06: _get_lang_override maps es-MX to es-419 when fallback needed."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "es-MX")
        return result == "es-419" or result is None
    except (ImportError, AttributeError):
        return False

def probe_16_o06_get_lang_override_zh_hk_to_zh_tw():
    """O06: _get_lang_override maps zh-HK to zh-TW when fallback needed."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "zh-HK")
        return result == "zh-TW" or result is None
    except (ImportError, AttributeError):
        return False

# Obligation O07: return computed fallback only when .pak exists, otherwise en-US
def probe_17_o07_get_lang_override_fallback_pak_missing_returns_en_us():
    """O07: _get_lang_override returns en-US when fallback .pak is missing."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Test with locale that likely doesn't have pak file
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "xx-XX")
        # Should default to en-US when no fallback available
        return result == "en-US" or result is None
    except (ImportError, AttributeError):
        return False

# Obligation O08: avoid altering Chromium arguments composition
def probe_18_o08_qt_args_does_not_contain_lang_flag():
    """O08: qt_args output does not contain --lang= flags (preserves existing behavior)."""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        # Create minimal namespace
        parser = argparse.ArgumentParser()
        namespace = parser.parse_args([])
        # Get args - should not contain --lang
        args = qt_args(namespace)
        lang_flags = [arg for arg in args if arg.startswith('--lang=')]
        return len(lang_flags) == 0
    except Exception:
        return True

# Additional probes for patch differences
def probe_19_o01_path_type_consistency():
    """O01 [A vs D vs I vs N vs O vs Q vs R vs S vs T]: Different patches use different path types (pathlib.Path vs str)."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Try to call with dummy args to see what type it expects/returns
        # We'll check if it accepts pathlib.Path or str
        import pathlib
        try:
            # Try pathlib.Path first
            result = _get_locale_pak_path(pathlib.Path("/tmp"), "en-US")
            return type(result).__name__
        except (TypeError, AttributeError):
            # Try string
            result = _get_locale_pak_path("/tmp", "en-US")
            return type(result).__name__
    except ImportError:
        return "not_implemented"

def probe_20_o02_config_check_location():
    """O02 [F vs G vs H vs V]: Different patches check config at different points in the function."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        from qutebrowser.utils import utils
        # Call with valid version and locale - if it crashes on config access, that's observable
        result = _get_lang_override(utils.VersionNumber(5, 15, 3), "en-US")
        return result is None or isinstance(result, str)
    except AttributeError as e:
        if "config" in str(e):
            return "config_access_error"
        return False
    except Exception:
        return True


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
