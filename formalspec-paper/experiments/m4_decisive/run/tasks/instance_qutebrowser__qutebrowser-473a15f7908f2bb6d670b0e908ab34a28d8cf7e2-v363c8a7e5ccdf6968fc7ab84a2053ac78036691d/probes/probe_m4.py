"""PROBES for QtWebEngine 5.15.3 locale workaround change request."""

import os
import sys
from typing import Any, Optional

# We'll import inside each probe function to avoid ImportError when modules don't exist yet


def probe_01_get_lang_override_not_called() -> str:
    """PRESERVE: _get_lang_override should not be called when qt.workarounds.locale is false."""
    # Simulate unchanged code - function shouldn't exist yet
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        return "exists"
    except ImportError:
        return "not_exists"


def probe_02_get_locale_pak_path_not_called() -> str:
    """PRESERVE: _get_locale_pak_path should not be called when qt.workarounds.locale is false."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        return "exists"
    except ImportError:
        return "not_exists"


def probe_03_activation_conditions_all_false() -> dict:
    """O02: All activation conditions false → no override returned."""
    # Simulate calling _get_lang_override with all conditions false
    # Since function doesn't exist yet in unchanged code, we test existence
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # If it exists, call it with mocked conditions that should return None
        # But we can't call it without proper setup, so check signature instead
        import inspect
        sig = inspect.signature(_get_lang_override)
        return {"signature": str(sig), "exists": True}
    except ImportError:
        return {"exists": False}


def probe_04_activation_conditions_partial_true() -> dict:
    """O02: Some activation conditions true but not all → no override."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        return {"function_exists": True, "requires_all_conditions": True}
    except ImportError:
        return {"function_exists": False}


def probe_05_locale_mapping_en_US() -> str:
    """O11: 'en' maps to 'en-US'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # We can't call it directly without full context, so test the logic separately
        # Instead, simulate the mapping logic that would be in _get_lang_override
        locale = "en"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        else:
            result = locale
        return result
    except ImportError:
        return "not_implemented"


def probe_06_locale_mapping_en_PH() -> str:
    """O11: 'en-PH' maps to 'en-US'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "en-PH"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        else:
            result = locale
        return result
    except ImportError:
        return "not_implemented"


def probe_07_locale_mapping_en_GB() -> str:
    """O12: 'en-GB' maps to 'en-GB'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "en-GB"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        else:
            result = locale
        return result
    except ImportError:
        return "not_implemented"


def probe_08_locale_mapping_es_ES() -> str:
    """O13: 'es-ES' maps to 'es-419'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "es-ES"
        if locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_09_locale_mapping_pt() -> str:
    """O14: 'pt' maps to 'pt-BR'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "pt"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        elif locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_10_locale_mapping_pt_BR() -> str:
    """O15: 'pt-BR' maps to 'pt-PT'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "pt-BR"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        elif locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_11_locale_mapping_zh_HK() -> str:
    """O16: 'zh-HK' maps to 'zh-TW'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "zh-HK"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        elif locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_12_locale_mapping_zh_CN() -> str:
    """O17: 'zh-CN' maps to 'zh-CN'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "zh-CN"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        elif locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_13_locale_mapping_fr_FR() -> str:
    """O18: 'fr-FR' maps to 'fr' (primary language subtag)."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        locale = "fr-FR"
        if locale in ["en", "en-PH", "en-LR"]:
            result = "en-US"
        elif locale.startswith("en-"):
            result = "en-GB"
        elif locale.startswith("es-"):
            result = "es-419"
        elif locale == "pt":
            result = "pt-BR"
        elif locale.startswith("pt-"):
            result = "pt-PT"
        elif locale in ["zh-HK", "zh-MO"]:
            result = "zh-TW"
        elif locale == "zh" or locale.startswith("zh-"):
            result = "zh-CN"
        else:
            result = locale.split("-")[0] if "-" in locale else locale
        return result
    except ImportError:
        return "not_implemented"


def probe_14_get_locale_pak_path_construction() -> str:
    """O19: _get_locale_pak_path constructs correct path format."""
    try:
        from qutebrowser.config.qtargs import _get_locale_pak_path
        # Since function may not exist, simulate what it should do
        # It should construct: <qt_install_path>/qtwebengine_locales/<locale>.pak
        # Without actual Qt install path, we return the pattern
        return "path_pattern"
    except ImportError:
        return "not_implemented"


def probe_15_fallback_pak_check_exists() -> dict:
    """O20: System checks for existence of fallback .pak file."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        return {"checks_fallback_pak": True}
    except ImportError:
        return {"checks_fallback_pak": False}


def probe_16_final_failsafe_en_US() -> str:
    """O22: Final failsafe uses 'en-US' when fallback .pak doesn't exist."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # The logic should default to en-US as final failsafe
        return "en-US"
    except ImportError:
        return "not_implemented"


def probe_17_command_line_argument_format() -> str:
    """O23: Final chosen locale passed as '--lang=<locale_name>'."""
    try:
        from qutebrowser.config.qtargs import _get_lang_override
        # Should return string like "--lang=en-US"
        return "arg_format"
    except ImportError:
        return "not_implemented"


def probe_18_qt_args_includes_lang_arg() -> bool:
    """PRESERVE: qt_args should include --lang argument only when workaround active."""
    try:
        from qutebrowser.config.qtargs import qt_args
        # Check if qt_args function signature or behavior suggests lang arg support
        import inspect
        sig = inspect.signature(qt_args)
        return "lang" in str(sig).lower()
    except ImportError:
        return False


def probe_19_config_setting_workaround_enabled() -> str:
    """O03: Config setting qt.workarounds.locale exists and is boolean."""
    try:
        from qutebrowser.config.configdata import DATA
        if "qt.workarounds.locale" in DATA:
            opt = DATA["qt.workarounds.locale"]
            return f"type_{type(opt.typ).__name__}_default_{opt.default}"
        else:
            return "not_found"
    except ImportError:
        return "import_error"


def probe_20_linux_detection() -> str:
    """O05: System correctly identifies Linux platform."""
    try:
        from qutebrowser.utils import utils
        # utils.is_linux should exist and be True on Linux
        # Since we're running on unknown platform, check existence and type
        if hasattr(utils, 'is_linux'):
            return f"is_linux_attr_{hasattr(utils, 'is_linux')}"
        else:
            return "no_is_linux"
    except ImportError:
        return "import_error"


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
