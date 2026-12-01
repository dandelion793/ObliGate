"""
Behaviour probes for the float16-preservation change request.
Each probe observes one concrete scenario and returns what it sees.
"""

def probe_01_float16_scalar_ctor():
    """O01: Quantity(np.float16(1), u.km).dtype should be float16, not float64"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float16(1), u.km)
    return str(q.dtype)


def probe_02_float16_array_ctor():
    """O01: Quantity from float16 array without explicit dtype should preserve float16"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.array([1.0, 2.0, 3.0], dtype=np.float16), u.km)
    return str(q.dtype)


def probe_03_float16_nonint_value():
    """O01: Quantity from float16 non-integer should preserve float16 dtype and value"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float16(2.5), u.km)
    return (float(q.value), str(q.dtype))


def probe_04_float16_rmul():
    """O02: np.float16(1) * u.km should produce Quantity with float16 dtype"""
    import numpy as np
    from astropy import units as u
    q = np.float16(1) * u.km
    return str(q.dtype)


def probe_05_float16_mul():
    """O02: u.km * np.float16(1) should produce Quantity with float16 dtype"""
    import numpy as np
    from astropy import units as u
    q = u.km * np.float16(1)
    return str(q.dtype)


def probe_06_float16_array_mul():
    """O02: float16 array * unit should produce Quantity with float16 dtype"""
    import numpy as np
    from astropy import units as u
    q = np.array([1.0, 2.0], dtype=np.float16) * u.km
    return str(q.dtype)


def probe_07_float32_scalar_ctor():
    """O03: Quantity(np.float32(1), u.km).dtype should remain float32"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float32(1), u.km)
    return str(q.dtype)


def probe_08_float32_array_ctor():
    """O03: Quantity from float32 array should preserve float32 dtype"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.array([1.0, 2.0], dtype=np.float32), u.km)
    return str(q.dtype)


def probe_09_float32_mul():
    """O03: np.float32(1) * u.km should preserve float32 dtype"""
    import numpy as np
    from astropy import units as u
    q = np.float32(1) * u.km
    return str(q.dtype)


def probe_10_int_to_float():
    """O04: Quantity(1, u.km).dtype should be float64 (int converted to float)"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(1, u.km)
    return str(q.dtype)


def probe_11_bool_to_float():
    """O04: Quantity(True, u.km).dtype should be float64 (bool converted to float)"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(True, u.km)
    return str(q.dtype)


def probe_12_npint32_to_float():
    """O04: Quantity(np.int32(1), u.km).dtype should be float64 (int32 converted to float)"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.int32(1), u.km)
    return str(q.dtype)


def probe_13_npbool_array_to_float():
    """O04: Quantity from bool array should convert to float64"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.array([True, False], dtype=np.bool_), u.km)
    return str(q.dtype)


def probe_14_explicit_f64_from_f16():
    """O05: Quantity(np.float16(1), u.km, dtype=np.float64).dtype should be float64"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float16(1), u.km, dtype=np.float64)
    return str(q.dtype)


def probe_15_explicit_f32_from_f16():
    """O05: Quantity(np.float16(1), u.km, dtype=np.float32).dtype should be float32"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float16(1), u.km, dtype=np.float32)
    return str(q.dtype)


def probe_16_explicit_f64_from_f32():
    """O05: Quantity(np.float32(1), u.km, dtype=np.float64).dtype should be float64"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float32(1), u.km, dtype=np.float64)
    return str(q.dtype)


def probe_17_qty_from_f16_qty_copy():
    """O06: Quantity from float16 Quantity (same unit, default copy=True) should preserve float16"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q1 = Quantity(1, u.km, dtype=np.float16)
    q2 = Quantity(q1, u.km)
    return str(q2.dtype)


def probe_18_f64_preserved():
    """PRESERVE: Quantity from np.float64 should preserve float64 dtype"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.float64(1), u.km)
    return str(q.dtype)


def probe_19_pyfloat_to_f64():
    """PRESERVE: Quantity from Python float should have float64 dtype"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(1.0, u.km)
    return str(q.dtype)


def probe_20_int_array_to_float():
    """PRESERVE: Quantity from int32 array should convert to float64"""
    import numpy as np
    from astropy import units as u
    from astropy.units import Quantity
    q = Quantity(np.array([1, 2], dtype=np.int32), u.km)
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
