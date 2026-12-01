def probe_01_float16_dtype():
    """O01: (np.float16(1) * u.km).dtype should be dtype('float16')"""
    import numpy as np
    import astropy.units as u
    return (np.float16(1) * u.km).dtype

def probe_02_float32_dtype():
    """O02: (np.float32(1) * u.km).dtype should be dtype('float32')"""
    import numpy as np
    import astropy.units as u
    return (np.float32(1) * u.km).dtype

def probe_03_float64_dtype():
    """O03: (np.float64(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    return (np.float64(1) * u.km).dtype

def probe_04_float128_dtype():
    """O04: (np.float128(1) * u.km).dtype should be dtype('float128')"""
    import numpy as np
    import astropy.units as u
    # Note: float128 may not be available on all platforms, but we test it anyway
    try:
        return (np.float128(1) * u.km).dtype
    except (AttributeError, TypeError):
        return "unavailable"

def probe_05_float_dtype():
    """O05: (np.float(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    return (np.float(1) * u.km).dtype

def probe_06_float__dtype():
    """O05: (np.float_(1) * u.km).dtype should be dtype('float64')"""
    import numpy as np
    import astropy.units as u
    return (np.float_(1) * u.km).dtype

def probe_07_int_dtype():
    """O06: integer input should cast to float64 when dtype not specified"""
    import numpy as np
    import astropy.units as u
    return (np.int32(1) * u.km).dtype

def probe_08_bool_dtype():
    """O06: boolean input should cast to float64 when dtype not specified"""
    import numpy as np
    import astropy.units as u
    return (np.bool_(True) * u.km).dtype

def probe_09_float16_array():
    """O01 [A vs B vs C vs D]: float16 array dtype preservation"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0, 2.0], dtype=np.float16)
    return (arr * u.km).dtype

def probe_10_float32_array():
    """O02 [A vs B vs C vs D]: float32 array dtype preservation"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0, 2.0], dtype=np.float32)
    return (arr * u.km).dtype

def probe_11_float64_array():
    """O03 [A vs B vs C vs D]: float64 array dtype preservation"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0, 2.0], dtype=np.float64)
    return (arr * u.km).dtype

def probe_12_float16_scalar_from_array():
    """O01 [A vs B vs C vs D]: float16 scalar extracted from array"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0], dtype=np.float16)
    return (arr[0] * u.km).dtype

def probe_13_float32_scalar_from_array():
    """O02 [A vs B vs C vs D]: float32 scalar extracted from array"""
    import numpy as np
    import astropy.units as u
    arr = np.array([1.0], dtype=np.float32)
    return (arr[0] * u.km).dtype

def probe_14_float16_with_explicit_dtype():
    """PRESERVE: explicit dtype should override inference"""
    import numpy as np
    import astropy.units as u
    return (np.float16(1) * u.km).astype(np.float32).dtype

def probe_15_float16_copy_false():
    """PRESERVE: copy=False behavior with float16"""
    import numpy as np
    import astropy.units as u
    q = np.float16(1) * u.km
    # Create new quantity with same value but copy=False
    # We'll check if the dtype is preserved in the view
    return q.dtype

def probe_16_float16_quantity_constructor():
    """O01 [A vs B vs C vs D]: direct Quantity constructor with float16"""
    import numpy as np
    import astropy.units as u
    from astropy.units.quantity import Quantity
    return Quantity(np.float16(1), unit=u.km).dtype

def probe_17_float32_quantity_constructor():
    """O02 [A vs B vs C vs D]: direct Quantity constructor with float32"""
    import numpy as np
    import astropy.units as u
    from astropy.units.quantity import Quantity
    return Quantity(np.float32(1), unit=u.km).dtype

def probe_18_float64_quantity_constructor():
    """O03 [A vs B vs C vs D]: direct Quantity constructor with float64"""
    import numpy as np
    import astropy.units as u
    from astropy.units.quantity import Quantity
    return Quantity(np.float64(1), unit=u.km).dtype

def probe_19_float16_zero():
    """O01 [A vs B vs C vs D]: float16 zero value"""
    import numpy as np
    import astropy.units as u
    return (np.float16(0) * u.km).dtype

def probe_20_float16_negative():
    """O01 [A vs B vs C vs D]: float16 negative value"""
    import numpy as np
    import astropy.units as u
    return (np.float16(-1) * u.km).dtype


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
