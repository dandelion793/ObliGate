"""PROBES for color configuration input validation and parsing change request."""

import re


def probe_01_unknown_identifier():
    """O01: Unknown identifier triggers ValidationError with message ending in '<kind> not in [...]'.
    
    Tests 'foo(1,2,3)' → should raise ValidationError with message ending in 
    'foo not in [\'hsv\', \'hsva\', \'rgb\', \'rgba\']'
    """
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('foo(1,2,3)')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_02_rgb_too_few_values():
    """O01: rgb with too few values raises ValidationError ending in 'expected 3 values for rgb'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('rgb(1,2)')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_03_rgba_too_many_values():
    """O01: rgba with too many values raises ValidationError ending in 'expected 4 values for rgba'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('rgba(1,2,3,4,5)')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_04_hsv_three_values():
    """O01: hsv with exactly three values should succeed (no exception)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsv(10,20,30)')
        return {'type': 'hsv', 'components': [c.hue, c.saturation, c.value]}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_05_hsva_four_values():
    """O01: hsva with exactly four values should succeed (no exception)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsva(10,20,30,0.5)')
        return {'type': 'hsva', 'components': [c.hue, c.saturation, c.value, c.alpha]}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_06_hue_percentage_normalization():
    """O01: Hue percentage '10%' should normalize to ~36 (10% of 359), not ~25 (10% of 255)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsv(10%,50%,50%)')
        return round(c.hue, 1)  # Should be ~35.9, not ~25.5
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_07_saturation_percentage_normalization():
    """O01: Saturation percentage '50%' should normalize to 127.5 (50% of 255)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsv(0,50%,50%)')
        return round(c.saturation, 1)
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_08_alpha_decimal_normalization():
    """O01: Alpha decimal '0.5' should normalize to 127.5 (0.5 * 255)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('rgba(0,0,0,0.5)')
        return round(c.alpha, 1)
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_09_invalid_component_value():
    """O01: Component outside valid range (e.g., hue=400) raises ValidationError ending in 'must be a valid color value'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('hsv(400,50,50)')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_10_malformed_parentheses():
    """O01: Missing closing parenthesis raises ValidationError ending in 'must be a valid color'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('rgb(1,2,3')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_11_free_string_input():
    """O01: Free string 'foobar' raises ValidationError ending in 'must be a valid color'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('foobar')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_12_invalid_hex():
    """O01: Invalid hex '#00000G' raises ValidationError ending in 'must be a valid color'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('#00000G')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_13_whitespace_tolerance():
    """PRESERVE: Input with optional whitespace (e.g., '  rgb(  1 , 2 , 3  )  ') should parse successfully."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('  rgb(  1 , 2 , 3  )  ')
        return {'r': c.red, 'g': c.green, 'b': c.blue}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_14_rgb_integer_components():
    """PRESERVE: rgb(1,2,3) should produce RGB color with integer components."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('rgb(1,2,3)')
        return {'r': c.red, 'g': c.green, 'b': c.blue}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_15_rgba_alpha_component():
    """PRESERVE: rgba(1,2,3,0.8) should preserve alpha component correctly."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('rgba(1,2,3,0.8)')
        return round(c.alpha, 1)
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_16_hsv_component_order_preservation():
    """PRESERVE: hsv(120,100,100) should yield hue=120, saturation=100, value=100 (not swapped)."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsv(120,100,100)')
        return {'h': c.hue, 's': c.saturation, 'v': c.value}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_17_mixed_numeric_types():
    """O01: Mixed numeric types 'hsv(50%,0.5,200)' should parse and normalize correctly."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        c = Color('hsv(50%,0.5,200)')
        return {'h': round(c.hue, 1), 's': round(c.saturation, 1), 'v': c.value}
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)


def probe_18_empty_input():
    """O01: Empty string '' should raise ValidationError ending in 'must be a valid color'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_19_negative_component():
    """O01: Negative component '-10' should raise ValidationError ending in 'must be a valid color value'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('rgb(-10,0,0)')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
    return None


def probe_20_unbalanced_parentheses():
    """O01: Extra closing parenthesis 'rgb(1,2,3))' should raise ValidationError ending in 'must be a valid color'."""
    try:
        from qutebrowser.config.configtypes import Color  # type: ignore
        Color('rgb(1,2,3))')
    except Exception as e:
        if hasattr(e, 'args') and e.args:
            return str(e.args[0])
        return str(e)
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
