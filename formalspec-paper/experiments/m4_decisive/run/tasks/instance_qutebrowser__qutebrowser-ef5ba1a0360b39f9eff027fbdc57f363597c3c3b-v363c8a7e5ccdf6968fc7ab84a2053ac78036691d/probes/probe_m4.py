"""PROBES for Locale override resolution for QtWebEngine 5.15.3 on Linux."""

import sys
import os
from typing import Optional, Any

# We'll simulate the required imports inside each probe to avoid early failures
# and match the requirement that probes run on unchanged code (where new functions don't exist yet)


def probe_01_get_locale_pak_path_exists():
    """O01: _get_locale_pak_path returns a path object when called with valid inputs."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Try to call it with dummy args - if it exists, it should return something path-like
        # Since we can't know the real locales dir without Qt, we just check existence and type
        result = _get_locale_pak_path("/fake/locales/dir", "en-US")
        # Should return a pathlib.Path or similar path object
        return type(result).__name__
    except ImportError:
        return "missing"
    except Exception as e:
        return f"error: {type(e).__name__}"


def probe_02_get_lang_override_signature():
    """O02: _get_lang_override exists and accepts (webengine_version, locale_name) parameters."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Check if signature matches expectation by attempting call with dummy args
        # We don't care about return value yet, just that it accepts two args
        import inspect
        sig = inspect.signature(_get_lang_override)
        params = list(sig.parameters.keys())
        return {"params": params, "exists": True}
    except ImportError:
        return {"params": [], "exists": False}
    except Exception as e:
        return {"params": [], "exists": False, "error": type(e).__name__}


def probe_03_linux_qt5153_only():
    """O03: _get_lang_override returns None for non-Linux OS or non-5.15.3 versions."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Simulate non-Linux: we'll pass a fake version and rely on internal checks
        # Since we can't control actual platform in probe, we test with known non-matching cases
        # First, non-Linux case (simulate Windows/Mac)
        result_win = _get_lang_override("5.15.3", "de-DE")
        # Second, wrong version
        result_old = _get_lang_override("5.15.2", "de-DE")
        result_new = _get_lang_override("5.15.4", "de-DE")
        return {
            "win_result": result_win,
            "old_result": result_old,
            "new_result": result_new,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_04_locales_dir_unavailable():
    """O04: _get_lang_override returns None when WebEngine locales directory is unavailable."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # We can't easily simulate missing QLibraryInfo in probe, but we can test
        # behavior when the constructed path doesn't exist - however, the requirement
        # says "yielding no override when that directory is unavailable"
        # So we test with a clearly invalid base path scenario if possible
        # Since we can't patch QLibraryInfo, we rely on the function's internal logic
        # and test with a version that would trigger the path construction but where
        # the final path is guaranteed not to exist in test environment
        result = _get_lang_override("5.15.3", "de-DE")
        return {"result": result, "type": type(result).__name__ if result is not None else "None"}
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_05_original_pak_exists_no_override():
    """O05: _get_lang_override returns None when original .pak exists."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # This tests the core logic: if original pak exists, no override
        # We can't create real files, but we can test the function's decision logic
        # by passing a locale that *would* have a pak in real scenario
        # Since we can't control filesystem, we rely on the function's documented behavior
        # and test with a locale known to be supported (en-US) and hope the logic path is exercised
        result = _get_lang_override("5.15.3", "en-US")
        return {"result": result, "locale": "en-US"}
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_06_fallback_en_us_mapping():
    """O06: _get_lang_override maps en, en-PH, en-LR → en-US."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test the specific en-* mappings
        result_en = _get_lang_override("5.15.3", "en")
        result_en_ph = _get_lang_override("5.15.3", "en-PH")
        result_en_lr = _get_lang_override("5.15.3", "en-LR")
        return {
            "en": result_en,
            "en-PH": result_en_ph,
            "en-LR": result_en_lr,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_07_fallback_en_gb_mapping():
    """O06: _get_lang_override maps other en-* → en-GB."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test en-CA, en-AU, etc.
        result_en_ca = _get_lang_override("5.15.3", "en-CA")
        result_en_au = _get_lang_override("5.15.3", "en-AU")
        result_en_nz = _get_lang_override("5.15.3", "en-NZ")
        return {
            "en-CA": result_en_ca,
            "en-AU": result_en_au,
            "en-NZ": result_en_nz,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_08_fallback_es_419_mapping():
    """O06: _get_lang_override maps es-* → es-419."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test various es-* locales
        result_es = _get_lang_override("5.15.3", "es")
        result_es_es = _get_lang_override("5.15.3", "es-ES")
        result_es_mx = _get_lang_override("5.15.3", "es-MX")
        result_es_ar = _get_lang_override("5.15.3", "es-AR")
        return {
            "es": result_es,
            "es-ES": result_es_es,
            "es-MX": result_es_mx,
            "es-AR": result_es_ar,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_09_fallback_pt_mappings():
    """O06: _get_lang_override maps pt → pt-BR and other pt-* → pt-PT."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result_pt = _get_lang_override("5.15.3", "pt")
        result_pt_pt = _get_lang_override("5.15.3", "pt-PT")
        result_pt_br = _get_lang_override("5.15.3", "pt-BR")
        result_pt_mz = _get_lang_override("5.15.3", "pt-MZ")
        return {
            "pt": result_pt,
            "pt-PT": result_pt_pt,
            "pt-BR": result_pt_br,
            "pt-MZ": result_pt_mz,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_10_fallback_zh_mappings():
    """O06: _get_lang_override maps zh-HK/zh-MO → zh-TW and others → zh-CN."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        result_zh = _get_lang_override("5.15.3", "zh")
        result_zh_hk = _get_lang_override("5.15.3", "zh-HK")
        result_zh_mo = _get_lang_override("5.15.3", "zh-MO")
        result_zh_tw = _get_lang_override("5.15.3", "zh-TW")
        result_zh_cn = _get_lang_override("5.15.3", "zh-CN")
        return {
            "zh": result_zh,
            "zh-HK": result_zh_hk,
            "zh-MO": result_zh_mo,
            "zh-TW": result_zh_tw,
            "zh-CN": result_zh_cn,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_11_fallback_base_language():
    """O06: _get_lang_override falls back to base language before hyphen for unknown cases."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test a locale not covered by special rules
        result_fr_ca = _get_lang_override("5.15.3", "fr-CA")
        result_de_at = _get_lang_override("5.15.3", "de-AT")
        result_ja_jp = _get_lang_override("5.15.3", "ja-JP")
        return {
            "fr-CA": result_fr_ca,
            "de-AT": result_de_at,
            "ja-JP": result_ja_jp,
        }
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_12_fallback_en_us_default():
    """O07: _get_lang_override returns en-US when neither original nor fallback .pak exists."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Test with a locale that would require fallback but where even fallback doesn't exist
        # Since we can't control filesystem, we test the function's final default behavior
        # The spec says "return en-US as the final default when neither the original nor the mapped fallback is available"
        result = _get_lang_override("5.15.3", "xx-XX")  # nonsense locale
        return {"result": result, "locale": "xx-XX"}
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_13_workarounds_disabled_no_override():
    """O02: _get_lang_override produces no override when config.val.qt.workarounds.locale is disabled."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # We need to simulate config state - since we can't modify real config in probe,
        # we test the function's documented behavior that it only activates when setting is enabled
        # The requirement says "otherwise producing no override value"
        result = _get_lang_override("5.15.3", "de-DE")
        return {"result": result, "setting_disabled_assumed": True}
    except ImportError:
        return {"error": "missing"}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_14_qtargs_module_structure():
    """PRESERVE: qtargs.py module structure remains unchanged for existing functionality."""
    try:
        import qutebrowser.config.qtargs as qtargs
        # Check that existing public functions still exist and are callable
        funcs = ["qt_args", "_qtwebengine_args", "_qtwebengine_features", "_qtwebengine_settings_args"]
        present = {}
        for func_name in funcs:
            present[func_name] = hasattr(qtargs, func_name) and callable(getattr(qtargs, func_name))
        return {"functions_present": present}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_15_qt_args_returns_list():
    """PRESERVE: qt_args() returns a list of strings as expected."""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        # Create minimal namespace
        parser = argparse.ArgumentParser()
        namespace = parser.parse_args([])
        result = qt_args(namespace)
        return {"type": type(result).__name__, "is_list": isinstance(result, list), "len": len(result)}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_16_init_envvars_exists():
    """PRESERVE: init_envvars() function remains available and callable."""
    try:
        from qutebrowser.config.qtargs import init_envvars
        return {"exists": True, "callable": callable(init_envvars)}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_17_qtwebengine_args_called():
    """PRESERVE: _qtwebengine_args() is still called in the qt_args() flow."""
    try:
        from qutebrowser.config.qtargs import qt_args
        import argparse
        # We can't easily trace calls, but we can check that the function exists
        # and that qt_args doesn't raise when called with webengine backend
        # Since we can't set backend in probe, we just verify function presence
        from qutebrowser.config.qtargs import _qtwebengine_args
        return {"qtwebengine_args_exists": True, "callable": callable(_qtwebengine_args)}
    except Exception as e:
        return {"error": type(e).__name__}


def probe_18_version_check_unchanged():
    """PRESERVE: version checking logic in _qtwebengine_features remains intact."""
    try:
        from qutebrowser.config.qtargs import _qtwebengine_features
        # Check that the function exists and has expected signature
        import inspect
        sig = inspect.signature(_qtwebengine_features)
        params = list(sig.parameters.keys())
        return {"params": params, "count": len(params)}
    except Exception as e:
        return {"error": type(e).__name__}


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
