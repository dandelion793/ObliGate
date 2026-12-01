def probe_01_unknown_identifier():
    """O01: Unknown identifier should trigger ValidationError ending with '<kind> not in [...]'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: All patches differ in exact message format and quoting"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('foo(1,2,3)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_02_rgb_wrong_count():
    """O01: rgb with wrong component count should raise ValidationError ending with 'expected 3 values for rgb'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different error messages and validation ordering"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('rgb(1,2)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_03_rgba_wrong_count():
    """O01: rgba with wrong component count should raise ValidationError ending with 'expected 4 values for rgba'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different error messages and validation ordering"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('rgba(1,2,3)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_04_hsv_wrong_count():
    """O01: hsv with wrong component count should raise ValidationError ending with 'expected 3 values for hsv'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different error messages and validation ordering"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('hsv(1,2,3,4)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_05_hsva_wrong_count():
    """O01: hsva with wrong component count should raise ValidationError ending with 'expected 4 values for hsva'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different error messages and validation ordering"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('hsva(1,2,3)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_06_hue_percentage_normalization():
    """O01: hsv(10%,10%,10%) should normalize hue to ~36 (not 25) - tests the core hue percentage fix
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different normalization logic"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('hsv(10%,10%,10%)')
        # Extract hue value from QColor if possible, otherwise return success indicator
        if hasattr(color, 'hue') and callable(color.hue):
            return color.hue()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_07_rgb_percentage_normalization():
    """O01: rgb(10%,10%,10%) should normalize to ~25-26 range (0-255), not 35-36 (0-359)
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different channel-specific normalization"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('rgb(10%,10%,10%)')
        if hasattr(color, 'red') and callable(color.red):
            return color.red()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_08_malformed_parentheses():
    """O01: Malformed parentheses like 'rgb(1,2,3' should raise ValidationError ending with 'must be a valid color'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different parsing robustness"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('rgb(1,2,3')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_09_malformed_hex():
    """O01: Invalid hex like '#00000G' should raise ValidationError ending with 'must be a valid color'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different malformed input handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('#00000G')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_10_free_string():
    """O01: Free string like 'foobar' should raise ValidationError ending with 'must be a valid color'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different malformed input handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('foobar')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_11_decimal_input():
    """O01: Decimal input like 'rgb(0.5,0.5,0.5)' should be interpreted as fractions of 0-255 range
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different decimal handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('rgb(0.5,0.5,0.5)')
        if hasattr(color, 'red') and callable(color.red):
            return color.red()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_12_hue_decimal_input():
    """O01: Hue decimal input like 'hsv(0.1,0.1,0.1)' should be interpreted as fraction of 0-359 range (~36)
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different decimal handling for hue"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('hsv(0.1,0.1,0.1)')
        if hasattr(color, 'hue') and callable(color.hue):
            return color.hue()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_13_whitespace_tolerance():
    """PRESERVE: Whitespace around values should be tolerated (e.g., 'rgb( 1 , 2 , 3 )')
    PRESERVE [all patches]: This behavior should remain consistent across all implementations"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('rgb( 1 , 2 , 3 )')
        if hasattr(color, 'red') and callable(color.red):
            return color.red()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_14_transparent_color():
    """PRESERVE: 'transparent' should still work as before
    PRESERVE [all patches]: This behavior should remain consistent across all implementations"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('transparent')
        if hasattr(color, 'isValid') and callable(color.isValid):
            return color.isValid()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_15_named_color():
    """PRESERVE: Named colors like 'red' should still work as before
    PRESERVE [all patches]: This behavior should remain consistent across all implementations"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('red')
        if hasattr(color, 'red') and callable(color.red):
            return color.red()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_16_hex_color():
    """PRESERVE: Valid hex colors like '#ff0000' should still work as before
    PRESERVE [all patches]: This behavior should remain consistent across all implementations"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('#ff0000')
        if hasattr(color, 'red') and callable(color.red):
            return color.red()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_17_empty_input():
    """O01: Empty string should raise ValidationError ending with 'must be a valid color'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different empty input handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_18_boundary_values():
    """O01: Boundary values like 'hsv(0%,100%,100%)' should be accepted and normalized correctly
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different boundary handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('hsv(0%,100%,100%)')
        if hasattr(color, 'hue') and callable(color.hue):
            return color.hue()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"

def probe_19_invalid_component_value():
    """O01: Component outside range like 'hsv(400%,10%,10%)' should raise ValidationError ending with 'must be a valid color value'
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different range validation"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        QtColor().to_py('hsv(400%,10%,10%)')
    except ValidationError as e:
        return str(e)
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"
    return "no exception"

def probe_20_mixed_numeric_types():
    """O01: Mixed numeric types like 'hsv(10%,0.5,200)' should be handled consistently
    O01 [A vs B vs C vs D vs E vs F vs G vs H vs I vs J vs K vs L vs M vs N vs O vs P vs Q vs R vs S vs T vs U vs V]: Different mixed type handling"""
    from qutebrowser.config.configtypes import QtColor
    from qutebrowser.config.configexc import ValidationError
    try:
        color = QtColor().to_py('hsv(10%,0.5,200)')
        if hasattr(color, 'hue') and callable(color.hue):
            return color.hue()
        return "success"
    except ValidationError as e:
        return f"validation error: {str(e)}"
    except Exception as e:
        return f"unexpected exception: {type(e).__name__}"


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
