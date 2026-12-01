"""PROBES for QtColor hue percentage parsing fix."""

import re
import sys
from typing import Any, Optional, Union

def probe_01_hsv_hue_100_percent():
    """O01: hsv(100%, 100%, 100%) should parse to hue=359, not 255"""
    # Import inside function to avoid early ImportError
    from qutebrowser.config.configtypes import QtColor
    from PyQt5.QtGui import QColor
    color = QtColor().to_py('hsv(100%, 100%, 100%)')
    # Extract hue value from QColor
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_02_hsv_hue_50_percent():
    """O01: hsv(50%, 100%, 100%) should parse to hue=179 (50% of 359)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(50%, 100%, 100%)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_03_hsv_hue_0_percent():
    """O01: hsv(0%, 100%, 100%) should parse to hue=0"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(0%, 100%, 100%)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_04_hsva_hue_100_percent():
    """O01: hsva(100%, 100%, 100%, 100%) should parse to hue=359, alpha=255"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsva(100%, 100%, 100%, 100%)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value(), 'alpha': color.alpha()}

def probe_05_hsv_saturation_100_percent():
    """O01: saturation component in hsv should still scale to 0-255 (not 0-359)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(0%, 100%, 100%)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_06_hsv_value_100_percent():
    """O01: value component in hsv should still scale to 0-255 (not 0-359)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(0%, 100%, 100%)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_07_hsva_alpha_50_percent():
    """O01: alpha component in hsva should scale to 0-255 (50% -> 127.5 -> 127 or 128)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsva(0%, 0%, 0%, 50%)')
    return {'alpha': color.alpha()}

def probe_08_rgb_unchanged():
    """PRESERVE: rgb(255, 0, 0) should remain unchanged (red)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('rgb(255, 0, 0)')
    return {'red': color.red(), 'green': color.green(), 'blue': color.blue()}

def probe_09_rgba_unchanged():
    """PRESERVE: rgba(255, 0, 0, 128) should remain unchanged (semi-transparent red)"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('rgba(255, 0, 0, 128)')
    return {'red': color.red(), 'green': color.green(), 'blue': color.blue(), 'alpha': color.alpha()}

def probe_10_hsv_invalid_function():
    """O01: Invalid function name like 'hsl' should raise ValidationError"""
    from qutebrowser.config.configtypes import QtColor
    try:
        QtColor().to_py('hsl(0, 0, 0)')
        return {'error': None}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_11_hsv_wrong_component_count():
    """O01: hsv with wrong number of components (e.g., 4 args) should raise ValidationError"""
    from qutebrowser.config.configtypes import QtColor
    try:
        QtColor().to_py('hsv(0%, 0%, 0%, 0%)')
        return {'error': None}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_12_hsva_wrong_component_count():
    """O01: hsva with wrong number of components (e.g., 3 args) should raise ValidationError"""
    from qutebrowser.config.configtypes import QtColor
    try:
        QtColor().to_py('hsva(0%, 0%, 0%)')
        return {'error': None}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_13_hsv_boundary_hue_359():
    """O01: hsv(359, 100, 100) should be accepted as valid integer hue"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(359, 100, 100)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_14_hsv_boundary_hue_360():
    """O01: hsv(360, 100, 100) should be rejected or normalized (boundary test)"""
    from qutebrowser.config.configtypes import QtColor
    try:
        color = QtColor().to_py('hsv(360, 100, 100)')
        return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_15_hsv_mixed_units():
    """O01: hsv(50%, 128, 200) should handle mixed % and integer units correctly"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsv(50%, 128, 200)')
    return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}

def probe_16_hsv_negative_hue():
    """O01: hsv(-10%, 100, 100) should handle negative percentage correctly (clamp or error)"""
    from qutebrowser.config.configtypes import QtColor
    try:
        color = QtColor().to_py('hsv(-10%, 100, 100)')
        return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_17_hsva_alpha_0_percent():
    """O01: hsva(0%, 0%, 0%, 0%) should produce alpha=0"""
    from qutebrowser.config.configtypes import QtColor
    color = QtColor().to_py('hsva(0%, 0%, 0%, 0%)')
    return {'alpha': color.alpha()}

def probe_18_hsv_empty_string():
    """O01: Empty string should raise ValidationError"""
    from qutebrowser.config.configtypes import QtColor
    try:
        QtColor().to_py('')
        return {'error': None}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_19_hsv_whitespace():
    """O01: Whitespace-only string should raise ValidationError"""
    from qutebrowser.config.configtypes import QtColor
    try:
        QtColor().to_py('   ')
        return {'error': None}
    except Exception as e:
        return {'error_type': type(e).__name__}

def probe_20_hsv_trailing_comma():
    """O01: hsv(100%, 100%, 100%,) with trailing comma should be handled gracefully"""
    from qutebrowser.config.configtypes import QtColor
    try:
        color = QtColor().to_py('hsv(100%, 100%, 100%,)')
        return {'hue': color.hue(), 'saturation': color.saturation(), 'value': color.value()}
    except Exception as e:
        return {'error_type': type(e).__name__}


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
