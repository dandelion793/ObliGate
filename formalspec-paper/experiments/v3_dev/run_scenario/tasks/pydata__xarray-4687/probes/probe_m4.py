import numpy as np
import xarray as xr


def probe_01_dataarray_attrs_preserved():
    """O01: xr.where preserves attributes from input DataArray when called with DataArray arguments"""
    data = xr.DataArray(np.ones([10, 10], dtype=np.int8))
    data.attrs["attr_1"] = "test1"
    data.attrs["attr_2"] = "test2"
    result = xr.where(data == 1, 5, 0)
    return dict(result.attrs)


def probe_02_dataarray_attrs_preserved_minimal():
    """O01: xr.where preserves attributes from input DataArray in minimal case"""
    da = xr.DataArray(1)
    da.attrs['foo'] = 'bar'
    result = xr.where(da == 0, -1, da)
    return dict(result.attrs)


def probe_03_dataset_attrs_preserved():
    """O02: xr.where preserves attributes from input Dataset when called with Dataset arguments"""
    ds = xr.Dataset({"var": (("x",), [1, 2, 3])})
    ds.attrs["dataset_attr"] = "test"
    result = xr.where(ds.var == 1, 5, 0)
    # For Dataset, attrs are on the dataset itself, not individual variables
    # The where operation on a Dataset variable should preserve dataset attrs
    # We need to test where on a Dataset directly
    ds_with_attr = xr.Dataset({"var": (("x",), [1, 2, 3])})
    ds_with_attr.attrs["dataset_attr"] = "test"
    # xr.where on Dataset returns Dataset, so we check its attrs
    result_ds = xr.where(ds_with_attr == 1, 5, 0)
    return dict(result_ds.attrs)


def probe_04_variable_attrs_preserved():
    """O03: xr.where preserves attributes from input Variable when called with Variable arguments"""
    var = xr.Variable(("x",), [1, 2, 3])
    var.attrs["var_attr"] = "test"
    # xr.where on Variable should preserve attrs
    result_var = xr.where(var == 1, 5, 0)
    return dict(result_var.attrs)


def probe_05_scalar_inputs_no_attrs():
    """O04: xr.where maintains backward compatibility for scalar inputs (no attrs apply)"""
    da = xr.DataArray([1, 2, 3])
    # Using scalar condition and scalar values - no attrs to preserve
    result = xr.where(True, 5, 0)
    # Check that result is a DataArray (not scalar) but has no attrs
    return dict(result.attrs)


def probe_06_numpy_array_inputs_no_attrs():
    """O04: xr.where maintains backward compatibility for numpy array inputs (no attrs apply)"""
    np_arr = np.array([1, 2, 3])
    # xr.where with numpy arrays - no attrs to preserve
    result = xr.where(np_arr == 1, 5, 0)
    # Result should be numpy array, not DataArray, so no attrs attribute
    # But we need to return something observable - check if it has attrs attr
    return hasattr(result, 'attrs')


def probe_07_dataarray_dtype_preserved():
    """PRESERVE: xr.where maintains existing dtype behavior (not changing dtype preservation)"""
    data = xr.DataArray(np.ones([10, 10], dtype=np.int8))
    data.attrs["attr_1"] = "test1"
    result = xr.where(data == 1, 5, 0)
    return result.dtype.name


def probe_08_dataarray_name_preserved():
    """PRESERVE: xr.where preserves DataArray name (existing behavior must be maintained)"""
    data = xr.DataArray(np.ones([10, 10]), name="test_array")
    data.attrs["attr_1"] = "test1"
    result = xr.where(data == 1, 5, 0)
    return result.name


def probe_09_dataarray_coords_preserved():
    """PRESERVE: xr.where preserves DataArray coordinates (existing behavior must be maintained)"""
    data = xr.DataArray(
        np.ones([2, 2]), 
        coords={"x": [0, 1], "y": [0, 1]},
        dims=["x", "y"]
    )
    data.attrs["attr_1"] = "test1"
    result = xr.where(data == 1, 5, 0)
    # Check if coordinates are preserved by checking their existence
    return {"x_in_coords": "x" in result.coords, "y_in_coords": "y" in result.coords}


def probe_10_dataset_where_operation():
    """O02: xr.where on Dataset preserves dataset-level attributes"""
    ds = xr.Dataset(
        {"temp": (("time",), [20, 25, 30])},
        coords={"time": [0, 1, 2]}
    )
    ds.attrs["source"] = "test_data"
    # Apply where on the dataset
    result = xr.where(ds > 22, ds, 0)
    return dict(result.attrs)


def probe_11_variable_where_operation():
    """O03: xr.where on Variable preserves variable-level attributes"""
    var = xr.Variable(("x",), [1, 2, 3, 4])
    var.attrs["units"] = "meters"
    result = xr.where(var > 2, var, 0)
    return dict(result.attrs)


def probe_12_dataarray_with_multiple_attrs():
    """O01: xr.where preserves multiple attributes from DataArray"""
    da = xr.DataArray([1, 2, 3])
    da.attrs["a"] = 1
    da.attrs["b"] = "hello"
    da.attrs["c"] = [1, 2, 3]
    result = xr.where(da == 1, 10, 0)
    return dict(result.attrs)


def probe_13_dataarray_where_with_dataarray_args():
    """O01: xr.where preserves attributes when all args are DataArrays"""
    da1 = xr.DataArray([1, 2, 3])
    da1.attrs["from_da1"] = "yes"
    da2 = xr.DataArray([10, 20, 30])
    da2.attrs["from_da2"] = "yes"
    da3 = xr.DataArray([0, 0, 0])
    da3.attrs["from_da3"] = "yes"
    # xr.where(condition, x, y) where all are DataArrays
    result = xr.where(da1 == 2, da2, da3)
    return dict(result.attrs)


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
