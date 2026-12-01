import numpy as np
import xarray as xr


def probe_01_timedelta64_polyval_shape():
    """PRESERVE: polyval with timedelta64 coordinates returns correct shape"""
    values = np.array(
        [
            "2021-04-01T05:25:19.000000000",
            "2021-04-01T05:25:29.000000000",
            "2021-04-01T05:25:39.000000000",
        ],
        dtype="datetime64[ns]",
    )
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values - values[0]}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "shape": tuple(result.shape),
        "dims": list(result.dims),
        "coords_dims": {k: list(v.dims) for k, v in result.coords.items()},
    }


def probe_02_timedelta64_polyval_dtype():
    """PRESERVE: polyval with timedelta64 coordinates preserves numeric dtypes in result"""
    values = np.array(
        ["2021-04-01T05:25:19.000000000"], dtype="datetime64[ns]"
    )
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values - values[0]}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {"dtype": str(result.dtype), "data_dtype": str(result.data.dtype)}


def probe_03_timedelta64_polyval_coords_order():
    """O03: polyval with timedelta64 coordinates preserves coordinate order in output"""
    values = np.array(
        [
            "2021-04-01T05:25:19.000000000",
            "2021-04-01T05:25:29.000000000",
        ],
        dtype="datetime64[ns]",
    )
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values - values[0]}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    # Check if azimuth_time is first dim (as in correct behavior) or second (as in broken behavior)
    return {"dims": list(result.dims), "first_dim": result.dims[0] if result.dims else None}


def probe_04_timedelta64_polyval_values_small():
    """O03: polyval with small timedelta64 values produces finite results"""
    # Use small time deltas to avoid overflow issues
    values = np.array([0, 1000000000, 2000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "values": result.values.tolist(),
        "finite": bool(np.all(np.isfinite(result.values))),
        "max_abs": float(np.max(np.abs(result.values))) if result.size > 0 else 0.0,
    }


def probe_05_timedelta64_polyval_values_large():
    """O03: polyval with large timedelta64 values produces expected magnitude"""
    # Large timedelta that should produce reasonable polynomial evaluation
    values = np.array([0, 1000000000000, 2000000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Simple linear polynomial: 2*x + 1
    polyfit_coefficients = xr.DataArray(
        [[2.0, 3.0], [1.0, 1.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "values": result.values.tolist(),
        "finite": bool(np.all(np.isfinite(result.values))),
        "shape": tuple(result.shape),
    }


def probe_06_timedelta64_polyval_datetime_input():
    """PRESERVE: polyval with datetime64 coordinates works correctly"""
    values = np.array(
        ["2021-04-01T05:25:19.000000000"], dtype="datetime64[ns]"
    )
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {"shape": tuple(result.shape), "dims": list(result.dims)}


def probe_07_timedelta64_polyval_zero_degree():
    """O03: polyval with zero-degree polynomial and timedelta64 coordinates"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Constant polynomial: just the constant term
    polyfit_coefficients = xr.DataArray(
        [[5.0, 10.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "values": result.values.tolist(),
        "all_equal_to_constant": bool(np.allclose(result.values, [[5.0, 10.0], [5.0, 10.0]])),
    }


def probe_08_timedelta64_polyval_single_point():
    """O03: polyval with single-point timedelta64 coordinate"""
    values = np.array([0], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {"shape": tuple(result.shape), "values": result.values.tolist()}


def probe_09_timedelta64_polyval_empty_coefficients():
    """O03: polyval with empty coefficients array raises appropriate error"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Empty coefficients
    polyfit_coefficients = xr.DataArray(
        [], dims=("degree", "axis"), coords={"axis": [], "degree": []}
    )

    try:
        result = xr.polyval(azimuth_time, polyfit_coefficients)
        return {"result_shape": tuple(result.shape), "error": None}
    except Exception as e:
        return {"error_type": type(e).__name__, "error_str": str(e)}


def probe_10_timedelta64_polyval_mismatched_dims():
    """O03: polyval with mismatched dimensions between time and coefficients"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Coefficients with different axis count
    polyfit_coefficients = xr.DataArray(
        [[1.0], [2.0]],
        dims=("degree", "axis"),
        coords={"axis": [0], "degree": [1, 0]},
    )

    try:
        result = xr.polyval(azimuth_time, polyfit_coefficients)
        return {"shape": tuple(result.shape), "error": None}
    except Exception as e:
        return {"error_type": type(e).__name__, "error_str": str(e)}


def probe_11_timedelta64_polyval_negative_time():
    """O03: polyval with negative timedelta64 values"""
    values = np.array([-1000000000, 0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Simple quadratic: x^2 + 2x + 1
    polyfit_coefficients = xr.DataArray(
        [[1.0, 1.0], [2.0, 2.0], [1.0, 1.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [2, 1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "values": result.values.tolist(),
        "finite": bool(np.all(np.isfinite(result.values))),
    }


def probe_12_timedelta64_polyval_high_degree():
    """O03: polyval with high-degree polynomial and timedelta64 coordinates"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # High degree (4) polynomial with small coefficients
    polyfit_coefficients = xr.DataArray(
        [[1e-12, 1e-12], [1e-9, 1e-9], [1e-6, 1e-6], [1e-3, 1e-3], [1.0, 1.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [4, 3, 2, 1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "shape": tuple(result.shape),
        "finite": bool(np.all(np.isfinite(result.values))),
        "max_abs": float(np.max(np.abs(result.values))) if result.size > 0 else 0.0,
    }


def probe_13_timedelta64_polyval_name_preservation():
    """PRESERVE: polyval preserves DataArray name when possible"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
        name="coefficients",
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {"result_name": result.name, "input_name": azimuth_time.name}


def probe_14_timedelta64_polyval_attrs_preservation():
    """PRESERVE: polyval preserves attributes when possible"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(
        values,
        name="azimuth_time",
        coords={"azimuth_time": values},
        attrs={"units": "ns", "long_name": "azimuth time"},
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
        attrs={"source": "fit"},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "azimuth_attrs": dict(azimuth_time.attrs),
        "coeff_attrs": dict(polyfit_coefficients.attrs),
        "result_attrs": dict(result.attrs),
    }


def probe_15_timedelta64_polyval_coordinate_names():
    """O03: polyval preserves coordinate names in output"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"time_coord": values}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "input_coord_names": list(azimuth_time.coords.keys()),
        "result_coord_names": list(result.coords.keys()),
        "result_dims": list(result.dims),
    }


def probe_16_timedelta64_polyval_nan_handling():
    """O03: polyval handles NaN in timedelta64 coordinates appropriately"""
    values = np.array([0, np.nan, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "has_nan": bool(np.any(np.isnan(result.values))),
        "nan_positions": np.where(np.isnan(result.values)),
        "shape": tuple(result.shape),
    }


def probe_17_timedelta64_polyval_different_units():
    """O03: polyval with timedelta64 in different units (us vs ns)"""
    # Microsecond precision
    values_us = np.array([0, 10000, 20000], dtype="timedelta64[us]")
    azimuth_time_us = xr.DataArray(
        values_us, name="azimuth_time", coords={"azimuth_time": values_us}
    )

    # Nanosecond precision
    values_ns = np.array([0, 10000000, 20000000], dtype="timedelta64[ns]")
    azimuth_time_ns = xr.DataArray(
        values_ns, name="azimuth_time", coords={"azimuth_time": values_ns}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [1, 0]},
    )

    result_us = xr.polyval(azimuth_time_us, polyfit_coefficients)
    result_ns = xr.polyval(azimuth_time_ns, polyfit_coefficients)
    
    return {
        "us_shape": tuple(result_us.shape),
        "ns_shape": tuple(result_ns.shape),
        "us_finite": bool(np.all(np.isfinite(result_us.values))),
        "ns_finite": bool(np.all(np.isfinite(result_ns.values))),
    }


def probe_18_timedelta64_polyval_scalar_coefficients():
    """O03: polyval with scalar coefficients and timedelta64 coordinates"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Scalar coefficient array (0D)
    polyfit_coefficients = xr.DataArray(5.0)

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {
        "shape": tuple(result.shape),
        "values": result.values.tolist(),
        "scalar_input_handled": True,
    }


def probe_19_timedelta64_polyval_axis_dimension():
    """O03: polyval with explicit axis dimension handling"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Coefficients with axis dimension but no degree dimension
    polyfit_coefficients = xr.DataArray(
        [1.0, 2.0, 3.0],
        dims=("axis",),
        coords={"axis": [0, 1, 2]},
    )

    try:
        result = xr.polyval(azimuth_time, polyfit_coefficients)
        return {"shape": tuple(result.shape), "error": None}
    except Exception as e:
        return {"error_type": type(e).__name__, "error_str": str(e)}


def probe_20_timedelta64_polyval_degree_order():
    """O03: polyval respects degree ordering (highest first) with timedelta64"""
    values = np.array([0, 1000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(values, name="azimuth_time", coords={"azimuth_time": values})

    # Coefficients ordered as [x^2, x^1, x^0] (descending degree)
    polyfit_coefficients = xr.DataArray(
        [[1.0, 1.0], [2.0, 2.0], [3.0, 3.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1], "degree": [2, 1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    # For x=0: should be 3.0; for x=1e9: should be ~1e18 + 2e9 + 3
    return {
        "values": result.values.tolist(),
        "at_zero": result.values[0].tolist() if result.size > 0 else None,
        "finite": bool(np.all(np.isfinite(result.values))),
    }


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
