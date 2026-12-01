import numpy as np
import xarray as xr


def probe_01_timedelta64_polyval_result_values():
    """O01: polyval with timedelta64 coordinates produces correct numerical results matching 2022.3.0"""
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
    # Return the first few values to detect magnitude issues (1e6 vs 1e30)
    return {
        "shape": result.shape,
        "first_value": float(result.values[0, 0]) if result.size > 0 else None,
        "last_value": float(result.values[-1, -1]) if result.size > 0 else None,
        "dtype": str(result.dtype),
        "dims": list(result.dims),
    }


def probe_02_timedelta64_polyval_dim_order():
    """O04: polyval maintains coordinate dimension order (azimuth_time first)"""
    values = np.array(
        ["2021-04-01T00:00:00", "2021-04-01T00:00:10"], dtype="datetime64[ns]"
    )
    azimuth_time = xr.DataArray(
        values, name="azimuth_time", coords={"azimuth_time": values - values[0]}
    )

    polyfit_coefficients = xr.DataArray(
        [[1.0, 2.0], [3.0, 4.0]], dims=("degree", "axis"), coords={"axis": [0, 1]}
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    return {"dims": list(result.dims), "shape": result.shape}


def probe_03_timedelta64_ensure_numeric_conversion():
    """O02: _ensure_numeric converts timedelta64[ns] to float64 nanoseconds without datetime offsets"""
    from xarray.core.computation import _ensure_numeric
    
    # Create timedelta64 array representing 0, 10, 20 ns
    td_array = np.array([0, 10, 20], dtype="timedelta64[ns]")
    
    # Convert using _ensure_numeric
    result = _ensure_numeric(td_array)
    
    return {
        "input_dtype": str(td_array.dtype),
        "output_dtype": str(result.dtype),
        "output_values": result.tolist() if hasattr(result, "tolist") else list(result),
        "is_float": isinstance(result, (float, np.floating)) or (hasattr(result, "dtype") and np.issubdtype(result.dtype, np.floating)),
    }


def probe_04_datetime64_ensure_numeric_preservation():
    """O03: _ensure_numeric preserves datetime64 conversion behavior using datetime_to_numeric with offset"""
    from xarray.core.computation import _ensure_numeric
    from xarray.core.duck_array_ops import datetime_to_numeric
    
    # Create datetime64 array
    dt_array = np.array(["2021-01-01", "2021-01-02"], dtype="datetime64[D]")
    
    # Get expected conversion using datetime_to_numeric
    expected = datetime_to_numeric(dt_array)
    
    # Get actual conversion using _ensure_numeric
    actual = _ensure_numeric(dt_array)
    
    return {
        "input_dtype": str(dt_array.dtype),
        "expected_first": float(expected[0]) if hasattr(expected, "__len__") else float(expected),
        "actual_first": float(actual[0]) if hasattr(actual, "__len__") else float(actual),
        "same_behavior": np.allclose(expected, actual) if hasattr(expected, "__len__") else expected == actual,
    }


def probe_05_timedelta64_seconds_scale():
    """O05: polyval handles timedelta64 coordinates with seconds-scale values correctly (not 1e30)"""
    # Create timedelta64 array representing 0, 10, 20, 30, 40, 50 seconds
    td_values = np.array([0, 10, 20, 30, 40, 50], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Simple polynomial: f(x) = x^2 + 1000000
    polyfit_coefficients = xr.DataArray(
        [1.0, 0.0, 1000000.0],  # degree 2, 1, 0
        dims=("degree",),
        coords={"degree": [2, 1, 0]},
    )
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    # Check magnitude - should be around millions, not 1e30
    max_val = float(np.max(result.values)) if result.size > 0 else 0
    min_val = float(np.min(result.values)) if result.size > 0 else 0
    
    return {
        "max_value": max_val,
        "min_value": min_val,
        "magnitude_order": int(np.floor(np.log10(abs(max_val)))) if max_val != 0 else 0,
        "shape": result.shape,
    }


def probe_06_timedelta64_nanoseconds_scale():
    """O05: polyval handles timedelta64[ns] coordinates with nanosecond values correctly"""
    # Create timedelta64[ns] array representing 0, 1e9, 2e9 ns (0, 1, 2 seconds)
    td_values = np.array([0, 1000000000, 2000000000], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Simple linear polynomial: f(x) = 2*x + 1000000
    polyfit_coefficients = xr.DataArray(
        [2.0, 1000000.0],  # degree 1, 0
        dims=("degree",),
        coords={"degree": [1, 0]},
    )
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "values": [float(v) for v in result.values],
        "shape": result.shape,
        "dtype": str(result.dtype),
    }


def probe_07_empty_timedelta64_coordinate():
    """PRESERVE: polyval handles empty timedelta64 coordinate arrays gracefully"""
    td_values = np.array([], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Simple constant polynomial
    polyfit_coefficients = xr.DataArray([42.0], dims=("degree",), coords={"degree": [0]})
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "shape": result.shape,
        "size": result.size,
        "dtype": str(result.dtype),
        "dims": list(result.dims),
    }


def probe_08_mixed_dtype_coordinates():
    """PRESERVE: polyval handles mixed dtype scenarios (datetime64 + timedelta64) appropriately"""
    # Create datetime64 coordinate
    dt_values = np.array(["2021-01-01", "2021-01-02"], dtype="datetime64[D]")
    dt_da = xr.DataArray(dt_values, coords={"time": dt_values})
    
    # Create timedelta64 coordinate
    td_values = np.array([0, 86400], dtype="timedelta64[s]")  # 1 day in seconds
    td_da = xr.DataArray(td_values, coords={"time": td_values})
    
    # Simple constant polynomial
    polyfit_coefficients = xr.DataArray([100.0], dims=("degree",), coords={"degree": [0]})
    
    # Test both
    dt_result = xr.polyval(dt_da, polyfit_coefficients)
    td_result = xr.polyval(td_da, polyfit_coefficients)
    
    return {
        "datetime64_shape": dt_result.shape,
        "timedelta64_shape": td_result.shape,
        "datetime64_dtype": str(dt_result.dtype),
        "timedelta64_dtype": str(td_result.dtype),
    }


def probe_09_single_element_timedelta64():
    """PRESERVE: polyval handles single-element timedelta64 coordinate correctly"""
    td_values = np.array([123456789], dtype="timedelta64[ns]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Quadratic polynomial
    polyfit_coefficients = xr.DataArray(
        [1.0, 2.0, 3.0], dims=("degree",), coords={"degree": [2, 1, 0]}
    )
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "shape": result.shape,
        "value": float(result.values[0]) if result.size > 0 else None,
        "dims": list(result.dims),
    }


def probe_10_negative_timedelta64():
    """O02: _ensure_numeric handles negative timedelta64 values correctly"""
    from xarray.core.computation import _ensure_numeric
    
    # Negative timedelta64 values
    td_array = np.array([-10, 0, 10], dtype="timedelta64[ns]")
    
    result = _ensure_numeric(td_array)
    
    return {
        "input_values": td_array.tolist(),
        "output_values": result.tolist(),
        "negative_handled": result[0] < 0,
        "zero_handled": result[1] == 0,
    }


def probe_11_timedelta64_different_units():
    """O02: _ensure_numeric handles different timedelta64 units consistently"""
    from xarray.core.computation import _ensure_numeric
    
    # Different units: days, seconds, milliseconds, nanoseconds
    td_days = np.array([1], dtype="timedelta64[D]")
    td_seconds = np.array([86400], dtype="timedelta64[s]")
    td_ms = np.array([86400000], dtype="timedelta64[ms]")
    td_ns = np.array([86400000000000], dtype="timedelta64[ns]")
    
    results = {
        "days": _ensure_numeric(td_days).item(),
        "seconds": _ensure_numeric(td_seconds).item(),
        "milliseconds": _ensure_numeric(td_ms).item(),
        "nanoseconds": _ensure_numeric(td_ns).item(),
    }
    
    return {
        "all_equal": abs(results["days"] - results["seconds"]) < 1e-10 and
                     abs(results["seconds"] - results["milliseconds"]) < 1e-10 and
                     abs(results["milliseconds"] - results["nanoseconds"]) < 1e-10,
        "values": {k: float(v) for k, v in results.items()},
    }


def probe_12_timedelta64_with_attrs():
    """PRESERVE: polyval preserves attributes when timedelta64 coordinate has attrs"""
    td_values = np.array([0, 10, 20], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(
        td_values,
        coords={"azimuth_time": td_values},
        attrs={"units": "seconds", "long_name": "Time since start"}
    )
    
    polyfit_coefficients = xr.DataArray(
        [1.0, 0.0, 0.0],  # x^2
        dims=("degree",),
        coords={"degree": [2, 1, 0]},
        attrs={"description": "Quadratic coefficients"}
    )
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "input_attrs_keys": list(azimuth_time.attrs.keys()),
        "result_attrs_keys": list(result.attrs.keys()),
        "result_coords_keys": list(result.coords.keys()),
        "shape": result.shape,
    }


def probe_13_timedelta64_multi_dimensional():
    """O04: polyval maintains dimension order for multi-dimensional timedelta64 coordinates"""
    # Create 2D timedelta64 array
    td_values = np.array([[0, 10], [20, 30]], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(
        td_values,
        coords={"x": [0, 1], "y": [0, 1]},
        dims=("x", "y")
    )
    
    # Simple constant polynomial
    polyfit_coefficients = xr.DataArray([42.0], dims=("degree",), coords={"degree": [0]})
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "input_dims": list(azimuth_time.dims),
        "result_dims": list(result.dims),
        "result_shape": result.shape,
        "input_shape": azimuth_time.shape,
    }


def probe_14_timedelta64_large_values():
    """O02: _ensure_numeric handles large timedelta64 values without overflow"""
    from xarray.core.computation import _ensure_numeric
    
    # Large timedelta64 value (1 year in nanoseconds)
    # 365 days * 24 * 60 * 60 * 1e9 ns
    large_td = np.array([31536000000000000], dtype="timedelta64[ns]")
    
    result = _ensure_numeric(large_td)
    
    return {
        "input_value": int(large_td[0]),
        "output_value": float(result[0]),
        "is_finite": np.isfinite(result[0]),
        "dtype": str(result.dtype),
    }


def probe_15_timedelta64_zero_duration():
    """O02: _ensure_numeric handles zero-duration timedelta64 correctly"""
    from xarray.core.computation import _ensure_numeric
    
    # Zero duration timedelta64
    zero_td = np.array([0], dtype="timedelta64[ns]")
    
    result = _ensure_numeric(zero_td)
    
    return {
        "input_value": int(zero_td[0]),
        "output_value": float(result[0]),
        "is_zero": result[0] == 0.0,
        "dtype": str(result.dtype),
    }


def probe_16_polyval_with_scalar_coefficients():
    """PRESERVE: polyval handles scalar coefficient arrays correctly"""
    td_values = np.array([0, 10, 20], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Scalar coefficient (constant polynomial)
    polyfit_coefficients = xr.DataArray(100.0)
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "shape": result.shape,
        "values": [float(v) for v in result.values],
        "dims": list(result.dims),
    }


def probe_17_timedelta64_with_missing_values():
    """O02: _ensure_numeric handles timedelta64 with NaT values"""
    from xarray.core.computation import _ensure_numeric
    
    # Timedelta64 array with NaT
    td_values = np.array([0, 10, np.timedelta64('NaT')], dtype="timedelta64[ns]")
    
    result = _ensure_numeric(td_values)
    
    return {
        "input_has_nat": np.isnat(td_values[2]),
        "output_has_nan": np.isnan(result[2]),
        "output_values": [float(v) if not np.isnan(v) else "nan" for v in result],
        "dtype": str(result.dtype),
    }


def probe_18_polyval_degree_order():
    """O01: polyval produces correct results for different polynomial degrees with timedelta64"""
    td_values = np.array([0, 1, 2, 3], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(td_values, coords={"azimuth_time": td_values})
    
    # Linear: f(x) = 2x + 5
    linear_coeffs = xr.DataArray([2.0, 5.0], dims=("degree",), coords={"degree": [1, 0]})
    linear_result = xr.polyval(azimuth_time, linear_coeffs)
    
    # Quadratic: f(x) = x^2 + 2x + 1
    quad_coeffs = xr.DataArray([1.0, 2.0, 1.0], dims=("degree",), coords={"degree": [2, 1, 0]})
    quad_result = xr.polyval(azimuth_time, quad_coeffs)
    
    return {
        "linear_values": [float(v) for v in linear_result.values],
        "quadratic_values": [float(v) for v in quad_result.values],
        "linear_shape": linear_result.shape,
        "quadratic_shape": quad_result.shape,
    }


def probe_19_timedelta64_coordinate_name_preservation():
    """O04: polyval preserves coordinate name in result when input is DataArray"""
    td_values = np.array([0, 10], dtype="timedelta64[s]")
    azimuth_time = xr.DataArray(td_values, name="azimuth_time", coords={"azimuth_time": td_values})
    
    polyfit_coefficients = xr.DataArray([1.0, 0.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "input_name": azimuth_time.name,
        "result_name": result.name,
        "result_coords": list(result.coords.keys()),
        "result_dims": list(result.dims),
    }


def probe_20_timedelta64_with_custom_index():
    """O04: polyval maintains custom index structure for timedelta64 coordinates"""
    td_values = np.array([0, 10, 20], dtype="timedelta64[s]")
    # Create with custom dimension name
    azimuth_time = xr.DataArray(
        td_values,
        coords={"time_index": td_values},
        dims=("time_index",)
    )
    
    polyfit_coefficients = xr.DataArray([1.0, 0.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    return {
        "input_dims": list(azimuth_time.dims),
        "input_coords": list(azimuth_time.coords.keys()),
        "result_dims": list(result.dims),
        "result_coords": list(result.coords.keys()),
        "shape": result.shape,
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
