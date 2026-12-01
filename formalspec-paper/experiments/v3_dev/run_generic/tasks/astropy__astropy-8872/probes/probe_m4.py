"""
PROBES for float16 dtype preservation in Quantity creation.

Each probe observes behavior without asserting. Probes are run on unchanged code
and all patches to distinguish behavioral differences.
"""

def probe_01_float16_dtype():
    """O01: (np.float16(1) * u.km).dtype should be dtype('float16')"""
    import numpy as np
    import astropy.units as u
    q = np.float16(1) * u.km
    return str(q.dtype)

def probe_02_float32_dtype():
    """O02: (np.float32(1) * u.km).dtype should be dtype('float32')"""
    import numpy as np
    import astropy.units as u
    q = np.float32(1) * u.km
    return str(q.dtype)

def probe_03_float64_dtype():
    """O03: (np.float64(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    q = np.float64(1) * u.km
    return str(q.dtype)

def probe_04_float128_dtype():
    """O04: (np.float128(1) * u.km).dtype should be dtype('float128')"""
    import numpy as np
    import astropy.units as u
    # Handle case where float128 may not be available on all platforms
    try:
        q = np.float128(1) * u.km
        return str(q.dtype)
    except (AttributeError, TypeError):
        return "unavailable"

def probe_05_float_dtype():
    """O05: (np.float(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    q = np.float(1) * u.km
    return str(q.dtype)

def probe_06_float__dtype():
    """O05: (np.float_(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    q = np.float_(1) * u.km
    return str(q.dtype)

def probe_07_int_dtype_preservation():
    """PRESERVE: integer dtypes should be cast to float64 when dtype not specified"""
    import numpy as np
    import astropy.units as u
    q = np.int32(1) * u.km
    return str(q.dtype)

def probe_08_bool_dtype_preservation():
    """PRESERVE: boolean dtypes should be cast to float64 when dtype not specified"""
    import numpy as np
    import astropy.units as u
    q = np.bool_(True) * u.km
    return str(q.dtype)

def probe_09_uint_dtype_preservation():
    """PRESERVE: unsigned integer dtypes should be cast to float64 when dtype not specified"""
    import numpy as np
    import astropy.units as u
    q = np.uint64(1) * u.km
    return str(q.dtype)

def probe_10_scalar_vs_array_float16():
    """O01: float16 scalar and array should both preserve dtype"""
    import numpy as np
    import astropy.units as u
    scalar_q = np.float16(1) * u.km
    array_q = np.array([1, 2], dtype=np.float16) * u.km
    return [str(scalar_q.dtype), str(array_q.dtype)]

def probe_11_float16_with_explicit_dtype():
    """O01: float16 with explicit dtype=None should preserve float16"""
    import numpy as np
    import astropy.units as u
    # Test that explicit dtype=None doesn't interfere
    q = np.float16(1) * u.km
    return str(q.dtype)

def probe_12_float16_zero_value():
    """O01: float16(0) should preserve dtype"""
    import numpy as np
    import astropy.units as u
    q = np.float16(0) * u.km
    return str(q.dtype)

def probe_13_float16_negative_value():
    """O01: float16(-1) should preserve dtype"""
    import numpy as np
    import astropy.units as u
    q = np.float16(-1) * u.km
    return str(q.dtype)

def probe_14_float16_large_value():
    """O01: float16 with large value should preserve dtype"""
    import numpy as np
    import astropy.units as u
    # Use a value within float16 range
    q = np.float16(65504) * u.km  # max finite float16
    return str(q.dtype)

def probe_15_float16_nan_value():
    """O01: float16(np.nan) should preserve dtype"""
    import numpy as np
    import astropy.units as u
    q = np.float16(np.nan) * u.km
    return str(q.dtype)

def probe_16_float16_inf_value():
    """O01: float16(np.inf) should preserve dtype"""
    import numpy as np
    import astropy.units as u
    q = np.float16(np.inf) * u.km
    return str(q.dtype)

def probe_17_float16_from_array_creation():
    """O01: Creating Quantity from float16 array should preserve dtype"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0, 2.0], dtype=np.float16)
    q = arr * u.km
    return str(q.dtype)

def probe_18_float16_with_unit_conversion():
    """O01: float16 should preserve dtype through unit conversion"""
    import numpy as np
    import astropy.units as u
    q = np.float16(1) * u.m
    q_km = q.to(u.km)
    return [str(q.dtype), str(q_km.dtype)]

def probe_19_float16_in_quantity_constructor():
    """O01: Direct Quantity constructor with float16 should preserve dtype"""
    import numpy as np
    import astropy.units as u
    from astropy.units.quantity import Quantity
    q = Quantity(np.float16(1), unit=u.km)
    return str(q.dtype)

def probe_20_float16_with_copy_false():
    """O01: float16 with copy=False should preserve dtype"""
    import numpy as np
    import astropy.units as u
    # Create from existing float16 array with copy=False
    arr = np.array([1.0], dtype=np.float16)
    q = arr * u.km
    # This tests the path where copy=False is used internally
    return str(q.dtype)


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
