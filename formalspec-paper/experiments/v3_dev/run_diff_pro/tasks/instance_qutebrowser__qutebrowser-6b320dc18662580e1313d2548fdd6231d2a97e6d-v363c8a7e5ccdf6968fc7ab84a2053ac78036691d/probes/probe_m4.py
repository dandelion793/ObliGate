def probe_01_hsv_hue_percentage():
    """O01: hsv(100%, 100%, 100%) should parse to hue=359, not 255.
    All patches must handle this correctly to satisfy the requirement.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(100%, 100%, 100%)")
        return (color.hue(), color.saturation(), color.value())
    except ValidationError:
        return "ValidationError"

def probe_02_hsv_hue_50_percent():
    """O01: hsv(50%, 100%, 100%) should parse to hue=179 or 180 (rounded).
    Different patches may use int() vs round() leading to different results.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(50%, 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_03_hsv_hue_0_percent():
    """O01: hsv(0%, 100%, 100%) should parse to hue=0.
    Boundary case for percentage parsing.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(0%, 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_04_hsva_hue_percentage():
    """O01: hsva(100%, 100%, 100%, 100%) should parse to hue=359.
    Tests alpha channel handling with correct hue scaling.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsva(100%, 100%, 100%, 100%)")
        return (color.hue(), color.saturation(), color.value(), color.alpha())
    except ValidationError:
        return "ValidationError"

def probe_05_rgb_percentage_unchanged():
    """PRESERVE: rgb(100%, 100%, 100%) should still parse to (255, 255, 255).
    RGB components must continue using 0-255 range, not 0-359.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("rgb(100%, 100%, 100%)")
        return (color.red(), color.green(), color.blue())
    except ValidationError:
        return "ValidationError"

def probe_06_rgba_percentage_unchanged():
    """PRESERVE: rgba(100%, 100%, 100%, 100%) should still parse to (255, 255, 255, 255).
    RGBA components must continue using 0-255 range.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("rgba(100%, 100%, 100%, 100%)")
        return (color.red(), color.green(), color.blue(), color.alpha())
    except ValidationError:
        return "ValidationError"

def probe_07_hsv_absolute_values_unchanged():
    """PRESERVE: hsv(359, 255, 255) should parse to hue=359, not be affected by percentage logic.
    Absolute values must continue working as before.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(359, 255, 255)")
        return (color.hue(), color.saturation(), color.value())
    except ValidationError:
        return "ValidationError"

def probe_08_invalid_function_name():
    """O01: Invalid color function names should raise ValidationError.
    Tests validation of function name itself.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("xyz(100%, 100%, 100%)")
        return "no_error"
    except ValidationError as e:
        return "ValidationError"

def probe_09_hsv_wrong_component_count():
    """O01: hsv with wrong number of components should raise ValidationError.
    Tests validation of component count for hsv.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("hsv(100%, 100%)")
        return "no_error"
    except ValidationError as e:
        return "ValidationError"

def probe_10_hsva_wrong_component_count():
    """O01: hsva with wrong number of components should raise ValidationError.
    Tests validation of component count for hsva.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("hsva(100%, 100%, 100%)")
        return "no_error"
    except ValidationError as e:
        return "ValidationError"

def probe_11_rgb_wrong_component_count():
    """O01: rgb with wrong number of components should raise ValidationError.
    Tests validation of component count for rgb.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("rgb(100%, 100%)")
        return "no_error"
    except ValidationError as e:
        return "ValidationError"

def probe_12_hsv_hue_99_percent():
    """O01 [A vs H vs R vs T]: hsv(99%, 100%, 100%) should parse to hue=356 or 357.
    Different rounding strategies (int vs round) and floating point precision handling lead to differences.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(99%, 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_13_hsv_hue_1_percent():
    """O01 [A vs H vs R vs T]: hsv(1%, 100%, 100%) should parse to hue=3 or 4.
    Boundary case where rounding vs truncation matters most.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(1%, 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_14_hsv_mixed_formats():
    """O01 [A vs E vs Q vs T]: hsv(50%, 255, 255) should parse with hue=179/180 and others unchanged.
    Tests mixed percentage and absolute values in same call.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(50%, 255, 255)")
        return (color.hue(), color.saturation(), color.value())
    except ValidationError:
        return "ValidationError"

def probe_15_hsva_mixed_formats():
    """O01 [A vs E vs Q vs T]: hsva(50%, 255, 255, 128) should parse with hue=179/180 and others unchanged.
    Tests mixed formats with alpha channel.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsva(50%, 255, 255, 128)")
        return (color.hue(), color.saturation(), color.value(), color.alpha())
    except ValidationError:
        return "ValidationError"

def probe_16_hsv_float_percentage():
    """O01 [B vs E vs T]: hsv(33.3%, 100%, 100%) should handle float percentages.
    Different patches handle float parsing differently (round vs int, precision issues).
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(33.3%, 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_17_hsv_empty_string():
    """O01: Empty string should raise ValidationError.
    Tests basic error handling for invalid input.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("")
        return "no_error"
    except ValidationError:
        return "ValidationError"

def probe_18_hsv_invalid_percentage():
    """O01: hsv(100%%, 100%, 100%) should raise ValidationError for malformed percentage.
    Tests robustness against double % signs.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("hsv(100%%, 100%, 100%)")
        return "no_error"
    except ValidationError:
        return "ValidationError"

def probe_19_hsv_trailing_whitespace():
    """O01 [M vs S]: hsv(100% , 100%, 100%) should handle whitespace after %.
    Some patches strip whitespace, others don't.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py("hsv(100% , 100%, 100%)")
        return color.hue()
    except ValidationError:
        return "ValidationError"

def probe_20_hsv_non_numeric():
    """O01: hsv(foo%, 100%, 100%) should raise ValidationError for non-numeric percentage.
    Tests error handling for invalid numeric input.
    """
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py("hsv(foo%, 100%, 100%)")
        return "no_error"
    except ValidationError:
        return "ValidationError"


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
