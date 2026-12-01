import numpy as np
import astropy.units as u


def probe_01_float16_scalar_multiplication():
    """PRESERVE: float16 scalar multiplication produces Quantity with float64 dtype"""
    result = np.float16(1) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_02_float32_scalar_multiplication():
    """PRESERVE: float32 scalar multiplication preserves float32 dtype"""
    result = np.float32(1) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_03_float64_scalar_multiplication():
    """PRESERVE: float64 scalar multiplication preserves float64 dtype"""
    result = np.float64(1) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_04_float128_scalar_multiplication():
    """PRESERVE: float128 scalar multiplication preserves float128 dtype (if available)"""
    try:
        result = np.float128(1) * u.km
        return {'dtype': str(result.dtype), 'value': float(result.value)}
    except AttributeError:
        return {'dtype': 'not_available', 'value': None}


def probe_05_float_scalar_multiplication():
    """PRESERVE: built-in float scalar multiplication produces float64 dtype"""
    result = float(1) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_06_float__scalar_multiplication():
    """PRESERVE: np.float_ scalar multiplication produces float64 dtype"""
    result = np.float_(1) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_07_float16_array_multiplication():
    """O03: float16 array multiplication should preserve float16 dtype (but currently upgrades)"""
    arr = np.array([1.0, 2.0], dtype=np.float16)
    result = arr * u.km
    return {'dtype': str(result.dtype), 'shape': result.shape, 'value_dtype': str(result.value.dtype)}


def probe_08_float16_zero_multiplication():
    """O03: float16 zero scalar multiplication should preserve float16 dtype"""
    result = np.float16(0) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_09_float16_negative_multiplication():
    """O03: float16 negative scalar multiplication should preserve float16 dtype"""
    result = np.float16(-1.5) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_10_float16_large_value_multiplication():
    """O03: float16 large value scalar multiplication should preserve float16 dtype"""
    # Use max value that fits in float16
    result = np.float16(65504.0) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_11_float16_inf_multiplication():
    """O03: float16 inf scalar multiplication should preserve float16 dtype"""
    result = np.float16(np.inf) * u.km
    return {'dtype': str(result.dtype), 'value': str(result.value) if np.isinf(result.value) else float(result.value)}


def probe_12_float16_nan_multiplication():
    """O03: float16 nan scalar multiplication should preserve float16 dtype"""
    result = np.float16(np.nan) * u.km
    return {'dtype': str(result.dtype), 'value': 'nan' if np.isnan(result.value) else float(result.value)}


def probe_13_float16_with_unit_conversion():
    """O03: float16 scalar with unit conversion should preserve float16 dtype"""
    result = np.float16(1) * u.m
    converted = result.to(u.km)
    return {'original_dtype': str(result.dtype), 'converted_dtype': str(converted.dtype)}


def probe_14_float16_quantity_creation():
    """O03: Direct Quantity creation from float16 should preserve float16 dtype"""
    from astropy.units import Quantity
    result = Quantity(np.float16(1), unit=u.km)
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_15_float16_array_quantity_creation():
    """O03: Direct Quantity creation from float16 array should preserve float16 dtype"""
    from astropy.units import Quantity
    arr = np.array([1.0, 2.0], dtype=np.float16)
    result = Quantity(arr, unit=u.km)
    return {'dtype': str(result.dtype), 'shape': result.shape}


def probe_16_float16_mixed_precision_operation():
    """O03: float16 mixed with float32 should preserve appropriate precision"""
    a = np.float16(1)
    b = np.float32(2)
    result = a * u.km + b * u.m
    return {'dtype': str(result.dtype), 'value': float(result.to(u.km).value)}


def probe_17_float16_ufunc_application():
    """O03: Applying ufunc to float16 Quantity should preserve float16 dtype"""
    result = np.float16(1) * u.km
    sqrt_result = np.sqrt(result)
    return {'original_dtype': str(result.dtype), 'sqrt_dtype': str(sqrt_result.dtype)}


def probe_18_float16_dimensionless_quantity():
    """O03: float16 dimensionless quantity should preserve float16 dtype"""
    result = np.float16(1) * u.dimensionless_unscaled
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_19_float16_small_value_multiplication():
    """O03: float16 very small value scalar multiplication should preserve float16 dtype"""
    result = np.float16(1e-4) * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


def probe_20_float16_from_string_conversion():
    """O03: float16 created via string conversion should preserve float16 dtype"""
    # This tests the path where string parsing might affect dtype handling
    from astropy.units import Quantity
    # Create a Quantity from string that should be parsed as float16
    # Since direct string->float16 isn't supported, we test the boundary case
    # of creating from float16 value that came from string parsing context
    s = "1.0"
    float16_val = np.float16(float(s))
    result = float16_val * u.km
    return {'dtype': str(result.dtype), 'value': float(result.value)}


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
