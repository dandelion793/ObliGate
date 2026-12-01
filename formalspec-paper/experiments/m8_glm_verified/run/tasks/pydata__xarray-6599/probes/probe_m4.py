"""
Behaviour probes for the polyval/timedelta64 bug fix.
Each probe observes; it never asserts.
"""


def probe_01_timedelta64_ensure_numeric_ns():
    """O01: _ensure_numeric converts timedelta64[ns] DataArray to float64 relative to zero timedelta"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    td = xr.DataArray(np.array([0, 10, 20, 30], dtype="timedelta64[ns]"))
    result = _ensure_numeric(td)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_02_timedelta64_ensure_numeric_seconds():
    """O01: _ensure_numeric converts timedelta64[s] DataArray to float64 relative to zero timedelta"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    td = xr.DataArray(np.array([0, 10, 20], dtype="timedelta64[s]"))
    result = _ensure_numeric(td)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_03_timedelta64_ensure_numeric_large_ns():
    """O01: _ensure_numeric converts large timedelta64[ns] values (seconds-scale) to float64 correctly"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    # 10 seconds = 10_000_000_000 ns
    td = xr.DataArray(
        np.array([0, 10_000_000_000, 20_000_000_000], dtype="timedelta64[ns]")
    )
    result = _ensure_numeric(td)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "first": float(arr[0]), "second": float(arr[1])}


def probe_04_timedelta64_ensure_numeric_variable():
    """O01: _ensure_numeric converts timedelta64[ns] Variable to float64"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    td = xr.Variable("t", np.array([0, 5, 10], dtype="timedelta64[ns]"))
    result = _ensure_numeric(td)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_05_polyval_timedelta64_values():
    """O02: polyval with timedelta64 coordinate produces correct result values"""
    import numpy as np
    import xarray as xr

    coord = xr.DataArray(
        np.array([0, 10, 20, 30, 40, 50], dtype="timedelta64[ns]"),
        dims="t",
    )
    # Simple polynomial: y = 2*x + 1
    coeffs = xr.DataArray(
        [1.0, 2.0], dims="degree", coords={"degree": [1, 0]}
    )
    result = xr.polyval(coord, coeffs)
    return {"values": result.values.tolist(), "dims": list(result.dims)}


def probe_06_polyval_timedelta64_bug_report():
    """O02: polyval with timedelta64 coordinate using the exact bug report example"""
    import numpy as np
    import xarray as xr

    values = np.array(
        [
            "2021-04-01T05:25:19.000000000",
            "2021-04-01T05:25:29.000000000",
            "2021-04-01T05:25:39.000000000",
            "2021-04-01T05:25:49.000000000",
            "2021-04-01T05:25:59.000000000",
            "2021-04-01T05:26:09.000000000",
        ],
        dtype="datetime64[ns]",
    )
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values - values[0]}
    )
    polyfit_coefficients = xr.DataArray(
        [
            [2.33333335e-43, 1.62499999e-43, 2.79166678e-43],
            [-1.15316667e-30, 1.49518518e-31, 9.08833333e-31],
            [-2.50272583e-18, -1.23851062e-18, -2.99098229e-18],
            [5.83965193e-06, -1.53321770e-07, -4.84640242e-06],
            [4.44739216e06, 1.45053974e06, 5.29960857e06],
        ],
        dims=("degree", "axis"),
        coords={"axis": [0, 1, 2], "degree": [4, 3, 2, 1, 0]},
    )
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "shape": list(result.shape),
        "dims": list(result.dims),
        "first_row": result.values[0].tolist() if result.shape[0] == 6 else result.values[:, 0].tolist(),
    }


def probe_07_polyval_timedelta64_dimension_order():
    """O04: polyval with timedelta64 coordinate preserves dimension order (coord dim before other dims)"""
    import numpy as np
    import xarray as xr

    coord = xr.DataArray(
        np.array([0, 10, 20], dtype="timedelta64[ns]"),
        dims="time",
    )
    coeffs = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"degree": [1, 0], "axis": [0, 1]},
    )
    result = xr.polyval(coord, coeffs)
    return {"dims": list(result.dims), "shape": list(result.shape)}


def probe_08_datetime64_ensure_numeric():
    """O03: _ensure_numeric converts datetime64[ns] DataArray to float64 using epoch offset"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    dt = xr.DataArray(
        np.array(["1970-01-01", "1970-01-02"], dtype="datetime64[ns]")
    )
    result = _ensure_numeric(dt)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_09_datetime64_ensure_numeric_epoch():
    """O03: _ensure_numeric with datetime64[ns] at epoch produces zero"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    dt = xr.DataArray(np.array(["1970-01-01"], dtype="datetime64[ns]"))
    result = _ensure_numeric(dt)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "value": float(arr[0])}


def probe_10_datetime64_ensure_numeric_post_epoch():
    """O03: _ensure_numeric with datetime64[ns] one day after epoch produces correct ns count"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    dt = xr.DataArray(np.array(["1970-01-02"], dtype="datetime64[ns]"))
    result = _ensure_numeric(dt)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    # One day = 86400 seconds = 86400000000000 ns
    return {"dtype": str(arr.dtype), "value": float(arr[0])}


def probe_11_polyval_numeric_float_coords():
    """O05: polyval with float coordinates produces correct results"""
    import numpy as np
    import xarray as xr

    coord = xr.DataArray([0.0, 1.0, 2.0, 3.0], dims="x")
    coeffs = xr.DataArray([5.0, 3.0], dims="degree", coords={"degree": [1, 0]})
    result = xr.polyval(coord, coeffs)
    return {"values": result.values.tolist(), "dims": list(result.dims)}


def probe_12_polyval_numeric_int_coords():
    """O05: polyval with int coordinates produces correct results"""
    import numpy as np
    import xarray as xr

    coord = xr.DataArray([0, 1, 2, 3], dims="x")
    coeffs = xr.DataArray([5.0, 3.0], dims="degree", coords={"degree": [1, 0]})
    result = xr.polyval(coord, coeffs)
    return {"values": result.values.tolist(), "dims": list(result.dims)}


def probe_13_preserve_ensure_numeric_float_passthrough():
    """PRESERVE: _ensure_numeric with float DataArray returns float values unchanged"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    arr_in = xr.DataArray([1.5, 2.5, 3.5])
    result = _ensure_numeric(arr_in)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_14_preserve_ensure_numeric_int_passthrough():
    """PRESERVE: _ensure_numeric with int DataArray returns numeric values"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    arr_in = xr.DataArray([1, 2, 3])
    result = _ensure_numeric(arr_in)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_15_preserve_polyval_numeric_dimension_order():
    """PRESERVE: polyval with numeric coordinates preserves dimension order"""
    import numpy as np
    import xarray as xr

    coord = xr.DataArray([1.0, 2.0, 3.0], dims="x")
    coeffs = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"degree": [1, 0], "axis": [0, 1]},
    )
    result = xr.polyval(coord, coeffs)
    return {"dims": list(result.dims), "shape": list(result.shape)}


def probe_16_preserve_datetime64_polyval():
    """PRESERVE: polyval with datetime64 coordinate continues to work correctly"""
    import numpy as np
    import xarray as xr

    dt_coord = xr.DataArray(
        np.array(["2020-01-01", "2020-01-02", "2020-01-03"], dtype="datetime64[ns]"),
        dims="time",
    )
    coeffs = xr.DataArray([1.0, 0.0], dims="degree", coords={"degree": [1, 0]})
    result = xr.polyval(dt_coord, coeffs)
    return {"dims": list(result.dims), "shape": list(result.shape), "dtype": str(result.dtype)}


def probe_17_timedelta64_ensure_numeric_zero_only():
    """O01: _ensure_numeric with all-zero timedelta64[ns] produces all-zero float64"""
    import numpy as np
    import xarray as xr
    from xarray.core.computation import _ensure_numeric

    td = xr.DataArray(np.array([0, 0, 0], dtype="timedelta64[ns]"))
    result = _ensure_numeric(td)
    arr = np.asarray(result.values if hasattr(result, "values") else result)
    return {"dtype": str(arr.dtype), "values": arr.tolist()}


def probe_18_polyval_timedelta64_quadratic():
    """O02: polyval with timedelta64 coordinate and quadratic polynomial produces correct values"""
    import numpy as np
    import xarray as xr

    # Use timedelta64[s] for simpler arithmetic: x = 0, 1, 2, 3 seconds
    coord = xr.DataArray(
        np.array([0, 1, 2, 3], dtype="timedelta64[s]"),
        dims="t",
    )
    # y = x^2 + 2x + 1 = (x+1)^2, so results should be 1, 4, 9, 16
    coeffs = xr.DataArray(
        [1.0, 2.0, 1.0], dims="degree", coords={"degree": [2, 1, 0]}
    )
    result = xr.polyval(coord, coeffs)
    return {"values": result.values.tolist(), "dims": list(result.dims)}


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
