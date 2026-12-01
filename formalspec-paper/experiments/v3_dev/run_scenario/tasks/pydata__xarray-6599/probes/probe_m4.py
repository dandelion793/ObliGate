import numpy as np
import xarray as xr


def probe_01_timedelta64_polyval_correctness():
    """O01: polyval with timedelta64 coordinates produces correct numerical results matching xarray=2022.3.0
    O05: polyval handles timedelta64 coordinates with values like [0, 10, 20, 30, 40, 50] seconds correctly, producing results on the order of millions (not 1e30)
    """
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
    # Return the first few values to check correctness without requiring exact floating point match
    # The key is that values should be ~millions, not ~1e30
    return {
        "shape": result.shape,
        "first_row": result[0].values.tolist(),
        "first_value": float(result[0, 0]),
        "last_value": float(result[-1, -1]),
        "dtype": str(result.dtype),
    }


def probe_02_timedelta64_dimension_order():
    """O04: polyval maintains the same dimension order as the input coordinate when the coordinate is a DataArray"""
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
    # Check that the result dimensions are in order: azimuth_time first, then axis
    # In correct behavior, dims should be ('azimuth_time', 'axis')
    return {
        "dims": list(result.dims),
        "coord_dims": list(azimuth_time.dims),
        "result_shape": result.shape,
    }


def probe_03_datetime64_conversion_preserved():
    """O03: _ensure_numeric preserves existing datetime64 conversion behavior using datetime_to_numeric with the specified offset"""
    # This probe tests that datetime64 conversion still works correctly
    # by using a simple datetime64 array and checking polyval behavior
    import xarray.core.computation as comp
    
    # Create a simple datetime64 array
    dates = np.array(["2020-01-01", "2020-01-02", "2020-01-03"], dtype="datetime64[D]")
    da = xr.DataArray(dates, dims="time", coords={"time": dates})
    
    # Simple coefficients for linear polynomial: y = 2*x + 1
    coeffs = xr.DataArray([2.0, 1.0], dims="degree", coords={"degree": [1, 0]})
    
    # polyval should work with datetime64 coordinates
    result = xr.polyval(da, coeffs)
    
    # The result should be numeric and have reasonable values
    # For datetime64[D], the numeric representation is days since epoch
    # So values should be around 2*18262 + 1 = ~36525 for 2020-01-01 (epoch is 1970-01-01)
    return {
        "shape": result.shape,
        "first_value": float(result[0]),
        "dtype": str(result.dtype),
    }


def probe_04_timedelta64_numeric_conversion():
    """O02: _ensure_numeric converts timedelta64 arrays to their numeric representation (e.g., timedelta64[ns] values should become float64 values representing nanoseconds) without applying datetime offsets"""
    # Test that timedelta64 conversion produces expected numeric values
    # Create timedelta64 array: [0, 10, 20, 30, 40, 50] seconds
    td_values = np.array([0, 10, 20, 30, 40, 50], dtype="timedelta64[s]")
    da = xr.DataArray(td_values, dims="time", coords={"time": td_values})
    
    # Simple linear polynomial: y = 1e-9 * x + 0 (should give us nanoseconds as floats)
    coeffs = xr.DataArray([1e-9, 0.0], dims="degree", coords={"degree": [1, 0]})
    
    result = xr.polyval(da, coeffs)
    
    # With correct conversion, 10 seconds should become 10e9 nanoseconds, times 1e-9 = 10.0
    # So result should be approximately [0, 10, 20, 30, 40, 50]
    return {
        "values": result.values.tolist(),
        "shape": result.shape,
        "dtype": str(result.dtype),
    }


def probe_05_timedelta64_ns_precision():
    """O02: _ensure_numeric converts timedelta64[ns] arrays to float64 nanoseconds correctly"""
    # Test with nanosecond precision timedelta64
    td_values = np.array([0, 1000000000, 2000000000], dtype="timedelta64[ns]")  # 0, 1, 2 seconds
    da = xr.DataArray(td_values, dims="time", coords={"time": td_values})
    
    # Simple identity polynomial: y = 1*x + 0
    coeffs = xr.DataArray([1.0, 0.0], dims="degree", coords={"degree": [1, 0]})
    
    result = xr.polyval(da, coeffs)
    
    # Should return approximately [0, 1e9, 2e9] but converted to float64
    return {
        "values": [float(v) for v in result.values],
        "shape": result.shape,
    }


def probe_06_polyval_output_shape_consistency():
    """PRESERVE: polyval output shape consistency with coordinate dimensions"""
    # This tests that the behavior already working is preserved
    # Using the original MVCE but checking shape consistency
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
        [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]],
        dims=("degree", "axis"),
        coords={"axis": [0, 1, 2], "degree": [1, 0]},
    )

    result = xr.polyval(azimuth_time, polyfit_coefficients)
    
    # Original behavior: result should have dims (azimuth_time, axis) with shape (3, 3)
    return {
        "input_shape": azimuth_time.shape,
        "coeff_shape": polyfit_coefficients.shape,
        "result_shape": result.shape,
        "result_dims": list(result.dims),
    }


def probe_07_timedelta64_small_values_correctness():
    """O05: polyval handles small timedelta64 values correctly (seconds scale)"""
    # Test with small timedelta64 values that should produce reasonable results
    # [0, 1, 2, 3, 4, 5] seconds
    td_values = np.array([0, 1, 2, 3, 4, 5], dtype="timedelta64[s]")
    da = xr.DataArray(td_values, dims="time", coords={"time": td_values})
    
    # Quadratic polynomial: y = 1000*x^2 + 2000*x + 3000
    coeffs = xr.DataArray([1000.0, 2000.0, 3000.0], dims="degree", coords={"degree": [2, 1, 0]})
    
    result = xr.polyval(da, coeffs)
    
    # Expected values: [3000, 1000+2000+3000=6000, 4000+4000+3000=11000, ...]
    return {
        "computed_values": [float(v) for v in result.values],
        "expected_range": [3000, 15000],
    }


def probe_08_datetime64_vs_timedelta64_comparison():
    """PRESERVE: datetime64 and timedelta64 both work with polyval, with appropriate conversions"""
    # Compare behavior between datetime64 and timedelta64 inputs
    # datetime64 case
    dates = np.array(["2020-01-01", "2020-01-02", "2020-01-03"], dtype="datetime64[D]")
    da_dt = xr.DataArray(dates, dims="time", coords={"time": dates})
    
    # timedelta64 case
    td_values = np.array([0, 1, 2], dtype="timedelta64[D]")
    da_td = xr.DataArray(td_values, dims="time", coords={"time": td_values})
    
    # Same simple linear coefficients
    coeffs = xr.DataArray([1.0, 0.0], dims="degree", coords={"degree": [1, 0]})
    
    result_dt = xr.polyval(da_dt, coeffs)
    result_td = xr.polyval(da_td, coeffs)
    
    return {
        "datetime64_shape": result_dt.shape,
        "timedelta64_shape": result_td.shape,
        "datetime64_dtype": str(result_dt.dtype),
        "timedelta64_dtype": str(result_td.dtype),
        "both_computed": True,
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
