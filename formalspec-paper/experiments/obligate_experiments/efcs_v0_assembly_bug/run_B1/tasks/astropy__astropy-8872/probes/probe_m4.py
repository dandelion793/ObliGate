import numpy as np
import astropy.units as u


def probe_b1g0_01_float16_dtype():
    """O01: (np.float16(1) * u.km).dtype should be dtype('float16')"""
    result = (np.float16(1) * u.km)
    return str(result.dtype)


def probe_b1g0_02_float32_dtype():
    """O02: (np.float32(1) * u.km).dtype should be dtype('float32')"""
    result = (np.float32(1) * u.km)
    return str(result.dtype)


def probe_b1g0_03_float64_dtype():
    """O03: (np.float64(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float64(1) * u.km)
    return str(result.dtype)


def probe_b1g0_04_float128_dtype():
    """O04: (np.float128(1) * u.km).dtype should be dtype('float128')"""
    # Only test if float128 is available on this platform
    try:
        result = (np.float128(1) * u.km)
        return str(result.dtype)
    except (AttributeError, TypeError):
        return "unavailable"


def probe_b1g0_05_float_dtype():
    """O05: (np.float(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float(1) * u.km)
    return str(result.dtype)


def probe_b1g0_06_float__dtype():
    """O05: (np.float_(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float_(1) * u.km)
    return str(result.dtype)


def probe_b1g0_07_int_dtype():
    """O06: integer input should cast to float64 when dtype not specified"""
    result = (np.int32(1) * u.km)
    return str(result.dtype)


def probe_b1g0_08_bool_dtype():
    """O06: boolean input should cast to float64 when dtype not specified"""
    result = (np.bool_(True) * u.km)
    return str(result.dtype)


def probe_b1g0_09_float16_array():
    """O01 [A vs B vs C vs D]: float16 array dtype preservation"""
    arr = np.array([1.0, 2.0], dtype=np.float16)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g0_10_float32_array():
    """O02 [A vs B vs C vs D]: float32 array dtype preservation"""
    arr = np.array([1.0, 2.0], dtype=np.float32)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g0_11_float64_array():
    """O03 [A vs B vs C vs D]: float64 array dtype preservation"""
    arr = np.array([1.0, 2.0], dtype=np.float64)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g0_12_float16_scalar_with_explicit_dtype():
    """O01 [A vs B vs C vs D]: float16 scalar with explicit dtype=None"""
    # Test the path where dtype is None and we go through the casting logic
    # Create Quantity explicitly to trigger the __new__ path with dtype=None
    from astropy.units.quantity import Quantity
    q = Quantity(np.float16(1), unit=u.km, dtype=None)
    return str(q.dtype)


def probe_b1g0_13_float16_scalar_with_explicit_dtype_float32():
    """O01 [A vs B vs C vs D]: float16 scalar with explicit dtype=float32"""
    from astropy.units.quantity import Quantity
    q = Quantity(np.float16(1), unit=u.km, dtype=np.float32)
    return str(q.dtype)


def probe_b1g0_14_float16_array_with_explicit_dtype():
    """O01 [A vs B vs C vs D]: float16 array with explicit dtype=None"""
    from astropy.units.quantity import Quantity
    arr = np.array([1.0, 2.0], dtype=np.float16)
    q = Quantity(arr, unit=u.km, dtype=None)
    return str(q.dtype)


def probe_b1g0_15_float16_zero():
    """O01 [A vs B vs C vs D]: float16 zero value preservation"""
    result = (np.float16(0.0) * u.km)
    return str(result.dtype)


def probe_b1g0_16_float16_negative():
    """O01 [A vs B vs C vs D]: float16 negative value preservation"""
    result = (np.float16(-1.0) * u.km)
    return str(result.dtype)


def probe_b1g0_17_float16_large():
    """O01 [A vs B vs C vs D]: float16 large value preservation"""
    result = (np.float16(65504.0) * u.km)  # max float16
    return str(result.dtype)


def probe_b1g0_18_preserve_float32_upcast():
    """PRESERVE: float32 should not be upcast to float64 unnecessarily"""
    result = (np.float32(1.0) * u.km)
    return str(result.dtype)


def probe_b1g0_19_preserve_float64_upcast():
    """PRESERVE: float64 should not be upcast to higher precision"""
    result = (np.float64(1.0) * u.km)
    return str(result.dtype)


def probe_b1g0_20_preserve_integer_behavior():
    """PRESERVE: integer behavior unchanged - should still become float64"""
    result = (np.int64(1) * u.km)
    return str(result.dtype)




import numpy as np
import astropy.units as u


def probe_b1g1_01_float16_dtype():
    """O01: (np.float16(1) * u.km).dtype should be dtype('float16')"""
    result = (np.float16(1) * u.km)
    return str(result.dtype)


def probe_b1g1_02_float32_dtype():
    """O02: (np.float32(1) * u.km).dtype should be dtype('float32')"""
    result = (np.float32(1) * u.km)
    return str(result.dtype)


def probe_b1g1_03_float64_dtype():
    """O03: (np.float64(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float64(1) * u.km)
    return str(result.dtype)


def probe_b1g1_04_float128_dtype():
    """O04: (np.float128(1) * u.km).dtype should be dtype('float128')"""
    # Only test if float128 is available on this platform
    try:
        result = (np.float128(1) * u.km)
        return str(result.dtype)
    except (AttributeError, TypeError):
        return "unavailable"


def probe_b1g1_05_float_dtype():
    """O05: (np.float(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float(1) * u.km)
    return str(result.dtype)


def probe_b1g1_06_float__dtype():
    """O05: (np.float_(1) * u.km).dtype should be dtype('float64')"""
    result = (np.float_(1) * u.km)
    return str(result.dtype)


def probe_b1g1_07_int_dtype():
    """O06: integer input should cast to float64 when dtype not specified"""
    result = (np.int32(1) * u.km)
    return str(result.dtype)


def probe_b1g1_08_bool_dtype():
    """O06: boolean input should cast to float64 when dtype not specified"""
    result = (np.bool_(True) * u.km)
    return str(result.dtype)


def probe_b1g1_09_float16_array_dtype():
    """O01 [A vs B vs C vs D]: float16 array should preserve dtype"""
    arr = np.array([1.0, 2.0], dtype=np.float16)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g1_10_float32_array_dtype():
    """O02 [A vs B vs C vs D]: float32 array should preserve dtype"""
    arr = np.array([1.0, 2.0], dtype=np.float32)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g1_11_float64_array_dtype():
    """O03 [A vs B vs C vs D]: float64 array should preserve dtype"""
    arr = np.array([1.0, 2.0], dtype=np.float64)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g1_12_float16_scalar_with_explicit_dtype():
    """O01 [A vs B vs C vs D]: float16 scalar with explicit dtype=float16 should preserve"""
    # Test that explicit dtype doesn't interfere
    result = u.Quantity(np.float16(1), unit=u.km, dtype=np.float16)
    return str(result.dtype)


def probe_b1g1_13_float16_scalar_with_explicit_dtype64():
    """PRESERVE: float16 scalar with explicit dtype=float64 should become float64"""
    result = u.Quantity(np.float16(1), unit=u.km, dtype=np.float64)
    return str(result.dtype)


def probe_b1g1_14_int_scalar_with_explicit_dtype32():
    """PRESERVE: int scalar with explicit dtype=float32 should become float32"""
    result = u.Quantity(np.int32(1), unit=u.km, dtype=np.float32)
    return str(result.dtype)


def probe_b1g1_15_float16_zero():
    """O01 [A vs B vs C vs D]: float16 zero should preserve dtype"""
    result = (np.float16(0.0) * u.km)
    return str(result.dtype)


def probe_b1g1_16_float16_negative():
    """O01 [A vs B vs C vs D]: float16 negative value should preserve dtype"""
    result = (np.float16(-1.0) * u.km)
    return str(result.dtype)


def probe_b1g1_17_float16_large():
    """O01 [A vs B vs C vs D]: float16 large value should preserve dtype"""
    result = (np.float16(65504.0) * u.km)  # max float16
    return str(result.dtype)


def probe_b1g1_18_float16_array_with_nan():
    """O01 [A vs B vs C vs D]: float16 array with NaN should preserve dtype"""
    arr = np.array([1.0, np.nan], dtype=np.float16)
    result = (arr * u.km)
    return str(result.dtype)


def probe_b1g1_19_float16_scalar_from_list():
    """O01 [A vs B vs C vs D]: float16 from list should preserve dtype"""
    # Create float16 via list conversion to test different code path
    arr = np.array([1.0], dtype=np.float16)
    result = (arr[0] * u.km)
    return str(result.dtype)


def probe_b1g1_20_float16_with_unit_conversion():
    """O01 [A vs B vs C vs D]: float16 with unit conversion should preserve dtype"""
    # Test through to() method chain
    q = np.float16(1) * u.m
    result = q.to(u.km)
    return str(result.dtype)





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
