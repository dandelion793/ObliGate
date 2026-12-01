import numpy as np
import xarray as xr


def probe_01_timedelta64_coord_basic():
    """O01: polyval with timedelta64 coordinate produces correct numerical results.
    Basic case matching MVCE structure but simplified for determinism.
    """
    # Create timedelta64 values: [0, 10, 20, 30, 40, 50] nanoseconds (to keep numbers small)
    values = np.array([0, 10, 20, 30, 40, 50], dtype="timedelta64[ns]")
    coord = xr.DataArray(values, coords={"t": values}, dims=("t",))
    
    # Simple polynomial: 1 + 2*x (so result should be [1, 21, 41, 61, 81, 101])
    coeffs = xr.DataArray([2.0, 1.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord, coeffs)
    return {
        "shape": result.shape,
        "dims": list(result.dims),
        "values": result.values.tolist()[:3],  # first 3 values for compactness
        "dtype": str(result.dtype),
    }


def probe_02_datetime64_coord_basic():
    """O03: _ensure_numeric preserves existing datetime64 conversion behavior.
    Check that datetime64 conversion still uses 1970-01-01 offset.
    """
    values = np.array(["2021-01-01", "2021-01-02"], dtype="datetime64[D]")
    da = xr.DataArray(values, dims=("time",))
    
    # This calls _ensure_numeric internally through polyval's preprocessing
    try:
        # Use dummy coeffs to trigger _ensure_numeric without full polyval logic
        coeffs = xr.DataArray([1.0], dims=("degree",))
        # We'll use a minimal polyval call that forces _ensure_numeric
        result = xr.polyval(da, coeffs)
        numeric_values = result.values
    except Exception:
        # Fallback: manually test _ensure_numeric if polyval fails
        from xarray.core.computation import _ensure_numeric
        numeric_da = _ensure_numeric(da)
        numeric_values = numeric_da.values
    
    return {
        "values": numeric_values.tolist(),
        "dtype": str(numeric_values.dtype),
    }


def probe_03_timedelta64_direct_data():
    """O02: _ensure_numeric converts timedelta64 arrays to numeric representation without datetime offsets.
    Test when DataArray contains timedelta64 data directly (not as coordinate).
    """
    values = np.array([0, 10, 20], dtype="timedelta64[ns]")
    da = xr.DataArray(values, dims=("x",))
    
    from xarray.core.computation import _ensure_numeric
    numeric_da = _ensure_numeric(da)
    
    return {
        "values": numeric_da.values.tolist(),
        "dtype": str(numeric_da.dtype),
        "is_float": np.issubdtype(numeric_da.dtype, np.floating),
    }


def probe_04_datetime64_with_coord():
    """O04: polyval maintains dimension order as input coordinate.
    Test dimension order preservation when coordinate has same name as dim.
    """
    values = np.array([0, 10, 20], dtype="timedelta64[ns]")
    coord_da = xr.DataArray(values, coords={"x": values}, dims=("x",))
    
    coeffs = xr.DataArray([1.0, 2.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord_da, coeffs)
    
    return {
        "input_dims": list(coord_da.dims),
        "result_dims": list(result.dims),
        "first_dim_matches": result.dims[0] == coord_da.dims[0],
    }


def probe_05_timedelta64_large_values():
    """O05: polyval handles timedelta64 coordinates producing results on order of millions, not 1e30.
    Test with larger timedelta values to check scaling.
    """
    # 1 second = 1e9 ns, so [0, 1e9, 2e9, 3e9] represents [0, 1, 2, 3] seconds
    values = np.array([0, 1000000000, 2000000000, 3000000000], dtype="timedelta64[ns]")
    coord = xr.DataArray(values, dims=("t",))
    
    # Polynomial: 1e6 * x + 1e6 (so result should be ~[1e6, 2e6, 3e6, 4e6])
    coeffs = xr.DataArray([1e6, 1e6], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord, coeffs)
    
    return {
        "max_abs_value": float(np.max(np.abs(result.values))),
        "order_of_magnitude": int(np.floor(np.log10(np.max(np.abs(result.values))))) if np.max(np.abs(result.values)) > 0 else 0,
        "values": result.values.tolist(),
    }


def probe_06_mixed_dtypes_in_dataset():
    """PRESERVE: _ensure_numeric handles Dataset with mixed dtypes correctly.
    Ensure datetime64 and timedelta64 in same Dataset are both converted.
    """
    from xarray.core.computation import _ensure_numeric
    
    ds = xr.Dataset({
        "dt64": (["x"], np.array(["2021-01-01"], dtype="datetime64[D]")),
        "td64": (["x"], np.array([10], dtype="timedelta64[ns]")),
        "float": (["x"], [1.0]),
    })
    
    numeric_ds = _ensure_numeric(ds)
    
    return {
        "dt64_dtype": str(numeric_ds["dt64"].dtype),
        "td64_dtype": str(numeric_ds["td64"].dtype),
        "float_dtype": str(numeric_ds["float"].dtype),
    }


def probe_07_1d_coord_vs_data_discrepancy():
    """O02 [A vs B vs D]: Different patches handle 1D DataArray with coordinate of same name differently.
    When coord.name exists in coord.coords and differs from coord.data, patches behave differently.
    """
    # Create DataArray where data and coordinate differ
    data_values = np.array([1, 2, 3], dtype="timedelta64[ns]")
    coord_values = np.array([10, 20, 30], dtype="timedelta64[ns]")
    
    coord_da = xr.DataArray(
        data_values,
        coords={"x": coord_values},
        dims=("x",)
    )
    coord_da.name = "x"  # Make name match dimension
    
    coeffs = xr.DataArray([1.0, 0.0], dims=("degree",), coords={"degree": [1, 0]})
    
    try:
        result = xr.polyval(coord_da, coeffs)
        return {
            "result_shape": result.shape,
            "result_values_first": float(result.values[0]) if result.size > 0 else None,
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_08_timedelta64_coord_with_offset_behavior():
    """O02 [C vs others]: Patch C uses different offset handling for timedelta64 (np.timedelta64(0)).
    Test whether timedelta64 conversion uses zero offset vs other approaches.
    """
    values = np.array([1, 2, 3], dtype="timedelta64[s]")  # seconds, not ns
    coord = xr.DataArray(values, dims=("t",))
    
    from xarray.core.computation import _ensure_numeric
    numeric_da = _ensure_numeric(coord)
    
    # Check if conversion preserved relative differences
    original_diffs = np.diff(values.astype("int64"))
    numeric_diffs = np.diff(numeric_da.values.astype("int64"))
    
    return {
        "original_diffs": original_diffs.tolist(),
        "numeric_diffs": numeric_diffs.tolist(),
        "diffs_equal": np.array_equal(original_diffs, numeric_diffs),
        "numeric_values": numeric_da.values.tolist(),
    }


def probe_09_datetime64_coord_with_custom_offset():
    """O03 [B vs others]: Patch B explicitly handles datetime64 coordinate with custom offset.
    Test behavior when datetime64 coordinate has different epoch than 1970-01-01.
    """
    # Use epoch 2000-01-01 instead of 1970-01-01
    values = np.array(["2000-01-01", "2000-01-02"], dtype="datetime64[D]")
    coord = xr.DataArray(values, coords={"t": values}, dims=("t",))
    
    from xarray.core.computation import _ensure_numeric
    numeric_da = _ensure_numeric(coord)
    
    return {
        "values": numeric_da.values.tolist(),
        "min_value": float(numeric_da.values.min()),
        "max_value": float(numeric_da.values.max()),
    }


def probe_10_polyval_dimension_order_preservation():
    """O04 [D vs others]: Patch D explicitly handles dimension order for 1D DataArrays with coordinate.
    Test that result dimensions match input coordinate dimensions exactly.
    """
    # Create coordinate with multiple dimensions to test ordering
    values = np.array([[0, 10], [20, 30]], dtype="timedelta64[ns]")
    coord = xr.DataArray(values, coords={"x": [0, 1], "y": [0, 1]}, dims=("x", "y"))
    
    coeffs = xr.DataArray([1.0, 2.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord, coeffs)
    
    return {
        "input_dims": list(coord.dims),
        "result_dims": list(result.dims),
        "dims_match": list(coord.dims) == list(result.dims),
        "result_shape": result.shape,
    }


def probe_11_timedelta64_ns_vs_us_conversion():
    """O02 [A vs C vs D]: Different patches handle timedelta64 unit conversion differently.
    Test conversion consistency across different timedelta64 units.
    """
    # Test with microseconds
    values_us = np.array([1, 2, 3], dtype="timedelta64[us]")
    da_us = xr.DataArray(values_us, dims=("t",))
    
    # Test with nanoseconds  
    values_ns = np.array([1000, 2000, 3000], dtype="timedelta64[ns]")
    da_ns = xr.DataArray(values_ns, dims=("t",))
    
    from xarray.core.computation import _ensure_numeric
    numeric_us = _ensure_numeric(da_us)
    numeric_ns = _ensure_numeric(da_ns)
    
    # They should be equivalent (1us = 1000ns)
    return {
        "us_values": numeric_us.values.tolist(),
        "ns_values": numeric_ns.values.tolist(),
        "ratio_consistent": abs(numeric_us.values[0] / numeric_ns.values[0] - 1.0) < 1e-10 if numeric_ns.values[0] != 0 else False,
    }


def probe_12_empty_timedelta64_array():
    """PRESERVE: Edge case - empty timedelta64 array handling.
    Ensure empty arrays don't crash and maintain type safety.
    """
    values = np.array([], dtype="timedelta64[ns]")
    coord = xr.DataArray(values, dims=("t",))
    
    coeffs = xr.DataArray([1.0], dims=("degree",))
    
    try:
        result = xr.polyval(coord, coeffs)
        return {
            "result_shape": result.shape,
            "result_size": result.size,
            "result_dtype": str(result.dtype),
        }
    except Exception as e:
        return {"error": str(type(e).__name__)}


def probe_13_polyval_with_scalar_coefficients():
    """PRESERVE: Basic polyval functionality with scalar coefficients should work.
    Ensure core polynomial evaluation isn't broken.
    """
    coord = xr.DataArray([1, 2, 3], dims=("x",))
    coeffs = xr.DataArray([2.0, 1.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord, coeffs)
    
    return {
        "values": result.values.tolist(),
        "expected": [3.0, 5.0, 7.0],  # 2*x + 1
        "matches_expected": np.allclose(result.values, [3.0, 5.0, 7.0]),
    }


def probe_14_timedelta64_coordinate_name_mismatch():
    """O04 [B vs D]: Patches B and D have different logic for when to use coordinate vs data.
    Test when coordinate name doesn't match dimension name.
    """
    values = np.array([0, 10, 20], dtype="timedelta64[ns]")
    # Coordinate name 'time' doesn't match dimension 't'
    coord = xr.DataArray(values, coords={"time": values}, dims=("t",))
    
    coeffs = xr.DataArray([1.0, 0.0], dims=("degree",), coords={"degree": [1, 0]})
    
    result = xr.polyval(coord, coeffs)
    
    return {
        "input_dims": list(coord.dims),
        "result_dims": list(result.dims),
        "coord_name_in_coords": "time" in coord.coords,
        "result_shape": result.shape,
    }


def probe_15_high_degree_polynomial():
    """O05: Test high-degree polynomial to ensure numerical stability isn't compromised.
    Large coefficients should produce reasonable results, not overflow.
    """
    values = np.array([0, 1, 2], dtype="timedelta64[ns]")
    coord = xr.DataArray(values, dims=("t",))
    
    # High degree but reasonable coefficients: x^2 + 1000*x + 1000000
    coeffs = xr.DataArray([1.0, 1000.0, 1000000.0], dims=("degree",), coords={"degree": [2, 1, 0]})
    
    result = xr.polyval(coord, coeffs)
    
    return {
        "values": result.values.tolist(),
        "max_abs_value": float(np.max(np.abs(result.values))),
        "has_overflow": np.any(np.isinf(result.values)) or np.any(np.isnan(result.values)),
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
